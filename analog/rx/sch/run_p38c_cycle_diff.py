#!/usr/bin/env python3
"""P3.8c — cycle-by-cycle model vs ideal CT leaf + mid-period KA [SCH/MODEL].

Short runs (~300 clocks). Flat top-level probes (VACASK cannot save hierarchy).
Compares clocked (DFF≈delay 1) and continuous ideal cmp; fixed CIFB R_fb weights.
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np

import build_ctsd as BLD
import run_p32c_hr3 as B
import run_p33_tia as T
import run_p37g_ctsd_hr3 as G
import run_p38b_ctsd_remap as R

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_SUM = os.path.join(HERE, "out", "summary_p38c_cycle_diff.txt")
N_CYC = 300
A = (0.04, 0.15, 0.4)
C = (0.15, 0.4)
FS = G.FS
CI = G.CI
VDD = 1.2
VDIFF = 0.40
AMP_MODEL = 0.5
VFS = G.VFS
VREF_HALF = G.VREF_HALF
R1 = 1.0 / (A[0] * FS * CI)
R2 = 1.0 / (A[1] * FS * CI)
R3 = 1.0 / (A[2] * FS * CI)
RFB2 = 1.0 / (A[1] * C[0] * FS * CI)
RFB3 = 1.0 / (A[2] * C[1] * FS * CI)
RFB2_BUG = 1.0 / (C[0] * FS * CI)
RFB3_BUG = 1.0 / (C[1] * FS * CI)
DFF_INC = os.path.join(HERE, "netlists", "rx_ctsd_cmp.inc")


def append(s: str = "") -> None:
    print(s, flush=True)
    with open(OUT_SUM, "a") as f:
        f.write(s + "\n")


def setup_env(cmp: str = "dff") -> None:
    os.environ["CTSD_CINT"] = "14.4676e-12"
    os.environ["CTSD_CMP"] = cmp
    os.environ["CTSD_FS"] = "36e6"
    os.environ["CTSD_PULSE"] = "nrz"
    os.environ["CTSD_A1"] = "0.04"
    os.environ["CTSD_A2"] = "0.15"
    os.environ["CTSD_A3"] = "0.4"
    os.environ["CTSD_C2"] = "0.15"
    os.environ["CTSD_C3"] = "0.4"
    os.environ["CTSD_K_ELD"] = "0"
    os.environ["CTSD_NG_TAIL"] = "8"
    os.environ["CTSD_NG_IN"] = "16"
    os.environ["CTSD_NG_LOAD"] = "4"
    os.environ["CTSD_RBIAS"] = "8k"
    os.environ["CTSD_WIN"] = "60u"


def model_trace(n: int, f_tone: float, delay: int = 0) -> dict:
    x = np.zeros(3)
    y = 0.0
    dac_pipe = [0.0] * max(delay, 0)
    xs, bits, us = [], [], []
    dt = 1.0 / R.STEPS
    for k in range(n):
        u = AMP_MODEL * math.sin(2.0 * math.pi * f_tone * k / FS)
        y = 1.0 if x[2] >= 0.0 else -1.0
        if delay > 0:
            dac_pipe.append(y)
            dac_val = dac_pipe.pop(0)
        else:
            dac_val = y
        for _ in range(R.STEPS):
            x = R.ct_step(x, u, dac_val, A, C, 0.0, dt)
            x = np.clip(x, -5.0, 5.0)
        xs.append(x.copy())
        bits.append(y)
        us.append(u)
    return dict(x=np.asarray(xs), bit=np.asarray(bits), u=np.asarray(us))


def _ideal_int(name: str, inp: str, inn: str, outp: str, outn: str) -> str:
    # Non-inverting vcvs + C to inn: with NRZ DAC (bit=0 → tap_p=vrefp)
    # this matches model dx = a*(u - dac) sign. (MOS OTA is inverting but
    # the Cfb connection to the opposite input restores the loop sign.)
    return f"""
  e{name}p ({outp} mid{name} {inp} {inn}) vcvs gain=1e5
  e{name}n ({outn} mid{name} {inn} {inp}) vcvs gain=1e5
  r{name}cm (mid{name} 0) resistor r=1k
  c{name}p ({outp} {inn}) capacitor c={CI*1e12:.4g}p
  c{name}n ({outn} {inp}) capacitor c={CI*1e12:.4g}p
  r{name}lp ({outp} mid{name}) resistor r=10meg
  r{name}ln ({outn} mid{name}) resistor r=10meg
"""


def _dac_nrz(rfb2: float, rfb3: float) -> str:
    return f"""
