# Programmatic RTB Auction System

A Python simulation of **Real-Time Bidding (RTB)** in programmatic advertising. This project is a three-stage progression — from a simple manual bidding game, to a multi-DSP contextual exchange, to a signal-driven self-learning system that drops its training wheels mid-run and bids blind.

---

## Overview

Real-Time Bidding is the backbone of modern programmatic advertising. Every time a webpage loads, an auction runs in milliseconds to determine which ad gets shown to which user. This project simulates that process across three generations of increasing sophistication — each one built directly from the lessons and failure modes discovered in the last.

---

## Files

### `Bid_rudimentary.py` — Interactive Bidding Simulator
A beginner-friendly simulation where **you** bid against two automated algorithms for ad slots.

**Features:**
- Manual bidding interface via terminal input
- Two self-calibrating algorithm agents (`A1`, `A2`) with adjustable bid ranges
- Credit/budget system with per-bidder wallets
- Win history tracking and quality scoring for tiebreakers
- Dynamic auction floor/ceiling generation

**How it works:**
1. Set starting credits for yourself and each algorithm
2. Each round, a bid opportunity is generated with a random value ceiling
3. You and both algorithms submit bids; the highest bid above the secret floor wins
4. The winner pays their bid and their credit balance is deducted
5. Algorithms self-calibrate based on recent win streaks — winning too much lowers aggression, losing too much raises it

**Observed limitation — price war collapse:**
During testing, a supply-demand collapse emerged: with only two aggressive agents competing for every single impression, their calibration weights would continuously ratchet upward toward the ceiling price. Because neither agent had any reason to hold back — there was always exactly one rival and always one slot to win — the streak-loss penalty kept pushing bids higher until both were routinely paying near-maximum value for every placement. This is a known failure mode in first-price auctions with a small number of symmetric, win-hungry bidders and no contextual reason to walk away. This finding directly motivated the design of `DSP_Bid_system.py`, which introduces more bidders, niche targeting, income signals, and a conservative 85% final-bid discount to break the price war dynamic and produce more economically realistic outcomes.

**Run it:**
```bash
python "Bid_rudimentary.py"
```

---

### `DSP_Bid_system.py` — Full RTB Exchange Simulation
A realistic multi-DSP ad auction environment with **10 automated Demand-Side Platforms** competing for impressions across user profiles and content niches.

**Features:**
- 10 pre-configured DSP bots, each assigned a target advertising niche
- Randomised user profiles with income levels (`Low`, `Medium`, `High`) and reading niches
- Contextual niche matching with bid multipliers
- Income-based bid adjustment
- Retargeting: DSPs bid higher on users they've previously reached
- Adaptive weight calibration based on recent win/loss history per niche
- Detailed end-of-simulation report: budget ledger, win counts, full transaction log

**DSP Roster:**

| DSP | Target Niche |
|-----|-------------|
| SpaceX_Recruit_DSP | Space |
| SciFi_Media_DSP | Space |
| Mercedes_DSP | Automotive |
| Toyota_DSP | Automotive |
| Suzuki_DSP | Automotive |
| Gucci_Luxury_DSP | Fashion |
| Nike_Fitness_DSP | Fitness |
| Amex_Finance_DSP | Finance |
| GreenEarth_DSP | Nature |
| Global_Retail_Network | Food |

**Run it:**
```bash
python "DSP_Bid_system.py"
```

---

### `Self_learning_bid.py` — Signal-Driven Self-Learning DSP Exchange

The third and most advanced stage, built after identifying a fundamental problem with the previous two: **random outcome generation is a bad teacher**. In `DSP_Bid_system.py`, bots adapted their weights based purely on win/loss streaks — but winning an impression that a user immediately skips is not actually a good outcome. There was no feedback signal connecting bid behaviour to real advertising value, so the bots were optimising for the wrong thing.

This version replaces random user outcomes with **operator-supplied engagement signals**, turning the auction into a genuine feedback loop.

**The core insight — two-phase training:**

