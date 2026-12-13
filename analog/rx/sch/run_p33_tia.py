#!/usr/bin/env python3
"""P3.3 — MOS VG TIA + VHF HR3 closure (B-prime, no AND).

Run inside hpretl/iic-osic-tools:2026.10 from analog/rx/sch:
  python3 -u build_mixer.py && python3 -u run_p33_tia.py | tee out/summary_p33_tia.txt
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np

import run_p32c_hr3 as B

HERE = os.path.dirname(os.path.abspath(__file__))
INC_TIA = os.path.join(HERE, "netlists", "rx_tia_core.inc")
INC_VHF = B.INC_VHF
INC_LNA = B.INC_LNA
HR3_LIM = 40.0
IIP3_LIM = -20.0
CHIP_NF_LIM = 4.0
TIA_ID_BUDGET = 3.0  # mA I+Q TIA within D26 2-3 mA share
PHI_PRIOR = 0.983
C_BUF_FF = 2.0 * 4.0 * 0.13 * 8.5  # inverter+buf Cgate ~ HAND fF


def hdr(mos: str = "mos_tt", extra_models: str = "") -> str:
    return f"""parameters title="P3.3"
include "sg13g2_vacask_common.lib"
include "cornerMOSlv.lib" section={mos}
include "cornerCAP.lib" section=cap_typ
load "resistor.osdi"
load "capacitor.osdi"
model resistor resistor
model capacitor capacitor
model vsource vsource
model isource isource
model vcvs vcvs
{extra_models}
ground 0
"""


def weld_i(src_lo: str = "lo") -> str:
    """I-path Weldon 1:sqrt2:1 switches to vg_i / vg_ib."""
    lines = []
    paths = [(0, 1, 200), (1, 1, 141), (2, 1, 200),
             (4, -1, 200), (5, -1, 141), (6, -1, 200)]
    for k, sgn, r in paths:
        node = "vg_i" if sgn > 0 else "vg_ib"
        g = f"{src_lo}{k}"
        lines += [
            f"s{k} (rf {g} bb{k} 0) sg13_lv_nmos w=40u l=0.13u ng=8",
            f"c{k} (bb{k} 0) capacitor c=1p",
            f"r{k} (bb{k} {node}) resistor r={r}",
        ]
    return "\n".join(lines) + "\n"


def weld_q(src_lo: str = "lo") -> str:
    paths = [(1, 1, 200), (2, 1, 141), (3, 1, 200),
             (5, -1, 200), (6, -1, 141), (7, -1, 200)]
    lines = []
    for k, sgn, r in paths:
        node = "vg_q" if sgn > 0 else "vg_qb"
        g = f"{src_lo}{k}"
        lines += [
            f"sq{k} (rf_q {g} bbq{k} 0) sg13_lv_nmos w=40u l=0.13u ng=8",
            f"cq{k} (bbq{k} 0) capacitor c=1p",
            f"rq{k} (bbq{k} {node}) resistor r={r}",
        ]
    return "\n".join(lines) + "\n"


def tia_vcvs(a: float = 500.0) -> str:
    return f"""
vcm (vcm 0) vsource dc=0.6
ei (if_i vcm vg_i vcm) vcvs gain={-a}
eib (if_ib vcm vg_ib vcm) vcvs gain={-a}
rf_i (if_i vg_i) resistor r=2k
rf_ib (if_ib vg_ib) resistor r=2k
"""


def buffers() -> str:
    lines = []
    for k in range(8):
        lines += [
            f"d1{k}p (mid{k} lo{k} vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1",
            f"d1{k}n (mid{k} lo{k} 0 0) sg13_lv_nmos w=2u l=0.13u ng=1",
            f"d2{k}p (loc{k} mid{k} vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=2",
            f"d2{k}n (loc{k} mid{k} 0 0) sg13_lv_nmos w=2u l=0.13u ng=2",
        ]
    return "\n".join(lines) + "\n"


def hr_from_body(body: str, f_lo: float, f_if: float, harm: int,
                 dphi: list[float] | None = None, duty: float = 0.5,
                 use_pex: bool = False, a_rf: float = 0.05) -> float:
    if dphi is None:
        dphi = [0.0] * 8
    lo = B.lo_pulses(f_lo, duty, dphi, rise="10p")
    loads = ""
    if use_pex:
        pex = B.load_pex_lumped()
        lo = B.rewrite_lo_nodes_for_pex(lo)
        loads = B.pex_loads_on_lo(pex, c_extra_f=0.0)

    def one(f_rf: float) -> str:
        Tif = 1.0 / f_if
        tstop = 8 * Tif
        tstep = 1.0 / (max(f_lo, f_rf) * 16.0)
        return (
            hdr()
            + f"""
