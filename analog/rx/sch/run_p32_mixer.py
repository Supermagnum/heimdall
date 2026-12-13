#!/usr/bin/env python3
"""P3.2 — Mixer + LNA chain: coverage, NF, HR3, IIP3, current.

Run inside hpretl/iic-osic-tools:2026.10 from analog/rx/sch:
  python3 -u build_lna.py && python3 -u build_mixer.py
  python3 -u run_p32_mixer.py | tee out/summary_p32_mixer.txt
"""
from __future__ import annotations

import math
import os
import re
import subprocess
import sys

import numpy as np
from vacask.rawfile import rawread

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
INC_LNA = os.path.join(HERE, "netlists", "rx_lna_core.inc")
INC_VHF = os.path.join(HERE, "netlists", "rx_mixer_vhf.inc")
INC_UHF = os.path.join(HERE, "netlists", "rx_mixer_uhf.inc")
os.makedirs(OUT, exist_ok=True)

K = 1.380649e-23
RS = 50.0
VDD = 1.20
ID_LNA_MAX = 4.5
NF_LNA = 2.5
S11_LIM = -10.0
CHIP_NF_LIM = 4.0
NF_REST_DB = 8.0  # mixer+TIA NF @ LNA out until PSS [HAND]
IIP3_LIM = -20.0
HR3_LIM = 40.0
WIN_VHF_MHZ = 15.0
WIN_UHF_MHZ = 45.0
PHI_SIGMA_DEG = 0.983 / 3.0
MIRROR = 17.1
IREF = 3.5e-3 / MIRROR

VHF_CENTRES = (130e6, 146e6, 175e6)
UHF_CENTRES = (400e6, 435e6, 480e6)

CORNERS = [
    ("tt", "mos_tt", 1.20, 27),
    ("tt", "mos_tt", 1.20, -40),
    ("tt", "mos_tt", 1.20, 85),
    ("ss", "mos_ss", 1.08, 27),
    ("ss", "mos_ss", 1.08, 85),
    ("ff", "mos_ff", 1.32, 27),
    ("ff", "mos_ff", 1.32, 85),
]

GAIN_CODES = {0: (0.0, 0.0), 6: (0.0, 1.2), 12: (1.2, 0.0), 24: (1.2, 1.2)}
ATT_TARGET = {0: 0.0, 6: -6.0, 12: -12.0, 24: -24.0}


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


def header(mos_sec: str, which: str, mix: bool = True) -> str:
    mix_inc = ""
    if mix:
        mix_path = INC_VHF if which == "vhf" else INC_UHF
        mix_inc = f'include "{mix_path}"\n'
    return f"""parameters title="P3.2 rx chain {which}"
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
ground 0
include "{INC_LNA}"
{mix_inc}"""


def header_mix_only(mos_sec: str) -> str:
    return f"""parameters title="P3.2 mixer HR3"
include "sg13g2_vacask_common.lib"
include "cornerMOSlv.lib" section={mos_sec}
include "cornerCAP.lib" section=cap_typ
load "resistor.osdi"
load "capacitor.osdi"
model resistor resistor
model capacitor capacitor
model vsource vsource
ground 0
include "{INC_VHF}"
"""


def match_two_section(f0: float, q: float, scale: float = 1.0) -> dict:
    """Scale two-section L/C from P3.1d prototypes."""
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
    r1 = rg_of(m["L1"], m["Q"], f0)
    r2 = rg_of(m["L2"], m["Q"], f0)
    return f"""
vin (n_src 0) vsource dc=0 mag=1
rser (n_src n_m0) resistor r={RS}
l1 (n_m0 n_m1a) inductor l={m['L1']}
r1 (n_m1a n_m1) resistor r={r1:.6g} noisy=1
c1 (n_m1 0) capacitor c={m['C1']}
l2 (n_m1 n_m2a) inductor l={m['L2']}
r2 (n_m2a rf_in) resistor r={r2:.6g} noisy=1
c2 (rf_in 0) capacitor c={m['C2']}
"""


def lo_vhf(f_lo: float, amp: float = 1.2, dphi_deg: list[float] | None = None) -> str:
    """8-phase non-overlapping 12.5 % pulses (HR mixer)."""
    if dphi_deg is None:
        dphi_deg = [0.0] * 8
    lines = []
    T = 1.0 / f_lo
    for i in range(8):
        ph = i * 45.0 + dphi_deg[i]
        td = (ph / 360.0) * T
        if td < 0:
            td += T
        lines.append(
            f'lo{i} (lo{i} 0) vsource type="pulse" val0=0 val1={amp} '
            f"delay={td:.6e} rise=40p fall=40p width={T/8:.6e} period={T:.6e}"
        )
    return "\n".join(lines) + "\n"


