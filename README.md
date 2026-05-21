# Programmatic RTB Auction System

A Python simulation of **Real-Time Bidding (RTB)** in programmatic advertising. This project includes two progressively complex auction environments — from a simple manual vs. algorithm bidding game to a full multi-DSP ad exchange with contextual targeting and budget management.

---

## Overview

Real-Time Bidding is the backbone of modern programmatic advertising. Every time a webpage loads, an auction runs in milliseconds to determine which ad gets shown to which user. This project simulates that process with adaptive bidding algorithms, user profiling, niche targeting, and budget constraints.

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

## How the Algorithm Works

Both files share the same core adaptive bidding logic:

1. **Bid Range (weights):** Each agent has a `[low, high]` range as a percentage of the auction ceiling.
2. **Streak Detection:** The agent reviews its last 3 relevant auctions.
   - 3 consecutive wins → lower the range (avoid overspending)
   - 3 consecutive losses → raise the range (become more aggressive)
3. **Bid Calculation (`DSP_Bid_system.py`):** The base bid is further adjusted by:
   - **Niche match multiplier** — 1.2× for matching niche, 0.7× for mismatch
   - **Income multiplier** — 1.3× for high-income users, 0.7× for low-income
   - **Retargeting multiplier** — 1.1× for previously seen users
   - **Final discount** — 85% of expected value (simulates second-price-style conservatism)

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
├── Bid_rudimentary.py      # Manual + algorithm bidding game
├── DSP_Bid_system.py       # Full multi-DSP RTB simulation
└── README.md
```

---

## Potential Extensions

- Second-price (Vickrey) auction mode
- Real-time visualisation of bid curves and budget burn
- Frequency capping to limit how often one user is retargeted
- CSV export of auction logs for analysis
- More sophisticated ML-based bidding strategies
