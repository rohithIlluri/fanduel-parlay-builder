#!/usr/bin/env python3
"""
Live Parlay Tracker - Simple TUI for checking parlay status

Usage:
    python src/live_tracker.py                    # Check all legs
    python src/live_tracker.py --match "Dortmund" # Filter by match
    python src/live_tracker.py --refresh 30       # Auto-refresh every 30s
    python src/live_tracker.py --manual           # Enter scores manually
"""

import json
import argparse
import re
import sys
import time
from datetime import datetime
from dataclasses import dataclass, field
from typing import List, Dict, Optional, Tuple
from enum import Enum

# Check for rich library
try:
    from rich.console import Console
    from rich.table import Table
    from rich.panel import Panel
    from rich.layout import Layout
    from rich.text import Text
    from rich.live import Live
    from rich.prompt import Prompt, IntPrompt
    from rich import box
    RICH_AVAILABLE = True
except ImportError:
    RICH_AVAILABLE = False
    print("Note: Install 'rich' for better TUI: pip install rich")


class LegStatus(Enum):
    """Status of a parlay leg."""
    PENDING = "PENDING"
    LIVE = "LIVE"
    WON = "WON"
    LOST = "LOST"
    PUSH = "PUSH"


class ParlayStatus(Enum):
    """Overall parlay status."""
    PENDING = "PENDING"
    ALIVE = "ALIVE"
    DEAD = "DEAD"
    WON = "WON"


@dataclass
class LiveStats:
    """Live match statistics."""
    home_score: int = 0
    away_score: int = 0
    minute: int = 0
    status: str = "scheduled"  # scheduled, live, finished
    home_shots_on_target: int = 0
    away_shots_on_target: int = 0
    home_corners: int = 0
    away_corners: int = 0


@dataclass
class TrackedLeg:
    """A parlay leg with tracking info."""
    leg_num: int
    match: str
    home_team: str
    away_team: str
    league: str
    selection: str
    category: str
    odds: int
    verified: bool

    status: LegStatus = LegStatus.PENDING
    progress: float = 0.0
    current_value: str = ""
    target_value: str = ""
    notes: str = ""


@dataclass
class MatchTracker:
    """Tracks a single match with all its legs."""
    match_name: str
    home_team: str
    away_team: str
    league: str
    kickoff: str
    live_stats: LiveStats = field(default_factory=LiveStats)
    legs: List[TrackedLeg] = field(default_factory=list)