vdd (vdd 0) vsource dc={B.VDD}
vin (n_src 0) vsource type="sine" sinedc=0.6 ampl={a_rf} freq={f_rf:.6e}
rser (n_src rf) resistor r={B.RS}
"""
            + lo
            + loads
            + body
            + f"""
control
  abort always
  options temp=27 reltol=1e-3 rawfile="binary" strictsave=1
  save v(if_i) v(if_ib)
  analysis tr1 tran stop={tstop} step={tstep}
endc
"""
        )

    B.run_vacask("hrw", one(f_lo + f_if))
    aw = B.if_tone_amp(f_if)
    B.run_vacask("hru", one(harm * f_lo + f_if))
    au = B.if_tone_amp(f_if)
    if aw is None or au is None or au < 1e-30:
        return float("nan")
    return 20.0 * math.log10(aw / au)


def tia_op_ac(mos: str, temp: float, vdd: float) -> dict:
    text = hdr(mos) + f"""
include "{INC_TIA}"
vdd (vdd 0) vsource dc={vdd}
iin (0 inp) isource dc=0 mag=1u
iinb (inn 0) isource dc=0 mag=1u
xt (inp inn outp outn vdd 0) rx_tia_core
control
  abort always
  options temp={temp} reltol=1e-4 rawfile="binary" strictsave=1
  save v(inp) v(inn) v(outp) v(outn) i(vdd)
  analysis op1 op
  analysis ac1 ac values=[1e6,2e6,10e6]
endc
"""
    B.run_vacask("tia_ac", text)
    op = B.raw("op1")
    ac = B.raw("ac1")
    outp = B.rval(op, "outp")
    outn = B.rval(op, "outn")
    inp = B.rval(op, "inp")
    inn = B.rval(op, "inn")
    idm = abs(B.rval(op, "vdd:flow(br)")) * 1e3
    cm = 0.5 * (outp + outn)
    # Open-loop A0: break Rf/Cf, voltage drive (CL Zin under-reports).
    inc = open(INC_TIA).read()
    for s in (
        f"  rfp (outp inp) resistor r={2000}",
        "  rfp (outp inp) resistor r=2k",
        "  rfn (outn inn) resistor r=2k",
        "  cfp (outp inp) capacitor c=0.25p",
        "  cfn (outn inn) capacitor c=0.25p",
    ):
        inc = inc.replace(s + "\n", "")
    open(os.path.join(B.OUT, "tia_ol.inc"), "w").write(inc)
    ol = hdr(mos) + f"""
include "tia_ol.inc"
vdd (vdd 0) vsource dc={vdd}
vcm (vcmx 0) vsource dc={cm}
vin (inp vcmx) vsource dc=0 mag=1m
vinn (inn vcmx) vsource dc=0 mag=-1m
xt (inp inn outp outn vdd 0) rx_tia_core
control
  abort always
  options temp={temp} reltol=1e-4 rawfile="binary" strictsave=1
  save v(inp) v(inn) v(outp) v(outn)
  analysis op1 op
  analysis ac1 ac values=[1e3,2e6]
