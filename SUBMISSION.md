# Submission copy / 提交文案

## Upstream PR (BYTEX-TRADE/bytex)

Title: `feat(community): add Quiet Coil volatility-compression strategy (PandiChang)`

Body (EN):
Adds `examples/community/PandiChang-quiet-coil/`: a long-only JSON document
that enters only while Bollinger bandwidth is statistically quiet (width
z-score < −1 over 50 bars), price crosses above HMA(21) on a bar close, and
CMO(14) > 0. Risk-percent sizing 0.75% capped at 20% of balance, stop under
the lower band by 1.5 ATR, 2R target, breakeven trail after 1R, 48-bar time
stop. README gives the exact validate/backtest commands; the bundled
result.json is a labelled seeded reference simulation for mechanics checking,
to be replaced by the engine `reports/<run-id>/result.json` from the CI /
reviewer run on catalog data. Hackathon: Community strategy track.

中文对照：新增社区策略 Quiet Coil——布林带宽 z 分数 <−1（压缩）+ 收盘
上穿 HMA(21) + CMO(14)>0 三确认才做多；0.75% 风险仓位、20% 上限、
下轨下方 1.5ATR 止损、2R 止盈、+1R 移保本、48 根时间止损。随附
result.json 是标注清楚的种子参考模拟（验机制），正式证据以引擎回测
result.json 为准。

## DoraHacks BUIDL

- Track: Community strategy
- GitHub username: PandiChang
- Link: <upstream PR URL — fill after PR is opened>
- One-liner (EN): Quiet Coil — enter only out of statistically quiet
  volatility compression, with HMA cross + CMO confirmation and capped
  risk-percent sizing.
- 一句话（中文）：只在波动率统计压缩时入场，HMA 上穿 + CMO 双确认，
  风险仓位封顶。
