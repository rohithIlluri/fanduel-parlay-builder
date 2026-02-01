#!/usr/bin/env python3
"""
FanDuel Parlay Calculator

Calculates parlay odds, multipliers, implied probabilities, and potential returns.
"""

import json
import argparse
from typing import List, Dict, Optional
from dataclasses import dataclass


@dataclass
class Selection:
    """Represents a single parlay leg/selection."""
    leg_number: int
    match: str
    selection: str
    american_odds: int
    category: str
    verified: bool = True

    @property
    def decimal_odds(self) -> float:
        """Convert American odds to decimal."""
        return american_to_decimal(self.american_odds)

    @property
    def implied_probability(self) -> float:
        """Calculate implied probability."""
        return implied_probability(self.american_odds)


def american_to_decimal(american_odds: int) -> float:
    """
    Convert American odds to decimal odds.

    Args:
        american_odds: Odds in American format (e.g., -450, +150)

    Returns:
        Decimal odds (e.g., 1.222, 2.500)

    Examples:
        >>> american_to_decimal(-450)
        1.222
        >>> american_to_decimal(+150)
        2.500
    """
    if american_odds > 0:
        return 1 + (american_odds / 100)
    else:
        return 1 + (100 / abs(american_odds))


def decimal_to_american(decimal_odds: float) -> int:
    """
    Convert decimal odds to American odds.

    Args:
        decimal_odds: Odds in decimal format (e.g., 1.50, 2.50)

    Returns:
        American odds (e.g., -200, +150)
    """
    if decimal_odds >= 2.0:
        return int((decimal_odds - 1) * 100)
    else:
        return int(-100 / (decimal_odds - 1))


def implied_probability(american_odds: int) -> float:
    """
    Calculate implied probability from American odds.

    Args:
        american_odds: Odds in American format

    Returns:
        Probability as decimal (0.0 to 1.0)

    Examples:
        >>> implied_probability(-450)
        0.818  # 81.8%
        >>> implied_probability(+150)
        0.400  # 40.0%
    """
    if american_odds > 0:
        return 100 / (american_odds + 100)
    else:
        return abs(american_odds) / (abs(american_odds) + 100)


def calculate_parlay_multiplier(selections: List[Dict]) -> float:
    """
    Calculate the combined multiplier for a parlay.

    Args:
        selections: List of dicts with 'odds' key (American format)

    Returns:
        Combined decimal multiplier
    """
    multiplier = 1.0
    for sel in selections:
        odds = sel.get('odds') or sel.get('american_odds')
        decimal = american_to_decimal(odds)
        multiplier *= decimal
    return multiplier


def calculate_return(stake: float, multiplier: float) -> float:
    """
    Calculate potential return from stake and multiplier.

    Args:
        stake: Amount wagered
        multiplier: Combined decimal odds

    Returns:
        Total return (includes stake)
    """
    return stake * multiplier


def calculate_profit(stake: float, multiplier: float) -> float:
    """
    Calculate profit from stake and multiplier.

    Args:
        stake: Amount wagered
        multiplier: Combined decimal odds

    Returns:
        Profit (excludes stake)
    """
    return (stake * multiplier) - stake


def calculate_hedge(parlay_payout: float, hedge_decimal_odds: float) -> Dict:
    """
    Calculate hedge bet to guarantee profit.

    Args:
        parlay_payout: Potential parlay payout
        hedge_decimal_odds: Decimal odds for hedge bet

    Returns:
        Dict with hedge amount and guaranteed profits
    """
    hedge_amount = parlay_payout / hedge_decimal_odds

    return {
        'hedge_amount': round(hedge_amount, 2),
        'if_hedge_wins': round(hedge_amount * hedge_decimal_odds, 2),
        'if_parlay_wins': round(parlay_payout - hedge_amount, 2),
        'guaranteed_min': round(min(
            hedge_amount * hedge_decimal_odds,
            parlay_payout - hedge_amount
        ), 2)
    }


