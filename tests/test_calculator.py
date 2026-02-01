#!/usr/bin/env python3
"""
Unit tests for the parlay calculator.
"""

import sys
import os
import unittest

# Add src to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from calculator import (
    american_to_decimal,
    decimal_to_american,
    implied_probability,
    calculate_parlay_multiplier,
    calculate_return,
    calculate_profit,
    calculate_hedge,
    ParlayCalculator
)


class TestOddsConversion(unittest.TestCase):
    """Test odds conversion functions."""

    def test_american_to_decimal_negative(self):
        """Test conversion of negative American odds."""
        self.assertAlmostEqual(american_to_decimal(-100), 2.0, places=2)
        self.assertAlmostEqual(american_to_decimal(-200), 1.5, places=2)
        self.assertAlmostEqual(american_to_decimal(-450), 1.222, places=2)
        self.assertAlmostEqual(american_to_decimal(-850), 1.118, places=2)

    def test_american_to_decimal_positive(self):
        """Test conversion of positive American odds."""
        self.assertAlmostEqual(american_to_decimal(100), 2.0, places=2)
        self.assertAlmostEqual(american_to_decimal(150), 2.5, places=2)
        self.assertAlmostEqual(american_to_decimal(200), 3.0, places=2)
        self.assertAlmostEqual(american_to_decimal(500), 6.0, places=2)

    def test_decimal_to_american_favorite(self):
        """Test conversion of decimal odds to American (favorites)."""
        self.assertEqual(decimal_to_american(1.5), -200)
        self.assertEqual(decimal_to_american(1.67), -149)  # Close to -150

    def test_decimal_to_american_underdog(self):
        """Test conversion of decimal odds to American (underdogs)."""
        self.assertEqual(decimal_to_american(2.0), 100)
        self.assertEqual(decimal_to_american(2.5), 150)
        self.assertEqual(decimal_to_american(3.0), 200)


class TestImpliedProbability(unittest.TestCase):
    """Test implied probability calculations."""

    def test_implied_prob_negative(self):
        """Test implied probability for favorites."""
        self.assertAlmostEqual(implied_probability(-200), 0.667, places=2)
        self.assertAlmostEqual(implied_probability(-450), 0.818, places=2)
        self.assertAlmostEqual(implied_probability(-850), 0.895, places=2)

    def test_implied_prob_positive(self):
        """Test implied probability for underdogs."""
        self.assertAlmostEqual(implied_probability(100), 0.5, places=2)
        self.assertAlmostEqual(implied_probability(150), 0.4, places=2)
        self.assertAlmostEqual(implied_probability(200), 0.333, places=2)

    def test_implied_prob_even(self):
        """Test implied probability at even odds."""
        self.assertAlmostEqual(implied_probability(-100), 0.5, places=2)
        self.assertAlmostEqual(implied_probability(100), 0.5, places=2)


class TestParlayCalculations(unittest.TestCase):
    """Test parlay calculation functions."""

    def test_simple_parlay_multiplier(self):
        """Test basic parlay multiplier calculation."""
        selections = [
            {'odds': -200},  # 1.5 decimal
            {'odds': 100},   # 2.0 decimal
        ]
        multiplier = calculate_parlay_multiplier(selections)
        self.assertAlmostEqual(multiplier, 3.0, places=2)

    def test_three_leg_parlay(self):
        """Test three-leg parlay."""
        selections = [
            {'odds': -200},  # 1.5
            {'odds': -150},  # 1.67
            {'odds': 100},   # 2.0
        ]
        multiplier = calculate_parlay_multiplier(selections)
        expected = 1.5 * 1.67 * 2.0  # ~5.0
        self.assertAlmostEqual(multiplier, expected, places=1)

    def test_return_calculation(self):
        """Test return calculation."""
        self.assertEqual(calculate_return(10, 3.0), 30.0)
        self.assertEqual(calculate_return(100, 2.5), 250.0)

    def test_profit_calculation(self):
        """Test profit calculation."""
        self.assertEqual(calculate_profit(10, 3.0), 20.0)
        self.assertEqual(calculate_profit(100, 2.5), 150.0)


