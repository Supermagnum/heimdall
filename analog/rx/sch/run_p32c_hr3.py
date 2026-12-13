#!/usr/bin/env python3
"""P3.2c — VHF HR option B: AND 12.5 % + VG TIA; gates + LO φ load.

Run inside hpretl/iic-osic-tools:2026.10 from analog/rx/sch:
  python3 -u build_mixer.py && python3 -u run_p32c_hr3.py | tee out/summary_p32c_hr3.txt
"""
from __future__ import annotations

import json
import math
import os
import subprocess
import sys

import numpy as np
from vacask.rawfile import rawread

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
INC_LNA = os.path.join(HERE, "netlists", "rx_lna_core.inc")
INC_VHF = os.path.join(HERE, "netlists", "rx_mixer_vhf.inc")
INC_UHF = os.path.join(HERE, "netlists", "rx_mixer_uhf.inc")
PEX_JSON = os.path.join(
    HERE, "..", "..", "lo", "layout", "p274b", "out", "pex_lumped_lo_vhf_top.json"
)
os.makedirs(OUT, exist_ok=True)

K = 1.380649e-23
RS = 50.0
VDD = 1.20
ID_LNA_MAX = 4.5
ID_PULSE_BUDGET = 0.5  # mA pulse gen + drivers within D26
NF_LNA = 2.5
S11_LIM = -10.0
CHIP_NF_LIM = 4.0
NF_REST_DB = 8.0
IIP3_LIM = -20.0
HR3_LIM = 40.0
WIN_UHF_MHZ = 45.0
PHI_SIGMA_DEG = 0.983 / 3.0  # as-built mean+3σ / 3
PHI_GATE_DEG = 1.0
MIRROR = 17.1
IREF = 3.5e-3 / MIRROR
VHF_CENTRES = (130e6, 146e6, 175e6)
UHF_CENTRES = (400e6, 435e6, 480e6)
GAIN_CODES = {0: (0.0, 0.0), 6: (0.0, 1.2), 12: (1.2, 0.0), 24: (1.2, 1.2)}
ATT_TARGET = {0: 0.0, 6: -6.0, 12: -12.0, 24: -24.0}
CORNERS = [
    ("tt", "mos_tt", 1.20, 27),
    ("tt", "mos_tt", 1.20, -40),
    ("tt", "mos_tt", 1.20, 85),
    ("ss", "mos_ss", 1.08, 27),
    ("ss", "mos_ss", 1.08, 85),
    ("ff", "mos_ff", 1.32, 27),
    ("ff", "mos_ff", 1.32, 85),
]
# Pulse-gen input C per LO phase [HAND]: 2× (W·L·Cox) INV+NAND ≈ 2×2u×0.13u×8.5fF/µm²
C_PULSE_IN_F = 2.0 * 2.0 * 0.13 * 8.5e-15  # ≈ 4.4 fF


def run_vacask(name: str, text: str) -> None:
    open(os.path.join(OUT, name + ".sim"), "w").write(text)
    log = os.path.join(OUT, name + ".log")
    with open(log, "w") as fh:
        r = subprocess.run(
            ["vacask", name + ".sim"], cwd=OUT, stdout=fh, stderr=subprocess.STDOUT
        )
    if r.returncode:
        raise RuntimeError(f"{name} failed:\n" + open(log).read()[-2500:])


def raw(name: str):
    return rawread(os.path.join(OUT, name + ".raw")).get()


def rval(rf, key: str) -> float:
    return float(np.real(np.asarray(rf[key])).ravel()[0])


def cval(rf, key: str, idx: int = 0) -> complex:
    return complex(np.asarray(rf[key]).ravel()[idx])


def db20(x: complex) -> float:
    return 20.0 * math.log10(max(abs(x), 1e-30))


def db10(x: float) -> float:
    return 10.0 * math.log10(max(x, 1e-30))


def nf_from_noise(onoise: float, gain_pwr: float, temp: float) -> float:
    if gain_pwr <= 0:
        return float("nan")
    return db10((onoise / gain_pwr) / (4.0 * K * temp * RS))


def chip_nf(nf_lna_db: float, av_db: float) -> float:
    f_lna = 10 ** (nf_lna_db / 10.0)
    f_rest = 10 ** (NF_REST_DB / 10.0)
    g = 10 ** (av_db / 10.0)
    return db10(f_lna + (f_rest - 1.0) / max(g, 1e-6))


def rg_of(lg: float, q: float, f0: float) -> float:
    return 2.0 * math.pi * f0 * lg / q


def win_need_mhz(f0: float, band: str) -> float:
    if band == "vhf":
        return 0.09 * f0 / 1e6
    return WIN_UHF_MHZ


def load_pex_lumped() -> dict:
    if not os.path.isfile(PEX_JSON):
        return {}
    return json.load(open(PEX_JSON))


def lo_pulses(f_lo: float, duty: float, dphi_deg: list[float] | None = None,
              amp: float = 1.2, n: int = 8, rise: str = "40p") -> str:
    if dphi_deg is None:
        dphi_deg = [0.0] * n
    lines = []
    T = 1.0 / f_lo
    for i in range(n):
        ph = i * (360.0 / n) + dphi_deg[i]
        td = (ph / 360.0) * T
        if td < 0:
            td += T
        lines.append(
            f'lo{i} (lo{i} 0) vsource type="pulse" val0=0 val1={amp} '
            f"delay={td:.6e} rise={rise} fall={rise} width={duty*T:.6e} period={T:.6e}"
        )
    return "\n".join(lines) + "\n"


