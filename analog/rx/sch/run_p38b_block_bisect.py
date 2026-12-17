#!/usr/bin/env python3
"""P3.8b — real-block bisect after remapped NRZ ideal verify [SCH].

Steps: all-MOS (baseline), then swap comparator/DAC via CTSD_CMP.
INT1/2/3 stay MOS in build_ctsd; hybrid ideal-INT needs run_p38_ctsd_debug
hybrids — here we do: mos+ideal_cmp → mos+dff → report.

Target short SNDR ≥ 60 dB.
"""
from __future__ import annotations

import os
import sys

import numpy as np

import build_ctsd as BLD
import run_p32c_hr3 as B
import run_p37g_ctsd_hr3 as G

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_SUM = os.path.join(HERE, "out", "summary_p38b_block_bisect.txt")
N = 32768
VDIFF = 0.40


def load_env() -> None:
    chosen = os.path.join(HERE, "out", "p38b_remap_chosen.txt")
    kv = {}
    if os.path.isfile(chosen):
        for ln in open(chosen):
            if "=" in ln:
                k, v = ln.strip().split("=", 1)
                kv[k] = v
    os.environ["CTSD_CINT"] = "14.4676e-12"
    os.environ["CTSD_FS"] = "36e6"
    os.environ["CTSD_PULSE"] = kv.get("pulse", "nrz")
    os.environ["CTSD_A1"] = kv.get("a1", "0.04")
    os.environ["CTSD_A2"] = kv.get("a2", "0.15")
    os.environ["CTSD_A3"] = kv.get("a3", "0.4")
    os.environ["CTSD_C2"] = kv.get("c2", "0.15")
    os.environ["CTSD_C3"] = kv.get("c3", "0.4")
    os.environ["CTSD_K_ELD"] = kv.get("k_eld", "0")
    os.environ["CTSD_NG_TAIL"] = "8"
    os.environ["CTSD_NG_IN"] = "16"
    os.environ["CTSD_NG_LOAD"] = "4"
    os.environ["CTSD_RBIAS"] = "8k"
    os.environ["CTSD_WIN"] = "60u"


def run_one(tag: str, cmp_mode: str) -> dict:
    os.environ["CTSD_CMP"] = cmp_mode
    BLD.build()
    tper = 1.0 / G.FS
    ft = G.inband_tone_hz(N)
    text = G._ctsd_deck(
        "mos_tt", 27.0, 1.2, ampl_se=0.5 * VDIFF, f_tone=ft,
        n_cycles=N, noise=True,
    )
    print(f"  running {tag} cmp={cmp_mode}…", flush=True)
    B.run_vacask(f"p38b_bisect_{tag}", text)
    tr = B.raw("tr1")
    ys = G._sample_bits(tr, N, tper, 1.2)
    m = G._band_sndr(ys, ft)
    tog = int(np.sum(np.abs(np.diff(ys)) > 0.5))
    valid = tog >= 8 and 0.2 <= m["duty"] <= 0.8
    return dict(
        tag=tag, cmp=cmp_mode, sndr_db=m["sndr_db"], duty=m["duty"],
        toggles=tog, k_bw=m["k_bw"], valid=valid,
        ok=valid and m["sndr_db"] >= 60.0,
    )


def main() -> int:
    load_env()
    lines = [
        "# P3.8b block bisect remapped NRZ [SCH]\n\n",
        f"N={N} Vdiff={VDIFF} pulse={os.environ.get('CTSD_PULSE')} "
        f"k_eld={os.environ.get('CTSD_K_ELD')}\n\n",
        "| Step | SNDR | duty | tog | k_bw | valid | gate | Tag |\n",
        "|---|---:|---:|---:|---:|---|---|---|\n",
    ]
    open(OUT_SUM, "w").writelines(lines)
    rows = []
    for tag, cmp in (
        ("mos_ideal_cmp", "ideal"),
        ("mos_dff_cmp", "dff"),
    ):
        r = run_one(tag, cmp)
        rows.append(r)
        line = (
            f"| {r['tag']} | {r['sndr_db']:.1f} | {r['duty']:.3f} | "
            f"{r['toggles']} | {r['k_bw']} | {r['valid']} | "
            f"{'PASS' if r['ok'] else 'MISS'} | SCH |\n"
        )
        print(line, flush=True)
        with open(OUT_SUM, "a") as f:
            f.write(line)
    # restore production-ish default
    os.environ["CTSD_CMP"] = "dff"
    BLD.build()
    any_pass = any(r["ok"] for r in rows)
    with open(OUT_SUM, "a") as f:
        f.write(f"\nShort SNDR ≥ 60 dB: {'PASS' if any_pass else 'MISS'}\n")
    return 0 if any_pass else 1


if __name__ == "__main__":
    raise SystemExit(main())
