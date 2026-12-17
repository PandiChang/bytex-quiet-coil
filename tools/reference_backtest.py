#!/usr/bin/env python3
"""Deterministic reference simulation of the Quiet Coil document logic.

This is NOT the Bytex engine. It mirrors strategy.json rule-for-rule on a
seeded synthetic series so a reviewer can check the idea's mechanics before
running the engine backtest (see README). No cherry-picking: seed, generator
and parameters are fixed below and reported in result.json.
"""
import json, math, random, statistics, sys
from pathlib import Path

SEED, BARS, START = 20261217, 6000, 50000.0
BB_P, BB_K, WIDTH_LB, QUIET_Z = 20, 2.0, 50, -1.0
HMA_P, CMO_P, ATR_P, ATR_MULT = 21, 14, 14, 1.5
RISK_PCT, MAX_PCT_BAL, FEE, SLIP = 0.0075, 0.20, 0.0005, 0.0002
TARGET_R, TIME_STOP, START_BAL = 2.0, 48, 100000.0


def gen_bars():
    """Regime-switching walk: quiet coils alternate with drifts and noise."""
    rng = random.Random(SEED)
    price, bars, regime, left = START, [], "coil", 120
    drift = 0.0
    for _ in range(BARS):
        if left == 0:
            regime = rng.choice(["coil", "up", "down", "noise"])
            left = rng.randint(60, 220)
            drift = {"coil": 0.0, "up": 0.0016, "down": -0.0016, "noise": 0.0}[regime]
        vol = {"coil": 0.0006, "up": 0.0018, "down": 0.0018, "noise": 0.0035}[regime]
        o = price
        c = o * math.exp(drift + rng.gauss(0, vol))
        h = max(o, c) * math.exp(abs(rng.gauss(0, vol / 2)))
        l = min(o, c) * math.exp(-abs(rng.gauss(0, vol / 2)))
        bars.append((o, h, l, c)); price = c; left -= 1
    return bars


def wma(xs, p):
    w = list(range(1, p + 1)); s = sum(w)
    return [None] * (p - 1) + [sum(a * b for a, b in zip(xs[i - p + 1:i + 1], w)) / s
                               for i in range(p - 1, len(xs))]


def hma(xs, p):
    half, root = max(1, p // 2), max(1, round(math.sqrt(p)))
    a, b = wma(xs, half), wma(xs, p)
    raw = [None if x is None or y is None else 2 * x - y for x, y in zip(a, b)]
    vals = [x for x in raw if x is not None]
    sm = wma(vals, root)
    return [None] * (len(xs) - len(sm)) + sm


def run():
    bars = gen_bars(); closes = [b[3] for b in bars]
    bb_lo, widths = [], []
    for i in range(len(closes)):
        if i < BB_P - 1: bb_lo.append(None); widths.append(None); continue
        w = closes[i - BB_P + 1:i + 1]; m = statistics.fmean(w)
        sd = statistics.pstdev(w)
        bb_lo.append(m - BB_K * sd); widths.append((2 * BB_K * sd) / m if m else None)
    width_z = []
    for i in range(len(closes)):
        w = [x for x in widths[max(0, i - WIDTH_LB + 1):i + 1] if x is not None]
        if len(w) < WIDTH_LB or widths[i] is None: width_z.append(None); continue
        sd = statistics.pstdev(w)
        width_z.append((widths[i] - statistics.fmean(w)) / sd if sd > 0 else 0.0)
    h = hma(closes, HMA_P)
    cmo = []
    for i in range(len(closes)):
        if i < CMO_P: cmo.append(None); continue
        d = [closes[j] - closes[j - 1] for j in range(i - CMO_P + 1, i + 1)]
        up = sum(x for x in d if x > 0); dn = -sum(x for x in d if x < 0)
        cmo.append(100 * (up - dn) / (up + dn) if up + dn > 0 else 0.0)
    atr = []
    for i in range(len(bars)):
        if i < ATR_P: atr.append(None); continue
        trs = [max(bars[j][1] - bars[j][2], abs(bars[j][1] - closes[j - 1]),
                   abs(bars[j][2] - closes[j - 1])) for j in range(i - ATR_P + 1, i + 1)]
        atr.append(statistics.fmean(trs))

    bal, peak, max_dd, trades, pos = START_BAL, START_BAL, 0.0, [], None
    equity = []
    for i in range(1, len(bars)):
        o, hi, lo, c = bars[i]
        if pos:  # manage: stop (incl. breakeven trail), target, time stop
            if hi >= pos["entry"] + (pos["entry"] - pos["stop0"]):
                pos["stop"] = max(pos["stop"], pos["entry"])
            exit_px = reason = None
            if lo <= pos["stop"]: exit_px, reason = pos["stop"], "stop"
            elif hi >= pos["target"]: exit_px, reason = pos["target"], "target"
            elif i - pos["bar"] >= TIME_STOP: exit_px, reason = c, "time"
            if exit_px:
                px = exit_px * (1 - SLIP)
                pnl = pos["qty"] * (px - pos["entry"]) - FEE * pos["qty"] * (px + pos["entry"])
                bal += pnl
                trades.append({"entryBar": pos["bar"], "exitBar": i, "reason": reason,
                               "entry": round(pos["entry"], 2), "exit": round(px, 2),
                               "qty": round(pos["qty"], 6), "pnlUsdt": round(pnl, 2)})
                pos = None
        if not pos and None not in (width_z[i], h[i], h[i - 1], cmo[i], bb_lo[i], atr[i]):
            quiet = width_z[i] < QUIET_Z
            cross = closes[i - 1] <= h[i - 1] and c > h[i]
            if quiet and cross and cmo[i] > 0:
                entry = c * (1 + SLIP)
                stop = bb_lo[i] - ATR_MULT * atr[i]
                risk_unit = entry - stop
                if risk_unit > 0:
                    qty = min(bal * RISK_PCT / risk_unit, bal * MAX_PCT_BAL / entry)
                    if qty > 0:
                        pos = {"bar": i, "entry": entry, "stop": stop, "stop0": stop,
                               "target": entry + TARGET_R * risk_unit, "qty": qty}
        mark = bal + (pos["qty"] * (c - pos["entry"]) if pos else 0.0)
        equity.append(mark); peak = max(peak, mark); max_dd = max(max_dd, peak - mark)
    wins = [t for t in trades if t["pnlUsdt"] > 0]
    return {"kind": "reference-simulation-not-engine-result",
            "note": "Seeded synthetic data; mechanics check only. Engine result.json must come from `bytex backtest` (see README).",
            "seed": SEED, "bars": BARS, "startPrice": START, "currency": "USDT",
            "startingBalance": START_BAL, "endingBalance": round(bal, 2),
            "netPnlUsdt": round(bal - START_BAL, 2),
            "maxDrawdownUsdt": round(max_dd, 2),
            "trades": len(trades), "wins": len(wins),
            "winRate": round(len(wins) / len(trades), 4) if trades else None,
            "feeRate": FEE, "slippageRate": SLIP,
            "exitReasons": {r: sum(1 for t in trades if t["reason"] == r)
                            for r in ("stop", "target", "time")},
            "tradeLog": trades}


if __name__ == "__main__":
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else None
    res = run(); text = json.dumps(res, indent=2)
    if out: out.write_text(text + "\n")
    print(text[:1200])