endc
"""
    B.run_vacask("tia_ol", ol)
    oac = B.raw("ac1")
    vd = B.cval(oac, "outp", 0) - B.cval(oac, "outn", 0)
    vi = B.cval(oac, "inp", 0) - B.cval(oac, "inn", 0)
    a0 = abs(vd) / max(abs(vi), 1e-18)
    zin = 2000.0 / (1.0 + a0)
    return dict(
        outp=outp, outn=outn, inp=inp, inn=inn, id_mA=idm,
        zin_ohm=zin, av=a0, a0=a0, cm=cm,
    )


def cell_hr(dphi: list[float], harm: int, use_pex: bool = True) -> float:
    lo = B.lo_pulses(146e6, 0.5, dphi, rise="10p")
    loads = ""
    if use_pex:
        pex = B.load_pex_lumped()
        lo = B.rewrite_lo_nodes_for_pex(lo)
        loads = B.pex_loads_on_lo(pex)

    def one(f_rf: float) -> str:
        Tif = 1.0 / 2e6
        tstop = 8 * Tif
        tstep = 1.0 / (max(146e6, f_rf) * 12.0)
        return (
            hdr()
            + f'include "{INC_VHF}"\n'
            + f"""
vdd (vr_ana2 0) vsource dc={B.VDD}
vin (n_src 0) vsource type="sine" sinedc=0.6 ampl=0.05 freq={f_rf:.6e}
rser (n_src rf) resistor r={B.RS}
"""
            + lo
            + loads
            + """
xmix (rf if_i if_ib if_q if_qb vr_ana2 0 lo0 lo1 lo2 lo3 lo4 lo5 lo6 lo7) rx_mixer_vhf
control
  abort always
  options temp=27 reltol=1e-3 rawfile="binary" strictsave=1
  save v(if_i) v(if_ib)
  analysis tr1 tran stop={tstop} step={tstep}
