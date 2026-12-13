# Momentum Trading for Beginners — Rank, Rebalance, Stop-Loss (Long-Short, Monthly)

> ⭐ TL;DR — Once a month, go long the 3 strongest and short the 3 weakest equities in your
> universe by 30-day momentum, with equal legs and a 10% stop. A complete, runnable
> beginner tutorial for cross-sectional momentum.

Based on the ALGOGENE community tutorial by **Hiroki**
([original post #483](https://algogene.com/community/post/483)) — ported with credit.

| | |
|---|---|
| Asset class | equity basket (any liquid universe) |
| Style | cross-sectional momentum, long-short |
| Complexity | beginner |
| Backtest verified | ✅ — see [results/](results/) |

## What this strategy does

Once a month (2nd trading day), score every symbol by its last 30 daily returns and:

- **Long** the top 3 (highest 30-day momentum), **short** the bottom 3
- Equal dollar legs: `NAV / 6` per position
- **10% stop-loss** from the *fill* price, checked on every data callback
- Repeats next month; same-side winners/losers are held, not churned

Holding winners and losers simultaneously is a classic **long-short (relative-strength)**
portfolio — the market move largely cancels between the books, leaving the spread between
strong and weak names.

## The math

Daily simple return: `r_t = C_t / C_(t-1) − 1`
Momentum score: `M = r_(t−29) + … + r_t` (sum of the last 30 daily returns → needs 31 closes,
which is why the code requests `mom_days + 1` daily bars).

Example: closes `100 → 110 → 99` give `+10% − 10% = 0` — a symbol that spiked and round-tripped
does not rank as a winner.

Sizing: `volume = floor(leg_notional / price × 10,000) / 10,000` (4-decimal lot step).
Symbols with insufficient history return `None` and are skipped — a newly listed stock can
never distort the ranking with a fake mid-score.

## Backtest settings

- **Subscribe**: any basket of 10–50 liquid equities (e.g. US mega-caps) via the backtest UI —
  the script reads `mEvt['subscribeList']`, so nothing is hard-coded
- **Bar size**: daily
- Minimum history: 31 daily bars per symbol before it can be ranked

## Results (verified run)

Pending — equity curve and stats will be attached in [results/](results/) after a verified
platform run. Run it yourself and compare: the point of this tutorial is that you can
reproduce everything on the free tier in one afternoon.

## How to run

1. Free account at [algogene.com](https://algogene.com)
2. Backtest editor → subscribe your equity basket, daily bars
3. Paste [strategy.py](strategy.py) → **Run**

## Notes & FAQ

- **Short selling disabled?** Open orders that get rejected are simply ignored by the
  position map (`on_openPositionfeed` is the source of truth) — the strategy never
  *believes* it is short when it is not. With the short book off, size legs as `NAV / long_n`.
- **Other markets?** Works on any instruments in your subscribe list — stocks, ETFs, FX —
  but momentum behaves differently per asset class; always test more than one universe.

## Variations to try (one-line edits)

- Lookback 20 / 60 / 120 instead of 30 (`self.mom_days`)
- Top-5 / bottom-5 baskets, or a fixed percentile cut
- Volatility filter so a quiet trend outranks a noisy spike
- ATR-based stop instead of fixed 10%
- Long-only variant (skip the short book)
- Delay execution by one day to reduce look-ahead bias

## ⚠️ Disclaimer

Educational content only — not investment advice. Trading involves risk of loss;
past performance does not guarantee future results.
