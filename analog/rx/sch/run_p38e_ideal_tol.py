#!/usr/bin/env python3
"""P3.8e — ideal CTSD at tighter reltol/abstol vs model [SCH/MODEL].

One run at N=32768; report whether SNDR rises toward model 106 dB.
"""
from __future__ import annotations

import os
import sys

import numpy as np

import build_ctsd as BLD
import run_p32c_hr3 as B
import run_p33_tia as T
import run_p37g_ctsd_hr3 as G
import run_p38b_ctsd_remap as R
import run_p38c_cycle_diff as D

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "summary_p38e_ideal_tol.txt")
N = 32768
VDIFF = 0.40
VDD = 1.2


def append(s: str = "") -> None:
    print(s, flush=True)
    with open(OUT, "a") as f:
        f.write(s + "\n")


def run_flat_tol(n: int, f_tone: float, reltol: float, abstol: str, tag: str) -> dict:
    """Flat ideal INT + DFF like D.run_flat, with selectable tolerances."""
    D.setup_env(cmp="dff")
    BLD.build()
    tper = 1.0 / D.FS
    ampl_se = 0.5 * VDIFF
    vrp = 0.6 + D.VREF_HALF
    vrn = 0.6 - D.VREF_HALF
    tstop = n * tper
    tstep = tper / 8.0
    cmp = D._cmp_dff()
    leaf = f"""
rin_p (ainp n1p) resistor r={D.R1:.6g}
rin_n (ainn n1n) resistor r={D.R1:.6g}
{D._ideal_int("1", "n1p", "n1n", "x1p", "x1n")}
r2p (x1p n2p) resistor r={D.R2:.6g}
r2n (x1n n2n) resistor r={D.R2:.6g}
{D._ideal_int("2", "n2p", "n2n", "x2p", "x2n")}
r3p (x2p n3p) resistor r={D.R3:.6g}
r3n (x2n n3n) resistor r={D.R3:.6g}
{D._ideal_int("3", "n3p", "n3n", "x3p", "x3n")}
{cmp}
{D._dac_nrz(D.RFB2, D.RFB3)}
"""
    text = (
        T.hdr("mos_tt")
        + f'include "{os.path.join(HERE, "netlists", "rx_ctsd_cmp.inc")}"\n'
        + f"vsup (vdd 0) vsource dc={VDD}\n"
        + "vcm (vcm 0) vsource dc=0.6\n"
        + f"vrefp (vrefp 0) vsource dc={vrp}\n"
        + f"vrefn (vrefn 0) vsource dc={vrn}\n"
        + f'vinp (ainp vcm) vsource type="sine" sinedc=0 ampl={ampl_se} '
        f"freq={f_tone:.6e}\n"
        + f'vinn (ainn vcm) vsource type="sine" sinedc=0 ampl={ampl_se} '
        f"freq={f_tone:.6e} delay={0.5/max(f_tone,1):.6e}\n"
        + f'clk (clk 0) vsource type="pulse" val0=0 val1={VDD} '
        f"period={tper:.6e} width={0.5*tper:.6e} rise=50p fall=50p\n"
        + leaf
        + f"""
control
  abort always
  options temp=27 reltol={reltol} abstol={abstol} rawfile="binary" strictsave=1
  save v(bit) v(x1p) v(x1n) v(x2p) v(x2n) v(x3p) v(x3n)
  analysis {tag}_tr tran stop={tstop:.6e} step={tstep:.6e} maxstep={tstep:.6e} icmode="uic"
endc
"""
    )
    append(f"  vacask {tag} reltol={reltol} abstol={abstol}…")
    B.run_vacask(f"p38e_{tag}", text)
    tr = B.raw(f"{tag}_tr")
    bits = D.sample_bits_phase(tr, n, tper, VDD, 0.5)
    ys = bits[n // 4 :]
    sc = G._band_sndr(ys.astype(float), f_tone)
    v1 = np.real(np.asarray(tr["x1p"]) - np.asarray(tr["x1n"]))
    # sample mid-period for swing peaks
    times = (np.arange(n // 4, n) + 0.5) * tper
    t = np.real(np.asarray(tr["time"]).ravel())
    idx = np.clip(np.searchsorted(t, times), 1, len(t) - 1)
    peak = float(np.max(np.abs(v1[idx])))
    return dict(sndr_db=sc["sndr_db"], duty=sc["duty"], peak_v1=peak)


def main() -> int:
    open(OUT, "w").write(
        "# P3.8e — ideal CTSD tighter tol vs model\n\n"
        "PDK a49358cc; container hpretl/iic-osic-tools:2026.10.\n\n"
    )
    f = R.inband_tone(N)
    m = R.simulate_ct(D.A, D.C, pulse="nrz", delay=1, k_eld=0.0, n=N, amp=0.5)
    append("| Case | SNDR | notes | Tag |")
    append("|---|---:|---|---|")
    append(
        f"| MODEL NRZ dly1 | {m['sndr_db']:.1f} dB | N={N} | MODEL |"
    )
    append(
        f"| SCH ideal reltol=1e-3 (P3.8d) | 84.4 dB | cached | SCH |"
    )
    try:
        r = run_flat_tol(N, f, 1e-4, "1e-12", "ideal_tol")
        d = abs(r["sndr_db"] - m["sndr_db"])
        append(
            f"| SCH ideal reltol=1e-4 abstol=1e-12 | {r['sndr_db']:.1f} dB | "
            f"Δ={d:.1f} duty={r['duty']:.3f} |v1|_pk={r['peak_v1']:.3f} | SCH |"
        )
        rose = r["sndr_db"] > 84.4 + 1.0
        append(
            f"\nToward model: {'YES' if rose else 'NO'} "
            f"(84.4 → {r['sndr_db']:.1f}; model {m['sndr_db']:.1f})\n"
        )
    except Exception as e:
        append(f"| SCH ideal tighter | FAIL {e} | — | SCH |")
        append("\nToward model: FAIL\n")
        return 1
    append(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