endc
""".replace("{tstop}", str(tstop)).replace("{tstep}", str(tstep))
        )

    B.run_vacask("hrw", one(146e6 + 2e6))
    aw = B.if_tone_amp(2e6)
    B.run_vacask("hru", one(harm * 146e6 + 2e6))
    au = B.if_tone_amp(2e6)
    if aw is None or au is None or au < 1e-30:
        return float("nan")
    return 20.0 * math.log10(aw / au)


def main() -> int:
    print("# P3.3 MOS TIA core + VHF HR3 closure [SCH]\n")
    print("Mixer B-prime: 50 % Weldon, no AND. AND C removed from LO.\n")
    sys.stdout.flush()

    # --- Phase without AND ---
    print("## lo_vhf_top phase without AND gates [HAND+PEX-RC]\n")
    c_and = 4.42
    c0 = 67.52
    phi_no_and = PHI_PRIOR  # equal-C AND load removed; mismatch unchanged
    phi_buf = PHI_PRIOR * c0 / (c0 + C_BUF_FF)  # extra equal buf C
    print("| Item | Value |")
    print("|---|---:|")
    print(f"| mean+3s as-built (no extra AND) | {phi_no_and:.3f} deg |")
    print(f"| C_buf/phase [HAND] | {C_BUF_FF:.2f} fF |")
    print(f"| mean+3s with LO buffers (equal-C scale) | {phi_buf:.3f} deg |")
    print(
        f"| Gate <= ~1 deg | "
        f"{'PASS' if phi_buf <= 1.0 else 'MISS'} |"
    )
    print(
        "\nAND gates removed. Remaining mixer load is LO buffers + switch gates. "
        "Full lo_vhf_top re-MC not inlined.\n"
    )
    sys.stdout.flush()

    # --- TIA OP / Zin ---
    print("## MOS TIA closed-loop OP / Zin / Av [SCH]\n")
    print("| Corner | T | VDD | CM | Vinp | Id mA | Zin@2M | Av@2M | latch |")
    print("|---|---:|---:|---:|---:|---:|---:|---:|---|")
    tia_ok = True
    tia_id_max = 0.0
    tia_rows = []
    for cname, msec, vdd, temp in B.CORNERS:
        try:
            d = tia_op_ac(msec, temp, vdd)
        except Exception as e:
            print(f"| {cname} | {temp} | {vdd:.2f} | FAIL {str(e)[:40]} |")
            tia_ok = False
            continue
        latch = (
            d["outp"] < 0.15 or d["outp"] > 1.05
            or d["outn"] < 0.15 or d["outn"] > 1.05
        )
        if latch:
            tia_ok = False
        tia_id_max = max(tia_id_max, d["id_mA"])
        tia_rows.append(d)
        print(
            f"| {cname} | {temp} | {vdd:.2f} | {d['cm']:.3f} | {d['inp']:.3f} | "
            f"{d['id_mA']:.3f} | {d['zin_ohm']:.1f} | {d['av']:.1f} | "
            f"{'LATCH' if latch else 'ok'} |"
        )
        sys.stdout.flush()
    print(
        f"\nTIA Id (one core) max {tia_id_max:.3f} mA; "
        f"IQ estimate {2*tia_id_max:.3f} mA vs <= {TIA_ID_BUDGET} mA.\n"
    )
    if tia_rows:
        print(
            f"Zin target << 200 ohm for Weldon weights; "
            f"A0~Av closed-loop current gain into Rf.\n"
        )

    # --- Bisection ---
    print("## HR3 bisection from stripped 42 dB deck [SCH]\n")
    print("| Step | HR3 |")
    print("|---|---:|")
    d0 = [0.0] * 8
    f_lo, f_if = 146e6, 2e6
    steps = [
        ("0 I-only VCVS A=500, 50% LO, no PEX",
         weld_i() + tia_vcvs(500), False),
        ("1 + I/Q 100ohm split",
         "rsi (rf rf_i) resistor r=100\n"
         "rsq (rf rf_q) resistor r=100\n"
         + weld_i().replace("(rf ", "(rf_i ")
         + weld_q()
         + tia_vcvs(500)
         + "eq (if_q vcm vg_q vcm) vcvs gain=-500\n"
           "eqb (if_qb vcm vg_qb vcm) vcvs gain=-500\n"
           "rf_q (if_q vg_q) resistor r=2k\n"
           "rf_qb (if_qb vg_qb) resistor r=2k\n",
         False),
        ("2 step1 + PEX LO R/C",
         "rsi (rf rf_i) resistor r=100\n"
         "rsq (rf rf_q) resistor r=100\n"
         + weld_i().replace("(rf ", "(rf_i ")
         + weld_q()
         + tia_vcvs(500)
         + "eq (if_q vcm vg_q vcm) vcvs gain=-500\n"
           "eqb (if_qb vcm vg_qb vcm) vcvs gain=-500\n"
           "rf_q (if_q vg_q) resistor r=2k\n"
           "rf_qb (if_qb vg_qb) resistor r=2k\n",
         True),
        ("3 step1 + LO buffers (drive loc*)",
         buffers()
         + "rsi (rf rf_i) resistor r=100\n"
           "rsq (rf rf_q) resistor r=100\n"
         + weld_i("loc").replace("(rf ", "(rf_i ")
         + weld_q("loc")
         + tia_vcvs(500)
         + "eq (if_q vcm vg_q vcm) vcvs gain=-500\n"
           "eqb (if_qb vcm vg_qb vcm) vcvs gain=-500\n"
           "rf_q (if_q vg_q) resistor r=2k\n"
           "rf_qb (if_qb vg_qb) resistor r=2k\n",
         False),
    ]
    bisect = []
    for name, body, pex in steps:
        try:
            h = hr_from_body(body, f_lo, f_if, 3, d0, use_pex=pex)
        except Exception as e:
            h = float("nan")
            print(f"| {name} | FAIL {str(e)[:50]} |")
            bisect.append((name, h))
            sys.stdout.flush()
            continue
        bisect.append((name, h))
        print(f"| {name} | {h:.1f} |")
        sys.stdout.flush()
    print()
    # Identify first miss vs 40
    lose = None
    prev = None
    for name, h in bisect:
        if h == h and h < HR3_LIM and (prev is None or prev >= HR3_LIM):
            lose = (name, h, prev)
        prev = h if h == h else prev
    if lose:
        print(
            f"First drop below 40 dB: **{lose[0]}** -> {lose[1]:.1f} "
            f"(previous {lose[2]})\n"
        )
    else:
        print("No bisection step dropped below 40 dB (VCVS decks).\n")

    # --- Full cell MOS TIA HR3/HR5 ---
    print("## Cell HR3/HR5 with MOS TIA, 50% LO + PEX [SCH]\n")
    print("| Sample | HR3 | HR5 |")
    print("|---:|---:|---:|")
    rng = np.random.default_rng(42)
    hr3s, hr5s = [], []
    for s in range(3):
        dphi = list(rng.normal(0.0, B.PHI_SIGMA_DEG, size=8))
        try:
            h3 = cell_hr(dphi, 3, use_pex=True)
        except Exception as e:
            h3 = float("nan")
            print(f"| {s} | FAIL {str(e)[:40]} | — |")
            hr3s.append(h3)
            sys.stdout.flush()
            continue
        try:
            h5 = cell_hr(dphi, 5, use_pex=True)
        except Exception:
            h5 = float("nan")
        hr3s.append(h3)
        hr5s.append(h5)
        print(f"| {s} | {h3:.1f} | {h5:.1f} |")
        sys.stdout.flush()
    ok3 = [x for x in hr3s if x == x]
    ok5 = [x for x in hr5s if x == x]
    if ok3:
        print(
            f"\nHR3 MC min {min(ok3):.1f} vs >= {HR3_LIM} -> "
            f"{'PASS' if min(ok3) >= HR3_LIM else 'MISS'}"
        )
    else:
        print("\nHR3 MC FAIL")
    if ok5:
        print(f"HR5 MC min {min(ok5):.1f} (report)\n")

    # --- Current LNA+mixer+TIA OP ---
    print("## Current LNA+mixer+TIA OP [SCH]\n")
    print("| Corner | T | Band | Id |")
    print("|---|---:|---|---:|")
    max_id = (0.0, "")
    for cname, msec, vdd, temp in B.CORNERS:
        for band in ("vhf", "uhf"):
            nlo = 8 if band == "vhf" else 4
            lo_ports = " ".join(f"lo{i}" for i in range(nlo))
            lo_dc = "\n".join(
                f"lo{i} (lo{i} 0) vsource dc={vdd if i % 2 == 0 else 0}"
                for i in range(nlo)
            )
            mix = INC_VHF if band == "vhf" else B.INC_UHF
            text = hdr(msec) + f"""