The ceiling price problem identified earlier (bots being anchored to a value they shouldn't know) is addressed here with a deliberate two-phase design rather than a full fix:

- **Phase 1 (Cycles 1–50):** The operator provides the ceiling. Bots can see it and use it as a valuation anchor while their internal weights, income calibrations, and niche calibrations are still forming. This is the training wheels phase — a controlled environment where bots build up enough statistical history to make independent decisions.
- **Phase 2 (Cycles 51+):** Ceiling input is disabled entirely. Bots receive `None` and must bid using only their accumulated `w1` anchor and a fixed internal market estimate of `$35`. If a bot's calibrations are well-trained, it survives. If not, it overbids, hits the risk shutdown, and goes bankrupt. The market selects for competence.

**New learning signals:**

After each won impression, the operator enters what the user actually did:

| Signal | Meaning | Hit Weight |
|--------|---------|------------|
| Skipped | Ad was ignored | 0 — increments global skip counter, penalises `w1` over time |
| Hovered | User showed interest | +1 hit toward niche/income density |
| Clicked | User engaged | +1 hit |
| Purchased | User converted | +2 hits (double weight) |

These hits feed into per-niche and per-income **density scores** — if a DSP is winning impressions in a segment but getting high engagement, it raises its multiplier for that segment. If it keeps winning but users skip, it lowers its base aggression (`w1`). This means a bot that wins a lot but delivers poor engagement will self-correct downward, unlike the previous versions where winning was always rewarded.

**Additional mechanics:**
- 8 pre-seeded DSP bots with industry-realistic starting calibrations (Goldman aggressively targets high-income Finance; NatGeo is income-agnostic for Nature)
- Consecutive win penalty scales non-linearly (`streak^1.5`) to prevent dominance lock-in
- Repeat user multiplier adjusts dynamically — seen a user before, bid more; but if they didn't engage, the multiplier decays
- Risk shutdown: if a bot's calculated ideal bid exceeds its remaining budget, credits are zeroed and memory is frozen rather than allowing debt
- Tiebreaker favours the bot with the *fewest* global wins, distributing market share more fairly

**Test data (`cli_inputs.txt`):**
A 100-cycle input file is included to reproduce a full simulation run without manual entry — 50 cycles with ceiling (Phase 1) followed by 50 blind cycles (Phase 2). Pipe it directly:
```bash
python "Self_learning_bid.py" < cli_inputs.txt
```

**Run it interactively:**
```bash
python "Self_learning_bid.py"
```

---

## How the Algorithm Evolved

| | `Bid_rudimentary.py` | `DSP_Bid_system.py` | `Self_learning_bid.py` |
|---|---|---|---|
| Ceiling visible to bots | Yes | Yes | Phase 1 only |
| Learning signal | Win/loss streak | Win/loss streak | Engagement (Skipped/Hovered/Clicked/Purchased) |
| Calibration axes | 1 (global weight range) | 3 (niche, income, retargeting) | 4 (w1, niche density, income density, repeat user) |
| Price war protection | None | 85% bid shading | 85% shading + progressive win streak penalty |
| Random teacher | Yes | Yes | No — operator-supplied signals |
| Bankruptcy mechanic | No | No | Yes — memory frozen on collapse |

---

## Auction Mechanics

- Each auction generates a random **ceiling** (max possible value) and a secret **floor** (minimum acceptable bid)
- All eligible bids are collected; bids below the floor are discarded
- The highest valid bid wins
- **Tiebreaker:** historical win count (quality score) — more past wins = higher priority; random selection if still tied
- The winner pays their full bid amount (first-price auction model)

---

## Requirements

- Python 3.x
- No external dependencies — standard library only (`random`)

---

## Project Structure

```
Programmatic-RTB-Auction-System/
├── Bid_rudimentary.py          # Manual + algorithm bidding game
├── DSP_Bid_system.py           # Full multi-DSP RTB simulation
├── Self_learning_bid.py        # Signal-driven self-learning exchange
├── cli_inputs.txt              # 100-cycle test data for Self_learning_bid.py
└── README.md
```

---

## Potential Extensions

- Second-price (Vickrey) auction mode
- Real-time visualisation of bid curves and budget burn
- Frequency capping to limit how often one user is retargeted
- CSV export of auction logs for analysis
- More sophisticated ML-based bidding strategies
