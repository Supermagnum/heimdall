#!/usr/bin/env python3
"""P3.8b — quick remapped NRZ SCH gate (N=16384, noise off)."""
from __future__ import annotations

import os
import sys

import numpy as np

import build_ctsd as BLD
import run_p32c_hr3 as B
import run_p37g_ctsd_hr3 as G

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_SUM = os.path.join(HERE, "out", "summary_p38b_circuit_verify.txt")
N = 16384
VDIFF = 0.40


def main() -> int:
    chosen = os.path.join(HERE, "out", "p38b_remap_chosen.txt")
    kv = {}
    if os.path.isfile(chosen):
        for ln in open(chosen):
            if "=" in ln:
                k, v = ln.strip().split("=", 1)
                kv[k] = v
    os.environ["CTSD_CINT"] = "14.4676e-12"
    os.environ["CTSD_CMP"] = "ideal"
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
    BLD.build()
    tper = 1.0 / G.FS
    ft = G.inband_tone_hz(N)
    text = G._ctsd_deck(
        "mos_tt", 27.0, 1.2, ampl_se=0.5 * VDIFF, f_tone=ft,
        n_cycles=N, noise=False,
    )
    print(f"quick remapped nrz N={N} noise=0…", flush=True)
    B.run_vacask("p38b_remap_nrz_q", text)
    tr = B.raw("tr1")
    ys = G._sample_bits(tr, N, tper, 1.2)
    m = G._band_sndr(ys, ft)
    tog = int(np.sum(np.abs(np.diff(ys)) > 0.5))
    valid = tog >= 8 and 0.2 <= m["duty"] <= 0.8
    ok = valid and m["sndr_db"] >= 60.0
    line = (
        f"remap circuit pulse={os.environ['CTSD_PULSE']} "
        f"k_eld={os.environ['CTSD_K_ELD']} "
        f"N={N} noise=0 SNDR={m['sndr_db']:.1f} duty={m['duty']:.3f} "
        f"tog={tog} k_bw={m['k_bw']} valid={valid} "
        f"{'PASS' if ok else 'MISS'} [SCH]\n"
    )
    print(line, flush=True)
    open(OUT_SUM, "w").write(
        "# P3.8b circuit verify remapped CTSD [SCH]\n"
        "# N=16384 noise=0 quick gate "
        "(full N=32768 noise=1 abandoned after >90 min)\n"
        + line
    )
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
