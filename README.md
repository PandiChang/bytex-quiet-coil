# bytex-quiet-coil

**Quiet Coil** — a long-only volatility-compression release strategy as a
Bytex Engine v2 JSON document, prepared for the Bytex Open-Source Trading
Engine Hackathon (DoraHacks, Community strategy track, $50 USD × 15 places,
deadline 2027-01-06).

- Submission directory (mirrors the upstream layout):
  `examples/community/PandiChang-quiet-coil/` — `strategy.json`,
  `backtest.json`, `result.json` (reference simulation, see its README),
  `README.md` with the idea, risk rules and exact reproduce commands.
- `tools/validate_document.py` — offline structural check of the document
  against the catalog port shapes (the authoritative check is
  `bytex documents validate`, which needs .NET).
- `tools/reference_backtest.py` — deterministic, seeded mechanics check.
- `tests/` — document validity, determinism, risk-cap and result-file tests.
- `RECHECK.md` — self-review log. `SUBMISSION.md` — PR / DoraHacks copy.

Status: document + reference evidence complete; engine validation/backtest
and the upstream PR + DoraHacks submission are the remaining steps (they need
a .NET environment and the DoraHacks web flow). Work that stays in a fork
does not count for the hackathon — the PR into `BYTEX-TRADE/bytex` is the
submission, and its link goes on DoraHacks with the GitHub username.

中文：Quiet Coil 是给 Bytex 黑客松「社区策略」赛道（$50 USD×15 名，
2027-01-06 截止）准备的 JSON 策略：布林带宽 z 分数压缩 + 上穿 HMA +
CMO 动量确认才做多，0.75% 风险仓位、20% 上限、2R 止盈、48 根时间止损。
本仓 result.json 是种子合成数据的参考模拟（只验机制、非收益承诺）；
还差 .NET 环境跑引擎校验/回测、向上游提 PR、DoraHacks 交链接。