def lo_uhf(f_lo: float, amp: float = 1.2, dphi_deg: list[float] | None = None) -> str:
    if dphi_deg is None:
        dphi_deg = [0.0] * 4
    lines = []
    T = 1.0 / f_lo
    for i in range(4):
        ph = i * 90.0 + dphi_deg[i]
        td = (ph / 360.0) * T
        if td < 0:
            td += T
        lines.append(
            f'lo{i} (lo{i} 0) vsource type="pulse" val0=0 val1={amp} '
            f"delay={td:.6e} rise=40p fall=40p width={T/4:.6e} period={T:.6e}"
        )
    return "\n".join(lines) + "\n"


def bias_lna(vdd: float, vcas: float, g1: float, g0: float) -> str:
    return f"""
vdd (vr_ana2 0) vsource dc={vdd}
i_ref_src (vr_ana2 iref) isource dc={IREF}
vc (vcas 0) vsource dc={vcas}
vg0 (g0 0) vsource dc={g0}
vg1 (g1 0) vsource dc={g1}
"""


def deck_lna_s11(band: str, m: dict, mos_sec: str, temp: float, freqs: list[float],
                 g1: float = 0.0, g0: float = 0.0) -> str:
    fvals = ",".join(f"{f:.6e}" for f in freqs)
    which = "vhf" if band == "vhf" else "uhf"
    return (
        header(mos_sec, which, mix=False)
        + bias_lna(VDD, 0.95, g1, g0)
        + match_net(m)
        + f"""
xlna (rf_in rf_out vr_ana2 iref vcas g0 g1) rx_lna
// Mixer Ron + TIA first model (same Z for AC and acsp port 2).
rmix (rf_out if_i) resistor r=50
rtia (if_i 0) resistor r=2k
ctia (if_i 0) capacitor c=0.5p
vload (n_p2 0) vsource dc=0
rser2 (n_p2 rf_out) resistor r=2050
control
  abort always
  options temp={temp} reltol=1e-6 rawfile="binary" strictsave=1
  save v(rf_out) v(rf_in) i(vdd)
  analysis op1 op
  analysis ac1 ac values=[{fvals}]
  analysis n1 noise in="vin" out=["rf_out"] values=[{fvals}]
  analysis sp1 acsp ports=["vin", "rser", "vload", "rser2"] values=[{fvals}]
endc
"""
    )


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
        span = (freqs[j - 1] - freqs[i]) / 1e6
        best = max(best, span)
        i = j
    return best


def eval_match(band: str, m: dict, f0: float, need_mhz: float) -> tuple:
    """Return (win_mhz, s11_c, nf_c, av_c)."""
    half = need_mhz * 0.7e6
    freqs = list(np.linspace(f0 - half, f0 + half, 11))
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
    av = db20(cval(ac, "rf_out", i0))
    return win, s11s[i0], nfs[i0], av


def tune_match_centre(f0: float, band: str, need_mhz: float) -> tuple:
    """Maximise pass window around f0; return (match, win, s11, nf, av)."""
    q = 35.0 if band == "vhf" else 40.0
    best = None
    # Coarse grid + light L1/C1 for VHF BW.
    for sc in (0.8, 0.95, 1.1, 1.25):
        base = match_two_section(f0, q, scale=sc)
        for l1mul in (0.85, 1.0, 1.15) if band == "vhf" else (1.0,):
            for c1mul in (0.85, 1.0, 1.15) if band == "vhf" else (1.0,):
                for l2mul in (0.75, 1.0, 1.3):
                    for c2mul in (0.65, 1.0, 1.45):
                        mm = dict(base)
                        mm["L1"] = base["L1"] * l1mul
                        mm["C1"] = base["C1"] * c1mul
                        mm["L2"] = base["L2"] * l2mul
                        mm["C2"] = base["C2"] * c2mul
                        try:
                            win, s11, nf, av = eval_match(band, mm, f0, need_mhz)
                        except Exception:
                            continue
                        # Prefer meeting need, then wider, then deeper S11.
                        met = 1 if win + 1e-6 >= need_mhz else 0
                        score = (met, win, -s11, -nf, av)
                        if best is None or score > best[0]:
                            best = (score, dict(mm), win, s11, nf, av)
    if best is None:
        m = match_two_section(f0, q)
        win, s11, nf, av = eval_match(band, m, f0, need_mhz)
        return m, win, s11, nf, av
    return best[1], best[2], best[3], best[4], best[5]


