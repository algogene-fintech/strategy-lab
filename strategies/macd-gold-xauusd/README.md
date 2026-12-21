# MACD Trend-Following for Gold (XAUUSD) — Histogram Zero-Cross, Long/Short

> ⭐ TL;DR — On XAUUSD daily bars, go long when the MACD(12,26,9) histogram crosses above zero
> and flip short when it crosses below, sizing ~98% of available balance each flip. A complete,
> runnable beginner tutorial for trend-following with MACD — no talib required.

Based on the ALGOGENE community tutorial by **Henry Tsai**
([original post #478](https://algogene.com/community/post/478), in Chinese) — ported with credit.

| | |
|---|---|
| Asset class | gold spot (XAUUSD) |
| Style | trend-following, long/short |
| Complexity | beginner |
| Backtest verified | ⏳ code-ready, results pending — see [results/](results/) |

## What this strategy does

MACD does not predict tomorrow's gold price — it tells you whether fast momentum has overtaken
slow momentum. The system trades **the crossing event**, not the level:

- Compute the MACD **histogram** on daily closes: `hist = DIF − DEA`
  where `DIF = EMA12 − EMA26` and `DEA = EMA9(DIF)`
- **Histogram crosses above zero** (was ≤ 0, now > 0) → MACD *golden cross* → target state = **long**
- **Histogram crosses below zero** (was ≥ 0, now < 0) → MACD *death cross* → target state = **short**
  (or flat if short selling is disabled)
- Only act when the target state differs from the current position state: close all open
  positions in the instrument first, then open the new direction at market
- Position size ≈ 98% of available balance ÷ price ÷ contract size (a 2% buffer for fees and
  spread so a "paper-full" order doesn't get rejected)
- One decision per new daily bar (timestamp de-duplication — never re-order the same candle)

The key detail: signals fire **only on the zero-cross bar**. Buying every day the histogram is
positive would re-send orders throughout the whole trend.

## The math

EMA is seeded with the simple average of the first `period` values (the talib convention), then
recursed with smoothing constant `k = 2 / (period + 1)`:

```
k     = 2 / (period + 1)
EMA_t = price_t × k + EMA_(t−1) × (1 − k)
DIF   = EMA12 − EMA26
DEA   = EMA9(DIF)
hist  = DIF − DEA
```

A rising histogram means momentum is accelerating; shrinking means it is fading; the sign flip
is the directional event. The script computes all of this by hand from 200 historical daily
closes (`getHistoricalBar(..., 200, 'D')`) so every line stays auditable — indicator history
shorter than `slow + signal + 5` bars is skipped as not warmed up.

## Backtest settings

- **Instrument**: `XAUUSD` (gold vs USD — note it is *not* the typo `XAUSD`, which matches nothing)
- **Bar size**: daily (`D`)
- **Short selling**: enabled (death cross opens a short)
- **MACD parameters**: 12 / 26 / 9, capital fraction 0.98, market orders
- Signal engine calls `on_bulkdatafeed` once per daily bar; fills come back via `on_orderfeed`,
  and `on_openPositionfeed` keeps the live `tradeID` map used for closing

## Results (verified run)

Pending — equity curve and stats will be attached in [results/](results/) after a verified
platform run. Run it yourself and compare.

Three things to check when you run it: whether the equity curve relies on just a few big trades,
whether max drawdown happened in a trend or a chop, and whether the trade log shows
close-then-open on the same day (expected on every flip, by design).

## How to run

1. Free account at [algogene.com](https://algogene.com)
2. Backtest editor → instrument `XAUUSD`, daily bars, **allow short selling**
3. Paste [strategy.py](strategy.py) → **Run**

## Notes & FAQ

- **What exactly is a "MACD golden cross" here?** The histogram moving from below (or exactly
  at) zero to above it — the same event charting software draws as DIF crossing above DEA.
- **MACD vs RSI?** RSI measures overbought/oversold (mean-reversion flavored); MACD measures
  whether the fast/slow EMA gap has flipped (trend-following flavored). Different rules,
  different exit philosophy.
- **Why daily and not 5-minute bars?** Fewer crossovers, less noise, easier to compare against
  news days. The same 12/26/9 on intraday bars usually needs fresh cost/whipsaw tuning.
- **A rejected open is not fatal.** If the open order is rejected (e.g. margin), `pos_state`
  resets to flat and the strategy retries on the next daily bar.

## Variations to try (one-line edits)

- Fast/slow/signal `8/21/5` or `19/39/9` instead of the classic 12/26/9
- Long-only: set `self.allow_short = False` (death cross then just closes the long)
- Add a stop-loss (fixed dollar, ATR-based) or a moving-average filter — right now a flip holds
  until the opposite cross, so adverse runs can draw down deeply
- Chop filter: accept a golden cross only if the daily close is above the 50-day MA
- Confirm with RSI, AD line, or a breakout band to cut false crosses
- Out-of-sample honesty: re-run on a different gold period, or on `XAGUSD` (silver)

## ⚠️ Disclaimer

Educational content only — not investment advice. Trading involves risk of loss;
past performance does not guarantee future results.
