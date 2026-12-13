# Contributing to ALGOGENE Strategy Lab

Thanks for your interest! This library ports the best strategy tutorials from the
[ALGOGENE community forum](https://algogene.com/community) into runnable, reusable code —
and accepts new strategies from the community.

## Ways to contribute
1. **Port a forum post** — turn a great forum tutorial into a strategy folder
2. **Improve a strategy** — better risk management, clearer code, more markets
3. **Add a new strategy** — your own idea, fully backtested
4. **Translations** — bilingual READMEs (EN / 繁體中文 / 简体中文) are welcome
5. **Fix docs/bugs** — typos, broken logic, outdated API usage

## Strategy folder requirements (review checklist)

A PR is accepted when the folder contains:

- [ ] `README.md` with these sections: TL;DR · Author credit + link to original forum post ·
      Strategy rules · Math/logic · Backtest settings (instruments, bar size, date range) ·
      **Verified results** (equity curve + stats screenshot in `results/`) · How to run · Variations to try
- [ ] `strategy.py` — complete `AlgoEvent` script, runs as-is on the ALGOGENE backtest engine
- [ ] Parameters live in `AlgoEvent.__init__` (no magic numbers buried in the logic)
- [ ] `results/` — screenshot of a **real platform run** (no mock numbers)
- [ ] Disclaimer block at the bottom of the README
- [ ] No API keys, secrets, or credentials of any kind

## Attribution & rights

- Original forum authors are **always credited** with a link to the source post
- By opening a PR you confirm you hold the rights to the submitted material and
  agree to license it under this repo's [MIT license](LICENSE)
- Ported posts: if you are the original author and prefer NOT to be mirrored here,
  open an issue and we will remove it promptly

## Style guide

- Follow AlgoAPI conventions: `AlgoEvent` class, `start()`, `on_bulkdatafeed()` /
  `on_marketdatafeed()`, `on_orderfeed()`, `on_openPositionfeed()`
- Prefer explicit guards (`if symbol not in bd: continue`) over silent exceptions
- Comment the *why*, not the *what*

## Process

1. Open an issue first ("Strategy proposal" template) — avoids duplicate work
2. Fork → branch `strategy/<name>` → commit
3. PR with a filled checklist — review within ~1 week

## Disclaimer

Submissions are published for **educational purposes only** and must not be presented
as investment advice or guaranteed performance.