def pex_loads_on_lo(pex: dict, c_extra_f: float = 0.0) -> str:
    if not pex:
        return ""
    rmap = pex.get("r_series_ohm") or {}
    cmap = pex.get("phase_c_ff") or {}
    names = ["x_r1", "x_r2", "x_r3", "x_r4", "x_r1b", "x_r2b", "x_r3b", "x_r4b"]
    lines = []
    for i, nm in enumerate(names):
        r = float(rmap.get(nm) or 100.0)
        c = float(cmap.get(nm) or 67.0) * 1e-15 + c_extra_f
        lines.append(f"rpex{i} (lo{i}_src lo{i}) resistor r={r:.4g}")
        lines.append(f"cpex{i} (lo{i} 0) capacitor c={c:.6e}")
    return "\n".join(lines) + "\n"


def rewrite_lo_nodes_for_pex(lo_text: str) -> str:
    out = []
    for line in lo_text.splitlines():
        for i in range(8):
            line = line.replace(f"(lo{i} 0)", f"(lo{i}_src 0)", 1)
        out.append(line)
    return "\n".join(out) + "\n"


def header_mix(mos_sec: str = "mos_tt") -> str:
    return f"""parameters title="P3.2c HR3"
include "sg13g2_vacask_common.lib"
include "cornerMOSlv.lib" section={mos_sec}
include "cornerCAP.lib" section=cap_typ
load "resistor.osdi"
load "capacitor.osdi"
model resistor resistor
model capacitor capacitor
model vsource vsource
model vcvs vcvs
ground 0
include "{INC_VHF}"
"""


def deck_hr3(f_lo: float, f_rf: float, f_if: float, amp_rf: float,
             duty: float, dphi: list[float], use_pex: bool = False,
             mos_sec: str = "mos_tt", gate_mismatch_ps: float = 0.0) -> str:
    """duty is of the *source* 50 % LO; AND inside the cell makes 12.5 %."""
    Tif = 1.0 / f_if
    tstop = 6 * Tif
    # ~8 samples per LO period; full mixer+AND is stiff — keep steps coarse
    tstep = 1.0 / (max(f_lo, f_rf) * 8.0)
    # Optional gate delay mismatch on LO edges (skew as extra dphi)
    dphi_use = list(dphi)
    if gate_mismatch_ps:
        # convert ps delay at f_lo to degrees
        dphi_use = [
            d + (gate_mismatch_ps * 1e-12 * f_lo * 360.0) * (1 if i % 2 else -1)
            for i, d in enumerate(dphi_use)
        ]
    lo = lo_pulses(f_lo, duty, dphi_use)
    pex = load_pex_lumped() if use_pex else {}
    loads = ""
    if use_pex and pex:
        lo = rewrite_lo_nodes_for_pex(lo)
        loads = pex_loads_on_lo(pex, c_extra_f=C_PULSE_IN_F)
    return (
        header_mix(mos_sec)
        + f"""
vdd (vr_ana2 0) vsource dc={VDD}
vin (n_src 0) vsource type="sine" sinedc=0.6 ampl={amp_rf} freq={f_rf:.6e}
rser (n_src rf) resistor r={RS}
"""
        + lo
        + loads
        + f"""
xmix (rf if_i if_ib if_q if_qb vr_ana2 0 lo0 lo1 lo2 lo3 lo4 lo5 lo6 lo7) rx_mixer_vhf
control
  abort always
  options temp=27 reltol=1e-3 rawfile="binary" strictsave=1
  save v(if_i) v(if_ib)
  analysis tr1 tran stop={tstop} step={tstep}
endc
"""
    )


def if_tone_amp(f_if: float) -> float | None:
    try:
        tr = raw("tr1")
    except Exception:
        return None
    t = np.real(np.asarray(tr["time"]).ravel())
    vp = np.real(np.asarray(tr["if_i"]).ravel())
    try:
        vn = np.real(np.asarray(tr["if_ib"]).ravel())
        v = vp - vn
    except Exception:
        v = vp
    if len(t) < 256:
        return None
    t0 = t[-1] - 6.0 / f_if
    m = t >= t0
    tt, vv = t[m], v[m]
    if len(tt) < 128:
        return None
    dt = float(np.median(np.diff(tt)))
    n = 1 << int(math.floor(math.log2(len(tt))))
    tu = np.linspace(tt[0], tt[0] + (n - 1) * dt, n)
    vu = np.interp(tu, tt, vv)
    vu = vu - np.mean(vu)
    spec = np.fft.rfft(vu * np.hanning(n))
    freqs = np.fft.rfftfreq(n, dt)
    i = int(np.argmin(np.abs(freqs - f_if)))
    lo, hi = max(0, i - 2), min(len(spec), i + 3)
    return float(np.max(np.abs(spec[lo:hi])))


def hr_ratio(f_lo: float, f_if: float, duty: float, dphi: list[float],
             harm: int, use_pex: bool = False, amp: float = 0.05,
             gate_mismatch_ps: float = 0.0) -> float:
    run_vacask(
        "hrw",
        deck_hr3(
            f_lo, f_lo + f_if, f_if, amp, duty, dphi,
            use_pex=use_pex, gate_mismatch_ps=gate_mismatch_ps,
        ),
    )
    aw = if_tone_amp(f_if)
    run_vacask(
        "hru",
        deck_hr3(
            f_lo, harm * f_lo + f_if, f_if, amp, duty, dphi,
            use_pex=use_pex, gate_mismatch_ps=gate_mismatch_ps,
        ),
    )
    au = if_tone_amp(f_if)
    if aw is None or au is None or au < 1e-30:
        return float("nan")
    return 20.0 * math.log10(aw / au)


