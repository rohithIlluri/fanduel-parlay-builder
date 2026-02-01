#!/usr/bin/env python3
"""
Parlay Analyzer - Optimization and validation logic.
"""

import json
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass
from calculator import american_to_decimal, implied_probability


@dataclass
class AnalysisResult:
    """Results from parlay analysis."""
    is_valid: bool
    errors: List[str]
    warnings: List[str]
    score: float  # 0-100 quality score
    recommendations: List[str]


# Correlation rules - combinations that are typically blocked
BLOCKED_COMBINATIONS = [
    ("moneyline", "spread"),  # Same team ML + spread
    ("win", "clean_sheet"),   # Team win + clean sheet
    ("under_0.5", "btts_yes"),  # No goals + both score
]

# Categories that combine well
COMPATIBLE_CATEGORIES = {
    "goals": ["btts", "team_goals", "corners", "shots_on_target", "wins"],
    "btts": ["goals", "team_goals", "corners", "shots_on_target"],
    "team_goals": ["goals", "btts", "corners", "shots_on_target", "wins"],
    "shots_on_target": ["goals", "btts", "corners", "wins"],
    "corners": ["goals", "btts", "shots_on_target", "wins"],
    "wins": ["goals", "team_goals", "corners", "shots_on_target"],
    "double_chance": ["btts", "corners", "shots_on_target"],
}


def check_correlation_conflicts(selections: List[Dict]) -> List[str]:
    """
    Check for blocked correlation combinations.

    Args:
        selections: List of parlay selections

    Returns:
        List of conflict descriptions
    """
    conflicts = []

    # Group by match
    by_match = {}
    for sel in selections:
        match = sel.get('match', '')
        if match not in by_match:
            by_match[match] = []
        by_match[match].append(sel)

    # Check each match for conflicts
    for match, legs in by_match.items():
        categories = [leg.get('category', '') for leg in legs]
        selections_text = [leg.get('selection', '').lower() for leg in legs]

        # Check for contradictory bets
        if 'under' in ' '.join(selections_text) and 'btts yes' in ' '.join(selections_text):
            conflicts.append(f"{match}: Under goals conflicts with BTTS Yes")

        # Check for redundant bets
        if categories.count('wins') > 1:
            conflicts.append(f"{match}: Multiple win markets may conflict")

    return conflicts


def calculate_quality_score(selections: List[Dict]) -> float:
    """
    Calculate a quality score for the parlay (0-100).

    Factors:
    - Verification rate
    - Category diversity
    - Odds distribution
    - Match distribution
    """
    score = 100.0

    # Verification penalty
    verified = sum(1 for s in selections if s.get('verified', False))
    verification_rate = verified / len(selections) if selections else 0
    if verification_rate < 1.0:
        score -= (1 - verification_rate) * 20  # Up to -20 for unverified

    # Category diversity bonus
    categories = set(s.get('category', '') for s in selections)
    if len(categories) >= 5:
        score += 5  # Bonus for diversity
    elif len(categories) <= 2:
        score -= 10  # Penalty for concentration

    # Match distribution
    matches = set(s.get('match', '') for s in selections)
    legs_per_match = len(selections) / len(matches) if matches else 0
    if legs_per_match > 5:
        score -= 10  # Too concentrated in few matches

    # Odds quality - prefer mix of favorites and slight value
    odds_list = [s.get('odds', 0) for s in selections]
    heavy_favorites = sum(1 for o in odds_list if o <= -500)
    if heavy_favorites / len(odds_list) > 0.5:
        score -= 5  # Too many heavy favorites (low value)

    return max(0, min(100, score))


def get_recommendations(selections: List[Dict]) -> List[str]:
    """
    Generate recommendations for improving the parlay.
    """
    recommendations = []

    # Check verification
    unverified = [s for s in selections if not s.get('verified', False)]
    if unverified:
        recommendations.append(
            f"Verify {len(unverified)} unverified selections before placing bet"
        )

    # Check leg count
    if len(selections) > 10:
        recommendations.append(
            "Consider splitting into multiple smaller parlays for better odds"
        )

    # Check for value
    all_heavy = all(s.get('odds', 0) <= -300 for s in selections)
    if all_heavy:
        recommendations.append(
            "All selections are heavy favorites - consider adding value picks"
        )

    # Check match concentration
    by_match = {}
    for sel in selections:
        match = sel.get('match', '')
        by_match[match] = by_match.get(match, 0) + 1

    concentrated = [m for m, c in by_match.items() if c > 4]
    if concentrated:
        recommendations.append(
            f"High concentration in: {', '.join(concentrated)}. Spread risk across more matches."
        )

    return recommendations


