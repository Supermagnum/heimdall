#!/usr/bin/env python3
"""P3.8 — pure ideal CT CIFB-3 (vcvs ints + NRZ DAC) short SNDR [SCH].

Env: P38_N (default 4096), P38_VDIFF, P38_DAC_INV=0|1
"""
from __future__ import annotations

import os
import sys

import numpy as np

import run_p32c_hr3 as B
import run_p33_tia as T
import run_p37g_ctsd_hr3 as G

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_SUM = os.path.join(HERE, "out", "summary_p38_ideal_ct.txt")
N = int(os.environ.get("P38_N", "4096"))
VDIFF = float(os.environ.get("P38_VDIFF", "0.40"))
DAC_INV = os.environ.get("P38_DAC_INV", "0") == "1"
FS = G.FS
CI = 14.4676e-12
R1 = 1.0 / (0.04 * FS * CI)
R2 = 1.0 / (0.15 * FS * CI)
R3 = 1.0 / (0.4 * FS * CI)
VFS = G.VFS
VREF_HALF = min(0.5 * VFS, 0.55)


def leaf() -> str:
    if DAC_INV:
        sw = (
            "  mbn (tap_n bit vrefn vss) sg13_lv_nmos w=12u l=0.13u ng=4\n"
            "  mbp (tap_p bitb vrefp vdd) sg13_lv_pmos w=12u l=0.13u ng=4\n"
            "  mbn2 (tap_p bitb vrefn vss) sg13_lv_nmos w=12u l=0.13u ng=4\n"
            "  mbp2 (tap_n bit vrefp vdd) sg13_lv_pmos w=12u l=0.13u ng=4\n"
        )
    else:
        sw = (
            "  mbn (tap_p bit vrefn vss) sg13_lv_nmos w=12u l=0.13u ng=4\n"
            "  mbp (tap_n bitb vrefp vdd) sg13_lv_pmos w=12u l=0.13u ng=4\n"
            "  mbn2 (tap_n bitb vrefn vss) sg13_lv_nmos w=12u l=0.13u ng=4\n"
            "  mbp2 (tap_p bit vrefp vdd) sg13_lv_pmos w=12u l=0.13u ng=4\n"
        )
    return f"""
// p38 ideal CT CIFB-3 dac_inv={int(DAC_INV)}
subckt rx_ctsd_ideal (ainp ainn bit bitb clk clkb vrefp vrefn vdd vss)
  rin_p (ainp n1p) resistor r={R1:.6g}
  rin_n (ainn n1n) resistor r={R1:.6g}
  e1p (x1p mid1 n1p n1n) vcvs gain=1e5
  e1n (x1n mid1 n1n n1p) vcvs gain=1e5
  r1cm (mid1 0) resistor r=1k
  c1p (x1p n1n) capacitor c={CI*1e12:.4g}p
  c1n (x1n n1p) capacitor c={CI*1e12:.4g}p
  r1lp (x1p mid1) resistor r=10meg
  r1ln (x1n mid1) resistor r=10meg
  r2p (x1p n2p) resistor r={R2:.6g}
  r2n (x1n n2n) resistor r={R2:.6g}
  e2p (x2p mid2 n2p n2n) vcvs gain=1e5
  e2n (x2n mid2 n2n n2p) vcvs gain=1e5
  r2cm (mid2 0) resistor r=1k
  c2p (x2p n2n) capacitor c={CI*1e12:.4g}p
  c2n (x2n n2p) capacitor c={CI*1e12:.4g}p
  r2lp (x2p mid2) resistor r=10meg
  r2ln (x2n mid2) resistor r=10meg
  r3p (x2p n3p) resistor r={R3:.6g}
  r3n (x2n n3n) resistor r={R3:.6g}
  e3p (x3p mid3 n3p n3n) vcvs gain=1e5
  e3n (x3n mid3 n3n n3p) vcvs gain=1e5
  r3cm (mid3 0) resistor r=1k
  c3p (x3p n3n) capacitor c={CI*1e12:.4g}p
  c3n (x3n n3p) capacitor c={CI*1e12:.4g}p
  r3lp (x3p mid3) resistor r=10meg
  r3ln (x3n mid3) resistor r=10meg
  ecmp (cmp_raw 0 x3p x3n) vcvs gain=1e4
  rclip_p (cmp_raw vdd) resistor r=10k
  rclip_n (cmp_raw vss) resistor r=10k
  inv1_p (bit_n cmp_raw vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
  inv1_n (bit_n cmp_raw vss vss) sg13_lv_nmos w=2u l=0.13u ng=1
  inv2_p (bit bit_n vdd vdd) sg13_lv_pmos w=8u l=0.13u ng=1
  inv2_n (bit bit_n vss vss) sg13_lv_nmos w=4u l=0.13u ng=1
  invb_p (bitb bit vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
  invb_n (bitb bit vss vss) sg13_lv_nmos w=2u l=0.13u ng=1
  rdac_p (tap_p n1p) resistor r={R1:.6g}
  rdac_n (tap_n n1n) resistor r={R1:.6g}
{sw}ends
"""


