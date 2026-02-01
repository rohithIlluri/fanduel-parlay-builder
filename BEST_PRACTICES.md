# Betting Best Practices & Risk Management

A comprehensive guide to building profitable parlays while managing risk.

---

## Table of Contents

1. [Bankroll Management](#bankroll-management)
2. [Parlay Building Strategies](#parlay-building-strategies)
3. [Value Identification](#value-identification)
4. [SGP Optimization](#sgp-optimization)
5. [Hedging Strategies](#hedging-strategies)
6. [Common Mistakes to Avoid](#common-mistakes-to-avoid)
7. [Pre-Bet Checklist](#pre-bet-checklist)

---

## Bankroll Management

### The 2.5% Rule

**Never risk more than 2.5% of your total bankroll on a single parlay.**

| Bankroll | Max Bet | Unit Size (1%) |
|----------|---------|----------------|
| $100 | $2.50 | $1.00 |
| $500 | $12.50 | $5.00 |
| $1,000 | $25.00 | $10.00 |
| $5,000 | $125.00 | $50.00 |

### Unit System

Divide your bankroll into 100 units for consistent bet sizing:

```
Bankroll = $500
1 Unit = $5
Standard Bet = 1-2 units ($5-$10)
Parlay Bet = 0.5-1 unit ($2.50-$5)
```

### Why Smaller for Parlays?

Parlays have higher variance. A 26-leg parlay might hit 24/26 and still lose everything. Smaller stakes protect your bankroll during inevitable losing streaks.

---

## Parlay Building Strategies

### Leg Count Guidelines

| Legs | Win Probability | Recommended Use |
|------|-----------------|-----------------|
| 2 | ~25-35% | Regular betting |
| 3-4 | ~10-20% | Occasional plays |
| 5-8 | ~2-8% | Entertainment only |
| 10+ | <1% | Lottery tickets |

### The "Lock" Strategy

Build parlays around heavy favorites (-300 or better):

```
Leg 1: -800 favorite (89% implied)
Leg 2: -500 favorite (83% implied)
Leg 3: -450 favorite (82% implied)
Leg 4: -300 favorite (75% implied)

Combined: 1.125 × 1.20 × 1.22 × 1.33 = 2.19x
```

Even with four "locks," you only get ~2.2x return. But win rate is much higher.

### Correlation Stacking

Combine bets that logically support each other:

**Good Correlations:**
- Team to win + Over 2.5 goals (winning teams often score multiple)
- BTTS Yes + Over 2.5 goals (both scoring = more goals)
- Heavy favorite win + Team over 1.5 goals
- High possession team + More corners

**Bad Correlations (Often Blocked):**
- Team win + Team clean sheet (too correlated)
- Under 1.5 goals + BTTS Yes (contradictory)
- Player goal + Same player 2+ goals (redundant)

---

## Value Identification

### Implied Probability Formula

```python
# For negative odds (favorites)
prob = |odds| / (|odds| + 100)

# For positive odds (underdogs)
prob = 100 / (odds + 100)

# Examples:
-450 → 450 / 550 = 81.8%
+150 → 100 / 250 = 40.0%
```

### Finding Value

A bet has value when:
**True Probability > Implied Probability**

Example:
- Odds: -200 (implied 66.7%)
- Your analysis: 75% true probability
- Edge: 75% - 66.7% = 8.3% value

### Where Value Hides

| Market | Efficiency | Value Potential |
|--------|------------|-----------------|
| Moneyline | High | Low |
| Totals (O/U) | High | Low |
| Corners | Medium | Medium |
| Shots on Target | Low | High |
| Player Props | Low | High |
| Live Betting | Low | High |

Focus on less efficient markets (corners, SOT, player props) for better value.

---

## SGP Optimization

### Allowed Combinations

✅ **Safe to Combine:**
- Different match markets (goals + corners + SOT)
- Team performance + Match totals
- Player props + Team outcomes (usually)
- BTTS + Over goals

### Blocked Combinations

❌ **Will Be Rejected:**
- Moneyline + Same team spread
- Win + Clean sheet (same team)
- Contradictory outcomes (Under 0.5 + BTTS)

### SGP Sweet Spots

Best SGP structures for soccer:

**3-Leg SGP:**
```
1. Match result (favorite win)
2. Over/Under goals
3. Corners or SOT market
```

**4-Leg SGP:**
```
1. Match result
2. BTTS Yes/No
3. Team goals over
4. Corners market
```

---

## Hedging Strategies

### When to Hedge

Hedge when:
1. Significant payout is within reach (3+ legs won, 1 pending)
2. Circumstances changed (key player injury announced)
3. You want guaranteed profit over maximum EV

### Hedge Calculation

```
Parlay potential payout: $500
Final leg odds: -150 (decimal 1.67)

To guarantee profit:
Hedge bet = Potential Payout / Decimal Odds
Hedge bet = $500 / 1.67 = $299

If hedge wins: $299 × 1.67 = $500 (minus original stake)
If parlay wins: $500 - $299 hedge = $201 profit
```

### Hedging Warnings

⚠️ **Hedging costs money long-term:**
- You pay vigorish (vig) twice
- Reduces expected value
- Only use for peace of mind or changed circumstances

---

## Common Mistakes to Avoid

### 1. Chasing Losses
**Wrong:** "I lost $50, let me bet $100 to win it back"
**Right:** Stick to your unit size regardless of recent results

### 2. Overconfidence in "Locks"
**Wrong:** "Real Madrid can't lose, I'll put my whole bankroll"
**Right:** Even -800 favorites lose ~11% of the time

### 3. Too Many Legs
**Wrong:** 10-leg parlay because "they're all winners"
**Right:** Each leg multiplies your chance of losing

### 4. Ignoring Line Movement
**Wrong:** Betting without checking if odds changed
**Right:** Verify odds right before placing bet

### 5. Emotional Betting
**Wrong:** Betting on your favorite team "because they'll win"
**Right:** Bet based on value, not loyalty

### 6. No Record Keeping
**Wrong:** "I think I'm up overall"
**Right:** Track every bet, win rate, ROI

---

## Pre-Bet Checklist

Before placing any parlay:

### Research Phase
- [ ] Checked team news and injuries
- [ ] Reviewed recent form (last 5 matches)
- [ ] Analyzed head-to-head history
- [ ] Considered home/away factors

### Value Phase
- [ ] Calculated implied probability for each leg
- [ ] Identified value in at least one leg
- [ ] Compared odds across multiple books
- [ ] Checked for line movement

### Risk Phase
- [ ] Bet is within bankroll limits (≤2.5%)
- [ ] Using proper unit sizing
- [ ] Not chasing previous losses
- [ ] Comfortable losing this amount

### Technical Phase
- [ ] All legs are SGP-compatible
- [ ] No blocked/correlated combinations
- [ ] Verified final multiplier
- [ ] Double-checked all selections

### Final Confirmation
- [ ] Odds haven't changed significantly
- [ ] No last-minute team news
- [ ] Ready to accept the loss if it happens

---

## Quick Reference Card

```
BANKROLL RULES
├── Max bet: 2.5% of bankroll
├── Parlay bet: 0.5-1 unit
└── Never chase losses

PARLAY GUIDELINES
├── 2-4 legs optimal
├── Use heavy favorites as anchors
├── Combine independent markets
└── Verify SGP compatibility

VALUE HUNTING
├── Implied prob = odds / (odds + 100)
├── True prob > implied = value
├── Focus on corners, SOT, props
└── Shop odds across books

HEDGING
├── Only when payout is significant
├── Calculate: payout / decimal odds
├── Remember: costs EV long-term
└── Use for peace of mind only
```

---

## Remember

**The goal is long-term profitability, not short-term wins.**

- Small edges compound over time
- Discipline beats luck
- Bankroll management is everything
- Entertainment value has worth too