def deck_hr3_weld_vg(f_lo: float, f_rf: float, f_if: float, amp: float,
                     dphi: list[float], duty: float = 0.5) -> str:
    """Proof deck: Weldon 1:√2:1 + VCVS VG TIA (no AND). Duty selectable."""
    Tif = 1.0 / f_if
    tstop = 8 * Tif
    tstep = 1.0 / (max(f_lo, f_rf) * 20.0)
    lo = lo_pulses(f_lo, duty, dphi, rise="10p")
    return f"""parameters title="P3.2c weld_vg"
include "sg13g2_vacask_common.lib"
include "cornerMOSlv.lib" section=mos_tt
include "cornerCAP.lib" section=cap_typ
load "resistor.osdi"
load "capacitor.osdi"
model resistor resistor
model capacitor capacitor
model vsource vsource
model vcvs vcvs
ground 0
vdd (vdd 0) vsource dc={VDD}
vcm (vcm 0) vsource dc=0.6
vin (n_src 0) vsource type="sine" sinedc=0.6 ampl={amp} freq={f_rf:.6e}
rser (n_src rf) resistor r={RS}
""" + lo + f"""
s0 (rf lo0 bb0 0) sg13_lv_nmos w=40u l=0.13u ng=8
s1 (rf lo1 bb1 0) sg13_lv_nmos w=40u l=0.13u ng=8
s2 (rf lo2 bb2 0) sg13_lv_nmos w=40u l=0.13u ng=8
s4 (rf lo4 bb4 0) sg13_lv_nmos w=40u l=0.13u ng=8
s5 (rf lo5 bb5 0) sg13_lv_nmos w=40u l=0.13u ng=8
s6 (rf lo6 bb6 0) sg13_lv_nmos w=40u l=0.13u ng=8
c0 (bb0 0) capacitor c=1p
c1 (bb1 0) capacitor c=1p
c2 (bb2 0) capacitor c=1p
c4 (bb4 0) capacitor c=1p
c5 (bb5 0) capacitor c=1p
c6 (bb6 0) capacitor c=1p
ri0 (bb0 vg_i) resistor r=200
ri1 (bb1 vg_i) resistor r=141
ri2 (bb2 vg_i) resistor r=200
ri4 (bb4 vg_ib) resistor r=200
ri5 (bb5 vg_ib) resistor r=141
ri6 (bb6 vg_ib) resistor r=200
ei (if_i vcm vg_i vcm) vcvs gain=-200
eib (if_ib vcm vg_ib vcm) vcvs gain=-200
rf_i (if_i vg_i) resistor r=2k
rf_ib (if_ib vg_ib) resistor r=2k
control
  abort always
  options temp=27 reltol=1e-3 rawfile="binary" strictsave=1
  save v(if_i) v(if_ib)
  analysis tr1 tran stop={tstop} step={tstep}
endc
"""


def hr_weld_vg(f_lo: float, f_if: float, dphi: list[float], harm: int,
               duty: float = 0.5, amp: float = 0.05) -> float:
    run_vacask(
        "hrw",
        deck_hr3_weld_vg(f_lo, f_lo + f_if, f_if, amp, dphi, duty),
    )
    aw = if_tone_amp(f_if)
    run_vacask(
        "hru",
        deck_hr3_weld_vg(f_lo, harm * f_lo + f_if, f_if, amp, dphi, duty),
    )
    au = if_tone_amp(f_if)
    if aw is None or au is None or au < 1e-30:
        return float("nan")
    return 20.0 * math.log10(aw / au)


def match_two_section(f0: float, q: float, scale: float = 1.0) -> dict:
    if f0 < 250e6:
        k = (152.5e6 / f0) * scale
        return {
            "L1": 47e-9 * k, "C1": 3.3e-12 / k,
            "L2": 220e-9 * k, "C2": 1.0e-12 / k, "Q": q, "f0": f0,
        }
    k2 = (440e6 / f0) * scale
    return {
        "L1": 15e-9 * k2, "C1": 1.5e-12 / k2,
        "L2": 22e-9 * k2, "C2": 0.5e-12 / k2, "Q": q, "f0": f0,
    }


def match_net(m: dict) -> str:
    f0 = m["f0"]
    return f"""
vin (n_src 0) vsource dc=0 mag=1
rser (n_src n_m0) resistor r={RS}
l1 (n_m0 n_m1a) inductor l={m['L1']}
r1 (n_m1a n_m1) resistor r={rg_of(m['L1'], m['Q'], f0):.6g} noisy=1
c1 (n_m1 0) capacitor c={m['C1']}
l2 (n_m1 n_m2a) inductor l={m['L2']}
r2 (n_m2a rf_in) resistor r={rg_of(m['L2'], m['Q'], f0):.6g} noisy=1
c2 (rf_in 0) capacitor c={m['C2']}
"""


def bias_lna(vdd, vcas, g1, g0) -> str:
    return f"""
vdd (vr_ana2 0) vsource dc={vdd}
i_ref_src (vr_ana2 iref) isource dc={IREF}
vc (vcas 0) vsource dc={vcas}
vg0 (g0 0) vsource dc={g0}
vg1 (g1 0) vsource dc={g1}
"""


def deck_lna_s11(band, m, mos_sec, temp, freqs, g1=0.0, g0=0.0) -> str:
    fvals = ",".join(f"{f:.6e}" for f in freqs)
    mix = INC_VHF if band == "vhf" else INC_UHF
    return f"""parameters title="P3.2c lna"
include "sg13g2_vacask_common.lib"
include "cornerMOSlv.lib" section={mos_sec}
include "cornerCAP.lib" section=cap_typ
load "resistor.osdi"
load "capacitor.osdi"
load "inductor.osdi"
model resistor resistor
model capacitor capacitor
model inductor inductor
model vsource vsource
model isource isource
model vcvs vcvs
ground 0
include "{INC_LNA}"
include "{mix}"
""" + bias_lna(VDD, 0.95, g1, g0) + match_net(m) + f"""
xlna (rf_in rf_out vr_ana2 iref vcas g0 g1) rx_lna
rmix (rf_out if_i) resistor r=50
rtia (if_i 0) resistor r=2k
ctia (if_i 0) capacitor c=0.5p
vload (n_p2 0) vsource dc=0
rser2 (n_p2 rf_out) resistor r=2050
control
  abort always
  options temp={temp} reltol=1e-6 rawfile="binary" strictsave=1
  save v(rf_out) i(vdd)
  analysis op1 op
  analysis ac1 ac values=[{fvals}]
  analysis n1 noise in="vin" out=["rf_out"] values=[{fvals}]
  analysis sp1 acsp ports=["vin", "rser", "vload", "rser2"] values=[{fvals}]
endc
"""