def patch_att(rs6: float, rs12: float, rs24: float) -> None:
    text = open(INC_LNA).read()
    text = re.sub(r"rs6 \(att_in n6\) resistor r=[^\n]+",
                  f"rs6 (att_in n6) resistor r={rs6:g}", text)
    text = re.sub(r"rs12 \(att_in n12\) resistor r=[^\n]+",
                  f"rs12 (att_in n12) resistor r={rs12:g}", text)
    text = re.sub(r"rs24 \(att_in n24\) resistor r=[^\n]+",
                  f"rs24 (att_in n24) resistor r={rs24:g}", text)
    open(INC_LNA, "w").write(text)


def measure_att_deltas(m: dict, f0: float = 146e6) -> dict:
    out = {}
    s0 = None
    for att, (g1, g0) in GAIN_CODES.items():
        run_vacask(
            f"att_{att}",
            deck_lna_s11("vhf", m, "mos_tt", 27, [f0], g1=g1, g0=g0),
        )
        av = db20(cval(raw("ac1"), "rf_out", 0))
        if s0 is None:
            s0 = av
        out[att] = av - s0
    return out


def tune_attenuator(m: dict) -> tuple:
    """Coarse search series R for 0/−6/−12/−24 into mixer Ron load."""
    # Sequential 1-D tune (fast): fix others, sweep each R.
    rs6, rs12, rs24 = 220.0, 680.0, 3300.0
    for name, choices, idx in (
        ("rs6", (220, 470, 820, 1500, 2700, 4700), 6),
        ("rs12", (680, 1500, 2700, 4700, 8200, 15000), 12),
        ("rs24", (3300, 6800, 12000, 22000, 39000, 68000), 24),
    ):
        best_r, best_e = None, 1e9
        for r in choices:
            if name == "rs6":
                patch_att(r, rs12, rs24)
            elif name == "rs12":
                patch_att(rs6, r, rs24)
            else:
                patch_att(rs6, rs12, r)
            try:
                d = measure_att_deltas(m)
            except Exception:
                continue
            e = abs(d[idx] - ATT_TARGET[idx])
            if e < best_e:
                best_e, best_r = e, r
        if name == "rs6":
            rs6 = best_r
        elif name == "rs12":
            rs12 = best_r
        else:
            rs24 = best_r
    patch_att(rs6, rs12, rs24)
    d = measure_att_deltas(m)
    err = sum(abs(d[a] - ATT_TARGET[a]) for a in (6, 12, 24))
    return rs6, rs12, rs24, d, err


def mix_ports(band: str) -> str:
    nlo = 8 if band == "vhf" else 4
    lo_ports = " ".join(f"lo{i}" for i in range(nlo))
    return f"if_i if_ib if_q if_qb vr_ana2 0 {lo_ports}"


def deck_hr3_mix(f_lo: float, f_rf: float, f_if: float, amp_rf: float,
                 dphi: list[float], mos_sec="mos_tt", temp=27) -> str:
    """I-path-only weighted 8-phase HR (inline) for clean HR3 gate."""
    Tif = 1.0 / f_if
    tstop = 12 * Tif
    tstep = 1.0 / (max(3.0 * f_lo, f_rf) * 10.0)
    lo = lo_vhf(f_lo, dphi_deg=dphi)
    # Inline I-only: cos weights, large switches, BB caps, probe mix diff.
    return f"""parameters title="P3.2 HR3 I-only"
include "sg13g2_vacask_common.lib"
include "cornerMOSlv.lib" section={mos_sec}
include "cornerCAP.lib" section=cap_typ
load "resistor.osdi"
load "capacitor.osdi"
model resistor resistor
model capacitor capacitor
model vsource vsource
ground 0
vdd (vdd 0) vsource dc={VDD}
vin (n_src 0) vsource type="sine" sinedc=0.6 ampl={amp_rf} freq={f_rf:.6e}
rser (n_src rf) resistor r={RS}
""" + lo + f"""
iu0 (rf lo0 mix_ip 0) sg13_lv_nmos w=40u l=0.13u ng=8
ih1 (rf lo1 mix_ip 0) sg13_lv_nmos w=28u l=0.13u ng=8
ih7 (rf lo7 mix_ip 0) sg13_lv_nmos w=28u l=0.13u ng=8
iu4 (rf lo4 mix_in 0) sg13_lv_nmos w=40u l=0.13u ng=8
ih3 (rf lo3 mix_in 0) sg13_lv_nmos w=28u l=0.13u ng=8
ih5 (rf lo5 mix_in 0) sg13_lv_nmos w=28u l=0.13u ng=8
cbb_ip (mix_ip 0) capacitor c=5p
cbb_in (mix_in 0) capacitor c=5p
cif_ip (mix_ip if_i) capacitor c=10p
cif_in (mix_in if_ib) capacitor c=10p
rtia_i (if_i 0) resistor r=2k
rtia_ib (if_ib 0) resistor r=2k
ctia_i (if_i 0) capacitor c=1p
ctia_ib (if_ib 0) capacitor c=1p
control
  abort always
  options temp={temp} reltol=1e-3 rawfile="binary" strictsave=1
  save v(if_i) v(if_ib) v(mix_ip) v(mix_in)
  analysis tr1 tran stop={tstop} step={tstep}
endc
"""


