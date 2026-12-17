# Quiet Coil — volatility-compression release (community strategy)

Long-only JSON strategy document (Engine document format v2) for the Bytex
Open-Source Trading Engine Hackathon, Community strategy track.

## Idea

Most breakouts fail because they fire in already-expanded volatility: the
stop is wide, the move is crowded, and the first pullback takes you out.
Quiet Coil only arms when volatility is *statistically quiet* and then
demands two independent confirmations on the same bar close:

1. **Compression** — Bollinger bandwidth (20, 2σ) z-scored over 50 bars is
   below −1 (`ind.bbands:width` → `ind.zscore`). The market has been coiling.
2. **Release** — close crosses above the Hull moving average (21)
   (`cond.cross`, bar-close confirmed). HMA's low lag makes the cross a
   release signal rather than a late trend echo.
3. **Momentum share** — Chande Momentum Oscillator (14) > 0: more of the
   recent movement went up than down, so the cross is not a single-bar spike
   against the flow.

All three must hold on one bar (`cond.all` chain); entry phase only, one
position at a time (`onlyWhenFlat`, phase transition on `buy:filled`).

## Risk rules

- Sizing: `riskPercent` 0.75% of balance to the stop, hard-capped at
  `maxPercentOfBalance` 20 so a near stop can never balloon the position.
- Stop: lower Bollinger band minus 1.5 × ATR(14) (`risk.exit`, level anchor).
- Target: 2R. Trail: to breakeven after +1R. Time stop: 48 bars — a coil
  that has not released within 48 bars is not the trade that was planned.

## Market / timeframe

SIM BTCUSDT, 1-minute bars (`bx-candle:v2/SIM/BTCUSDT/minute/1/last/provider`),
starting balance 100,000 USDT, no parameter overrides (`backtest.json`).

## Reproduce

Validate the document (same validator CI runs), from the engine repo root:

```sh
dotnet run --project src/Bytex.Cli -- documents validate \
  --document examples/community/PandiChang-quiet-coil/strategy.json
```

Prepare a catalog with SIM BTCUSDT 1-minute bars, then run:

```sh
dotnet run --project src/Bytex.Cli -- backtest \
  --config examples/community/PandiChang-quiet-coil/backtest.json --output ./reports
```

The engine writes `reports/<run-id>/result.json`; that file — not the one in
this directory — is the submission evidence.

## About the bundled `result.json` (read this)

`result.json` here is a **deterministic reference simulation**, clearly
labelled `reference-simulation-not-engine-result`. It mirrors the document
rule-for-rule in Python (`tools/reference_backtest.py` in the source repo)
over 6,000 seeded synthetic bars (seed 20261217, regime-switching walk:
quiet coils alternating with up/down drifts and noise, start 50,000 USDT,
0.05% fee, 0.02% slippage per side). It exists so a reviewer can check the
mechanics — 48 trades, 54.17% wins, exits 18 stop / 19 target / 11 time,
max drawdown 1,361.37 USDT — before running the engine.

It is **not a performance claim**: the generator's up-drifts are exactly what
a long-only release strategy captures and its down-drifts are sidestepped by
construction, so net PnL (+19,335.03 USDT on this seed; +14k…+19k across
seeds 1/7/42/999) says nothing about live markets. Judge the entry/exit
mechanics and the risk caps, then run the engine backtest on real catalog
data. Regenerate the reference figures with:

```sh
python3 tools/reference_backtest.py examples/community/PandiChang-quiet-coil/result.json
python3 tools/validate_document.py examples/community/PandiChang-quiet-coil/strategy.json
```
