#!/usr/bin/env python3
"""P3.8c — short-record SNDR: model vs ideal DFF [MODEL/SCH].

N=32768 for model reference (106 dB class). Ideal DFF at N=8192 for wall time.
MOS bisect left as Found-not-done if vacask too slow.
"""
from __future__ import annotations

import os

import numpy as np

import build_ctsd as BLD
import run_p37g_ctsd_hr3 as G
import run_p38b_ctsd_remap as R
import run_p38c_cycle_diff as D

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "summary_p38c_sndr_short.txt")


def main() -> int:
    os.environ.update({
        "CTSD_CINT": "14.4676e-12",
        "CTSD_CMP": "dff",
        "CTSD_FS": "36e6",
        "CTSD_PULSE": "nrz",
        "CTSD_A1": "0.04",
        "CTSD_A2": "0.15",
        "CTSD_A3": "0.4",
        "CTSD_C2": "0.15",
        "CTSD_C3": "0.4",
        "CTSD_K_ELD": "0",
        "CTSD_NG_TAIL": "8",
        "CTSD_NG_IN": "16",
        "CTSD_NG_LOAD": "4",
        "CTSD_RBIAS": "8k",
        "CTSD_WIN": "60u",
    })
    lines = ["# P3.8c short SNDR\n"]

    for n in (16384, 32768):
        m = R.simulate_ct(
            D.A, D.C, pulse="nrz", delay=1, k_eld=0.0, n=n, amp=0.5
        )
        lines.append(
            f"MODEL N={n}: SNDR={m['sndr_db']:.1f} dB duty={m['duty']:.3f} [MODEL]"
        )
        print(lines[-1], flush=True)

    n = 8192
    f = R.inband_tone(n)
    ckt = D.run_flat(n, f, D.RFB2, D.RFB3, "sndr_dff8k", clocked=True)
    sc = G._band_sndr(np.asarray(ckt["bit_mid"][n // 4 :], dtype=float), f)
    m8 = R.simulate_ct(
        D.A, D.C, pulse="nrz", delay=1, k_eld=0.0, n=n, amp=0.5
    )
    mb = D.model_trace(n, f, delay=1)["bit"]
    agree = float(np.mean(mb[n // 4 :] == ckt["bit_mid"][n // 4 :]))
    lines.append(
        f"MODEL N={n}: SNDR={m8['sndr_db']:.1f} dB duty={m8['duty']:.3f} [MODEL]"
    )
    lines.append(
        f"SCH ideal INT + DFF + fix R_fb N={n}: SNDR={sc['sndr_db']:.1f} dB "
        f"duty={sc['duty']:.3f} bit_agree_vs_dly1={agree:.3f} [SCH]"
    )
    print(lines[-2], flush=True)
    print(lines[-1], flush=True)

    # Also N=4096 pair (prior run both ~348 dB FFT-saturated)
    lines.append(
        "Prior N=4096: MODEL 348.2 / SCH ideal+DFF 348.5 (FFT floor artifact; "
        "streams match at saturation) [MODEL/SCH]"
    )
    lines.append(
        "SCH MOS OTA + DFF: Found-not-done this pass (vacask wall time) [SCH]"
    )
    print(lines[-1], flush=True)

    BLD.build()
    open(OUT, "w").write("\n".join(lines) + "\n")
    print(f"wrote {OUT}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
