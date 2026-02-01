#!/usr/bin/env python3
"""
Utility functions for FanDuel Parlay Builder.
"""

from datetime import datetime
from typing import Dict, List, Optional
import json


def format_odds(american_odds: int) -> str:
    """
    Format American odds with proper sign.

    Args:
        american_odds: Odds value

    Returns:
        Formatted string (e.g., "-450", "+150")
    """
    if american_odds > 0:
        return f"+{american_odds}"
    return str(american_odds)


def format_currency(amount: float) -> str:
    """
    Format amount as USD currency.

    Args:
        amount: Dollar amount

    Returns:
        Formatted string (e.g., "$1,234.56")
    """
    return f"${amount:,.2f}"


def format_probability(prob: float, as_percent: bool = True) -> str:
    """
    Format probability for display.

    Args:
        prob: Probability as decimal (0.0 to 1.0)
        as_percent: Whether to display as percentage

    Returns:
        Formatted string (e.g., "81.8%" or "0.818")
    """
    if as_percent:
        return f"{prob * 100:.1f}%"
    return f"{prob:.3f}"


def load_json(filepath: str) -> Dict:
    """
    Load JSON file.

    Args:
        filepath: Path to JSON file

    Returns:
        Parsed JSON data
    """
    with open(filepath, 'r') as f:
        return json.load(f)


def save_json(data: Dict, filepath: str, indent: int = 2) -> None:
    """
    Save data to JSON file.

    Args:
        data: Data to save
        filepath: Output path
        indent: JSON indentation level
    """
    with open(filepath, 'w') as f:
        json.dump(data, f, indent=indent)


def get_timestamp() -> str:
    """
    Get current timestamp in ISO format.

    Returns:
        ISO format timestamp string
    """
    return datetime.now().isoformat()


def categorize_odds(american_odds: int) -> str:
    """
    Categorize odds by risk level.

    Args:
        american_odds: American format odds

    Returns:
        Risk category string
    """
    if american_odds <= -500:
        return "heavy_favorite"
    elif american_odds <= -200:
        return "favorite"
    elif american_odds < 0:
        return "slight_favorite"
    elif american_odds < 150:
        return "slight_underdog"
    elif american_odds < 300:
        return "underdog"
    else:
        return "heavy_underdog"


def validate_selection(selection: Dict) -> List[str]:
    """
    Validate a parlay selection.

    Args:
        selection: Selection dict to validate

    Returns:
        List of validation errors (empty if valid)
    """
    errors = []

    required_fields = ['match', 'selection', 'odds']
    for field in required_fields:
        if field not in selection:
            errors.append(f"Missing required field: {field}")

    if 'odds' in selection:
        odds = selection['odds']
        if not isinstance(odds, int):
            errors.append(f"Odds must be integer, got {type(odds).__name__}")
        elif odds == 0:
            errors.append("Odds cannot be zero")
        elif -99 < odds < 100 and odds != 0:
            errors.append(f"Invalid American odds: {odds}")

    return errors


def calculate_kelly_criterion(
    probability: float,
    decimal_odds: float,
    fraction: float = 0.25
) -> float:
    """
    Calculate Kelly Criterion bet size.

    Args:
        probability: True win probability (0.0 to 1.0)
        decimal_odds: Decimal odds
        fraction: Kelly fraction (default 0.25 = quarter Kelly)

    Returns:
        Recommended bet as fraction of bankroll
    """
    # Kelly formula: (bp - q) / b
    # where b = decimal odds - 1, p = win prob, q = loss prob
    b = decimal_odds - 1
    p = probability
    q = 1 - probability

    kelly = (b * p - q) / b

    # Apply fraction and ensure non-negative
    return max(0, kelly * fraction)


def group_by_category(selections: List[Dict]) -> Dict[str, List[Dict]]:
    """
    Group selections by category.

    Args:
        selections: List of selection dicts

    Returns:
        Dict mapping category to list of selections
    """
    grouped = {}
    for sel in selections:
        category = sel.get('category', 'unknown')
        if category not in grouped:
            grouped[category] = []
        grouped[category].append(sel)
    return grouped


def group_by_match(selections: List[Dict]) -> Dict[str, List[Dict]]:
    """
    Group selections by match.

    Args:
        selections: List of selection dicts

    Returns:
        Dict mapping match to list of selections
    """
    grouped = {}
    for sel in selections:
        match = sel.get('match', 'unknown')
        if match not in grouped:
            grouped[match] = []
        grouped[match].append(sel)
    return grouped


CATEGORY_ORDER = [
    'goals',
    'btts',
    'team_goals',
    'shots_on_target',
    'corners',
    'wins',
    'double_chance'
]


def sort_by_category(selections: List[Dict]) -> List[Dict]:
    """
    Sort selections by category priority.

    Args:
        selections: List of selection dicts

    Returns:
        Sorted list
    """
    def get_priority(sel):
        category = sel.get('category', 'unknown')
        try:
            return CATEGORY_ORDER.index(category)
        except ValueError:
            return len(CATEGORY_ORDER)

    return sorted(selections, key=get_priority)
