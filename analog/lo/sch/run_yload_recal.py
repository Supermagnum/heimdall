#!/usr/bin/env python3
"""P2.7.4c step 0 — recalibrate y-load estimator vs Johnson PEX [PEX-RC×HAND]."""
from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
sys.path.insert(0, HERE)
import yload_estimator as Y  # noqa: E402


def main():
    os.makedirs(OUT, exist_ok=True)
    lines = [
        "# P2.7.4c — y-load estimator recalibration [PEX-RC × HAND]\n\n",
        "Measured Johnson port `x_clk` wiring C is the converter-y load at "
        "attach [PEX-RC].\n",
        "HAND parts: **N × leaf ck** [PEX-RC leaf prove] + **spine** "
        "(horizontal bus) [HAND] + **trunk/via** (drops + port feed) "
        "[PEX − leaf − spine].\n",
        "No overall scale factor.\n\n",
        "## PEX split (spine kept at original HAND)\n\n",
        "| band | N | leaf Σ | spine HAND | trunk (=PEX−leaf−spine) | "
        "trunk/tap | **PEX total** | unit | tag |\n",
        "|---|---:|---:|---:|---:|---:|---:|---|---|\n",
    ]
    for b in ("uhf", "vhf"):
        s = Y.pex_split(b)
        lines.append(
            f"| {b} | {s['n']} | {s['leaf_fF']:.2f} | {s['spine_fF']:.2f} | "
            f"{s['trunk_fF']:.2f} | {s['trunk_per_tap_fF']:.2f} | "
            f"**{s['pex_fF']:.2f}** | fF | [PEX-RC×HAND] |\n"
        )
    lines += [
        "\n## Corrected estimator\n\n",
        f"`C = N×leaf_ck + spine_HAND + N×{Y.TRUNK_PER_TAP*1e15:.3f} fF` "
        f"(shared trunk/tap = N-weighted mean of residuals) "
        f"[PEX-RC×HAND].\n\n",
        "| band | leaf | spine | trunk N×t | **C_hat** | PEX | "
        "err % | gate ±15% | tag |\n",
        "|---|---:|---:|---:|---:|---:|---:|---|---|\n",
    ]
    ok_all = True
    for b in ("uhf", "vhf"):
        e = Y.estimate(b)
        pex = (Y.PEX_UHF if b == "uhf" else Y.PEX_VHF) * 1e15
        err = 100.0 * (e["total_fF"] - pex) / pex
        gate = "PASS" if abs(err) <= 15.0 else "FAIL"
        if gate != "PASS":
            ok_all = False
        lines.append(
            f"| {b} | {e['leaf_fF']:.2f} | {e['spine_fF']:.2f} | "
            f"{e['trunk_fF']:.2f} | **{e['total_fF']:.2f}** | {pex:.2f} | "
            f"{err:+.1f} | **{gate}** | [PEX-RC×HAND] |\n"
        )
    old_u = 74.34 + 20.0
    old_v = 148.60 + 35.0
    lines += [
        "\n## vs old HAND (leaf+spine only)\n\n",
        f"| band | old HAND | PEX | old err % |\n|---|---:|---:|---:|\n",
        f"| uhf | {old_u:.2f} | {Y.PEX_UHF*1e15:.2f} | "
        f"{100*(old_u-Y.PEX_UHF*1e15)/(Y.PEX_UHF*1e15):+.1f} |\n",
        f"| vhf | {old_v:.2f} | {Y.PEX_VHF*1e15:.2f} | "
        f"{100*(old_v-Y.PEX_VHF*1e15)/(Y.PEX_VHF*1e15):+.1f} |\n",
        "\n## Decision\n\n",
        "Keep leaf and spine values; **add** shared trunk/via term "
        f"**{Y.TRUNK_PER_TAP*1e15:.3f} fF per TSPC ck tap** "
        "(do not scale leaf/spine). Band-top estimators import "
        "`yload_estimator.estimate`.\n",
    ]
    if ok_all:
        lines.append("\n**PASS:** corrected HAND within ±15% of PEX both "
                     "bands.\n")
    else:
        lines.append("\n**FAIL:** corrected HAND outside ±15% — stop for "
                     "owner.\n")
    path = os.path.join(OUT, "summary_yload_recal.txt")
    open(path, "w").write("".join(lines))
    print("".join(lines), flush=True)
    print("WROTE", path, flush=True)
    return 0 if ok_all else 1


if __name__ == "__main__":
    raise SystemExit(main())