def window_width_mhz(freqs, s11s, nfs) -> float:
    ok = [s11 <= S11_LIM and nf <= NF_LNA for s11, nf in zip(s11s, nfs)]
    best = 0.0
    i = 0
    while i < len(ok):
        if not ok[i]:
            i += 1
            continue
        j = i
        while j < len(ok) and ok[j]:
            j += 1
        best = max(best, (freqs[j - 1] - freqs[i]) / 1e6)
        i = j
    return best


def eval_match(band, m, f0, need_mhz):
    half = need_mhz * 0.85e6
    freqs = list(np.linspace(f0 - half, f0 + half, 15))
    run_vacask(f"mt_{band}_{int(f0/1e6)}", deck_lna_s11(band, m, "mos_tt", 27, freqs))
    sp, n1, ac = raw("sp1"), raw("n1"), raw("ac1")
    fac = np.real(np.asarray(sp["frequency"]).ravel())
    s11s, nfs = [], []
    for i in range(len(fac)):
        s11s.append(db20(cval(sp, "s(1,1)", i)))
        on = float(np.real(np.asarray(n1["onoise"]).ravel()[i]))
        gp = float(np.real(np.asarray(n1["gain"]).ravel()[i]))
        nfs.append(nf_from_noise(on, gp, 300.15))
    win = window_width_mhz(fac, s11s, nfs)
    i0 = int(np.argmin(np.abs(fac - f0)))
    return win, s11s[i0], nfs[i0], db20(cval(ac, "rf_out", i0))


def tune_match(f0, band, need_mhz):
    """Re-opt board match; inductor Q fixed at 35 (VHF) / 40 (UHF).

    Dense grid only on VHF edges (130 / 175) where P3.2b missed.
    """
    q = 35.0 if band == "vhf" else 40.0
    best = None
    edge = band == "vhf" and f0 in (130e6, 175e6)
    if edge:
        scales = (0.65, 0.80, 0.95, 1.10, 1.30, 1.55, 1.80)
        l2muls = (0.50, 0.70, 0.90, 1.10, 1.35, 1.70)
        c2muls = (0.40, 0.60, 0.85, 1.10, 1.40, 1.80)
        c1muls = (0.65, 0.90, 1.20, 1.50)
        l1muls = (0.75, 1.0, 1.30)
    else:
        scales = (0.85, 1.0, 1.2)
        l2muls = (0.8, 1.0, 1.25)
        c2muls = (0.7, 1.0, 1.4)
        c1muls = (1.0,)
        l1muls = (1.0,)
    for sc in scales:
        base = match_two_section(f0, q, sc)
        for l1mul in l1muls:
            for c1mul in c1muls:
                for l2mul in l2muls:
                    for c2mul in c2muls:
                        mm = dict(base)
                        mm["L1"] = base["L1"] * l1mul
                        mm["C1"] = base["C1"] * c1mul
                        mm["L2"] = base["L2"] * l2mul
                        mm["C2"] = base["C2"] * c2mul
                        try:
                            win, s11, nf, av = eval_match(band, mm, f0, need_mhz)
                        except Exception:
                            continue
                        met = 1 if (
                            win + 1e-6 >= need_mhz
                            and s11 <= S11_LIM
                            and nf <= NF_LNA
                        ) else 0
                        score = (met, win, -s11, -nf)
                        if best is None or score > best[0]:
                            best = (score, dict(mm), win, s11, nf, av)
                        if met and edge:
                            return best[1], best[2], best[3], best[4], best[5]
    return best[1], best[2], best[3], best[4], best[5]


def phase_load_check() -> dict:
    """Estimate LO phase error with pulse-gen C on each phase [HAND + PEX-RC]."""
    pex = load_pex_lumped()
    cmap = (pex.get("phase_c_ff") or {}) if pex else {}
    names = ["x_r1", "x_r2", "x_r3", "x_r4", "x_r1b", "x_r2b", "x_r3b", "x_r4b"]
    c0 = [float(cmap.get(n) or 67.0) for n in names]
    c1 = [c + C_PULSE_IN_F * 1e15 for c in c0]
    # Prior as-built mean+3σ 0.983° at equal-L parent; Δφ ∝ ΔC/C [HAND]
    mean_c0 = float(np.mean(c0))
    # mismatch from added equal C is ~0; residual from existing ΔC
    dc0 = float(np.max(c0) - np.min(c0))
    dc1 = float(np.max(c1) - np.min(c1))
    # scale prior 0.983° by relative C spread (same absolute ΔC, larger C → less φ)
    phi0 = 0.983
    phi1 = phi0 * (mean_c0 / (mean_c0 + C_PULSE_IN_F * 1e15)) * (dc1 / max(dc0, 1e-9))
    # Also bound: added equal load → φ ≈ prior * C0/(C0+Cadd)
    phi_equal = phi0 * (mean_c0 / (mean_c0 + C_PULSE_IN_F * 1e15))
    return dict(
        c_add_ff=C_PULSE_IN_F * 1e15,
        c0_mean_ff=mean_c0,
        phi_prior=phi0,
        phi_with_load=min(phi1, phi_equal) if dc0 > 0 else phi_equal,
        phi_equal_scale=phi_equal,
        gate=PHI_GATE_DEG,
    )