def analyze_parlay(selections: List[Dict]) -> AnalysisResult:
    """
    Perform full analysis of a parlay.

    Args:
        selections: List of parlay selection dicts

    Returns:
        AnalysisResult with validation status and recommendations
    """
    errors = []
    warnings = []

    # Basic validation
    if len(selections) < 2:
        errors.append("Parlay must have at least 2 legs")

    # Check for conflicts
    conflicts = check_correlation_conflicts(selections)
    errors.extend(conflicts)

    # Calculate quality
    score = calculate_quality_score(selections)

    # Get recommendations
    recommendations = get_recommendations(selections)

    # Add warnings for borderline issues
    if score < 60:
        warnings.append(f"Low quality score ({score:.0f}/100)")

    unverified_count = sum(1 for s in selections if not s.get('verified', False))
    if unverified_count > 0:
        warnings.append(f"{unverified_count} selections need verification")

    return AnalysisResult(
        is_valid=len(errors) == 0,
        errors=errors,
        warnings=warnings,
        score=score,
        recommendations=recommendations
    )


def find_value_selections(selections: List[Dict],
                          true_probs: Dict[int, float]) -> List[Dict]:
    """
    Identify selections with positive expected value.

    Args:
        selections: Parlay selections
        true_probs: Dict mapping leg number to true probability estimate

    Returns:
        List of selections with positive EV
    """
    value_picks = []

    for sel in selections:
        leg = sel.get('leg', 0)
        odds = sel.get('odds', 0)

        if leg in true_probs:
            implied = implied_probability(odds)
            true_prob = true_probs[leg]

            if true_prob > implied:
                edge = true_prob - implied
                sel_copy = sel.copy()
                sel_copy['edge'] = round(edge * 100, 2)
                sel_copy['true_prob'] = round(true_prob * 100, 2)
                sel_copy['implied_prob'] = round(implied * 100, 2)
                value_picks.append(sel_copy)

    return sorted(value_picks, key=lambda x: x['edge'], reverse=True)


def optimize_parlay(selections: List[Dict],
                    max_legs: int = 10,
                    min_confidence: float = 0.7) -> List[Dict]:
    """
    Optimize parlay by selecting best legs.

    Args:
        selections: All available selections
        max_legs: Maximum legs to include
        min_confidence: Minimum implied probability

    Returns:
        Optimized selection list
    """
    # Filter by confidence
    confident = [
        s for s in selections
        if implied_probability(s.get('odds', 0)) >= min_confidence
    ]

    # Prioritize verified
    verified = [s for s in confident if s.get('verified', False)]
    unverified = [s for s in confident if not s.get('verified', False)]

    # Build optimized list
    optimized = verified[:max_legs]

    # Add unverified only if needed
    remaining = max_legs - len(optimized)
    if remaining > 0:
        optimized.extend(unverified[:remaining])

    return optimized


def print_analysis(result: AnalysisResult) -> None:
    """Print analysis results in formatted output."""
    print("\n" + "=" * 60)
    print("PARLAY ANALYSIS")
    print("=" * 60)

    status = "VALID" if result.is_valid else "INVALID"
    print(f"\nStatus: {status}")
    print(f"Quality Score: {result.score:.0f}/100")

    if result.errors:
        print("\nERRORS:")
        for error in result.errors:
            print(f"  - {error}")

    if result.warnings:
        print("\nWARNINGS:")
        for warning in result.warnings:
            print(f"  - {warning}")

    if result.recommendations:
        print("\nRECOMMENDATIONS:")
        for rec in result.recommendations:
            print(f"  - {rec}")

    print("=" * 60)


def main():
    """CLI entry point for analyzer."""
    import argparse

    parser = argparse.ArgumentParser(description='Analyze parlay selections')
    parser.add_argument('--file', '-f', type=str,
                        default='data/parlay-feb1-2026.json',
                        help='Path to parlay JSON file')

    args = parser.parse_args()

    try:
        with open(args.file, 'r') as f:
            data = json.load(f)
        selections = data.get('selections', [])
    except FileNotFoundError:
        print(f"Error: File not found: {args.file}")
        return 1

    result = analyze_parlay(selections)
    print_analysis(result)

    return 0 if result.is_valid else 1


if __name__ == '__main__':
    exit(main())
