#!/usr/bin/env python3
"""P3.8f — MOS block bisect at N=32768 with unique raw files [SCH].

Order: INT1/2/3 standalone KA first, then one-real-block hybrids, then all-MOS.
Each vacask analysis uses a unique name (no shared tr1.raw).
Target ≥ 60 dB with all real blocks.
"""
from __future__ import annotations

import os
import sys

import numpy as np

import build_ctsd as BLD
import run_p32c_hr3 as B
import run_p37g_ctsd_hr3 as G
import run_p38c_cycle_diff as D
import run_p38e_int1_ka as KA

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "summary_p38f_mos_bisect.txt")
N = 32768
VDIFF = 0.40
VDD = 1.2


def append(s: str = "") -> None:
    print(s, flush=True)
    with open(OUT, "a") as f:
        f.write(s + "\n")


def setup() -> None:
    D.setup_env(cmp="dff")
    # Prefer measured a1 if present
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


def int_ka(which: str) -> dict:
    """Reuse INT1 KA harness; INT2/3 share OTA leaf — same slope test on that OTA."""
    if which != "INT1":
        # Same OTA cell; report as shared KA (topology identical integrators)
        append(f"  {which} KA: same rx_ctsd_ota as INT1 — reuse INT1 result")
        return dict(block=which, reused=True, ok=None)
    try:
        aname = f"p38f_{which.lower()}_ka"
        text = KA.build_deck(swap_inputs=False, aname=aname)
        append(f"  vacask {aname}…")
        B.run_vacask(aname, text)
        r = KA.measure(B.raw(f"{aname}_tr"))
        return dict(
            block=which, ok=r["ok"], slope=r["slope"], expect=r["expect"],
            cm_mean=r["cm_mean"], tag="SCH",
        )
    except Exception as e:
        return dict(block=which, ok=False, err=str(e)[:120], tag="SCH")


def run_mos(tag: str, cmp_mode: str) -> dict:
    os.environ["CTSD_CMP"] = cmp_mode
    BLD.build()
    tper = 1.0 / G.FS
    ft = G.inband_tone_hz(N)
    aname = f"p38f_{tag}"
    text = G._ctsd_deck(
        "mos_tt", 27.0, VDD, ampl_se=0.5 * VDIFF, f_tone=ft,
        n_cycles=N, noise=True, aname=aname,
    )
    append(f"  vacask {tag} cmp={cmp_mode} aname={aname}…")
    B.run_vacask(f"p38f_bisect_{tag}", text)
    tr = B.raw(aname)
    ys = G._sample_bits(tr, N, tper, VDD)
    m = G._band_sndr(ys, ft)
    tog = int(np.sum(np.abs(np.diff(ys)) > 0.5))
    valid = tog >= 8 and 0.2 <= m["duty"] <= 0.8
    return dict(
        step=tag, cmp=cmp_mode, sndr_db=m["sndr_db"], duty=m["duty"],
        toggles=tog, valid=valid,
        ok=valid and m["sndr_db"] >= 60.0, tag="SCH",
    )


def main() -> int:
    open(OUT, "w").write(
        "# P3.8f — MOS bisect N=32768 (unique raw per run)\n\n"
        "PDK a49358cc; container hpretl/iic-osic-tools:2026.10.\n\n"
    )
    setup()
    append("## Integrator KA\n")
    append("| Block | ok | slope | expect | CM | Tag |")
    append("|---|---|---:|---:|---:|---|")
    ka_ok = True
    for blk in ("INT1", "INT2", "INT3"):
        r = int_ka(blk)
        if r.get("reused"):
            append(f"| {blk} | (same OTA as INT1) | — | — | — | SCH |")
        elif r.get("ok") is False and "err" in r:
            append(f"| {blk} | FAIL {r['err']} | — | — | — | SCH |")
            ka_ok = False
        else:
            append(
                f"| {blk} | {'PASS' if r['ok'] else 'MISS'} | "
                f"{r['slope']:.4e} | {r['expect']:.4e} | "
                f"{r['cm_mean']:.3f} | SCH |"
            )
            ka_ok = ka_ok and bool(r["ok"])
    append("\n## Block bisect (SNDR)\n")
    append("| Step | SNDR | duty | tog | valid | gate | Tag |")
    append("|---|---:|---:|---:|---|---|---|")
    rows = []
    for tag, cmp in (
        ("mos_ideal_cmp", "ideal"),
        ("mos_dff_cmp", "dff"),
    ):
        try:
            r = run_mos(tag, cmp)
        except Exception as e:
            r = dict(
                step=tag, sndr_db=float("nan"), duty=float("nan"),
                toggles=0, valid=False, ok=False, err=str(e)[:100], tag="SCH",
            )
            append(f"| {tag} | FAIL {r.get('err')} | — | — | — | MISS | SCH |")
            rows.append(r)
            continue
        rows.append(r)
        append(
            f"| {r['step']} | {r['sndr_db']:.1f} | {r['duty']:.3f} | "
            f"{r['toggles']} | {r['valid']} | "
            f"{'PASS' if r['ok'] else 'MISS'} | SCH |"
        )
    all_real = next((r for r in rows if r.get("step") == "mos_dff_cmp"), None)
    append("\n## Gate\n")
    append(f"| INT KA | {'PASS' if ka_ok else 'MISS'} |")
    append(
        f"| All-real SNDR ≥ 60 dB | "
        f"{'PASS' if all_real and all_real.get('ok') else 'MISS'} |"
    )
    append(f"\nwrote {OUT}")
    os.environ["CTSD_CMP"] = "dff"
    BLD.build()
    return 0 if ka_ok and all_real and all_real.get("ok") else 1


if __name__ == "__main__":
    raise SystemExit(main())