def main() -> int:
    path = os.path.join(HERE, "netlists", "rx_ctsd_p38_ideal.inc")
    open(path, "w").write(leaf())
    tper = 1.0 / FS
    ft = G.inband_tone_hz(N)
    ampl_se = 0.5 * VDIFF
    vdd = 1.2
    vrp = 0.6 + VREF_HALF
    vrn = 0.6 - VREF_HALF
    tstop = N * tper
    tstep = tper / 8.0
    text = (
        T.hdr("mos_tt")
        + f'include "{path}"\n'
        + f"vsup (vdd 0) vsource dc={vdd}\n"
        + "vcm (vcm 0) vsource dc=0.6\n"
        + f"vrefp (vrefp 0) vsource dc={vrp}\n"
        + f"vrefn (vrefn 0) vsource dc={vrn}\n"
        + f'vinp (ainp vcm) vsource type="sine" sinedc=0 ampl={ampl_se} '
        f"freq={ft:.6e}\n"
        + f'vinn (ainn vcm) vsource type="sine" sinedc=0 ampl={ampl_se} '
        f"freq={ft:.6e} delay={0.5/max(ft,1):.6e}\n"
        + f'clk (clk 0) vsource type="pulse" val0=0 val1={vdd} '
        f"period={tper:.6e} width={0.5*tper:.6e} rise=50p fall=50p\n"
        + "clkb_inv_p (clkb clk vdd vdd) sg13_lv_pmos w=2u l=0.13u ng=1\n"
        + "clkb_inv_n (clkb clk 0 0) sg13_lv_nmos w=1u l=0.13u ng=1\n"
        + "xadc (ainp ainn bit bitb clk clkb vrefp vrefn vdd 0) rx_ctsd_ideal\n"
        + f"""
control
  abort always
  options temp=27 reltol=1e-3 rawfile="binary" strictsave=1
  save v(bit)
  analysis tr1 tran stop={tstop:.6e} step={tstep:.6e} maxstep={tstep:.6e} icmode="uic"
endc
"""
    )
    print(
        f"ideal CT N={N} dac_inv={DAC_INV} f={ft:.0f} R1={R1:.0f}",
        flush=True,
    )
    B.run_vacask("p38_ideal_ct", text)
    tr = B.raw("tr1")
    ys = G._sample_bits(tr, N, tper, vdd)
    m = G._band_sndr(ys, ft)
    tog = int(np.sum(np.abs(np.diff(ys)) > 0.5))
    valid = tog >= 8 and 0.2 <= m["duty"] <= 0.8
    line = (
        f"ideal_ct N={N} dac_inv={int(DAC_INV)} SNDR={m['sndr_db']:.1f} "
        f"duty={m['duty']:.3f} tog={tog} k_bw={m['k_bw']} valid={valid} [SCH]\n"
    )
    print(line, flush=True)
    open(OUT_SUM, "a" if os.path.isfile(OUT_SUM) else "w").write(line)
    return 0 if valid else 1


if __name__ == "__main__":
    open(OUT_SUM, "w").write("# P3.8 ideal CT\n")
    raise SystemExit(main())