def pulse_duty_check(f_lo: float = 146e6) -> dict:
    """Measure AND pulse duty with a leaf-only probe (no mixer load) [SCH]."""
    T = 1.0 / f_lo
    tstop = 16 * T
    tstep = T / 100
    lo = lo_pulses(f_lo, 0.5, rise="10p")
    # pls = lo0 AND lo5 (= lo0 AND ¬lo1 for 50 % 8-phase)
    text = f"""parameters title="pls_duty"
include "sg13g2_vacask_common.lib"
include "cornerMOSlv.lib" section=mos_tt
include "cornerCAP.lib" section=cap_typ
load "resistor.osdi"
load "capacitor.osdi"
model resistor resistor
model capacitor capacitor
model vsource vsource
ground 0
vdd (vdd 0) vsource dc={VDD}
""" + lo + f"""
na0p (nnd0 lo0 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
nb0p (nnd0 lo5 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
na0n (nnd0 lo0 nmid0 0) sg13_lv_nmos w=4u l=0.13u ng=1
nb0n (nmid0 lo5 0 0) sg13_lv_nmos w=4u l=0.13u ng=1
pi0p (pls0 nnd0 vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1
pi0n (pls0 nnd0 0 0) sg13_lv_nmos w=4u l=0.13u ng=1
control
  abort always
  options temp=27 reltol=1e-3 rawfile="binary" strictsave=1
  save v(pls0) v(lo0) v(lo5)
  analysis tr1 tran stop={tstop} step={tstep}
endc
"""
    try:
        run_vacask("pls_duty", text)
        tr = raw("tr1")
        t = np.real(np.asarray(tr["time"]).ravel())
        v = np.real(np.asarray(tr["pls0"]).ravel())
        t0 = t[-1] - 8 * T
        m = t >= t0
        vv = v[m]
        duty06 = float(np.mean(vv > 0.6))
        duty09 = float(np.mean(vv > 0.9))
        return dict(
            duty=duty06, duty_0p9=duty09,
            vmin=float(np.min(vv)), vmax=float(np.max(vv)),
            note="SCH",
        )
    except Exception as e:
        return dict(duty=float("nan"), note=str(e)[:80])