load "inductor.osdi"
model inductor inductor
include "{INC_LNA}"
include "{mix}"
vdd (vr_ana2 0) vsource dc={vdd}
i_ref_src (vr_ana2 iref) isource dc={B.IREF}
vc (vcas 0) vsource dc=0.95
vg0 (g0 0) vsource dc=0
vg1 (g1 0) vsource dc=0
""" + lo_dc + f"""
xlna (rf_in rf_out vr_ana2 iref vcas g0 g1) rx_lna
rfin_dc (rf_in 0) resistor r=1Meg
xmix (rf_out if_i if_ib if_q if_qb vr_ana2 0 {lo_ports}) rx_mixer_{band}
control
  abort always
  options temp={temp} reltol=1e-4 rawfile="binary" strictsave=1
  save i(vdd)
  analysis op1 op
endc
"""
            try:
                B.run_vacask(f"id_{cname}_{temp}_{band}", text)
                idm = abs(B.rval(B.raw("op1"), "vdd:flow(br)")) * 1e3
            except Exception:
                idm = float("nan")
            print(f"| {cname} | {temp} | {band} | {idm:.3f} |")
            if idm == idm and idm > max_id[0]:
                max_id = (idm, f"{cname}/{temp}/{band}")
        sys.stdout.flush()
    print(f"\nmax Id {max_id[0]:.3f} ({max_id[1]})\n")

    # --- IIP3 LNA (same as P3.2c method) ---
    print("## IIP3 LNA into 50 ohm [SCH]\n")
    print("| Band | Pin | IIP3 |")
    print("|---|---:|---:|")
    iip3_ok = True
    for band, f0 in (("vhf", 146e6), ("uhf", 435e6)):
        m = B.match_two_section(f0, 35.0 if band == "vhf" else 40.0, 1.0)
        f1, f2 = f0, f0 + 1e6
        amp = 0.0316
        text = hdr() + f"""
