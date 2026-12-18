#!/usr/bin/env python3
"""P3.8g — MOS block bisect at N=32768, one real block at a time [SCH].

Steps (own vacask analysis / raw per run):
  1. INT1 real (INT2/3 ideal, dff cmp, ideal DAC path via leaf)
  2. INT2 real
  3. INT3 real
  4. all INT + ideal cmp (vcvs)
  5. all INT + dff cmp (all-real target)

Target ≥ 60 dB with all real blocks. Do not edit decisions.md.
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np

import build_ctsd as BLD
import run_p32c_hr3 as B
import run_p37g_ctsd_hr3 as G
import run_p38c_cycle_diff as D
import run_p38d_ctsd_sndr as P38D
import run_p38e_int1_ka as KA

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "summary_p38g_mos_bisect.txt")
N = 32768
VDIFF = 0.40
VDD = 1.2


def append(s: str = "") -> None:
    print(s, flush=True)
    with open(OUT, "a") as f:
        f.write(s + "\n")


def setup() -> None:
    D.setup_env(cmp="dff")
    path = os.path.join(HERE, "out", "p38f_a1_meas.txt")
    if os.path.isfile(path):
        kv = {}
        for ln in open(path):
            if "=" in ln:
                k, v = ln.strip().split("=", 1)
                kv[k] = v
        if "a1" in kv:
            os.environ["CTSD_A1"] = kv["a1"]
            append(f"Using measured CTSD_A1={kv['a1']} [SCH/MODEL]")
    # Ensure dfrbp is in rx_ctsd.inc for dff cmp [P3.8g]
    os.environ["CTSD_CMP"] = "dff"
    BLD.build()


def int1_ka() -> dict:
    aname = "p38g_int1_ka"
    try:
        text = KA.build_deck(swap_inputs=False, aname=aname)
        append(f"  vacask {aname}…")
        B.run_vacask(aname, text)
        r = KA.measure(B.raw(f"{aname}_tr"))
        return dict(
            ok=r["ok"], slope=r["slope"], expect=r["expect"],
            cm_mean=r["cm_mean"], tag="SCH",
        )
    except Exception as e:
        return dict(ok=False, err=str(e)[:160], tag="SCH")


def main() -> int:
    open(OUT, "w").write(
        "# P3.8g — MOS bisect N=32768 (one block at a time)\n\n"
        "PDK a49358cc; container hpretl/iic-osic-tools:2026.10.\n"
        "Do not edit decisions.md.\n\n"
    )
    setup()
    append("## INT1 KA\n")
    append("| ok | slope | expect | CM | Tag |")
    append("|---|---:|---:|---:|---|")
    ka = int1_ka()
    if "err" in ka:
        append(f"| FAIL {ka['err']} | — | — | — | SCH |")
        ka_ok = False
    else:
        append(
            f"| {'PASS' if ka['ok'] else 'MISS'} | {ka['slope']:.4e} | "
            f"{ka['expect']:.4e} | {ka['cm_mean']:.3f} | SCH |"
        )
        ka_ok = bool(ka["ok"])
    append("INT2/INT3: same rx_ctsd_ota as INT1 [SCH]\n")

    f_tone = G.inband_tone_hz(N)
    append("\n## Block bisect (SNDR)\n")
    append("| Step | SNDR | duty | tog | ≥60 | Tag |")
    append("|---|---:|---:|---:|---|---|")
    # Reuse p38d hybrid leaf writer: int1/2/3 = mos|ideal, cmp = dff|ideal
    steps = [
        ("p38g_mos_int1", "mos", "ideal", "ideal", "dff"),
        ("p38g_mos_int2", "ideal", "mos", "ideal", "dff"),
        ("p38g_mos_int3", "ideal", "ideal", "mos", "dff"),
        ("p38g_mos_int123_ideal_cmp", "mos", "mos", "mos", "ideal"),
        ("p38g_mos_all", "mos", "mos", "mos", "dff"),
    ]
    rows = []
    prev = None
    for tag, i1, i2, i3, cmp in steps:
        try:
            r = P38D.run_hybrid(tag, i1, i2, i3, cmp, f_tone)
        except Exception as e:
            r = dict(
                tag=tag, sndr_db=float("nan"), duty=float("nan"),
                toggles=0, ok=False, err=str(e)[-120:],
            )
            append(f"| {tag} | FAIL {str(e)[-60:]} | — | — | MISS | SCH |")
            rows.append(r)
            continue
        drop = ""
        if prev is not None and math.isfinite(prev) and math.isfinite(
                r["sndr_db"]):
            drop = f" (Δ={r['sndr_db'] - prev:+.1f})"
        append(
            f"| {tag}{drop} | {r['sndr_db']:.1f} | {r['duty']:.3f} | "
            f"{r['toggles']} | {'PASS' if r['ok'] else 'MISS'} | SCH |"
        )
        prev = r["sndr_db"]
        rows.append(r)

    all_real = next((r for r in rows if r.get("tag") == "p38g_mos_all"), None)
    # run_hybrid returns tag key as the step name
    all_real = next(
        (r for r in rows if str(r.get("tag", "")).endswith("mos_all")
         or r.get("tag") == "p38g_mos_all"),
        rows[-1] if rows else None,
    )
    append("\n## Gate\n")
    append(f"| INT1 KA | {'PASS' if ka_ok else 'MISS'} |")
    ok60 = bool(all_real and all_real.get("ok"))
    append(f"| All-real SNDR ≥ 60 dB | {'PASS' if ok60 else 'MISS'} |")
    append(f"\nwrote {OUT}")
    os.environ["CTSD_CMP"] = "dff"
    BLD.build()
    return 0 if ka_ok and ok60 else 1


if __name__ == "__main__":
    raise SystemExit(main())
