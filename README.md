<div align="center">

# 🧪 ALGOGENE Strategy Lab

**Free, backtest-verified trading strategies for the ALGOGENE cloud platform.**
Plain-English tutorial + full runnable Python code + recommended settings + verified results.

[![Platform](https://img.shields.io/badge/platform-ALGOGENE-2ea44f)](https://algogene.com)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-ff7f50)](CONTRIBUTING.md)
[![Community](https://img.shields.io/badge/community-forum-8a2be2)](https://algogene.com/community)

</div>

Every strategy in this library was originally shared and verified on the [ALGOGENE community forum](https://algogene.com/community) and is ported here **with full author credit**. Each folder is self-contained:

- `README.md` — the tutorial: idea, rules, math, backtest settings, results
- `strategy.py` — complete, runnable on the ALGOGENE backtest engine (no local install)
- `results/` — equity curve and statistics from a verified run

## 🚀 How to run any strategy (3 steps)

1. Create a **free account** at [algogene.com](https://algogene.com) — strategies run in the cloud, nothing to install
2. Open **Backtest**, subscribe the instruments and bar settings listed in the strategy README
3. Paste `strategy.py` into the editor → **Run** → compare your equity curve with ours

> Using data/Trading API or AI agents instead? See [`algogene_mcp_server`](https://github.com/algogene-fintech/algogene_mcp_server) (MCP for Claude/Cursor/etc.) and [`rest_api`](https://github.com/algogene-fintech/rest_api).

## 📚 Strategy index

| # | Strategy | Asset class | Style | Level | Status | Source |
|---|----------|-------------|-------|-------|--------|--------|
| 1 | [momentum-cross-sectional](strategies/momentum-cross-sectional/) | equity basket | long/short momentum | beginner | ✅ ported | [forum #483](https://algogene.com/community/post/483) |
| 2 | [macd-gold-xauusd](strategies/macd-gold-xauusd/) | gold (XAUUSD) | trend-following | beginner | ✅ ported | [forum #478](https://algogene.com/community/post/478) |
| 3 | [psy-sentiment-btc](strategies/psy-sentiment-btc/) | BTCUSD | sentiment | beginner | ✅ ported | [forum #477](https://algogene.com/community/post/477) |
| 4 | weekly-momentum-metals | XAUUSD + XAGUSD | weekly rebalance | beginner | 🚧 planned | [forum #454](https://algogene.com/community/post/454) |
| 5 | cpi-breakout-gold | gold (XAUUSD) | event-driven | intermediate | 🚧 planned | [forum #515](https://algogene.com/community/post/515) |
| 6 | martingale-explained | FX | guide + example | all | 🚧 planned | [forum #114](https://algogene.com/community/post/114) |

New strategies ship **every week**. Watch the repo to get notified, or propose one in [Issues](../../issues).

## 🗂 Folder convention

```
strategies/
  <strategy-name>/
    README.md      # tutorial + settings + results
    strategy.py    # full AlgoAPI backtest script
    results/       # equity curve, stats screenshot
```

## 🤝 Contributing

Ported from our community forum with author credit — PRs welcome!
See [CONTRIBUTING.md](CONTRIBUTING.md) for the template, verification checklist, and attribution rules.

## ⚠️ Disclaimer

All content is for **educational purposes only** and is **not investment advice**.
Trading involves substantial risk of loss; past backtest performance does not guarantee
future results. Test every strategy yourself before risking capital.

## 🔗 Links

[algogene.com](https://algogene.com) · [TechDoc](https://algogene.com/TechDoc) · [Community forum](https://algogene.com/community) · [MCP server](https://github.com/algogene-fintech/algogene_mcp_server) · [YouTube](https://www.youtube.com/@algogene)
