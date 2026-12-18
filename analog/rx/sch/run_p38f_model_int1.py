#!/usr/bin/env python3
"""P3.8f — put measured INT1 gain into behavioral model; report DR [MODEL].

Measured KA slope 6.4199e4 vs ideal 7.2000e4 → scale a1 by 0.89165 [SCH].
"""
from __future__ import annotations

import os
import sys

import run_p38b_ctsd_remap as R
import run_p38c_cycle_diff as D

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "summary_p38f_model_int1.txt")
N = 32768

# From summary_p38e_int1_ka.txt [SCH]
SLOPE_MEAS = 6.4199e4
SLOPE_IDEAL = 7.2000e4
A1_SCALE = SLOPE_MEAS / SLOPE_IDEAL


def append(s: str = "") -> None:
    print(s, flush=True)
    with open(OUT, "a") as f:
        f.write(s + "\n")


def main() -> int:
    open(OUT, "w").write(
        "# P3.8f — behavioral model with measured INT1 gain\n\n"
        "PDK a49358cc; container hpretl/iic-osic-tools:2026.10.\n\n"
    )
    a0 = D.A
    a_meas = (a0[0] * A1_SCALE, a0[1], a0[2])
    append(
        f"a1_scale = slope_meas/slope_ideal = {SLOPE_MEAS:.4e}/{SLOPE_IDEAL:.4e} "
        f"= {A1_SCALE:.5f} [SCH]\n"
    )
    append(f"A_ideal = {a0}")
    append(f"A_meas  = {a_meas}\n")
    append("| Case | SNDR | notes | Tag |")
    append("|---|---:|---|---|")
    m0 = R.simulate_ct(a0, D.C, pulse="nrz", delay=1, k_eld=0.0, n=N, amp=0.5)
    append(
        f"| MODEL a1={a0[0]:.4f} (ideal) | {m0['sndr_db']:.1f} dB | N={N} | MODEL |"
    )
    m1 = R.simulate_ct(
        a_meas, D.C, pulse="nrz", delay=1, k_eld=0.0, n=N, amp=0.5)
    append(
        f"| MODEL a1={a_meas[0]:.5f} (meas INT1) | {m1['sndr_db']:.1f} dB | "
        f"N={N} scale={A1_SCALE:.4f} | MODEL |"
    )
    # Small-tone DR estimate at amp=0.05 (peak), refer to FS
    m_lo = R.simulate_ct(
        a_meas, D.C, pulse="nrz", delay=1, k_eld=0.0, n=N, amp=0.05)
    # amp is relative to FS in remap; DR ≈ SNDR + 20*log10(1/amp) when amp<<1
    import math
    dr = m_lo["sndr_db"] + 20.0 * math.log10(1.0 / 0.05)
    append(
        f"| MODEL meas-a1 small-tone | SNDR={m_lo['sndr_db']:.1f} dB | "
        f"amp=0.05 → DR_est={dr:.1f} dB | MODEL |"
    )
    append(
        f"\nModel DR (meas INT1 a1): {m1['sndr_db']:.1f} dB at FS amp; "
        f"DR_est(small)={dr:.1f} dB [MODEL]\n"
    )
    # Persist chosen a1 for bisect / later
    chosen = os.path.join(HERE, "out", "p38f_a1_meas.txt")
    open(chosen, "w").write(
        f"a1_scale={A1_SCALE:.8g}\n"
        f"a1={a_meas[0]:.8g}\n"
        f"a2={a_meas[1]:.8g}\n"
        f"a3={a_meas[2]:.8g}\n"
        f"model_sndr_fs={m1['sndr_db']:.4f}\n"
        f"model_dr_est={dr:.4f}\n"
    )
    append(f"wrote {chosen}")
    append(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