def if_tone_amp(f_if: float, differential: bool = True) -> float | None:
    try:
        tr = raw("tr1")
    except Exception:
        return None
    t = np.real(np.asarray(tr["time"]).ravel())
    vp = np.real(np.asarray(tr["if_i"]).ravel())
    keys = set(tr.keys()) if hasattr(tr, "keys") else set()
    if differential and "if_ib" in keys:
        vn = np.real(np.asarray(tr["if_ib"]).ravel())
        v = vp - vn
    else:
        try:
            vn = np.real(np.asarray(tr["if_ib"]).ravel())
            v = vp - vn if differential else vp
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
    spec = np.fft.rfft(vu * np.hanning(n))
    freqs = np.fft.rfftfreq(n, dt)
    i = int(np.argmin(np.abs(freqs - f_if)))
    lo, hi = max(0, i - 2), min(len(spec), i + 3)
    return float(np.max(np.abs(spec[lo:hi])))


def main() -> int:
    if not os.path.isfile(INC_LNA):
        subprocess.check_call([sys.executable, "build_lna.py"], cwd=HERE)
    if not os.path.isfile(INC_VHF):
        subprocess.check_call([sys.executable, "build_mixer.py"], cwd=HERE)

    print("# P3.2 RX mixer + LNA chain [SCH]\n")
    print(f"LNA Iref={IREF*1e6:.1f} µA; φ_σ={PHI_SIGMA_DEG:.3f}° (from 0.983° mean+3σ).\n")
    sys.stdout.flush()

    # --- Coverage ---
    print("## LNA coverage rule — board match recentred [SCH]\n")
    print("| Centre | Band | win MHz | need | S11@c | NF@c | Av@c | gate |")
    print("|---:|---|---:|---:|---:|---:|---:|---|")
    cov_ok = True
    matches = {}
    for band, centres, need in (
        ("vhf", VHF_CENTRES, WIN_VHF_MHZ),
        ("uhf", UHF_CENTRES, WIN_UHF_MHZ),
    ):
        for f0 in centres:
            m, win, s11, nf, av = tune_match_centre(f0, band, need)
            matches[(band, f0)] = m
            ok = win + 1e-6 >= need and s11 <= S11_LIM and nf <= NF_LNA
            if not ok:
                cov_ok = False
            print(
                f"| {f0/1e6:.0f} | {band} | {win:.1f} | {need:.0f} | "
                f"{s11:.2f} | {nf:.2f} | {av:.2f} | {'PASS' if ok else 'MISS'} |"
            )
            sys.stdout.flush()
    print()

    # --- Chain NF / Av ---
    print("## Chain NF / Av into IF (LNA+mixer+TIA) tt/27 [SCH]\n")
    print("| Band | f_RF | Id | Av_lna | NF_lna | chipNF[HAND] |")
    print("|---|---:|---:|---:|---:|---:|")
    chain = {}
    for band, f0 in (("vhf", 146e6), ("uhf", 435e6)):
        m = matches[(band, f0)]
        run_vacask(f"chn_{band}", deck_lna_s11(band, m, "mos_tt", 27, [f0]))
        op, n1, ac = raw("op1"), raw("n1"), raw("ac1")
        idm = abs(rval(op, "vdd:flow(br)")) * 1e3
        on = float(np.real(np.asarray(n1["onoise"]).ravel()[0]))
        gp = float(np.real(np.asarray(n1["gain"]).ravel()[0]))
        nf = nf_from_noise(on, gp, 300.15)
        av = db20(cval(ac, "rf_out", 0))
        cnf = chip_nf(nf, av)
        print(
            f"| {band} | {f0/1e6:.0f} | {idm:.3f} | {av:.2f} | {nf:.2f} | "
            f"{cnf:.2f} |"
        )
        sys.stdout.flush()
        chain[band] = dict(id=idm, av=av, nf=nf, cnf=cnf, match=m, f0=f0)
    print()

    # --- Attenuator retune ---
    print("## Gain steps into mixer Ron load @ 146 MHz tt/27 [SCH]\n")
    m146 = matches[("vhf", 146e6)]
    rs6, rs12, rs24, deltas, err = tune_attenuator(m146)
    print(f"Selected rs6={rs6} rs12={rs12} rs24={rs24} (errΣ={err:.2f} dB)\n")
    print("| Code | Δ | target |")
    print("|---:|---:|---:|")
    step_ok = True
    for att in (0, 6, 12, 24):
        d = deltas[att]
        if abs(d - ATT_TARGET[att]) > 1.5 and att != 0:
            step_ok = False
        print(f"| −{att} | {d:.2f} | {ATT_TARGET[att]:.1f} |")
    print(f"Steps ±1.5 dB: {'PASS' if step_ok else 'MISS'}\n")
    sys.stdout.flush()

    # Sync build_lna.py constants
    bl = open(os.path.join(HERE, "build_lna.py")).read()
    bl = re.sub(r'RS6 = "[^"]+"', f'RS6 = "{rs6:g}"', bl)
    bl = re.sub(r'RS12 = "[^"]+"', f'RS12 = "{rs12:g}"', bl)
    bl = re.sub(r'RS24 = "[^"]+"', f'RS24 = "{rs24:g}"', bl)
    open(os.path.join(HERE, "build_lna.py"), "w").write(bl)

    # --- IIP3 ---
    print("## IIP3 transient (LNA into mixer Ron) tt/27 [SCH]\n")
    print("| Band | f1/f2 | Pin | IIP3 |")
    print("|---|---|---:|---:|")
    iip3_ok = True
    for band, f0 in (("vhf", 146e6), ("uhf", 435e6)):
        m = matches[(band, f0)]
        f1, f2 = f0, f0 + 1e6
        amp = 0.0316
        tstep = 1.0 / (f2 * 16)
        text = (
            header("mos_tt", band, mix=False)
            + bias_lna(VDD, 0.95, 0.0, 0.0)
            + f"""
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
rmix (rf_out if_i) resistor r=50
rtia (if_i 0) resistor r=2k
control
  abort always
  options temp=27 reltol=1e-3 rawfile="binary" strictsave=1
  save v(rf_out)
  analysis tr1 tran stop=20e-6 step={tstep}
endc
"""
        )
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

    # --- HR3 mixer-only MC ---
    print("## VHF HR3 mixer-only, LO phase MC (σ from 0.983° mean+3σ) [SCH]\n")
    print("| Sample | Δφ_rms ° | HR3 dB |")
    print("|---:|---:|---:|")
    f_lo = 146e6
    f_if = 2e6
    amp_rf = 0.05
    rng = np.random.default_rng(42)
    hr3_vals = []
    n_mc = 7
    for s in range(n_mc):
        dphi = list(rng.normal(0.0, PHI_SIGMA_DEG, size=8))
        try:
            run_vacask(
                "hr3w",
                deck_hr3_mix(f_lo, f_lo + f_if, f_if, amp_rf, dphi),
            )
            aw = if_tone_amp(f_if)
        except Exception:
            aw = None
        try:
            run_vacask(
                "hr3u",
                deck_hr3_mix(f_lo, 3 * f_lo + f_if, f_if, amp_rf, dphi),
            )
            au = if_tone_amp(f_if)
        except Exception:
            au = None
        if aw is None or au is None or au < 1e-18:
            hr3 = float("nan")
        else:
            hr3 = 20 * math.log10(aw / au)
        hr3_vals.append(hr3)
        hr3_s = f"{hr3:.1f}" if hr3 == hr3 else "FAIL"
        print(f"| {s} | {float(np.std(dphi)):.3f} | {hr3_s} |")
        sys.stdout.flush()
    hr3_ok = [h for h in hr3_vals if h == h]
    if hr3_ok:
        print(
            f"\nHR3 MC: min {min(hr3_ok):.1f} / median {float(np.median(hr3_ok)):.1f} / "
            f"mean {float(np.mean(hr3_ok)):.1f} dB vs ≥ {HR3_LIM} "
            f"→ {'PASS' if min(hr3_ok) >= HR3_LIM else 'MISS'}\n"
        )
    else:
        print("\nHR3 MC: no valid samples\n")
    sys.stdout.flush()

    # --- Current corners ---
    print("## Current corners — LNA + mixer drivers (LO alt DC) [SCH]\n")
    print("| Corner | T | Band | Id_tot |")
    print("|---|---:|---|---:|")
    max_id = (0.0, "")
    for cname, msec, vdd, temp in CORNERS:
        for band, f0 in (("vhf", 146e6), ("uhf", 435e6)):
            nlo = 8 if band == "vhf" else 4
            lo_ports = " ".join(f"lo{i}" for i in range(nlo))
            lo_dc = "\n".join(
                f"lo{i} (lo{i} 0) vsource dc={1.2 if i % 2 == 0 else 0.0}"
                for i in range(nlo)
            )
            text = (
                header(msec, band)
                + f"""
vdd (vr_ana2 0) vsource dc={vdd}
i_ref_src (vr_ana2 iref) isource dc={IREF}
vc (vcas 0) vsource dc=0.95
vg0 (g0 0) vsource dc=0
vg1 (g1 0) vsource dc=0
"""
                + lo_dc
                + f"""
xlna (rf_in rf_out vr_ana2 iref vcas g0 g1) rx_lna
rfin_dc (rf_in 0) resistor r=1Meg
xmix (rf_out {mix_ports(band)}) rx_mixer_{band}
control
  abort always
  options temp={temp} reltol=1e-6 rawfile="binary" strictsave=1
  save i(vdd)
  analysis op1 op
endc
"""
            )
            try:
                run_vacask(f"id_{cname}_{temp}_{band}", text)
                idm = abs(rval(raw("op1"), "vdd:flow(br)")) * 1e3
            except Exception:
                idm = float("nan")
            print(f"| {cname} | {temp} | {band} | {idm:.3f} |")
            if idm == idm and idm > max_id[0]:
                max_id = (idm, f"{cname}/{temp}/{band}")
        sys.stdout.flush()
    print()

    # --- Gate ---
    print("## Gate [SCH]\n")
    print("| Check | Limit | Result |")
    print("|---|---|---|")
    print(
        f"| Coverage windows | ≥{WIN_VHF_MHZ:.0f}/{WIN_UHF_MHZ:.0f} MHz | "
        f"{'PASS' if cov_ok else 'MISS'} |"
    )
    print(
        f"| Chip NF @ amateur ctr | ≤ {CHIP_NF_LIM} dB | "
        f"VHF {chain['vhf']['cnf']:.2f} / UHF {chain['uhf']['cnf']:.2f} → "
        f"{'PASS' if chain['vhf']['cnf'] <= CHIP_NF_LIM and chain['uhf']['cnf'] <= CHIP_NF_LIM else 'MISS'} |"
    )
    print(f"| Gain steps ±1.5 dB | 0/−6/−12/−24 | {'PASS' if step_ok else 'MISS'} |")
    print(f"| IIP3 | ≥ {IIP3_LIM} dBm | {'PASS' if iip3_ok else 'MISS'} |")
    if hr3_ok:
        print(
            f"| HR3 MC min | ≥ {HR3_LIM} dB | {min(hr3_ok):.1f} → "
            f"{'PASS' if min(hr3_ok) >= HR3_LIM else 'MISS'} |"
        )
    else:
        print(f"| HR3 MC min | ≥ {HR3_LIM} dB | FAIL |")
    print(
        f"| Id LNA+mix drivers | D26 / LNA≤{ID_LNA_MAX} | "
        f"max {max_id[0]:.3f} ({max_id[1]}) |"
    )

    # Match table for report
    print("\n## Match values used [SCH]\n")
    print("| Centre | L1 | C1 | L2 | C2 | Q |")
    print("|---:|---:|---:|---:|---:|---:|")
    for (band, f0), m in sorted(matches.items(), key=lambda x: x[0][1]):
        print(
            f"| {f0/1e6:.0f} | {m['L1']*1e9:.2f}n | {m['C1']*1e12:.2f}p | "
            f"{m['L2']*1e9:.2f}n | {m['C2']*1e12:.2f}p | {m['Q']:.0f} |"
        )

    if not cov_ok:
        print("\nRESULT: coverage rule MISS on at least one centre — see table.\n")
        return 2
    print("\nRESULT: coverage rule met; see open gates in table.\n")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)
    sys.exit(main())