class ParlayCalculator:
    """Main parlay calculation engine."""

    def __init__(self):
        self.selections: List[Selection] = []

    def load_selections(self, filepath: str) -> None:
        """Load selections from JSON file."""
        with open(filepath, 'r') as f:
            data = json.load(f)

        self.selections = []
        for i, sel in enumerate(data.get('selections', []), 1):
            self.selections.append(Selection(
                leg_number=i,
                match=sel['match'],
                selection=sel['selection'],
                american_odds=sel['odds'],
                category=sel.get('category', 'unknown'),
                verified=sel.get('verified', True)
            ))

    def add_selection(self, match: str, selection: str, odds: int,
                      category: str = 'unknown', verified: bool = True) -> None:
        """Add a selection to the parlay."""
        leg_num = len(self.selections) + 1
        self.selections.append(Selection(
            leg_number=leg_num,
            match=match,
            selection=selection,
            american_odds=odds,
            category=category,
            verified=verified
        ))

    def get_multiplier(self) -> float:
        """Calculate combined parlay multiplier."""
        multiplier = 1.0
        for sel in self.selections:
            multiplier *= sel.decimal_odds
        return multiplier

    def calculate_return(self, stake: float) -> float:
        """Calculate total return for given stake."""
        return stake * self.get_multiplier()

    def calculate_profit(self, stake: float) -> float:
        """Calculate profit for given stake."""
        return self.calculate_return(stake) - stake

    def get_combined_probability(self) -> float:
        """Calculate combined implied probability (independent events)."""
        prob = 1.0
        for sel in self.selections:
            prob *= sel.implied_probability
        return prob

    def get_summary(self) -> Dict:
        """Get parlay summary statistics."""
        verified = sum(1 for s in self.selections if s.verified)
        estimated = len(self.selections) - verified

        return {
            'total_legs': len(self.selections),
            'verified_legs': verified,
            'estimated_legs': estimated,
            'multiplier': round(self.get_multiplier(), 2),
            'combined_probability': round(self.get_combined_probability() * 100, 4),
            'categories': self._get_category_breakdown()
        }

    def _get_category_breakdown(self) -> Dict[str, int]:
        """Get count of selections by category."""
        breakdown = {}
        for sel in self.selections:
            breakdown[sel.category] = breakdown.get(sel.category, 0) + 1
        return breakdown

    def print_parlay(self, stake: float = 10.0) -> None:
        """Print formatted parlay details."""
        print("\n" + "=" * 80)
        print("FANDUEL PARLAY BUILDER")
        print("=" * 80)

        # Group by category
        categories = {}
        for sel in self.selections:
            if sel.category not in categories:
                categories[sel.category] = []
            categories[sel.category].append(sel)

        for category, sels in categories.items():
            print(f"\n### {category.upper()} ({len(sels)} legs)")
            print("-" * 80)
            print(f"{'#':<3} {'Match':<30} {'Selection':<25} {'Odds':<8} {'Dec':<6} {'Prob':<6} {'Status'}")
            print("-" * 80)

            for sel in sels:
                status = "✓" if sel.verified else "~"
                print(f"{sel.leg_number:<3} {sel.match:<30} {sel.selection:<25} "
                      f"{sel.american_odds:<8} {sel.decimal_odds:<6.3f} "
                      f"{sel.implied_probability*100:<5.1f}% {status}")

        # Summary
        summary = self.get_summary()
        print("\n" + "=" * 80)
        print("SUMMARY")
        print("=" * 80)
        print(f"Total Legs: {summary['total_legs']}")
        print(f"Verified: {summary['verified_legs']} | Estimated: {summary['estimated_legs']}")
        print(f"Combined Multiplier: {summary['multiplier']:.2f}x")
        print(f"Combined Probability: {summary['combined_probability']:.4f}%")
        print(f"\nStake: ${stake:.2f}")
        print(f"Potential Return: ${self.calculate_return(stake):,.2f}")
        print(f"Potential Profit: ${self.calculate_profit(stake):,.2f}")
        print("=" * 80)


def main():
    """CLI entry point."""
    parser = argparse.ArgumentParser(description='FanDuel Parlay Calculator')
    parser.add_argument('--file', '-f', type=str,
                        default='data/parlay-feb1-2026.json',
                        help='Path to parlay JSON file')
    parser.add_argument('--stake', '-s', type=float, default=10.0,
                        help='Stake amount (default: $10)')
    parser.add_argument('--verbose', '-v', action='store_true',
                        help='Print detailed parlay breakdown')

    args = parser.parse_args()

    calc = ParlayCalculator()

    try:
        calc.load_selections(args.file)
    except FileNotFoundError:
        print(f"Error: File not found: {args.file}")
        print("Run from project root or specify correct path.")
        return 1

    if args.verbose:
        calc.print_parlay(args.stake)
    else:
        summary = calc.get_summary()
        print(f"Legs: {summary['total_legs']} | "
              f"Multiplier: {summary['multiplier']:.2f}x | "
              f"${args.stake:.2f} → ${calc.calculate_return(args.stake):,.2f}")

    return 0


if __name__ == '__main__':
    exit(main())