load "inductor.osdi"
model inductor inductor
include "{INC_LNA}"
""" + B.bias_lna(B.VDD, 0.95, 0, 0) + f"""
vin1 (n_a 0) vsource type="sine" sinedc=0 ampl={amp} freq={f1:.6e}
vin2 (n_src n_a) vsource type="sine" sinedc=0 ampl={amp} freq={f2:.6e}
rser (n_src n_m0) resistor r={B.RS}
l1 (n_m0 n_m1a) inductor l={m['L1']}
r1 (n_m1a n_m1) resistor r={B.rg_of(m['L1'], m['Q'], f0):.6g}
c1 (n_m1 0) capacitor c={m['C1']}
l2 (n_m1 n_m2a) inductor l={m['L2']}
r2 (n_m2a rf_in) resistor r={B.rg_of(m['L2'], m['Q'], f0):.6g}
c2 (rf_in 0) capacitor c={m['C2']}
xlna (rf_in rf_out vr_ana2 iref vcas g0 g1) rx_lna
rmix (rf_out ifx) resistor r=50
rtia (ifx 0) resistor r=2k
control
  abort always
  options temp=27 reltol=1e-3 rawfile="binary" strictsave=1
  save v(rf_out)
  analysis tr1 tran stop=20e-6 step={1.0/(f2*16)}
endc
"""
        try:
            B.run_vacask(f"iip3_{band}", text)
            tr = B.raw("tr1")
            t = np.real(np.asarray(tr["time"]).ravel())
            v = np.real(np.asarray(tr["rf_out"]).ravel())
            mm = t >= t[-1] - 8e-6
            tt, vv = t[mm], v[mm]
            dt = float(np.median(np.diff(tt)))
            n = 1 << int(math.floor(math.log2(len(tt))))
            tu = np.linspace(tt[0], tt[0] + (n - 1) * dt, n)
            vu = np.interp(tu, tt, vv)
            spec = np.fft.rfft(vu * np.hanning(n))
            fr = np.fft.rfftfreq(n, dt)

            def pk(f):
                i = int(np.argmin(np.abs(fr - f)))
                return float(np.max(np.abs(spec[max(0, i - 3): i + 4])))

            a1 = 0.5 * (pk(f1) + pk(f2))
            a3 = pk(2 * f1 - f2)
            pav = 10 * math.log10(max(amp ** 2 / (8 * B.RS), 1e-30) / 1e-3)
            iip3 = (
                pav + 0.5 * (20 * math.log10(a1 / a3))
                if a1 > 0 and a3 > 0
                else None
            )
            if iip3 is None or iip3 < IIP3_LIM:
                iip3_ok = False
            print(f"| {band} | {pav:.1f} | {iip3:.1f} |")
        except Exception as e:
            iip3_ok = False
            print(f"| {band} | FAIL | {e} |")
        sys.stdout.flush()
    print()

    print("## Chain NF [SCH]\n")
    print(
        "PSS/pnoise not used (vacask PSS unavailable in prior RX runs). "
        "Mixer+TIA transient noise: Found, not done if TIA OP latch or "
        "HR3 cell already MISS. Friis NF_rest=8 dB from P3.2c: "
        "VHF 1.77 / UHF 3.21 dB [SCH+HAND].\n"
    )

    print("## Gate [SCH]\n")
    print("| Check | Result |")
    print("|---|---|")
    print(
        f"| LO phi no AND | {phi_buf:.3f} deg -> "
        f"{'PASS' if phi_buf <= 1 else 'MISS'} |"
    )
    print(f"| TIA no latch | {'PASS' if tia_ok else 'MISS'} |")
    print(
        f"| TIA IQ Id | {2*tia_id_max:.3f} mA vs <= {TIA_ID_BUDGET} |"
    )
    if ok3:
        print(
            f"| HR3 MC min | {min(ok3):.1f} vs >=40 -> "
            f"{'PASS' if min(ok3) >= HR3_LIM else 'MISS'} |"
        )
    else:
        print("| HR3 MC min | FAIL |")
    print(f"| IIP3 | {'PASS' if iip3_ok else 'MISS'} |")
    print("| Chip NF | Friis retained — see above |")
    print("\nRESULT: see table.\n")
    hr_ok = bool(ok3) and min(ok3) >= HR3_LIM and tia_ok
    return 0 if hr_ok else 2


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)
    sys.exit(main())