class LegEvaluator:
    """Evaluates leg status based on live stats."""

    def evaluate(self, leg: TrackedLeg, stats: LiveStats) -> Tuple[LegStatus, float, str, str]:
        """
        Evaluate a leg's status.
        Returns: (status, progress_percent, current_value, target_value)
        """
        selection = leg.selection.lower()
        category = leg.category

        # Dispatch to category handler
        if category == "goals":
            return self._eval_goals(leg, stats)
        elif category == "btts":
            return self._eval_btts(leg, stats)
        elif category == "team_goals":
            return self._eval_team_goals(leg, stats)
        elif category == "shots_on_target":
            return self._eval_sot(leg, stats)
        elif category == "corners":
            return self._eval_corners(leg, stats)
        elif category == "wins":
            return self._eval_wins(leg, stats)
        elif category == "double_chance":
            return self._eval_double_chance(leg, stats)
        else:
            return LegStatus.PENDING, 0.0, "?", "?"

    def _eval_goals(self, leg: TrackedLeg, stats: LiveStats) -> Tuple[LegStatus, float, str, str]:
        """Evaluate Over X.5 Goals."""
        total = stats.home_score + stats.away_score

        # Parse threshold (e.g., "Over 1.5 Goals" -> 1.5)
        match = re.search(r'over\s+(\d+\.?\d*)', leg.selection.lower())
        if not match:
            return LegStatus.PENDING, 0.0, str(total), "?"

        threshold = float(match.group(1))
        current = str(total)
        target = str(threshold)

        if total > threshold:
            return LegStatus.WON, 100.0, current, target
        elif stats.status == "finished":
            return LegStatus.LOST, (total / (threshold + 1)) * 100, current, target
        elif stats.status == "live":
            progress = min(99, (total / (threshold + 1)) * 100)
            return LegStatus.LIVE, progress, current, target
        else:
            return LegStatus.PENDING, 0.0, current, target

    def _eval_btts(self, leg: TrackedLeg, stats: LiveStats) -> Tuple[LegStatus, float, str, str]:
        """Evaluate Both Teams To Score."""
        home_scored = stats.home_score > 0
        away_scored = stats.away_score > 0
        both = home_scored and away_scored

        is_yes = "yes" in leg.selection.lower()
        current = f"{stats.home_score}-{stats.away_score}"
        target = "BTTS" if is_yes else "No BTTS"

        if is_yes:
            if both:
                return LegStatus.WON, 100.0, current, target
            elif stats.status == "finished":
                return LegStatus.LOST, 50 if (home_scored or away_scored) else 0, current, target
            elif stats.status == "live":
                progress = (50 if home_scored else 0) + (50 if away_scored else 0)
                return LegStatus.LIVE, progress, current, target
        else:  # BTTS No
            if both:
                return LegStatus.LOST, 0.0, current, target
            elif stats.status == "finished":
                return LegStatus.WON, 100.0, current, target
            elif stats.status == "live":
                return LegStatus.LIVE, 50.0, current, target

        return LegStatus.PENDING, 0.0, current, target

    def _eval_team_goals(self, leg: TrackedLeg, stats: LiveStats) -> Tuple[LegStatus, float, str, str]:
        """Evaluate team-specific goal totals."""
        selection = leg.selection.lower()

        # Determine which team
        if leg.home_team.lower() in selection:
            goals = stats.home_score
            team = leg.home_team
        else:
            goals = stats.away_score
            team = leg.away_team

        # Parse threshold
        match = re.search(r'over\s+(\d+\.?\d*)', selection)
        if not match:
            return LegStatus.PENDING, 0.0, str(goals), "?"

        threshold = float(match.group(1))
        current = f"{team}: {goals}"
        target = str(threshold)

        if goals > threshold:
            return LegStatus.WON, 100.0, current, target
        elif stats.status == "finished":
            return LegStatus.LOST, (goals / (threshold + 1)) * 100, current, target
        elif stats.status == "live":
            progress = min(99, (goals / (threshold + 1)) * 100)
            return LegStatus.LIVE, progress, current, target

        return LegStatus.PENDING, 0.0, current, target

    def _eval_sot(self, leg: TrackedLeg, stats: LiveStats) -> Tuple[LegStatus, float, str, str]:
        """Evaluate Shots on Target."""
        selection = leg.selection.lower()
        total_sot = stats.home_shots_on_target + stats.away_shots_on_target

        # Check if team-specific or match total
        if leg.home_team.lower() in selection:
            sot = stats.home_shots_on_target
            label = leg.home_team
        elif leg.away_team.lower() in selection:
            sot = stats.away_shots_on_target
            label = leg.away_team
        else:
            sot = total_sot
            label = "Match"

        # Parse threshold (e.g., "8+ Shots" -> 8)
        match = re.search(r'(\d+)\+', selection)
        if not match:
            return LegStatus.PENDING, 0.0, str(sot), "?"

        threshold = int(match.group(1))
        current = f"{label}: {sot}"
        target = f"{threshold}+"

        if sot >= threshold:
            return LegStatus.WON, 100.0, current, target
        elif stats.status == "finished":
            return LegStatus.LOST, (sot / threshold) * 100, current, target
        elif stats.status == "live":
            progress = min(99, (sot / threshold) * 100)
            return LegStatus.LIVE, progress, current, target

        return LegStatus.PENDING, 0.0, current, target

    def _eval_corners(self, leg: TrackedLeg, stats: LiveStats) -> Tuple[LegStatus, float, str, str]:
        """Evaluate corner totals."""
        total = stats.home_corners + stats.away_corners

        # Parse threshold
        match = re.search(r'over\s+(\d+)', leg.selection.lower())
        if not match:
            return LegStatus.PENDING, 0.0, str(total), "?"

        threshold = int(match.group(1))
        current = str(total)
        target = str(threshold)

        if total > threshold:
            return LegStatus.WON, 100.0, current, target
        elif stats.status == "finished":
            return LegStatus.LOST, (total / (threshold + 1)) * 100, current, target
        elif stats.status == "live":
            progress = min(99, (total / (threshold + 1)) * 100)
            return LegStatus.LIVE, progress, current, target

        return LegStatus.PENDING, 0.0, current, target

    def _eval_wins(self, leg: TrackedLeg, stats: LiveStats) -> Tuple[LegStatus, float, str, str]:
        """Evaluate moneyline/win bets."""
        selection = leg.selection.lower()
        score = f"{stats.home_score}-{stats.away_score}"

        home_win = stats.home_score > stats.away_score
        away_win = stats.away_score > stats.home_score
        draw = stats.home_score == stats.away_score

        # Determine which team bet on
        bet_home = leg.home_team.lower() in selection
        bet_away = leg.away_team.lower() in selection

        if bet_home:
            target = f"{leg.home_team} Win"
            if home_win and stats.status == "finished":
                return LegStatus.WON, 100.0, score, target
            elif (away_win or draw) and stats.status == "finished":
                return LegStatus.LOST, 0.0, score, target
            elif stats.status == "live":
                if home_win:
                    return LegStatus.LIVE, 75.0, score, target
                elif draw:
                    return LegStatus.LIVE, 50.0, score, target
                else:
                    return LegStatus.LIVE, 25.0, score, target
        elif bet_away:
            target = f"{leg.away_team} Win"
            if away_win and stats.status == "finished":
                return LegStatus.WON, 100.0, score, target
            elif (home_win or draw) and stats.status == "finished":
                return LegStatus.LOST, 0.0, score, target
            elif stats.status == "live":
                if away_win:
                    return LegStatus.LIVE, 75.0, score, target
                elif draw:
                    return LegStatus.LIVE, 50.0, score, target
                else:
                    return LegStatus.LIVE, 25.0, score, target

        return LegStatus.PENDING, 0.0, score, "?"

    def _eval_double_chance(self, leg: TrackedLeg, stats: LiveStats) -> Tuple[LegStatus, float, str, str]:
        """Evaluate double chance bets."""
        selection = leg.selection.lower()
        score = f"{stats.home_score}-{stats.away_score}"

        home_win = stats.home_score > stats.away_score
        away_win = stats.away_score > stats.home_score
        draw = stats.home_score == stats.away_score

        # Parse what's covered
        covers_home = leg.home_team.lower() in selection
        covers_away = leg.away_team.lower() in selection
        covers_draw = "draw" in selection

        target = leg.selection

        if stats.status == "finished":
            if (home_win and covers_home) or (away_win and covers_away) or (draw and covers_draw):
                return LegStatus.WON, 100.0, score, target
            else:
                return LegStatus.LOST, 0.0, score, target
        elif stats.status == "live":
            # Currently winning?
            if (home_win and covers_home) or (away_win and covers_away) or (draw and covers_draw):
                return LegStatus.LIVE, 80.0, score, target
            else:
                return LegStatus.LIVE, 40.0, score, target

        return LegStatus.PENDING, 0.0, score, target


