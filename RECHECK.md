# RECHECK — Quiet Coil (2026-12-17)

## 官方核实
- DoraHacks 详情页文本抓取失败；以 DevHunt/Eventbrite 镜像 + 上游仓
  `.github/hackathon/README.md` + `examples/community/README.md` 交叉核实：
  总池 $1,500 USD（USDT 经 DoraHacks 付，兑付未证实）；Run report $5×40、
  Community strategy $50×15、Indicator $50×4（8 个 starter 里选）、
  Exchange sandbox $20×6；volume bonus 前五 $100/$60/$40/$15/$15；
  2026-12-15 至 2027-01-06，线上，免费，GitHub 账号一人一号，AI 工具
  允许但须自己跑过；提交 = 上游仓 issue/PR 链接交 DoraHacks + GitHub
  用户名，fork 里的工作不算。
- 选赛道：Indicator 4 名额且 starter 多已被认领、Sandbox 6 个交易所
  已有 PR、Run report 仅 $5；Community strategy $50×15 且 JSON 无需 C#，
  低投入最优。上游 bounty-accepted 目前 0 件，竞争在 PR 质量/CI。
- 查撞题：上游最近 200 个 PR 标题无 quiet-coil/bandwidth/compression；
  已占角度（Keltner/RSI、VWAP、Ichimoku、Donchian、Supertrend 等）均避开。

## 复检轮次
1. 文档结构：自写校验器按目录端口形状查 13 节点/19 边——全端口、
   $param、必填输入、phase 不重叠、入场+出场齐全，OK；坏端口用例被拒。
2. 换角度（诚实性）：参考回测为种子合成数据且生成器对多头有利——
   README/result.json 显著标注非引擎结果、非收益承诺，并给出多 seed
   区间；不冒充引擎 result.json。
3. 换角度（风险）：仓位 20% 上限用例断言；确定性双跑一致；result.json
   与现跑一致；5 项测试全 PASS。
4. 卫生：全部 JSON 可解析；无密钥/地址；文件清单与上游要求四件套
   （README/strategy.json/backtest.json/result.json）对齐。

## 未完成（卡点）
- 本机无 .NET，且克隆的上游仓触发执行风险提示，未运行引擎：
  `documents validate` 与引擎回测 result.json 未生成——提交前必须补，
  否则 CI/评审证据不完整。
- 未向上游提 PR（需 fork+分支+PR，且应先有引擎结果）；未在 DoraHacks
  报名/交 BUIDL（需浏览器，报父代理）。
- 内部死线建议：2027-01-03 前完成引擎回测+PR，留 CI 修复余量。