class TestHedgeCalculation(unittest.TestCase):
    """Test hedge bet calculations."""

    def test_basic_hedge(self):
        """Test basic hedge calculation."""
        result = calculate_hedge(
            parlay_payout=500,
            hedge_decimal_odds=2.0
        )

        self.assertEqual(result['hedge_amount'], 250.0)
        self.assertEqual(result['if_hedge_wins'], 500.0)
        self.assertEqual(result['if_parlay_wins'], 250.0)

    def test_hedge_with_favorite(self):
        """Test hedge calculation with favorite odds."""
        result = calculate_hedge(
            parlay_payout=1000,
            hedge_decimal_odds=1.5  # -200 American
        )

        self.assertAlmostEqual(result['hedge_amount'], 666.67, places=2)


class TestParlayCalculator(unittest.TestCase):
    """Test ParlayCalculator class."""

    def setUp(self):
        """Set up test calculator."""
        self.calc = ParlayCalculator()

    def test_add_selection(self):
        """Test adding selections."""
        self.calc.add_selection(
            match="Team A vs Team B",
            selection="Team A Win",
            odds=-200,
            category="wins"
        )

        self.assertEqual(len(self.calc.selections), 1)
        self.assertEqual(self.calc.selections[0].american_odds, -200)

    def test_multiplier_calculation(self):
        """Test multiplier with multiple selections."""
        self.calc.add_selection("A vs B", "A Win", -200, "wins")
        self.calc.add_selection("C vs D", "Over 2.5", 100, "goals")

        multiplier = self.calc.get_multiplier()
        expected = 1.5 * 2.0
        self.assertAlmostEqual(multiplier, expected, places=2)

    def test_return_calculation(self):
        """Test return calculation through calculator."""
        self.calc.add_selection("A vs B", "A Win", -200, "wins")  # 1.5
        self.calc.add_selection("C vs D", "Over 2.5", 100, "goals")  # 2.0

        return_val = self.calc.calculate_return(10)
        self.assertAlmostEqual(return_val, 30.0, places=2)

    def test_summary(self):
        """Test summary generation."""
        self.calc.add_selection("A vs B", "A Win", -200, "wins", verified=True)
        self.calc.add_selection("C vs D", "Over 2.5", 100, "goals", verified=False)

        summary = self.calc.get_summary()

        self.assertEqual(summary['total_legs'], 2)
        self.assertEqual(summary['verified_legs'], 1)
        self.assertEqual(summary['estimated_legs'], 1)


class TestEdgeCases(unittest.TestCase):
    """Test edge cases and boundary conditions."""

    def test_very_heavy_favorite(self):
        """Test very heavy favorite odds."""
        decimal = american_to_decimal(-1000)
        self.assertAlmostEqual(decimal, 1.1, places=2)

        prob = implied_probability(-1000)
        self.assertAlmostEqual(prob, 0.909, places=2)

    def test_big_underdog(self):
        """Test big underdog odds."""
        decimal = american_to_decimal(1000)
        self.assertAlmostEqual(decimal, 11.0, places=2)

        prob = implied_probability(1000)
        self.assertAlmostEqual(prob, 0.091, places=2)

    def test_empty_parlay(self):
        """Test calculator with no selections."""
        calc = ParlayCalculator()

        self.assertEqual(calc.get_multiplier(), 1.0)
        self.assertEqual(calc.calculate_return(10), 10.0)


class TestRealWorldScenario(unittest.TestCase):
    """Test with real-world parlay scenario."""

    def test_26_leg_parlay(self):
        """Test calculation matching our actual 26-leg parlay."""
        # Subset of our actual selections
        selections = [
            {'odds': -850},   # Over 1.5 Goals
            {'odds': -800},   # Over 1.5 Goals
            {'odds': -600},   # Over 1.5 Goals
            {'odds': -450},   # Win
            {'odds': -450},   # Win
            {'odds': -200},   # Double Chance
            {'odds': -200},   # Double Chance
            {'odds': -120},   # Corners
            {'odds': -116},   # BTTS
        ]

        multiplier = calculate_parlay_multiplier(selections)

        # Should be a reasonable multiplier
        self.assertGreater(multiplier, 3.0)
        self.assertLess(multiplier, 100.0)

        # Check return calculation
        stake = 10
        return_val = calculate_return(stake, multiplier)
        self.assertEqual(return_val, stake * multiplier)


if __name__ == '__main__':
    unittest.main(verbosity=2)