class LiveTracker:
    """Main tracker class."""

    def __init__(self, parlay_file: str):
        self.parlay_file = parlay_file
        self.matches: Dict[str, MatchTracker] = {}
        self.evaluator = LegEvaluator()
        self.console = Console() if RICH_AVAILABLE else None
        self.parlay_data = {}

    def load_parlay(self) -> None:
        """Load parlay from JSON file."""
        with open(self.parlay_file, 'r') as f:
            self.parlay_data = json.load(f)

        # Build match trackers
        for match_info in self.parlay_data.get('matches', []):
            name = match_info['name']
            parts = name.split(' vs ')
            home = parts[0].strip() if parts else name
            away = parts[1].strip() if len(parts) > 1 else ""

            self.matches[name] = MatchTracker(
                match_name=name,
                home_team=home,
                away_team=away,
                league=match_info['league'],
                kickoff=match_info.get('kickoff', ''),
            )

        # Add legs to matches
        for sel in self.parlay_data.get('selections', []):
            match_name = sel['match']
            if match_name not in self.matches:
                continue

            match = self.matches[match_name]
            parts = match_name.split(' vs ')
            home = parts[0].strip() if parts else match_name
            away = parts[1].strip() if len(parts) > 1 else ""

            leg = TrackedLeg(
                leg_num=sel['leg'],
                match=match_name,
                home_team=home,
                away_team=away,
                league=sel['league'],
                selection=sel['selection'],
                category=sel['category'],
                odds=sel['odds'],
                verified=sel.get('verified', False),
                notes=sel.get('notes', '')
            )
            match.legs.append(leg)

    def update_match_stats(self, match_name: str, stats: LiveStats) -> None:
        """Update stats for a match and re-evaluate legs."""
        if match_name not in self.matches:
            return

        match = self.matches[match_name]
        match.live_stats = stats

        # Re-evaluate all legs for this match
        for leg in match.legs:
            status, progress, current, target = self.evaluator.evaluate(leg, stats)
            leg.status = status
            leg.progress = progress
            leg.current_value = current
            leg.target_value = target

    def get_parlay_status(self) -> Tuple[ParlayStatus, int, int, int]:
        """Get overall parlay status. Returns (status, won, lost, pending)."""
        won = 0
        lost = 0
        pending = 0

        for match in self.matches.values():
            for leg in match.legs:
                if leg.status == LegStatus.WON:
                    won += 1
                elif leg.status == LegStatus.LOST:
                    lost += 1
                else:
                    pending += 1

        if lost > 0:
            return ParlayStatus.DEAD, won, lost, pending
        elif pending == 0 and won > 0:
            return ParlayStatus.WON, won, lost, pending
        elif won > 0:
            return ParlayStatus.ALIVE, won, lost, pending
        else:
            return ParlayStatus.PENDING, won, lost, pending

    def manual_input(self) -> None:
        """Prompt user to enter match scores manually."""
        print("\n=== MANUAL SCORE ENTRY ===")
        print("Enter scores for each match. Press Enter to skip.\n")

        for match_name, match in self.matches.items():
            print(f"\n{match_name} ({match.league})")
            print("-" * 40)

            try:
                status_input = input("  Status (s=scheduled, l=live, f=finished) [s]: ").strip().lower()
                if status_input == 'f':
                    status = "finished"
                elif status_input == 'l':
                    status = "live"
                else:
                    status = "scheduled"

                if status in ("live", "finished"):
                    home_score = input(f"  {match.home_team} score [0]: ").strip()
                    home_score = int(home_score) if home_score else 0

                    away_score = input(f"  {match.away_team} score [0]: ").strip()
                    away_score = int(away_score) if away_score else 0

                    minute = input("  Minute [0]: ").strip()
                    minute = int(minute) if minute else 0

                    # Optional stats
                    print("  (Optional stats - press Enter to skip)")
                    home_sot = input(f"  {match.home_team} shots on target [0]: ").strip()
                    home_sot = int(home_sot) if home_sot else 0

                    away_sot = input(f"  {match.away_team} shots on target [0]: ").strip()
                    away_sot = int(away_sot) if away_sot else 0

                    corners = input("  Total corners [0]: ").strip()
                    corners = int(corners) if corners else 0

                    stats = LiveStats(
                        home_score=home_score,
                        away_score=away_score,
                        minute=minute,
                        status=status,
                        home_shots_on_target=home_sot,
                        away_shots_on_target=away_sot,
                        home_corners=corners // 2,
                        away_corners=corners - (corners // 2)
                    )
                    self.update_match_stats(match_name, stats)
                else:
                    # Keep as scheduled
                    self.update_match_stats(match_name, LiveStats(status="scheduled"))

            except (ValueError, KeyboardInterrupt):
                print("  Skipped.")
                continue

    def display_simple(self) -> None:
        """Simple text display without Rich."""
        parlay_status, won, lost, pending = self.get_parlay_status()
        stake = self.parlay_data.get('stake', 10.0)
        multiplier = self.parlay_data.get('summary', {}).get('combined_multiplier', 1.0)

        print("\n" + "=" * 80)
        print(f"  PARLAY STATUS: {parlay_status.value}")
        print(f"  Won: {won} | Lost: {lost} | Pending: {pending}")
        print(f"  Stake: ${stake:.2f} | Potential: ${stake * multiplier:,.2f}")
        print("=" * 80)

        for match_name, match in self.matches.items():
            stats = match.live_stats
            score = f"{stats.home_score}-{stats.away_score}" if stats.status != "scheduled" else "vs"
            status_str = f"({stats.minute}')" if stats.status == "live" else f"[{stats.status}]"

            print(f"\n{match.home_team} {score} {match.away_team} {status_str}")
            print("-" * 60)

            for leg in match.legs:
                status_symbol = {
                    LegStatus.WON: "[WIN]",
                    LegStatus.LOST: "[LOST]",
                    LegStatus.LIVE: "[LIVE]",
                    LegStatus.PENDING: "[---]"
                }.get(leg.status, "[---]")

                odds_str = f"+{leg.odds}" if leg.odds > 0 else str(leg.odds)
                print(f"  {leg.leg_num:2}. {leg.selection:<30} {odds_str:<7} {status_symbol}")
                if leg.current_value:
                    print(f"      Current: {leg.current_value} | Target: {leg.target_value}")

        print("\n" + "=" * 80)

    def display_rich(self) -> None:
        """Rich TUI display."""
        if not RICH_AVAILABLE:
            return self.display_simple()

        console = self.console
        parlay_status, won, lost, pending = self.get_parlay_status()
        stake = self.parlay_data.get('stake', 10.0)
        multiplier = self.parlay_data.get('summary', {}).get('combined_multiplier', 1.0)

        # Status colors
        status_colors = {
            ParlayStatus.PENDING: "white",
            ParlayStatus.ALIVE: "green",
            ParlayStatus.DEAD: "red",
            ParlayStatus.WON: "bold green",
        }
        leg_colors = {
            LegStatus.WON: "green",
            LegStatus.LOST: "red",
            LegStatus.LIVE: "yellow",
            LegStatus.PENDING: "dim white",
        }

        console.clear()

        # Header panel
        status_color = status_colors.get(parlay_status, "white")
        header = Text()
        header.append("PARLAY STATUS: ", style="bold")
        header.append(parlay_status.value, style=status_color)
        header.append(f"\nWon: {won} ", style="green")
        header.append(f"| Lost: {lost} ", style="red")
        header.append(f"| Pending: {pending}", style="yellow")
        header.append(f"\nStake: ${stake:.2f} | Potential: ${stake * multiplier:,.2f}")

        console.print(Panel(header, title="LIVE PARLAY TRACKER", border_style=status_color))

        # Match tables
        for match_name, match in self.matches.items():
            stats = match.live_stats

            # Match header
            if stats.status == "live":
                score_text = f"{stats.home_score} - {stats.away_score} ({stats.minute}')"
                match_style = "yellow"
            elif stats.status == "finished":
                score_text = f"{stats.home_score} - {stats.away_score} (FT)"
                match_style = "dim"
            else:
                score_text = "vs"
                match_style = "blue"

            title = f"{match.home_team} {score_text} {match.away_team} | {match.league}"

            # Legs table
            table = Table(
                title=title,
                title_style=match_style,
                box=box.ROUNDED,
                show_header=True,
                header_style="bold",
                expand=True
            )

            table.add_column("#", width=3, justify="right")
            table.add_column("Selection", width=30)
            table.add_column("Odds", width=7, justify="right")
            table.add_column("Status", width=8, justify="center")
            table.add_column("Progress", width=20)
            table.add_column("Current", width=15)

            for leg in match.legs:
                leg_color = leg_colors.get(leg.status, "white")
                odds_str = f"+{leg.odds}" if leg.odds > 0 else str(leg.odds)

                # Progress bar
                filled = int(leg.progress / 10)
                empty = 10 - filled
                if leg.status == LegStatus.WON:
                    bar_color = "green"
                elif leg.status == LegStatus.LOST:
                    bar_color = "red"
                else:
                    bar_color = "yellow"

                progress_bar = Text()
                progress_bar.append("[")
                progress_bar.append("█" * filled, style=bar_color)
                progress_bar.append("░" * empty, style="dim")
                progress_bar.append(f"] {leg.progress:.0f}%")

                table.add_row(
                    str(leg.leg_num),
                    leg.selection,
                    odds_str,
                    Text(leg.status.value, style=leg_color),
                    progress_bar,
                    leg.current_value or "-"
                )

            console.print(table)
            console.print()

        # Footer
        console.print(f"[dim]Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}[/dim]")
        console.print("[dim]Commands: 'm' = manual input, 'q' = quit, Enter = refresh[/dim]")


def main():
    parser = argparse.ArgumentParser(
        description='Live Parlay Tracker - Check your parlay status',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python src/live_tracker.py                  # Interactive mode
  python src/live_tracker.py --manual         # Enter scores manually
  python src/live_tracker.py --demo           # Demo with sample scores
        """
    )
    parser.add_argument('--file', '-f', type=str,
                        default='data/parlay-feb1-2026.json',
                        help='Path to parlay JSON file')
    parser.add_argument('--manual', '-m', action='store_true',
                        help='Enter match scores manually')
    parser.add_argument('--demo', '-d', action='store_true',
                        help='Run with demo scores')
    parser.add_argument('--refresh', '-r', type=int, default=0,
                        help='Auto-refresh interval in seconds (0=disabled)')

    args = parser.parse_args()

    try:
        tracker = LiveTracker(args.file)
        tracker.load_parlay()
    except FileNotFoundError:
        print(f"Error: File not found: {args.file}")
        print("Run from project root: python src/live_tracker.py")
        return 1
    except json.JSONDecodeError as e:
        print(f"Error: Invalid JSON: {e}")
        return 1

    # Demo mode - set some example scores
    if args.demo:
        demo_stats = {
            "Dortmund vs Heidenheim": LiveStats(
                home_score=3, away_score=1, minute=78, status="live",
                home_shots_on_target=7, away_shots_on_target=3,
                home_corners=5, away_corners=2
            ),
            "Real Madrid vs Rayo": LiveStats(
                home_score=2, away_score=0, minute=65, status="live",
                home_shots_on_target=6, away_shots_on_target=2,
                home_corners=7, away_corners=4
            ),
            "Man Utd vs Fulham": LiveStats(
                home_score=2, away_score=1, minute=90, status="finished",
                home_shots_on_target=5, away_shots_on_target=3,
            ),
            "Inter vs Cremonese": LiveStats(
                home_score=3, away_score=0, minute=90, status="finished",
                home_shots_on_target=8, away_shots_on_target=1,
            ),
            "Tottenham vs Man City": LiveStats(
                home_score=1, away_score=2, minute=55, status="live",
            ),
        }
        for match_name, stats in demo_stats.items():
            tracker.update_match_stats(match_name, stats)

        tracker.display_rich() if RICH_AVAILABLE else tracker.display_simple()
        return 0

    # Manual input mode
    if args.manual:
        tracker.manual_input()
        tracker.display_rich() if RICH_AVAILABLE else tracker.display_simple()
        return 0

    # Interactive mode
    print("Live Parlay Tracker")
    print("=" * 40)
    print("Press 'm' for manual input, 'q' to quit, Enter to refresh")
    print()

    while True:
        tracker.display_rich() if RICH_AVAILABLE else tracker.display_simple()

        if args.refresh > 0:
            print(f"\nAuto-refresh in {args.refresh} seconds...")
            time.sleep(args.refresh)
        else:
            try:
                cmd = input("\nCommand: ").strip().lower()
                if cmd == 'q':
                    break
                elif cmd == 'm':
                    tracker.manual_input()
            except KeyboardInterrupt:
                break

    print("\nGoodbye!")
    return 0


if __name__ == '__main__':
    sys.exit(main())
