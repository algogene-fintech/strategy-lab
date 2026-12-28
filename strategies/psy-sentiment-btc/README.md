# Psychological Line (PSY) Sentiment Strategy for Bitcoin — Long-Only Mean Reversion

> ⭐ TL;DR — On BTCUSD daily bars, compute PSY(12) — the share of the last 12 closes that
> closed up. Buy when PSY crosses **down** through 30 (fear stretched), close when it crosses
> **up** through 70 (euphoria stretched). A complete, runnable beginner sentiment tutorial —
> no TA library required.

Based on the ALGOGENE community tutorial by **TingTing**
([original post #477](https://algogene.com/community/post/477)) — ported with credit.

| | |
|---|---|
| Asset class | crypto (BTCUSD) |
| Style | sentiment, mean-reversion, long-only |
| Complexity | beginner |
| Backtest verified | ⏳ code-ready, results pending — see [results/](results/) |

## What this strategy does

The Psychological Line is a crowd-mood score: it counts how many of the last N daily closes
were higher than the day before, and turns that count into a percentage.

```
PSY(N) = (number of up-days in the last N bars ÷ N) × 100
```

A reading near 0 means almost every recent day was down; near 100 means almost every day
was up. Traders treat the extremes as overbought/oversold:

- **High PSY (70–75+)** — too many consecutive up-days; the crowd may be euphoric
- **Low PSY (25–30−)** — too many down-days; fear may be stretched
- **Mid-range PSY** — no extreme; this script stays flat and waits

The rules (long-only, no shorting):

1. **Lookback:** 12 daily closes (plus one extra bar so two PSY values exist for a crossover)
2. **Buy:** PSY crosses **down** through 30 (yesterday above 30, today below) while flat
3. **Sell / close:** PSY crosses **up** through 70 (yesterday below 70, today above) while long
4. **Size:** fixed 0.01 lot — easy to scale later
5. **Optional risk:** max hold 20 days (platform auto-close), plus optional stop-loss /
   take-profit distances in price points (off by default)

The key detail is the same as in the MACD port: signals fire **only on the crossing event**,
not the state. "Below 30" can last many days — buying on the state would spam an order on
every daily bar.

Think of it as: *buy when the crowd has been too pessimistic for a 12-day window, and get
out when optimism looks stretched.* That is mean reversion, not trend following — expect it
to struggle when Bitcoin trends hard and PSY stays extreme longer than the lookback.

## The math

No library needed — one loop over the last 14 daily closes from
`getHistoricalBar(..., 14, 'D')`:

```
up-day  = close_t > close_(t−1)
PSY_t   = 100 × (up-days among the last 12 closes) / 12
```

The first 12 slots stay `None` (warm-up). A buy signal needs both `PSY[-2] > 30` and
`PSY[-1] < 30`; the exit needs `PSY[-2] < 70` and `PSY[-1] > 70`.

## Backtest settings

- **Instrument**: `BTCUSD`
- **Bar size**: daily (`D`)
- **Short selling**: off (long-only by design)
- **Parameters**: lookback 12, bands 30/70, volume 0.01, max hold 20 days, no SL/TP
- One decision per daily bar (timestamp de-duplication); fills come back via `on_orderfeed`,
  and `on_openPositionfeed` keeps `net_pos` in sync so the strategy never double-buys

Reference point from the original post: the author's screenshot shows cumulative P&L
around **+95.92** over 2021–2025, with a sparse net-position histogram — the strategy is
selective, not always in the market. The path matters more than the end number: a sharp
dip into 2022, a long grind higher into 2024, another drawdown in 2025, then recovery.

## Results (verified run)

Pending — equity curve and stats will be attached in [results/](results/) after a verified
platform run. Run it yourself and compare against the forum reference above.

## How to run

1. Free account at [algogene.com](https://algogene.com)
2. Backtest editor → instrument `BTCUSD`, daily bars, **short selling off**, multi-year
   window (2021 onward)
3. Paste [strategy.py](strategy.py) → **Run**

## Notes & FAQ

- **Is PSY the same as RSI?** No. RSI weights the *size* of gains and losses; PSY only
  *counts* up-days vs down-days. PSY is easier to code by hand — a good first ALGOGENE project.
- **Why a cross instead of a level?** A cross is an event; a level is a state that can persist.
  Crossing keeps the bot from re-buying every bar while PSY stays oversold.
- **Can I use this on stocks or gold?** Yes — change `myinstrument` (e.g. `XAUUSD`) and
  recalibrate volume and any stop distances; Bitcoin's dollar range is not gold's.

## Variations to try (one-line edits)

- Change the window: 10 / 12 / 20 (`timeperiod`) — shorter is noisier, longer is slower
- Move the bands: 25/75 is stricter, 35/65 is looser (more trades, more whipsaws)
- Turn on stops: set `sl_distance` / `tp_distance` in price points
- Trend filter: skip buys while a 50-day MA is still falling — avoids falling knives in a bear
- Out-of-sample honesty: re-run on `ETHUSD` or a different BTC period before trusting 30/70

## ⚠️ Disclaimer

Educational content only — not investment advice. Trading involves risk of loss;
past performance does not guarantee future results.