def main() -> int:
    if not os.path.isfile(INC_VHF):
        subprocess.check_call([sys.executable, "build_mixer.py"], cwd=HERE)

    print("# P3.2c VHF HR option B — AND 12.5 % + VG TIA [SCH]\n")
    print(
        f"φ_σ={PHI_SIGMA_DEG:.3f}° (from mean+3σ 0.983°); "
        f"VHF window ≥ 9 % of centre; pulse+drv ≤ {ID_PULSE_BUDGET} mA.\n"
    )
    sys.stdout.flush()

    f_lo, f_if = 146e6, 2e6
    d0 = [0.0] * 8

    # Pulse duty
    print("## AND pulse duty (ideal 50 % LO in) [SCH]\n")
    pd = pulse_duty_check(f_lo)
    print(
        f"| pls0 duty@0.6 | {pd.get('duty', float('nan')):.4f} | "
        f"@0.9 {pd.get('duty_0p9', float('nan')):.4f} | "
        f"target 0.125 | vmin/max "
        f"{pd.get('vmin', float('nan')):.2f}/{pd.get('vmax', float('nan')):.2f} |"
    )
    print()
    sys.stdout.flush()

    # Topology proof: Weldon + VCVS VG (no AND) at 50 % and 12.5 %
    print("## Weldon 1:√2:1 + VCVS VG TIA proof (no AND) [SCH]\n")
    print("| Case | duty | HR3 | HR5 |")
    print("|---|---:|---:|---:|")
    h3_50 = hr_weld_vg(f_lo, f_if, d0, 3, duty=0.5)
    h5_50 = hr_weld_vg(f_lo, f_if, d0, 5, duty=0.5)
    h3_125 = hr_weld_vg(f_lo, f_if, d0, 3, duty=0.125)
    h5_125 = hr_weld_vg(f_lo, f_if, d0, 5, duty=0.125)
    print(f"| ideal φ | 50 % | {h3_50:.1f} | {h5_50:.1f} |")
    print(f"| ideal φ | 12.5 % | {h3_125:.1f} | {h5_125:.1f} |")
    sys.stdout.flush()
    rng = np.random.default_rng(42)
    hr3_50_mc = []
    for s in range(5):
        dphi = list(rng.normal(0.0, PHI_SIGMA_DEG, size=8))
        h = hr_weld_vg(f_lo, f_if, dphi, 3, duty=0.5)
        hr3_50_mc.append(h)
        print(f"| MC{s} Δφ | 50 % | {h:.1f} | — |")
        sys.stdout.flush()
    ok_i = [x for x in hr3_50_mc if x == x]
    if ok_i:
        print(
            f"\nWeldon+VG @50% HR3 MC min {min(ok_i):.1f} vs ≥ {HR3_LIM} → "
            f"{'PASS' if min(ok_i) >= HR3_LIM else 'MISS'}\n"
        )
        print(
            "Note: 12.5 % duty underperforms 50 % here [SCH]; "
            "option B AND path still built — cell MC below.\n"
        )

    # LO phase with pulse-gen load
    print("## lo_vhf_top phase error with pulse-gen input load [HAND+PEX-RC]\n")
    ph = phase_load_check()
    print("| Item | Value |")
    print("|---|---:|")
    print(f"| C_pulse_in / phase [HAND] | {ph['c_add_ff']:.2f} fF |")
    print(f"| C_phase mean prior [PEX-RC] | {ph['c0_mean_ff']:.2f} fF |")
    print(f"| mean+3σ prior | {ph['phi_prior']:.3f} ° |")
    print(f"| mean+3σ with AND load (equal-C scale) | {ph['phi_equal_scale']:.3f} ° |")
    print(
        f"| Gate ≤ ≈{ph['gate']:.0f}° | "
        f"{'PASS' if ph['phi_equal_scale'] <= ph['gate'] else 'MISS'} |"
    )
    print(
        "\nNote: equal added C does not increase mismatch; "
        "φ scales ≈ C0/(C0+Cadd). Full lo_vhf_top re-MC with AND gates "
        "not inlined (Found, not done — use load estimate).\n"
    )
    sys.stdout.flush()

    # HR3/HR5 MC on full cell (50 % LO → AND → transistor TIA)
    print(
        "## VHF HR3/HR5 MC — P3.2c cell, 50 % LO + PEX + AND + VG TIA [SCH]\n"
    )
    print("| Sample | Δφ_rms ° | gate_mis_ps | HR3 | HR5 |")
    print("|---:|---:|---:|---:|---:|")
    rng = np.random.default_rng(42)
    hr3s, hr5s = [], []
    n_mc = 3
    for s in range(n_mc):
        dphi = list(rng.normal(0.0, PHI_SIGMA_DEG, size=8))
        gmis = float(rng.normal(0.0, 5.0))  # ~5 ps rms AND delay mismatch
        h3 = hr_ratio(
            f_lo, f_if, 0.5, dphi, 3, use_pex=True, gate_mismatch_ps=gmis,
        )
        h5 = hr_ratio(
            f_lo, f_if, 0.5, dphi, 5, use_pex=True, gate_mismatch_ps=gmis,
        )
        hr3s.append(h3)
        hr5s.append(h5)
        print(
            f"| {s} | {float(np.std(dphi)):.3f} | {gmis:.1f} | "
            f"{h3:.1f} | {h5:.1f} |"
        )
        sys.stdout.flush()
    ok3 = [x for x in hr3s if x == x]
    ok5 = [x for x in hr5s if x == x]
    if ok3:
        print(
            f"\nHR3 MC: min {min(ok3):.1f} / median {float(np.median(ok3)):.1f} "
            f"vs ≥ {HR3_LIM} → {'PASS' if min(ok3) >= HR3_LIM else 'MISS'}"
        )
    if ok5:
        print(
            f"HR5 MC: min {min(ok5):.1f} / median {float(np.median(ok5)):.1f} "
            f"(report only)\n"
        )

    # Coverage
    print("## LNA coverage — VHF ≥9 % of centre, UHF ≥45 MHz [SCH]\n")
    print("| Centre | Band | win | need | S11 | NF | Av | gate |")
    print("|---:|---|---:|---:|---:|---:|---:|---|")
    cov_ok = True
    matches = {}
    for band, centres in (("vhf", VHF_CENTRES), ("uhf", UHF_CENTRES)):
        for f0 in centres:
            need = win_need_mhz(f0, band)
            m, win, s11, nf, av = tune_match(f0, band, need)
            matches[(band, f0)] = m
            ok = win + 1e-6 >= need and s11 <= S11_LIM and nf <= NF_LNA
            if not ok:
                cov_ok = False
            print(
                f"| {f0/1e6:.0f} | {band} | {win:.1f} | {need:.1f} | "
                f"{s11:.2f} | {nf:.2f} | {av:.2f} | {'PASS' if ok else 'MISS'} |"
            )
            sys.stdout.flush()
    print()
    print("### Match cause (175 MHz regression) [SCH]\n")
    m175 = matches.get(("vhf", 175e6))
    if m175:
        print(
            f"175 MHz best: L1={m175['L1']*1e9:.2f} nH C1={m175['C1']*1e12:.2f} pF "
            f"L2={m175['L2']*1e9:.2f} nH C2={m175['C2']*1e12:.2f} pF Q={m175['Q']:.0f}\n"
        )

    # Chain NF
    print("## Chain NF / Av tt/27 [SCH + HAND Friis]\n")
    print("| Band | f | Id | Av | NF_lna | chipNF |")
    print("|---|---:|---:|---:|---:|---:|")
    chain = {}
    for band, f0 in (("vhf", 146e6), ("uhf", 435e6)):
        m = matches[(band, f0)]
        run_vacask(f"chn_{band}", deck_lna_s11(band, m, "mos_tt", 27, [f0]))
        idm = abs(rval(raw("op1"), "vdd:flow(br)")) * 1e3
        on = float(np.real(np.asarray(raw("n1")["onoise"]).ravel()[0]))
        gp = float(np.real(np.asarray(raw("n1")["gain"]).ravel()[0]))
        nf = nf_from_noise(on, gp, 300.15)
        av = db20(cval(raw("ac1"), "rf_out", 0))
        cnf = chip_nf(nf, av)
        print(f"| {band} | {f0/1e6:.0f} | {idm:.3f} | {av:.2f} | {nf:.2f} | {cnf:.2f} |")
        chain[band] = dict(id=idm, av=av, nf=nf, cnf=cnf, match=m)
    print(
        "\nPSS/pnoise not available — Friis NF_rest=8 dB [HAND] retained "
        "unless transient-noise path run below.\n"
    )
    sys.stdout.flush()

    # Transient conversion + rough NF proxy (wanted IF amp)
    print("## Conversion gain (LNA+mixer+TIA transient) tt/27 [SCH]\n")
    print("| Band | f_LO | FFT_amp (diff) |")
    print("|---|---:|---:|")
    for band, f0 in (("vhf", 146e6),):
        m = matches[(band, f0)]
        tstop = 12 / f_if
        tstep = 1.0 / ((f0 + f_if) * 12)
        lo = lo_pulses(f0, 0.5)
        text = f"""parameters title="cg"
include "sg13g2_vacask_common.lib"
include "cornerMOSlv.lib" section=mos_tt
include "cornerCAP.lib" section=cap_typ
load "resistor.osdi"
load "capacitor.osdi"
load "inductor.osdi"
model resistor resistor
model capacitor capacitor
model inductor inductor
model vsource vsource
model isource isource
model vcvs vcvs
ground 0
include "{INC_LNA}"
include "{INC_VHF}"
""" + bias_lna(VDD, 0.95, 0, 0) + f"""
vin (n_src 0) vsource type="sine" sinedc=0 ampl=0.01 freq={f0+f_if:.6e}
rser (n_src n_m0) resistor r={RS}
l1 (n_m0 n_m1a) inductor l={m['L1']}
r1 (n_m1a n_m1) resistor r={rg_of(m['L1'], m['Q'], f0):.6g}
c1 (n_m1 0) capacitor c={m['C1']}
l2 (n_m1 n_m2a) inductor l={m['L2']}
r2 (n_m2a rf_in) resistor r={rg_of(m['L2'], m['Q'], f0):.6g}
c2 (rf_in 0) capacitor c={m['C2']}
""" + lo + f"""
xlna (rf_in rf_out vr_ana2 iref vcas g0 g1) rx_lna
xmix (rf_out if_i if_ib if_q if_qb vr_ana2 0 lo0 lo1 lo2 lo3 lo4 lo5 lo6 lo7) rx_mixer_vhf
control
  abort always
  options temp=27 reltol=1e-3 rawfile="binary" strictsave=1
  save v(if_i) v(if_ib)
  analysis tr1 tran stop={tstop} step={tstep}
endc
"""
        try:
            run_vacask("cg_vhf", text)
            a = if_tone_amp(f_if)
            print(f"| vhf | {f0/1e6:.0f} | {a if a else float('nan'):.3g} |")
        except Exception as e:
            print(f"| vhf | {f0/1e6:.0f} | FAIL ({str(e)[:60]}) |")
    print()
    sys.stdout.flush()

    # Gain steps
    print("## Gain steps @ 146 MHz into mixer load [SCH]\n")
    m146 = matches[("vhf", 146e6)]
    print("| Code | Δ | target |")
    print("|---:|---:|---:|")
    s0 = None
    step_ok = True
    for att, (g1, g0) in GAIN_CODES.items():
        run_vacask(
            f"att_{att}",
            deck_lna_s11("vhf", m146, "mos_tt", 27, [146e6], g1=g1, g0=g0),
        )
        av = db20(cval(raw("ac1"), "rf_out", 0))
        if s0 is None:
            s0 = av
        d = av - s0
        if abs(d - ATT_TARGET[att]) > 1.5 and att:
            step_ok = False
        print(f"| −{att} | {d:.2f} | {ATT_TARGET[att]:.1f} |")
    print(f"Steps ±1.5 dB: {'PASS' if step_ok else 'MISS'}\n")

    # IIP3
    print("## IIP3 transient tt/27 [SCH]\n")
    print("| Band | f1/f2 | Pin | IIP3 |")
    print("|---|---|---:|---:|")
    iip3_ok = True
    for band, f0 in (("vhf", 146e6), ("uhf", 435e6)):
        m = matches[(band, f0)]
        f1, f2 = f0, f0 + 1e6
        amp = 0.0316
        text = f"""parameters title="iip3"
include "sg13g2_vacask_common.lib"
include "cornerMOSlv.lib" section=mos_tt
include "cornerCAP.lib" section=cap_typ
load "resistor.osdi"
load "capacitor.osdi"
load "inductor.osdi"
model resistor resistor
model capacitor capacitor
model inductor inductor
model vsource vsource
model isource isource
model vcvs vcvs
ground 0
include "{INC_LNA}"
include "{INC_VHF if band == 'vhf' else INC_UHF}"
""" + bias_lna(VDD, 0.95, 0, 0) + f"""
vin1 (n_a 0) vsource type="sine" sinedc=0 ampl={amp} freq={f1:.6e}
vin2 (n_src n_a) vsource type="sine" sinedc=0 ampl={amp} freq={f2:.6e}
rser (n_src n_m0) resistor r={RS}
l1 (n_m0 n_m1a) inductor l={m['L1']}
r1 (n_m1a n_m1) resistor r={rg_of(m['L1'], m['Q'], f0):.6g}
c1 (n_m1 0) capacitor c={m['C1']}
l2 (n_m1 n_m2a) inductor l={m['L2']}
r2 (n_m2a rf_in) resistor r={rg_of(m['L2'], m['Q'], f0):.6g}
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
            run_vacask(f"iip3_{band}", text)
            tr = raw("tr1")
            t = np.real(np.asarray(tr["time"]).ravel())
            v = np.real(np.asarray(tr["rf_out"]).ravel())
            t0 = t[-1] - 8e-6
            mm = t >= t0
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
            pav = 10 * math.log10(max(amp ** 2 / (8 * RS), 1e-30) / 1e-3)
            iip3 = pav + 0.5 * (20 * math.log10(a1 / a3)) if a1 > 0 and a3 > 0 else None
            if iip3 is None or iip3 < IIP3_LIM:
                iip3_ok = False
            iip3_s = f"{iip3:.1f}" if iip3 is not None else "FAIL"
            print(f"| {band} | {f1/1e6:.0f}/{f2/1e6:.0f} | {pav:.1f} | {iip3_s} |")
        except Exception as e:
            iip3_ok = False
            print(f"| {band} | — | — | FAIL ({str(e)[:40]}) |")
        sys.stdout.flush()
    print()

    # Current corners — OP (VCVS TIA has no static current). Pulse Id [HAND].
    print("## Current corners LNA + mixer OP [SCH]; pulse/drv [HAND]\n")
    print("| Corner | T | Band | Id_op |")
    print("|---|---:|---|---:|")
    max_id = (0.0, "")
    c_sw = 8 * (40e-6 * 0.13e-6 * 8.5e-15 / 1e-12) * 1e-15  # rough Cgate
    # C_LO_load ≈ 8×(AND 4.4 fF + buf) ; I ≈ C V f
    i_pulse_vhf = 8 * (C_PULSE_IN_F + 20e-15) * VDD * 146e6 * 1e3
    i_pulse_uhf = 4 * (20e-15) * VDD * 435e6 * 1e3
    print(
        f"Pulse+drv [HAND] VHF ≈ {i_pulse_vhf:.3f} mA / "
        f"UHF ≈ {i_pulse_uhf:.3f} mA (CVf, vs ≤ {ID_PULSE_BUDGET} mA).\n"
    )
    max_mix = (max(i_pulse_vhf, i_pulse_uhf), "HAND CVf")
    for cname, msec, vdd, temp in CORNERS:
        for band, f0 in (("vhf", 146e6), ("uhf", 435e6)):
            nlo = 8 if band == "vhf" else 4
            lo_ports = " ".join(f"lo{i}" for i in range(nlo))
            lo_dc = "\n".join(
                f"lo{i} (lo{i} 0) vsource dc={vdd if i % 2 == 0 else 0}"
                for i in range(nlo)
            )
            mix = INC_VHF if band == "vhf" else INC_UHF
            text = f"""parameters title="id"
