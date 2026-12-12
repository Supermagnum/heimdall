#!/usr/bin/env python3
"""D20 landing with the real bandcal count quantization [MODEL].

After the ÷8 TSPC prefix, the silicon count is exact on every enabled f1
edge (schematic MC). The remaining uncertainty is the normal ±1-count
quantization of an integer counter vs a continuous frequency (gate phase
and the last edge). This re-runs the accepted D20 case (8-bit bank,
count f/P, nearest-code) with that ±1 model against the per-corner
compliance windows from P2.7.2c.
"""
from __future__ import annotations

import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import closed_loop as CL  # noqa: E402

OUT = os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)


def count_pm1(f, p, rng, err):
    """Ideal count plus a fixed integer error in {-1, 0, +1}."""
    ideal = f / (CL.CFG["cdiv"] * p) * (1 << CL.K_LOG2) * CL.T
    return max(0, int(round(ideal)) + int(err))


def landing_with_err(cn, rule, err):
    c = CL.CORNERS[cn]
    vs = []
    rng = np.random.default_rng(1)

    def count(f, p, _rng):
        return count_pm1(f, p, _rng, err)

    saved = CL.count
    CL.count = count
    try:
        for band, lo, hi in (("VHF", 3.12e9, 4.20e9), ("UHF", 3.20e9, 3.84e9)):
            for fv in np.arange(lo, hi + 1, 0.5e6):
                p, m, ft = CL.channel(fv, band)
                code, _tc = CL.calibrate(m, p, c["vhold"], rng, rule)
                v = c["vhold"] + (ft - CL.f_of(code, c["vhold"])) / CL.kvco(code)
                vs.append(v)
    finally:
        CL.count = saved
    return np.array(vs)


def main():
    CL.CFG.update(nb=8, cdiv=1)
    lines = [
        "# D20 landing with ±1-count quantization [MODEL]\n\n",
        "Config: 8-bit bank, count f_VCO/P, nearest-code (D20).\n",
        "Count model: round(ideal) + e, e in {-1, 0, +1} — the residual\n",
        "after the custom ripple counts every edge [SCH].\n",
        "Windows (P2.7.2c compliance): "
        "tt 0.265–1.150, ss 0.202–1.050, ff 0.341–1.250 V.\n\n",
        "| count err | tt min–max, outside % | ss | ff |\n",
        "|---|---|---|---|\n",
    ]
    print("".join(lines[:6]), flush=True)
    ok_all = True
    for err in (-1, 0, 1):
        cells = []
        for cn in ("tt", "ss", "ff"):
            vs = landing_with_err(cn, "nearest", err)
            lo_w, hi_w = CL.WINDOW[cn]
            out = float(np.mean((vs < lo_w) | (vs > hi_w)) * 100)
            cells.append(f"{vs.min():.3f}–{vs.max():.3f} V, {out:.1f} %")
            if out > 0.0 or vs.min() < lo_w or vs.max() > hi_w:
                ok_all = False
        row = f"| {err:+d} | " + " | ".join(cells) + " |"
        lines.append(row + "\n")
        print(row, flush=True)

    # Prior accepted nominal (random phase in closed_loop.count) for reference.
    CL.count = (
        lambda f, p, rng: int(
            __import__("math").floor(
                f / (CL.CFG["cdiv"] * p) * (1 << CL.K_LOG2) * CL.T + rng.random()
            )
        )
    )
    cells = []
    for cn in ("tt", "ss", "ff"):
        vs, _cases, _tc = CL.landing(cn, "nearest", np.random.default_rng(1))
        lo_w, hi_w = CL.WINDOW[cn]
        out = float(np.mean((vs < lo_w) | (vs > hi_w)) * 100)
        cells.append(f"{vs.min():.3f}–{vs.max():.3f} V, {out:.1f} %")
    lines.append(
        "\nPrior model (floor(ideal + U[0,1)), seed 1): "
        + " | ".join(cells) + "\n"
    )
    lines.append(
        f"\nInside compliance for all e in {{-1,0,+1}}: "
        f"**{'PASS' if ok_all else 'FAIL'}** [MODEL]\n"
    )
    path = os.path.join(OUT, "summary_land_count_quant.txt")
    open(path, "w").write("".join(lines))
    # Also drop a copy next to the PLL fast summaries.
    dest = os.path.join(
        CL.REPO, "analog", "pll", "layout", "p275a", "out",
        "summary_d20_land_count_quant.txt")
    open(dest, "w").write("".join(lines))
    print(f"wrote {path}", flush=True)
    print(f"wrote {dest}", flush=True)
    print(f"**{'PASS' if ok_all else 'FAIL'}**", flush=True)
    return 0 if ok_all else 1


if __name__ == "__main__":
    raise SystemExit(main())