rdac_p (tap_p n1p) resistor r={R1:.6g}
rdac_n (tap_n n1n) resistor r={R1:.6g}
rfb2_p (tap_p n2p) resistor r={rfb2:.6g}
rfb2_n (tap_n n2n) resistor r={rfb2:.6g}
rfb3_p (tap_p n3p) resistor r={rfb3:.6g}
rfb3_n (tap_n n3n) resistor r={rfb3:.6g}
rmid_p (vrefp vmid) resistor r=10k
rmid_n (vrefn vmid) resistor r=10k
mbn (tap_p bit vrefn 0) sg13_lv_nmos w=12u l=0.13u ng=4
mbp (tap_n bitb vrefp vdd) sg13_lv_pmos w=12u l=0.13u ng=4
mbn2 (tap_n bitb vrefn 0) sg13_lv_nmos w=12u l=0.13u ng=4
mbp2 (tap_p bit vrefp vdd) sg13_lv_pmos w=12u l=0.13u ng=4
"""


def _cmp_continuous() -> str:
    return """
ecmp (cmp_raw 0 x3p x3n) vcvs gain=1e4
rclip_p (cmp_raw vdd) resistor r=10k
rclip_n (cmp_raw 0) resistor r=10k
inv1_p (bit_n cmp_raw vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
inv1_n (bit_n cmp_raw 0 0) sg13_lv_nmos w=2u l=0.13u ng=1
inv2_p (bit bit_n vdd vdd) sg13_lv_pmos w=8u l=0.13u ng=1
inv2_n (bit bit_n 0 0) sg13_lv_nmos w=4u l=0.13u ng=1
invb_p (bitb bit vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
invb_n (bitb bit 0 0) sg13_lv_nmos w=2u l=0.13u ng=1
"""


def _cmp_dff() -> str:
    # Preamp + DFF from rx_ctsd_cmp.inc (already includes sg13g2_dfrbp_1)
    return """
xcmp (x3p x3n bit bitb clk vdd 0) rx_ctsd_cmp
"""


def sample_at(tr, name: str, times: np.ndarray) -> np.ndarray:
    t = np.real(np.asarray(tr["time"]).ravel())
    v = np.real(np.asarray(tr[name]).ravel())
    # searchsorted O(n log N) — argmin-per-sample was O(n·N) and hung on N=32k
    idx = np.searchsorted(t, times, side="left")
    idx = np.clip(idx, 1, len(t) - 1)
    left = idx - 1
    pick = np.where(np.abs(t[idx] - times) < np.abs(t[left] - times), idx, left)
    return v[pick]


def sample_bits_phase(tr, n_cycles, tper, vdd, phase: float) -> np.ndarray:
    t = np.real(np.asarray(tr["time"]).ravel())
    bit = np.real(np.asarray(tr["bit"]).ravel())
    times = (np.arange(n_cycles) + phase) * tper
    idx = np.searchsorted(t, times, side="left")
    idx = np.clip(idx, 1, len(t) - 1)
    left = idx - 1
    pick = np.where(np.abs(t[idx] - times) < np.abs(t[left] - times), idx, left)
    return np.where(bit[pick] > vdd * 0.5, 1.0, -1.0)


def run_flat(
    n: int, f_tone: float, rfb2: float, rfb3: float, tag: str, *, clocked: bool
) -> dict:
    setup_env(cmp="dff" if clocked else "ideal")
    tper = 1.0 / FS
    ampl_se = 0.5 * VDIFF
    vrp = 0.6 + VREF_HALF
    vrn = 0.6 - VREF_HALF
    tstop = n * tper
    tstep = tper / 8.0
    cmp = _cmp_dff() if clocked else _cmp_continuous()
    dff_include = f'include "{DFF_INC}"\n' if clocked else ""
    leaf = f"""
rin_p (ainp n1p) resistor r={R1:.6g}
rin_n (ainn n1n) resistor r={R1:.6g}
{_ideal_int("1", "n1p", "n1n", "x1p", "x1n")}
r2p (x1p n2p) resistor r={R2:.6g}
r2n (x1n n2n) resistor r={R2:.6g}
{_ideal_int("2", "n2p", "n2n", "x2p", "x2n")}
r3p (x2p n3p) resistor r={R3:.6g}
r3n (x2n n3n) resistor r={R3:.6g}
{_ideal_int("3", "n3p", "n3n", "x3p", "x3n")}
{cmp}
{_dac_nrz(rfb2, rfb3)}
"""
    text = (
        T.hdr("mos_tt")
        + dff_include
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
  options temp=27 reltol=1e-3 rawfile="binary" strictsave=1
  save v(bit) v(x1p) v(x1n) v(x2p) v(x2n) v(x3p) v(x3n) v(tap_p) v(tap_n)
  analysis tr1 tran stop={tstop:.6e} step={tstep:.6e} maxstep={tstep:.6e} icmode="uic"
endc
"""
    )
    print(f"vacask {tag} N={n} clocked={clocked}…", flush=True)
    B.run_vacask(f"p38c_{tag}", text)
    tr = B.raw("tr1")
    times_end = (np.arange(n) + 0.999) * tper
    times_mid = (np.arange(n) + 0.5) * tper
    v1 = sample_at(tr, "x1p", times_end) - sample_at(tr, "x1n", times_end)
    v2 = sample_at(tr, "x2p", times_end) - sample_at(tr, "x2n", times_end)
    v3 = sample_at(tr, "x3p", times_end) - sample_at(tr, "x3n", times_end)
    return dict(
        v1=v1, v2=v2, v3=v3,
        bit_mid=sample_bits_phase(tr, n, tper, VDD, 0.5),
        bit_075=sample_bits_phase(tr, n, tper, VDD, 0.75),
        bit_end=sample_bits_phase(tr, n, tper, VDD, 0.999),
        tap=sample_at(tr, "tap_p", times_mid) - sample_at(tr, "tap_n", times_mid),
        tr=tr, tper=tper,
    )


def first_bit_diverge(a: np.ndarray, b: np.ndarray, start: int = 0) -> int:
    for i in range(start, min(len(a), len(b))):
        if a[i] != b[i]:
            return i
    return -1


def first_state_diverge(mx, v1, v2, v3, vfs, thr=0.15, start: int = 2) -> int:
    for i in range(start, len(mx)):
        e1 = abs(mx[i, 0] - v1[i] / vfs)
        e2 = abs(mx[i, 1] - v2[i] / vfs)
        e3 = abs(mx[i, 2] - v3[i] / vfs)
        if max(e1, e2, e3) > thr:
            return i
    return -1


def bits_str(b, n=32) -> str:
    return "".join("+" if x > 0 else "-" for x in b[:n])


def ka_forced_bitstream(n: int = 64) -> dict:
    tper = 1.0 / FS
    tstop = n * tper
    tstep = tper / 8.0
    text = T.hdr("mos_tt") + f"""
vbit (bit 0) vsource type="pulse" val0=0 val1={VDD} period={4*tper:.6e} width={2*tper:.6e} rise=50p fall=50p
control
  abort always
  options temp=27 reltol=1e-3 rawfile="binary" strictsave=1
  save v(bit)
  analysis tr1 tran stop={tstop:.6e} step={tstep:.6e} maxstep={tstep:.6e} icmode="uic"
endc
"""
    B.run_vacask("p38c_bit_ka", text)
    trb = B.raw("tr1")
    got = sample_bits_phase(trb, n, tper, VDD, 0.5)
    exp = np.array([1.0 if (i % 4) < 2 else -1.0 for i in range(n)])
    n_ok = int(np.sum(got == exp))
    return dict(n_ok=n_ok, n=n, got=got, exp=exp, pass_=n_ok == n)


def report_case(label: str, mbits, mx, ckt, delay_name: str) -> None:
    d_mid = first_bit_diverge(mbits, ckt["bit_mid"], start=2)
    d_075 = first_bit_diverge(mbits, ckt["bit_075"], start=2)
    s = first_state_diverge(mx, ckt["v1"], ckt["v2"], ckt["v3"], VFS)
    append(
        f"{label}: duty_mid={np.mean(ckt['bit_mid']>0):.3f} "
        f"tog={int(np.sum(np.abs(np.diff(ckt['bit_mid']))>0.5))} "
        f"bit[0:32]={bits_str(ckt['bit_mid'])}"
    )
    append(
        f"  v3[0:8]={np.array2string(ckt['v3'][:8], precision=4)} "
        f"v3/VFS[0:8]={np.array2string(ckt['v3'][:8]/VFS, precision=4)}"
    )
    append(
        f"  vs model {delay_name}: bit_mid diverge@{d_mid} "
        f"bit_075 diverge@{d_075} state diverge@{s}"
    )
    if d_mid >= 0:
        k = d_mid
        append(
            f"  at bit@{k}: m={mbits[k]} c={ckt['bit_mid'][k]} "
            f"m_x3={mx[k,2]:.4f} c_v3/VFS={ckt['v3'][k]/VFS:.4f} "
            f"m_x1={mx[k,0]:.4f} c_v1/VFS={ckt['v1'][k]/VFS:.4f}"
        )
    elif s >= 0:
        k = s
        append(
            f"  state@{k}: m_x={mx[k]} "
            f"c_v/VFS={[ckt['v1'][k]/VFS, ckt['v2'][k]/VFS, ckt['v3'][k]/VFS]}"
        )
    else:
        append("  PASS: bit+state match within thr after settle.")


def main() -> int:
    open(OUT_SUM, "w").write("# P3.8c cycle-by-cycle model vs ideal CT [MODEL/SCH]\n\n")
    f_tone = R.inband_tone(N_CYC)
    append(f"N={N_CYC} FS={FS/1e6:.0f} MHz Vdiff={VDIFF} VFS={VFS} f_tone={f_tone:.3f} Hz")
    append(f"a={A} c={C} k_eld=0 pulse=nrz")
    append(f"R1={R1:.1f} R2={R2:.1f} R3={R3:.1f}")
    append(
        f"R_fb2 correct={RFB2:.1f} (bug={RFB2_BUG:.1f}, "
        f"I_fb too strong ×{RFB2/RFB2_BUG:.2f})"
    )
    append(
        f"R_fb3 correct={RFB3:.1f} (bug={RFB3_BUG:.1f}, "
        f"I_fb too strong ×{RFB3/RFB3_BUG:.2f})"
    )
    append("")

    append("## 0 — Coefficient + timing map [HAND]")
    append(
        "Model dx2=a2*(x1-c2*dac) ⇒ R_fb2=R2/c2. "
        "P3.8b build_ctsd used 1/(C2·fs·Ci) (a treated as 1)."
    )
    append(
        "Continuous ideal cmp ≠ sampled model (bit chatters inside Ts). "
        "DFF cmp ≈ model delay=1. Inverting ideal OTA + C to inp (MOS polarity)."
    )
    append("")

    append("## 1 — Model [MODEL]")
    m0 = model_trace(N_CYC, f_tone, delay=0)
    m1 = model_trace(N_CYC, f_tone, delay=1)
    append(
        f"dly0 tog={int(np.sum(np.abs(np.diff(m0['bit']))>0.5))} "
        f"duty={np.mean(m0['bit']>0):.3f} bit={bits_str(m0['bit'])}"
    )
    append(
        f"dly1 tog={int(np.sum(np.abs(np.diff(m1['bit']))>0.5))} "
        f"duty={np.mean(m1['bit']>0):.3f} bit={bits_str(m1['bit'])}"
    )
    append(f"model x3[0:8] dly1={np.array2string(m1['x'][:8,2], precision=4)}")
    append("")

    append("## 2 — Ideal CT continuous cmp + BUG rfb [SCH]")
    bug = run_flat(N_CYC, f_tone, RFB2_BUG, RFB3_BUG, "bug_cont", clocked=False)
    report_case("bug_cont", m0["bit"], m0["x"], bug, "dly0")
    append("")

    append("## 3 — Ideal CT continuous cmp + FIXED rfb [SCH]")
    fix_c = run_flat(N_CYC, f_tone, RFB2, RFB3, "fix_cont", clocked=False)
    report_case("fix_cont", m0["bit"], m0["x"], fix_c, "dly0")
    append("")

    append("## 4 — Ideal CT DFF cmp + FIXED rfb (≈ model delay=1) [SCH]")
    fix_d = run_flat(N_CYC, f_tone, RFB2, RFB3, "fix_dff", clocked=True)
    report_case("fix_dff", m1["bit"], m1["x"], fix_d, "dly1")
    append("")

    append("## 5 — Mid-period read-out KA [SCH]")
    b_mid, b_075 = fix_d["bit_mid"], fix_d["bit_075"]
    append(
        f"DFF leaf: agree mid↔0.75={float(np.mean(b_mid==b_075)):.3f} "
        f"duty_mid={np.mean(b_mid>0):.3f} duty_075={np.mean(b_075>0):.3f}"
    )
    ka = ka_forced_bitstream(64)
    append(
        f"forced bit mid-sample: {ka['n_ok']}/{ka['n']} exact "
        f"({'PASS' if ka['pass_'] else 'MISS'}) [SCH]"
    )
    if not ka["pass_"]:
        bad = [i for i in range(ka["n"]) if ka["got"][i] != ka["exp"][i]][:8]
        append(f"  mismatches@{bad}")
        append(
            f"  got={bits_str(ka['got'], 16)} exp={bits_str(ka['exp'], 16)}"
        )
    append(
        "Legacy G._sample_bits uses phase=0.75; owner asks mid-period (0.5). "
        "Switch _sample_bits to 0.5 after KA PASS."
    )
    append("")

    setup_env(cmp="dff")
    BLD.build()
    append("## 6 — build_ctsd regenerated [SCH]")
    append("R_fb2/R_fb3 = _r_of(A·C); CTSD_CMP=dff for delay≈1 match.")
    append("")
    append("DONE")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
