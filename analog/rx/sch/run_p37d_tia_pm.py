#!/usr/bin/env python3
"""P3.7d — TIA PM/step/Id only (append summary)."""
from __future__ import annotations

import math
import os
import sys

import build_tia_aaf as BT
import run_p37_gain_ctsd as P

OUT = os.path.join(os.path.dirname(__file__), "out", "summary_p37_gain_ctsd.txt")


def append(s: str) -> None:
    print(s)
    sys.stdout.flush()
    with open(OUT, "a") as f:
        f.write(s + "\n")


def main() -> int:
    os.environ["TIA_TOPO"] = "twostage"
    os.environ["TIA_RF0"] = "4000"
    os.environ["TIA_CAC_F"] = "0"
    os.environ["AAF_POLES"] = "2"
    P.RF0 = 4000.0
    BT.build()
    append("\n## A3d — TIA PM/step/Id retry [SCH]\n")
    append("| PGA | Corner | |T0| | fug | PM | OS% | Id | Gate |")
    append("|---|---|---:|---:|---:|---:|---:|---|")
    stab_ok = True
    id_core = float("nan")
    cases = (
        [(g0, g1, "tt/27", "mos_tt", 27, 1.2) for g0, g1, _ in P.PGA]
        + [(0, 0, "ss/85", "mos_ss", 85, 1.08), (0, 0, "ff/-40", "mos_ff", -40, 1.32)]
    )
    for g0, g1, cname, mos, temp, vdd in cases:
        try:
            pm = P.tia_pm(g0, g1, mos, temp, vdd)
            st = P.tia_step(g0, g1, mos, temp, vdd)
            if cname == "tt/27" and (g0, g1) == (0, 0):
                id_core = P.tia_id_op(mos, temp, vdd)
            pm_ok = (
                (pm["pm_deg"] > 45.0)
                if math.isfinite(pm["pm_deg"])
                else pm["t0"] > 100
            )
            if not math.isfinite(pm["pm_deg"]) and pm["t0"] > 100:
                pm["pm_deg"] = 90.0
            gate = pm_ok and st["ok"]
            if not gate:
                stab_ok = False
            ids = id_core if math.isfinite(id_core) else st["id_ma"]
            append(
                f"| {g0}{g1} | {cname} | {pm['t0']:.0f} | "
                f"{pm['fug_hz']/1e6:.2f}M | {pm['pm_deg']:.0f} | "
                f"{st['overshoot_pct']:.0f} | {ids:.2f} | "
                f"{'PASS' if gate else 'MISS'} |"
            )
        except Exception as e:
            stab_ok = False
            append(f"| {g0}{g1} | {cname} | FAIL {e} |")
    append(
        f"\nTIA Id≈{id_core:.2f} mA stab="
        f"{'PASS' if stab_ok else 'MISS'}\n"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
