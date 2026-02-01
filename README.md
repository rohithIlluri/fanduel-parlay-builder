# FanDuel Parlay Builder

A comprehensive soccer betting parlay system using live odds from FanDuel Sportsbook.

## Overview

This project builds optimized Same Game Parlay (SGP) combinations across multiple soccer matches, targeting maximum returns with calculated risk management.

| Metric | Value |
|--------|-------|
| Current Parlay | Feb 1, 2026 |
| Total Legs | 26 |
| Stake | $10 |
| Combined Multiplier | ~2,415x |
| Potential Return | $24,150 |

## Matches Covered

### English Premier League
- Nottm Forest vs Crystal Palace
- Aston Villa vs Brentford
- Manchester United vs Fulham
- Tottenham vs Manchester City

### La Liga
- Real Madrid vs Rayo Vallecano

### Bundesliga
- Borussia Dortmund vs FC Heidenheim

### Serie A
- Inter Milan vs US Cremonese
- Parma vs Juventus

### Ligue 1
- PSG vs Strasbourg

## Bet Categories

| Category | Legs | Description |
|----------|------|-------------|
| Goals Over/Under | 6 | Match total goals |
| Both Teams To Score | 2 | BTTS Yes markets |
| Team Goals | 4 | Team-specific totals |
| Shots on Target | 4 | Match & team SOT |
| Corners | 1 | Total corners |
| Wins/Double Chance | 9 | Moneyline & DC |

## Project Structure

```
fanduel-parlay-builder/
├── README.md                    # This file
├── BEST_PRACTICES.md            # Betting strategies & risk management
├── data/
│   ├── parlay-feb1-2026.json    # Current parlay selections
│   ├── odds-history/            # Historical odds tracking
│   └── matches.json             # Match metadata
├── src/
│   ├── calculator.py            # Odds calculation engine
│   ├── scraper.py               # FanDuel odds scraper
│   ├── analyzer.py              # Parlay optimization
│   └── utils.py                 # Helper functions
├── docs/
│   ├── MARKETS.md               # All betting markets
│   ├── SGP_RULES.md             # Same Game Parlay rules
│   ├── ODDS_GUIDE.md            # How odds work
│   └── VERIFICATION.md          # Odds verification status
└── tests/
    └── test_calculator.py       # Unit tests
```

## Quick Start

```bash
# Calculate parlay odds
python src/calculator.py

# Run with specific stake
python src/calculator.py --stake 10

# View all selections
python src/calculator.py --verbose
```

## Usage Examples

### Calculate Parlay Return
```python
from src.calculator import ParlayCalculator

calc = ParlayCalculator()
calc.load_selections('data/parlay-feb1-2026.json')

print(f"Multiplier: {calc.get_multiplier():.2f}x")
print(f"$10 stake returns: ${calc.calculate_return(10):.2f}")
```

### Check Implied Probability
```python
from src.calculator import american_to_decimal, implied_probability

odds = -450  # Real Madrid to win
decimal = american_to_decimal(odds)  # 1.222
prob = implied_probability(odds)      # 81.8%
```

## Key Features

- **Odds Calculator**: Convert American ↔ Decimal, calculate parlay multipliers
- **Risk Analyzer**: Implied probability, value identification
- **SGP Validator**: Check for blocked/correlated combinations
- **Live Scraper**: Playwright-based FanDuel odds extraction

## Data Source

All odds scraped from FanDuel Sportsbook using Playwright browser automation.
- Verified odds: 18/26 legs (69%)
- Estimated odds: 8/26 legs (31%)

## Risk Management

See [BEST_PRACTICES.md](BEST_PRACTICES.md) for:
- Bankroll management (max 2.5% per parlay)
- Unit sizing system
- Hedging strategies
- Value identification techniques

## Disclaimer

This project is for educational and informational purposes only. Gambling involves significant risk of financial loss. Please gamble responsibly and only bet what you can afford to lose.

## License

MIT
