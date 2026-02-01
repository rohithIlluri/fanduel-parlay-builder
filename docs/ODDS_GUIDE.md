# How Betting Odds Work

Complete guide to understanding, converting, and calculating betting odds.

---

## Odds Formats

### American Odds (Moneyline)

The standard format on US sportsbooks like FanDuel.

**Positive Odds (+)** = Underdog
- Shows profit on $100 stake
- +150 means $100 wins $150 profit

**Negative Odds (-)** = Favorite
- Shows stake needed to win $100
- -150 means $150 stake wins $100 profit

### Decimal Odds

Common in Europe and easier for calculations.

- Represents total return per $1 staked
- 2.50 means $1 returns $2.50 (profit of $1.50)
- Always includes stake in the return

### Fractional Odds

Traditional UK format.

- 3/1 (three-to-one) = $3 profit per $1 staked
- 1/3 (one-to-three) = $1 profit per $3 staked

---

## Conversion Formulas

### American to Decimal

```python
# Positive American odds
decimal = 1 + (american / 100)
# Example: +150 → 1 + (150/100) = 2.50

# Negative American odds
decimal = 1 + (100 / abs(american))
# Example: -150 → 1 + (100/150) = 1.667
```

### Decimal to American

```python
# Decimal >= 2.0 (underdog)
american = (decimal - 1) * 100
# Example: 2.50 → (2.50-1) * 100 = +150

# Decimal < 2.0 (favorite)
american = -100 / (decimal - 1)
# Example: 1.667 → -100/(1.667-1) = -150
```

### Quick Reference Table

| American | Decimal | Implied Prob |
|----------|---------|--------------|
| -1000 | 1.10 | 90.9% |
| -500 | 1.20 | 83.3% |
| -400 | 1.25 | 80.0% |
| -300 | 1.33 | 75.0% |
| -200 | 1.50 | 66.7% |
| -150 | 1.67 | 60.0% |
| -110 | 1.91 | 52.4% |
| +100 | 2.00 | 50.0% |
| +150 | 2.50 | 40.0% |
| +200 | 3.00 | 33.3% |
| +300 | 4.00 | 25.0% |
| +500 | 6.00 | 16.7% |

---

## Implied Probability

The probability "implied" by the odds, including the sportsbook's margin.

### Calculation

```python
# Negative odds
prob = abs(odds) / (abs(odds) + 100)
# -200 → 200/(200+100) = 66.7%

# Positive odds
prob = 100 / (odds + 100)
# +200 → 100/(200+100) = 33.3%
```

### The Overround (Vig)

Sportsbooks build in profit margin by making implied probabilities sum to >100%.

**Example: 3-Way Soccer Market**
```
Home Win: -150 (60.0%)
Draw: +250 (28.6%)
Away Win: +300 (25.0%)
---
Total: 113.6% ← Overround
```

The 13.6% excess is the book's edge.

---

## Parlay Calculations

### How Parlays Work

Multiply decimal odds of all selections:

```
Leg 1: -200 = 1.50 decimal
Leg 2: -150 = 1.67 decimal
Leg 3: +100 = 2.00 decimal

Parlay = 1.50 × 1.67 × 2.00 = 5.01 decimal
```

### Return Calculation

```
Return = Stake × Parlay Decimal Odds
Return = $10 × 5.01 = $50.10

Profit = Return - Stake
Profit = $50.10 - $10 = $40.10
```

### Large Parlay Example

Our 26-leg parlay:

```python
legs = [
    -850,  # 1.118
    -800,  # 1.125
    -600,  # 1.167
    # ... (23 more legs)
]

multiplier = 1.0
for odds in legs:
    if odds < 0:
        decimal = 1 + (100 / abs(odds))
    else:
        decimal = 1 + (odds / 100)
    multiplier *= decimal

# Result: ~2,415x multiplier
# $10 stake → $24,150 return
```

---

## Expected Value (EV)

### What is EV?

Expected Value tells you if a bet is profitable long-term.

```
EV = (Win Prob × Profit) - (Loss Prob × Stake)
```

### Positive EV Example

```
Odds: +150 (40% implied)
Your Analysis: 50% true probability

EV = (0.50 × $150) - (0.50 × $100)
EV = $75 - $50 = +$25

Positive EV = Profitable long-term
```

### Negative EV Example

```
Odds: -150 (60% implied)
Your Analysis: 55% true probability

Stake needed: $150 to win $100
EV = (0.55 × $100) - (0.45 × $150)
EV = $55 - $67.50 = -$12.50

Negative EV = Unprofitable long-term
```

---

## ROI (Return on Investment)

### Calculation

```
ROI = (Total Profit / Total Staked) × 100%
```

### Tracking Example

```
Month Results:
- 50 bets placed
- Total staked: $500
- Total returned: $475
- Profit: -$25

ROI = (-$25 / $500) × 100% = -5%
```

### Good ROI Targets

| Bettor Type | ROI Target |
|-------------|------------|
| Recreational | Break even |
| Skilled | 3-5% |
| Professional | 5-8% |
| Elite | 8%+ |

---

## Line Shopping

### Why It Matters

Different sportsbooks offer different odds:

```
Real Madrid to Win:
- FanDuel: -450
- DraftKings: -420
- BetMGM: -475
```

Choosing DraftKings saves money:
- FanDuel: Stake $450 to win $100
- DraftKings: Stake $420 to win $100
- Savings: $30 per $100 profit

### Impact on Parlays

Small differences compound:

```
3-leg parlay, each leg differs by 0.05 decimal:

Book A: 1.20 × 1.25 × 1.30 = 1.95
Book B: 1.25 × 1.30 × 1.35 = 2.19

Difference: 12% more on $100 = $12
```

---

## Closing Line Value (CLV)

### What is CLV?

The difference between your odds and the closing odds.

```
Your bet: -150 (placed Monday)
Closing line: -180 (at kickoff)

CLV = Your odds were 30 points better
```

### Why CLV Matters

- Consistently beating closing lines = +EV
- Market closes at most efficient price
- CLV tracks betting skill over time

---

## Practical Tips

### 1. Always Use Decimal for Calculations
American odds are for display; convert to decimal for math.

### 2. Understand Implied Probability
Know what chance the odds represent before betting.

### 3. Track Your Bets
Record odds, stakes, and results to calculate true ROI.

### 4. Compare Across Books
Even 0.05 decimal difference matters long-term.

### 5. Beware of Large Parlays
Each leg multiplies probability of losing.

```
10 legs at 70% each:
0.70^10 = 2.8% win probability
```

---

## Odds Calculation Cheat Sheet

```
AMERICAN TO DECIMAL
├── Positive: 1 + (odds/100)
│   +150 → 1 + 1.50 = 2.50
└── Negative: 1 + (100/|odds|)
    -150 → 1 + 0.67 = 1.67

IMPLIED PROBABILITY
├── Positive: 100 / (odds + 100)
│   +150 → 100/250 = 40%
└── Negative: |odds| / (|odds| + 100)
    -150 → 150/250 = 60%

PARLAY CALCULATION
Return = Stake × (Dec1 × Dec2 × Dec3 × ...)

EXPECTED VALUE
EV = (WinProb × Profit) - (LossProb × Stake)
Positive EV = Good bet
```