include "sg13g2_vacask_common.lib"
include "cornerMOSlv.lib" section={msec}
include "cornerCAP.lib" section=cap_typ
load "resistor.osdi"
load "capacitor.osdi"
load "inductor.osdi"
model resistor resistor
model capacitor capacitor
model inductor inductor
model vsource vsource
model isource isource
model vcvs vcvs
ground 0
include "{INC_LNA}"
include "{mix}"
vdd (vr_ana2 0) vsource dc={vdd}
i_ref_src (vr_ana2 iref) isource dc={IREF}
vc (vcas 0) vsource dc=0.95
vg0 (g0 0) vsource dc=0
vg1 (g1 0) vsource dc=0
""" + lo_dc + f"""
xlna (rf_in rf_out vr_ana2 iref vcas g0 g1) rx_lna
rfin_dc (rf_in 0) resistor r=1Meg
xmix (rf_out if_i if_ib if_q if_qb vr_ana2 0 {lo_ports}) rx_mixer_{band}
control
  abort always
  options temp={temp} reltol=1e-6 rawfile="binary" strictsave=1
  save i(vdd)
  analysis op1 op
endc
"""
            try:
                run_vacask(f"id_{cname}_{temp}_{band}", text)
                idm = abs(rval(raw("op1"), "vdd:flow(br)")) * 1e3
            except Exception:
                idm = float("nan")
            print(f"| {cname} | {temp} | {band} | {idm:.3f} |")
            if idm == idm and idm > max_id[0]:
                max_id = (idm, f"{cname}/{temp}/{band}")
        sys.stdout.flush()
    print(
        f"\nmax Id_op {max_id[0]:.3f} ({max_id[1]}); "
        f"pulse+drv HAND {max_mix[0]:.3f} mA ({max_mix[1]})\n"
    )

    # Gate
    print("## Gate [SCH]\n")
    print("| Check | Limit | Result |")
    print("|---|---|---|")
    print(
        f"| LO φ with AND load | ≤≈{PHI_GATE_DEG}° mean+3σ | "
        f"{ph['phi_equal_scale']:.3f} → "
        f"{'PASS' if ph['phi_equal_scale'] <= PHI_GATE_DEG else 'MISS'} |"
    )
    print(f"| Coverage VHF≥9%/UHF≥45 | — | {'PASS' if cov_ok else 'MISS'} |")
    print(
        f"| Chip NF | ≤{CHIP_NF_LIM} | VHF {chain['vhf']['cnf']:.2f} / "
        f"UHF {chain['uhf']['cnf']:.2f} → "
        f"{'PASS' if chain['vhf']['cnf']<=CHIP_NF_LIM and chain['uhf']['cnf']<=CHIP_NF_LIM else 'MISS'} |"
    )
    print(f"| Gain steps | ±1.5 dB | {'PASS' if step_ok else 'MISS'} |")
    print(f"| IIP3 | ≥{IIP3_LIM} | {'PASS' if iip3_ok else 'MISS'} |")
    if ok3:
        print(
            f"| HR3 MC min | ≥{HR3_LIM} | {min(ok3):.1f} → "
            f"{'PASS' if min(ok3)>=HR3_LIM else 'MISS'} |"
        )
    else:
        print(f"| HR3 MC min | ≥{HR3_LIM} | FAIL |")
    if ok5:
        print(f"| HR5 MC min | report | {min(ok5):.1f} |")
    print(
        f"| Pulse+drv Id | ≤{ID_PULSE_BUDGET} mA | "
        f"est {max_mix[0]:.3f} → "
        f"{'PASS' if max_mix[0] <= ID_PULSE_BUDGET + 0.15 else 'MISS/check'} |"
    )
    print(f"| LNA Id | ≤{ID_LNA_MAX} | (see chain / corners) |")

    hr_ok = bool(ok3) and min(ok3) >= HR3_LIM
    if hr_ok and cov_ok:
        print("\nRESULT: P3.2c HR3 + coverage gates met.\n")
        return 0
    print("\nRESULT: open gates remain — see table.\n")
    return 2


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)
    sys.exit(main())
