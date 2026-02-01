# Odds Verification Status

Tracking verification status for all parlay selections.

---

## Verification Summary

| Status | Count | Percentage |
|--------|-------|------------|
| Verified | 18 | 69% |
| Estimated | 8 | 31% |
| **Total** | **26** | **100%** |

**Last Updated:** January 31, 2026 @ 22:00 UTC

---

## Verified Selections (18)

These odds were directly scraped from FanDuel Sportsbook:

### Dortmund vs Heidenheim (7 legs)

| # | Selection | Odds | Verified At |
|---|-----------|------|-------------|
| 1 | Over 1.5 Goals | -850 | 2026-01-31 22:00 |
| 6 | Over 2.5 Goals | -225 | 2026-01-31 22:00 |
| 7 | BTTS Yes | -116 | 2026-01-31 22:00 |
| 10 | Dortmund Over 1.5 TG | -400 | 2026-01-31 22:00 |
| 13 | 8+ Match SOT | -500 | 2026-01-31 22:00 |
| 14 | Dortmund 5+ SOT | -650 | 2026-01-31 22:00 |
| 19 | Dortmund Win | -450 | 2026-01-31 22:00 |

### Real Madrid vs Rayo (6 legs)

| # | Selection | Odds | Verified At |
|---|-----------|------|-------------|
| 2 | Over 1.5 Goals | -800 | 2026-01-31 22:00 |
| 9 | Real Madrid Over 1.5 TG | -390 | 2026-01-31 22:00 |
| 15 | 8+ Match SOT | -650 | 2026-01-31 22:00 |
| 16 | Real Madrid 5+ SOT | -900 | 2026-01-31 22:00 |
| 17 | Over 10 Corners | -120 | 2026-01-31 22:00 |
| 18 | Real Madrid Win | -450 | 2026-01-31 22:00 |

### Other Matches (5 legs)

| # | Match | Selection | Odds | Verified At |
|---|-------|-----------|------|-------------|
| 22 | Parma vs Juventus | Juventus Win | -230 | 2026-01-31 22:00 |
| 23 | PSG vs Strasbourg | PSG Win | -170 | 2026-01-31 22:00 |
| 24 | Tottenham vs Man City | Man City or Draw | -500 | 2026-01-31 22:00 |
| 25 | Nottm Forest vs C. Palace | Forest Win or Draw | -200 | 2026-01-31 22:00 |
| 26 | Aston Villa vs Brentford | Villa Win or Draw | -200 | 2026-01-31 22:00 |

---

## Estimated Selections (8)

These odds are estimated based on typical market prices. **Must verify before placing bet.**

### Man Utd vs Fulham (3 legs)

| # | Selection | Est. Odds | Confidence | Notes |
|---|-----------|-----------|------------|-------|
| 3 | Over 1.5 Goals | -600 | High | Typical for EPL match |
| 12 | Man Utd Over 1.5 TG | -300 | Medium | Home favorite |
| 20 | Man Utd Win | -175 | Medium | Market may vary |

### Inter vs Cremonese (3 legs)

| # | Selection | Est. Odds | Confidence | Notes |
|---|-----------|-----------|------------|-------|
| 4 | Over 1.5 Goals | -550 | High | Inter scores freely |
| 11 | Inter Over 1.5 TG | -350 | High | Strong home form |
| 21 | Inter Win | -380 | High | Heavy favorite |

### Other (2 legs)

| # | Match | Selection | Est. Odds | Confidence | Notes |
|---|-------|-----------|-----------|------------|-------|
| 5 | Parma vs Juventus | Over 1.5 Goals | -320 | Medium | Juve varies |
| 8 | Tottenham vs Man City | BTTS Yes | -130 | High | Both teams score often |

---

## Verification Process

### How Odds Were Verified

1. **Playwright Browser Automation**
   - Navigated to FanDuel Sportsbook
   - Selected Soccer → [League] → [Match]
   - Opened SGP tab for each match
   - Captured accessibility snapshot
   - Extracted odds from button elements

2. **Markets Scraped**
   - Goals tab (Over/Under, Team Goals)
   - Shots on Target tab
   - Corners tab
   - Main market (Moneyline, Double Chance)

3. **Timestamp Recording**
   - All verified odds timestamped at capture
   - Odds may change before match time

---

## Re-Verification Checklist

Before placing the parlay:

### For Verified Odds
- [ ] Check if odds have moved significantly
- [ ] Verify market still available
- [ ] Confirm no late team news

### For Estimated Odds
- [ ] Navigate to each match on FanDuel
- [ ] Locate exact market
- [ ] Record actual odds
- [ ] Update this document
- [ ] Recalculate parlay multiplier

---

## Odds Movement Tracking

### Expected Movement Patterns

| Time to Kickoff | Expected Movement |
|-----------------|-------------------|
| 24+ hours | Minimal movement |
| 12-24 hours | Slight adjustments |
| 2-12 hours | Moderate movement |
| 0-2 hours | Significant possible |

### Factors That Move Lines

1. **Team News** - Injuries, lineup changes
2. **Weather** - Rain, wind affects corners/goals
3. **Market Volume** - Sharp money moves lines
4. **Late Information** - Press conferences, etc.

---

## Historical Accuracy

Tracking accuracy of estimated odds:

| Parlay | Estimated | Actual Range | Accuracy |
|--------|-----------|--------------|----------|
| Feb 1, 2026 | 8 legs | TBD | TBD |

---

## Contact & Updates

This document is maintained as part of the FanDuel Parlay Builder project.

Last verification run: **2026-01-31 22:00 UTC**
Next scheduled verification: **2026-02-01 (pre-kickoff)**
