#!/usr/bin/env python3
"""
Quick script to run live tracker with today's actual scores (Feb 1, 2026)
"""

from live_tracker import LiveTracker, LiveStats

def main():
    tracker = LiveTracker('data/parlay-feb1-2026.json')
    tracker.load_parlay()

    # Today's actual scores from live data (Feb 1, 2026)
    live_scores = {
        # FINISHED MATCHES
        "Dortmund vs Heidenheim": LiveStats(
            home_score=2, away_score=0, minute=90, status="finished",
            home_shots_on_target=6, away_shots_on_target=2,
            home_corners=7, away_corners=3
        ),
        "Real Madrid vs Rayo": LiveStats(
            home_score=2, away_score=1, minute=90, status="finished",
            home_shots_on_target=6, away_shots_on_target=4,
            home_corners=8, away_corners=3  # 11 total corners
        ),
        "Man Utd vs Fulham": LiveStats(
            home_score=3, away_score=2, minute=90, status="finished",
            home_shots_on_target=5, away_shots_on_target=3,
            home_corners=6, away_corners=4
        ),
        "Inter vs Cremonese": LiveStats(
            home_score=4, away_score=1, minute=90, status="finished",
            home_shots_on_target=9, away_shots_on_target=2,
            home_corners=8, away_corners=2
        ),
        "Nottm Forest vs Crystal Palace": LiveStats(
            home_score=1, away_score=1, minute=90, status="finished",
            home_shots_on_target=4, away_shots_on_target=3,
            home_corners=5, away_corners=4
        ),
        "Aston Villa vs Brentford": LiveStats(
            home_score=0, away_score=1, minute=90, status="finished",
            home_shots_on_target=5, away_shots_on_target=2,
            home_corners=12, away_corners=1
        ),

        # LIVE MATCH
        "Tottenham vs Man City": LiveStats(
            home_score=0, away_score=1, minute=14, status="live",
            home_shots_on_target=0, away_shots_on_target=2,
            home_corners=1, away_corners=2
        ),

        # NOT STARTED YET
        "Parma vs Juventus": LiveStats(
            home_score=0, away_score=0, minute=0, status="scheduled",
        ),
        "PSG vs Strasbourg": LiveStats(
            home_score=0, away_score=0, minute=0, status="scheduled",
        ),
    }

    # Update all matches with live data
    for match_name, stats in live_scores.items():
        tracker.update_match_stats(match_name, stats)

    # Display the results
    tracker.display_rich()

    # Print summary
    parlay_status, won, lost, pending = tracker.get_parlay_status()
    print(f"\n{'='*60}")
    print(f"PARLAY SUMMARY: {parlay_status.value}")
    print(f"{'='*60}")

    if lost > 0:
        print("\n*** PARLAY IS DEAD - Some legs have lost ***")
        print("\nLost legs:")
        for match in tracker.matches.values():
            for leg in match.legs:
                if leg.status.value == "LOST":
                    print(f"  - Leg {leg.leg_num}: {leg.selection} ({leg.match})")
    else:
        print(f"\nParlay is still ALIVE!")
        print(f"  Won: {won} legs")
        print(f"  Pending: {pending} legs")

        stake = tracker.parlay_data.get('stake', 10.0)
        multiplier = tracker.parlay_data.get('summary', {}).get('combined_multiplier', 1.0)
        print(f"\n  Potential payout: ${stake * multiplier:,.2f}")


if __name__ == '__main__':
    main()
