#!/usr/bin/env python3
"""P3.1c — LNA full-band: lower Qin, active load, attenuator, corners.

Run inside hpretl/iic-osic-tools:2026.10 from analog/rx/sch:
  python3 -u build_lna.py
  python3 -u run_p31c_lna.py | tee out/summary_p31c_lna.txt

Gates (D30 / rx-topology §1): full-band S11 < −10 dB, NF ≤ 2.5 dB,
S21 ≈ 18–22 dB, IIP3 ≥ −20 dBm, Id ≤ 4.5 mA, steps 0/−6/−12/−24,
all corners −40/27/85. If full-band S11+NF fail → option B and stop.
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
INC = os.path.join(HERE, "netlists", "rx_lna_core.inc")
os.makedirs(OUT, exist_ok=True)

K = 1.380649e-23
RS = 50.0
VDD = 1.20
ID_MAX_MA = 4.5
ID_TGT_MA = 3.0  # LNA core; SF buffer adds ~1 mA → total ≤ 4.5
NF_LNA = 2.5
S11_LIM = -10.0
IIP3_LIM = -20.0
S21_LO, S21_HI = 18.0, 22.0
# Mixer / TIA NF contributions for chip-NF estimate [HAND] from §3.5.
# Friis: F_chip = F_lna + (F_rest − 1)/G_lna; F_rest≈F_mix·F_tia ≈ 3.5 dB chain
# with LNA 2.2 → remainder ≈ 2.0 dB if G_lna large. Use NF_rest = 8 dB @ input
# of mixer (lossy passive) as conservative [HAND].
NF_REST_DB = 8.0

MIRROR = 17.1
IREF = ID_TGT_MA * 1e-3 / MIRROR

BANDS = {
    "vhf": {"f0": 152.5e6, "edges": (130e6, 152.5e6, 175e6),
            "span": np.linspace(130e6, 175e6, 7)},
    "uhf": {"f0": 440e6, "edges": (400e6, 440e6, 480e6),
            "span": np.linspace(400e6, 480e6, 7)},
}

# Lower-Q board Lg for bandwidth (ferrite / lossy wirewound) [DS-class].
LG_PARTS = {
    "vhf": {"L": 100e-9, "Q": 12.0, "fQ": 150e6, "pn": "ferrite/lossy ~100 nH Q≈12"},
    "uhf": {"L": 22e-9, "Q": 15.0, "fQ": 440e6, "pn": "ferrite/lossy ~22 nH Q≈15"},
}

MATCH = {
    "vhf": {"Lg": 100e-9, "Cp": 12e-12, "Q": 12.0},
    "uhf": {"Lg": 22e-9, "Cp": 4.7e-12, "Q": 15.0},
}

CORNERS = [
    ("tt", "mos_tt", 1.20, 27),
    ("tt", "mos_tt", 1.20, -40),
    ("tt", "mos_tt", 1.20, 85),
    ("ss", "mos_ss", 1.08, 27),
    ("ss", "mos_ss", 1.08, -40),
    ("ss", "mos_ss", 1.08, 85),
    ("ff", "mos_ff", 1.32, 27),
    ("ff", "mos_ff", 1.32, -40),
    ("ff", "mos_ff", 1.32, 85),
]

GAIN_CODES = {
    0: (0.0, 0.0),
    6: (0.0, 1.2),
    12: (1.2, 0.0),
    24: (1.2, 1.2),
}

ATT_TARGET = {0: 0.0, 6: -6.0, 12: -12.0, 24: -24.0}


def run_vacask(name: str, text: str) -> None:
    path = os.path.join(OUT, name + ".sim")
    open(path, "w").write(text)
    log = os.path.join(OUT, name + ".log")
    with open(log, "w") as fh:
        r = subprocess.run(
            ["vacask", name + ".sim"],
            cwd=OUT,
            stdout=fh,
            stderr=subprocess.STDOUT,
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


def chip_nf(nf_lna_db: float, s21_db: float) -> float:
    """Friis with NF_rest at LNA output [HAND]."""
    f_lna = 10 ** (nf_lna_db / 10.0)
    f_rest = 10 ** (NF_REST_DB / 10.0)
    g = 10 ** (s21_db / 10.0)
    return db10(f_lna + (f_rest - 1.0) / max(g, 1e-6))


def rg_of(lg: float, q: float, f0: float) -> float:
    return 2.0 * math.pi * f0 * lg / q


def patch_inc(**kwargs) -> None:
    """Patch numeric device values in rx_lna_core.inc."""
    text = open(INC).read()
    for key, val in kwargs.items():
        if key == "ls":
            text = re.sub(r"ls \(src 0\) inductor l=[^\n]+",
                          f"ls (src 0) inductor l={val}", text)
        elif key == "cex":
            text = re.sub(r"cex \(gate src\) capacitor c=[^\n]+",
                          f"cex (gate src) capacitor c={val}", text)
        elif key == "rpar":
            text = re.sub(r"rpar \(vr_ana2 drain\) resistor r=[^\n]+",
                          f"rpar (vr_ana2 drain) resistor r={val}", text)
        elif key in ("rs6", "rs12", "rs24"):
            text = re.sub(
                rf"{key} \([^)]+\) resistor r=[^\n]+",
                lambda m, v=val: re.sub(r"r=[^\n]+", f"r={v}", m.group(0)),
                text,
                count=1,
            )
        elif key == "cout":
            text = re.sub(
                r"cout \(drain buf_g\) capacitor c=[^\n]+",
                f"cout (drain buf_g) capacitor c={val}",
                text,
            )
    open(INC, "w").write(text)


def header(mos_sec: str) -> str:
    return f"""parameters title="P3.1c rx_lna"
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
include "{INC}"
"""


def bias_sources(vdd: float, vcas: float, g1: float, g0: float) -> str:
    return f"""
vdd (vr_ana2 0) vsource dc={vdd}
i_ref_src (vr_ana2 iref) isource dc={IREF}
vc (vcas 0) vsource dc={vcas}
vg0 (g0 0) vsource dc={g0}
vg1 (g1 0) vsource dc={g1}
"""


def match_block(band: str) -> str:
    m = MATCH[band]
    f0 = BANDS[band]["f0"]
    rg = rg_of(m["Lg"], m["Q"], f0)
    return f"""
vin (n_src 0) vsource dc=0 mag=1
rser (n_src n_match) resistor r={RS}
lg (n_match n_lg) inductor l={m['Lg']}
rg (n_lg rf_in) resistor r={rg:.6g} noisy=1
cp (rf_in 0) capacitor c={m['Cp']}
"""


def deck_op(vdd, vcas, mos_sec, temp, g1=0.0, g0=0.0) -> str:
    return (
        header(mos_sec)
        + bias_sources(vdd, vcas, g1, g0)
        + f"""
xlna (rf_in rf_out vr_ana2 iref vcas g0 g1) rx_lna
rfin_dc (rf_in 0) resistor r=1Meg
rl (rf_out 0) resistor r={RS}
control
  abort always
  options temp={temp} reltol=1e-6 rawfile="binary" strictsave=1
  save v(vr_ana2) v(iref) v(vcas) v(rf_out) i(vdd)
  analysis op1 op
endc
"""
    )


def deck_rf(band, vdd, vcas, mos_sec, temp, freqs, g1=0.0, g0=0.0) -> str:
    fvals = ",".join(f"{f:.6e}" for f in freqs)
    return (
        header(mos_sec)
        + bias_sources(vdd, vcas, g1, g0)
        + match_block(band)
        + f"""
xlna (rf_in rf_out vr_ana2 iref vcas g0 g1) rx_lna
vload (n_p2 0) vsource dc=0
rser2 (n_p2 rf_out) resistor r={RS}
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


def deck_iip3_tran(band, vdd, vcas, mos_sec, temp, f1, f2, amp_v) -> str:
    m = MATCH[band]
    f0 = BANDS[band]["f0"]
    rg = rg_of(m["Lg"], m["Q"], f0)
    tstep = 1.0 / (f2 * 20.0)
    tstop = 40e-6
    return (
        header(mos_sec)
        + bias_sources(vdd, vcas, 0.0, 0.0)
        + f"""
vin1 (n_a 0) vsource type="sine" sinedc=0 ampl={amp_v} freq={f1:.6e}
vin2 (n_src n_a) vsource type="sine" sinedc=0 ampl={amp_v} freq={f2:.6e}
rser (n_src n_match) resistor r={RS}
lg (n_match n_lg) inductor l={m['Lg']}
rg (n_lg rf_in) resistor r={rg:.6g}
cp (rf_in 0) capacitor c={m['Cp']}
xlna (rf_in rf_out vr_ana2 iref vcas g0 g1) rx_lna
rl (rf_out 0) resistor r={RS}
control
  abort always
  options temp={temp} reltol=1e-3 rawfile="binary" strictsave=1
  save v(rf_out)
  analysis tr1 tran stop={tstop} step={tstep}
endc
"""
    )


def pick_vcas() -> float:
    return 0.85  # cascode gate with PMOS load (drain ~0.9 V tt)


def id_ma_from_op() -> float:
    op = raw("op1")
    return abs(rval(op, "vdd:flow(br)")) * 1e3


def band_metrics(band: str, vdd, vcas, mos_sec, temp) -> dict:
    freqs = list(BANDS[band]["edges"])
    run_vacask(
        f"bm_{band}_{mos_sec}_{temp}",
        deck_rf(band, vdd, vcas, mos_sec, temp, freqs),
    )
    sp, n1, op = raw("sp1"), raw("n1"), raw("op1")
    fac = np.real(np.asarray(sp["frequency"])).ravel()
    idm = abs(rval(op, "vdd:flow(br)")) * 1e3
    s11s, s21s, nfs = [], [], []
    for f in freqs:
        i = int(np.argmin(np.abs(fac - f)))
        s11s.append(db20(cval(sp, "s(1,1)", i)))
        s21s.append(db20(cval(sp, "s(2,1)", i)))
        onoise = float(np.real(np.asarray(n1["onoise"]).ravel()[i]))
        gp = float(np.real(np.asarray(n1["gain"]).ravel()[i]))
        nfs.append(nf_from_noise(onoise, gp, temp + 273.15))
    return dict(
        id=idm,
        s11_min=min(s11s),  # most negative = best; we need worst (max)
        s11_worst=max(s11s),
        s21_ctr=s21s[1],
        nf_worst=max(nfs),
        s11s=s11s,
        s21s=s21s,
        nfs=nfs,
        freqs=freqs,
    )


def score_fullband(s11_worst, nf_worst, s21) -> float:
    return (
        (300.0 if s11_worst <= S11_LIM else 0.0)
        + (150.0 if nf_worst <= NF_LNA else 0.0)
        + (50.0 if S21_LO <= s21 <= S21_HI else max(0.0, 30.0 - abs(s21 - 20.0)))
        + s21
        + 5.0 * min(0.0, s11_worst + 10)
        - 15.0 * max(0.0, nf_worst - NF_LNA)
    )


def tune_core_and_match(vcas: float) -> None:
    """Sweep Cex/Ls (Qin) and board Lg/Cp for full-band S11+NF both bands."""
    print("## Core Qin + board match (full-band edges) tt/27 [SCH]\n")
    print("| Ls | Cex | Rpar | VHF worstS11/NF/S21 | UHF worstS11/NF/S21 | ok |")
    print("|---:|---:|---:|---|---|---|")
    best = None
    # Coarse grid aimed at full-band S11 (lower Qin via Cex + lower-Q Lg).
    for ls in (3.3e-9, 4.7e-9, 5.6e-9, 6.8e-9):
        for cex in (3.3e-12, 4.7e-12, 6.8e-12, 10e-12):
            for rpar in ("1.5k", "2.2k", "3.3k"):
                patch_inc(ls=f"{ls}", cex=f"{cex}", rpar=rpar)
                band_best = {}
                for band in ("vhf", "uhf"):
                    q = LG_PARTS[band]["Q"]
                    if band == "vhf":
                        grid = [
                            (lg, cp)
                            for lg in (47e-9, 68e-9, 100e-9, 150e-9)
                            for cp in (8e-12, 12e-12, 18e-12, 27e-12)
                        ]
                    else:
                        grid = [
                            (lg, cp)
                            for lg in (10e-9, 15e-9, 22e-9, 33e-9)
                            for cp in (2.2e-12, 4.7e-12, 8e-12, 12e-12)
                        ]
                    local = None
                    for lg, cp in grid:
                        MATCH[band] = {"Lg": lg, "Cp": cp, "Q": q}
                        try:
                            m = band_metrics(band, VDD, vcas, "mos_tt", 27)
                        except Exception:
                            continue
                        sc = score_fullband(m["s11_worst"], m["nf_worst"], m["s21_ctr"])
                        if local is None or sc > local[0]:
                            local = (sc, dict(MATCH[band]), m)
                    band_best[band] = local
                if not band_best["vhf"] or not band_best["uhf"]:
                    continue
                v, u = band_best["vhf"], band_best["uhf"]
                ok = (
                    v[2]["s11_worst"] <= S11_LIM
                    and u[2]["s11_worst"] <= S11_LIM
                    and v[2]["nf_worst"] <= NF_LNA
                    and u[2]["nf_worst"] <= NF_LNA
                )
                joint = v[0] + u[0] + (500.0 if ok else 0.0)
                print(
                    f"| {ls*1e9:.1f}n | {cex*1e12:.1f}p | {rpar} | "
                    f"{v[2]['s11_worst']:.1f}/{v[2]['nf_worst']:.2f}/{v[2]['s21_ctr']:.1f} | "
                    f"{u[2]['s11_worst']:.1f}/{u[2]['nf_worst']:.2f}/{u[2]['s21_ctr']:.1f} | "
                    f"{'YES' if ok else 'no'} |",
                    flush=True,
                )
                if best is None or joint > best[0]:
                    best = (joint, ls, cex, rpar, v, u, ok)
    if best is None:
        print("No viable core/match point.\n")
        return False
    _, ls, cex, rpar, v, u, ok = best
    patch_inc(ls=f"{ls}", cex=f"{cex}", rpar=rpar)
    MATCH["vhf"] = v[1]
    MATCH["uhf"] = u[1]
    print(
        f"\nSelected: Ls={ls*1e9:.1f}n Cex={cex*1e12:.1f}p Rpar={rpar}; "
        f"VHF Lg={MATCH['vhf']['Lg']*1e9:.0f}n Cp={MATCH['vhf']['Cp']*1e12:.2g}p; "
        f"UHF Lg={MATCH['uhf']['Lg']*1e9:.0f}n Cp={MATCH['uhf']['Cp']*1e12:.2g}p; "
        f"fullband={'PASS' if ok else 'MISS'}\n"
    )
    return ok


def tune_attenuator(vcas: float) -> None:
    """Retune series Rs for 0/−6/−12/−24 at VHF centre."""
    print("## Attenuator retune @ VHF 152.5 MHz tt/27 [SCH]\n")
    best = None
    for rs6 in (25, 33, 40, 50, 68):
        for rs12 in (80, 100, 120, 150, 180):
            for rs24 in (470, 560, 680, 820, 1000):
                patch_inc(rs6=str(rs6), rs12=str(rs12), rs24=str(rs24))
                deltas = {}
                s0 = None
                ok_steps = True
                for att, (g1, g0) in GAIN_CODES.items():
                    try:
                        run_vacask(
                            f"att_{att}",
                            deck_rf("vhf", VDD, vcas, "mos_tt", 27, [152.5e6],
                                    g1=g1, g0=g0),
                        )
                        s21 = db20(cval(raw("sp1"), "s(2,1)", 0))
                    except Exception:
                        ok_steps = False
                        break
                    if s0 is None:
                        s0 = s21
                    d = s21 - s0
                    deltas[att] = d
                    if abs(d - ATT_TARGET[att]) > 1.5 and att != 0:
                        ok_steps = False
                if s0 is None:
                    continue
                err = sum((deltas[a] - ATT_TARGET[a]) ** 2 for a in deltas)
                if best is None or err < best[0]:
                    best = (err, rs6, rs12, rs24, dict(deltas), ok_steps)
    if best:
        _, rs6, rs12, rs24, deltas, ok_steps = best
        patch_inc(rs6=str(rs6), rs12=str(rs12), rs24=str(rs24))
        print(f"Selected rs6={rs6} rs12={rs12} rs24={rs24}")
        print("| Code | ΔS21 | target |")
        print("|---:|---:|---:|")
        for a in (0, 6, 12, 24):
            print(f"| −{a} | {deltas[a]:.2f} | {ATT_TARGET[a]:.1f} |")
        print(f"Within ±1.5 dB: {'YES' if ok_steps else 'no'}\n")
        return ok_steps
    print("Attenuator tune failed.\n")
    return False


def iip3_from_tran(f1: float, f2: float, amp_v: float) -> float | None:
    try:
        tr = raw("tr1")
    except Exception:
        return None
    names = getattr(tr, "names", [])
    tkey = "time" if "time" in names else names[0]
    vkey = "rf_out" if "rf_out" in names else None
    if vkey is None:
        for k in names:
            if "rf_out" in k:
                vkey = k
                break
    if vkey is None:
        return None
    t = np.real(np.asarray(tr[tkey])).ravel()
    v = np.real(np.asarray(tr[vkey])).ravel()
    if len(t) < 512:
        return None
    t0 = t[-1] - 10e-6
    m = t >= t0
    tt, vv = t[m], v[m]
    if len(tt) < 512:
        return None
    dt = float(np.median(np.diff(tt)))
    if dt <= 0:
        return None
    n = 1 << int(math.floor(math.log2(len(tt))))
    tu = np.linspace(tt[0], tt[0] + (n - 1) * dt, n)
    vu = np.interp(tu, tt, vv)
    spec = np.fft.rfft(vu * np.hanning(n))
    freqs = np.fft.rfftfreq(n, dt)
    f_im3 = 2 * f1 - f2

    def peak(f: float) -> float:
        i = int(np.argmin(np.abs(freqs - f)))
        lo, hi = max(0, i - 3), min(len(spec), i + 4)
        return float(np.max(np.abs(spec[lo:hi])))

    a1 = 0.5 * (peak(f1) + peak(f2))
    a3 = peak(f_im3)
    if a1 < 1e-12 or a3 < 1e-18:
        return None
    pav_dbm = 10 * math.log10(max(amp_v ** 2 / (8 * RS), 1e-30) / 1e-3)
    return pav_dbm + 0.5 * (20 * math.log10(a1 / a3))


def option_b_compare(vcas: float) -> None:
    print("\n## Option B — resistive shunt-feedback CS [SCH]\n")
    print("Common-source + Rf; no Ls/Cex. Same Id≈3.5 mA. Full-band edges.\n")
    print("| Band | Id | S21 ctr | worst S11 | worst NF | gate |")
    print("|---|---:|---:|---:|---:|---|")
    for band in ("vhf", "uhf"):
        q = LG_PARTS[band]["Q"]
        f0 = BANDS[band]["f0"]
        edges = BANDS[band]["edges"]
        best = None
        for lg, cp, rf, rd in (
            [
                (68e-9, 12e-12, 600, 400),
                (82e-9, 8e-12, 800, 500),
                (100e-9, 5e-12, 1000, 600),
                (47e-9, 18e-12, 500, 350),
            ]
            if band == "vhf"
            else [
                (15e-9, 4.7e-12, 600, 400),
                (22e-9, 3.3e-12, 800, 500),
                (27e-9, 2.2e-12, 1000, 600),
                (12e-9, 6.8e-12, 500, 350),
            ]
        ):
            rg = rg_of(lg, q, f0)
            fvals = ",".join(f"{f:.6e}" for f in edges)
            text = f"""parameters title="P3.1c option B"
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
ground 0
vdd (vr_ana2 0) vsource dc={VDD}
i_ref_src (vr_ana2 iref) isource dc={IREF}
mref (vbias vbias 0 0) sg13_lv_nmos w=5u l=0.13u ng=1
r_iref_tie (iref vbias) resistor r=1
rbias (vbias gate) resistor r=5k
vin (n_src 0) vsource dc=0 mag=1
rser (n_src n_match) resistor r={RS}
lg (n_match n_lg) inductor l={lg}
rg (n_lg rf_in) resistor r={rg:.6g} noisy=1
cp (rf_in 0) capacitor c={cp}
cg (rf_in gate) capacitor c=20p
ms (drain gate 0 0) sg13_lv_nmos w=100u l=0.13u ng=20
rd (vr_ana2 drain) resistor r={rd}
rf (drain gate) resistor r={rf}
cgout (drain rf_out) capacitor c=8p
rout (rf_out 0) resistor r=10k
vload (n_p2 0) vsource dc=0
rser2 (n_p2 rf_out) resistor r={RS}
control
  abort always
  options temp=27 reltol=1e-6 rawfile="binary" strictsave=1
  save v(rf_out) i(vdd)
  analysis op1 op
  analysis n1 noise in="vin" out=["rf_out"] values=[{fvals}]
  analysis sp1 acsp ports=["vin", "rser", "vload", "rser2"] values=[{fvals}]
endc
"""
            try:
                run_vacask(f"optB_{band}", text)
                sp, n1, op = raw("sp1"), raw("n1"), raw("op1")
                fac = np.real(np.asarray(sp["frequency"])).ravel()
                idm = abs(rval(op, "vdd:flow(br)")) * 1e3
                s11s, s21s, nfs = [], [], []
                for f in edges:
                    i = int(np.argmin(np.abs(fac - f)))
                    s11s.append(db20(cval(sp, "s(1,1)", i)))
                    s21s.append(db20(cval(sp, "s(2,1)", i)))
                    on = float(np.real(np.asarray(n1["onoise"]).ravel()[i]))
                    gp = float(np.real(np.asarray(n1["gain"]).ravel()[i]))
                    nfs.append(nf_from_noise(on, gp, 300.15))
                sc = score_fullband(max(s11s), max(nfs), s21s[1])
                if best is None or sc > best[0]:
                    best = (sc, idm, s21s[1], max(s11s), max(nfs))
            except Exception:
                continue
        if best is None:
            print(f"| {band} | FAIL | — | — | — | — |")
        else:
            ok = best[3] <= S11_LIM and best[4] <= NF_LNA
            print(
                f"| {band} | {best[1]:.3f} | {best[2]:.2f} | {best[3]:.2f} | "
                f"{best[4]:.2f} | {'PASS' if ok else 'MISS'} |"
            )


def main() -> int:
    if not os.path.isfile(INC):
        subprocess.check_call([sys.executable, "build_lna.py"], cwd=HERE)

    print("# P3.1c RX LNA — full-band, active load, attenuator [SCH]\n")
    print(f"Iref={IREF*1e6:.1f} µA → Id≈{ID_TGT_MA} mA (mirror ×{MIRROR}).")
    print("Board Lg: lower-Q parts for bandwidth [DS-class].\n")
    for b, p in LG_PARTS.items():
        print(f"  {b}: {p['pn']} @ {p['fQ']/1e6:.0f} MHz")
    print()

    vcas = pick_vcas()
    print("## Tracking bias OP tt/27 [SCH]\n")
    run_vacask("op_tt27", deck_op(VDD, vcas, "mos_tt", 27))
    id0 = id_ma_from_op()
    print(f"Id = {id0:.3f} mA (target {ID_TGT_MA}, max {ID_MAX_MA}); vcas={vcas}\n")

    full_ok = tune_core_and_match(vcas)
    att_ok = tune_attenuator(vcas)

    # Nominal full-band
    print("## Nominal tt/27 full-band max gain [SCH]\n")
    print("| Band | f | Id | S21 | S11 | NF | chipNF |")
    print("|---|---:|---:|---:|---:|---:|---:|")
    nom = {}
    both_ok = True
    for band, meta in BANDS.items():
        m = band_metrics(band, VDD, vcas, "mos_tt", 27)
        for f, s11, s21, nf in zip(m["freqs"], m["s11s"], m["s21s"], m["nfs"]):
            cnf = chip_nf(nf, s21)
            print(
                f"| {band} | {f/1e6:.1f} | {m['id']:.3f} | {s21:.2f} | "
                f"{s11:.2f} | {nf:.2f} | {cnf:.2f} |"
            )
        ok = m["s11_worst"] <= S11_LIM and m["nf_worst"] <= NF_LNA
        if not ok:
            both_ok = False
        nom[band] = m
        print(
            f"  → worst S11={m['s11_worst']:.2f} NF={m['nf_worst']:.2f} "
            f"S21ctr={m['s21_ctr']:.2f} [{'PASS' if ok else 'MISS'}]"
        )

    # Gain steps
    print("\n## On-chip gain steps @ VHF 152.5 MHz tt/27 [SCH]\n")
    print("| Code | S21 | Δ | target |")
    print("|---:|---:|---:|---:|")
    s0 = None
    step_ok = True
    for att, (g1, g0) in GAIN_CODES.items():
        run_vacask(
            f"gain_{att}",
            deck_rf("vhf", VDD, vcas, "mos_tt", 27, [152.5e6], g1=g1, g0=g0),
        )
        s21 = db20(cval(raw("sp1"), "s(2,1)", 0))
        if s0 is None:
            s0 = s21
        d = s21 - s0
        if abs(d - ATT_TARGET[att]) > 1.5 and att != 0:
            step_ok = False
        print(f"| −{att} | {s21:.2f} | {d:.2f} | {ATT_TARGET[att]:.1f} |")
    print(f"Steps within ±1.5 dB: {'PASS' if step_ok else 'MISS'}\n")

    # IIP3
    print("## IIP3 transient two-tone tt/27 [SCH]\n")
    print("| Band | f1/f2 | Pin/tone | IIP3 | vs ≥ −20 |")
    print("|---|---|---:|---:|---|")
    for band, meta in BANDS.items():
        f1, f2 = meta["f0"], meta["f0"] + 1e6
        iip3 = None
        pav = None
        for amp in (0.0316, 0.02, 0.01):
            pav = 10 * math.log10(max(amp ** 2 / (8 * RS), 1e-30) / 1e-3)
            try:
                run_vacask(
                    f"iip3_{band}",
                    deck_iip3_tran(band, VDD, vcas, "mos_tt", 27, f1, f2, amp),
                )
                iip3 = iip3_from_tran(f1, f2, amp)
                if iip3 is not None:
                    break
            except Exception as e:
                pav = str(e)[:50]
        if iip3 is None:
            print(f"| {band} | {f1/1e6:.1f}/{f2/1e6:.1f} | — | FAIL ({pav}) | — |")
        else:
            print(
                f"| {band} | {f1/1e6:.1f}/{f2/1e6:.1f} | {pav:.1f} | {iip3:.1f} | "
                f"{'PASS' if iip3 >= IIP3_LIM else 'MISS'} |"
            )

    # Corners × full-band edges
    print("\n## Corners × temps — full-band edges, max gain [SCH]\n")
    print("| Corner | T | VDD | Band | Id | S21ctr | worstS11 | worstNF |")
    print("|---|---:|---:|---|---:|---:|---:|---:|")
    max_id = (0.0, "")
    worst_s11 = (-999.0, "")
    worst_nf = (-1.0, "")
    corners_ok = True
    for cname, msec, vdd, temp in CORNERS:
        for band in ("vhf", "uhf"):
            try:
                m = band_metrics(band, vdd, vcas, msec, temp)
            except Exception as e:
                print(f"| {cname} | {temp} | {vdd} | {band} | FAIL | — | — | — |")
                print(f"  {str(e)[:100]}")
                corners_ok = False
                continue
            print(
                f"| {cname} | {temp} | {vdd:.2f} | {band} | {m['id']:.3f} | "
                f"{m['s21_ctr']:.2f} | {m['s11_worst']:.2f} | {m['nf_worst']:.2f} |"
            )
            if m["id"] > max_id[0]:
                max_id = (m["id"], f"{cname}/{temp}/{band}")
            if m["s11_worst"] > worst_s11[0]:
                worst_s11 = (m["s11_worst"], f"{cname}/{temp}/{band}")
            if m["nf_worst"] > worst_nf[0]:
                worst_nf = (m["nf_worst"], f"{cname}/{temp}/{band}")
            if m["s11_worst"] > S11_LIM or m["nf_worst"] > NF_LNA or m["id"] > ID_MAX_MA:
                corners_ok = False

    print("\n## Gate [SCH]\n")
    print("| Check | Limit | Result |")
    print("|---|---|---|")
    id_ok = max_id[0] <= ID_MAX_MA
    print(
        f"| Id all corners | ≤ {ID_MAX_MA} mA | "
        f"max {max_id[0]:.3f} ({max_id[1]}) → {'PASS' if id_ok else 'MISS'} |"
    )
    s_ok = both_ok and nom["vhf"]["s11_worst"] <= S11_LIM and nom["uhf"]["s11_worst"] <= S11_LIM
    print(
        f"| S11 full-band tt/27 | < {S11_LIM} dB | "
        f"VHF {nom['vhf']['s11_worst']:.2f} / UHF {nom['uhf']['s11_worst']:.2f}; "
        f"corner worst {worst_s11[0]:.2f} ({worst_s11[1]}) → "
        f"{'PASS' if s_ok and corners_ok else 'MISS'} |"
    )
    n_ok = both_ok and nom["vhf"]["nf_worst"] <= NF_LNA and nom["uhf"]["nf_worst"] <= NF_LNA
    print(
        f"| NF full-band tt/27 | ≤ {NF_LNA} dB | "
        f"VHF {nom['vhf']['nf_worst']:.2f} / UHF {nom['uhf']['nf_worst']:.2f}; "
        f"corner worst {worst_nf[0]:.2f} ({worst_nf[1]}) → "
        f"{'PASS' if n_ok and corners_ok else 'MISS'} |"
    )
    s21v, s21u = nom["vhf"]["s21_ctr"], nom["uhf"]["s21_ctr"]
    g_ok = S21_LO <= s21v <= S21_HI and S21_LO <= s21u <= S21_HI
    print(
        f"| S21 tt/27 centre | {S21_LO}–{S21_HI} dB | "
        f"VHF {s21v:.2f} / UHF {s21u:.2f} → {'PASS' if g_ok else 'MISS'} |"
    )
    print(f"| Gain steps ±1.5 dB | 0/−6/−12/−24 | {'PASS' if step_ok else 'MISS'} |")
    cnf_v = chip_nf(nom["vhf"]["nfs"][1], s21v)
    cnf_u = chip_nf(nom["uhf"]["nfs"][1], s21u)
    print(
        f"| Chip NF est. [HAND] | ≤ 4 dB | "
        f"VHF {cnf_v:.2f} / UHF {cnf_u:.2f} "
        f"(NF_rest={NF_REST_DB} dB) → "
        f"{'PASS' if cnf_v <= 4 and cnf_u <= 4 else 'MISS'} |"
    )

    if not (both_ok and full_ok):
        print(
            "\nRESULT: full-band S11 < −10 dB with NF ≤ 2.5 dB **not** met "
            "→ D30 option B comparison; owner decision.\n"
        )
        option_b_compare(vcas)
        return 2

    if not (corners_ok and g_ok and step_ok and id_ok):
        print(
            "\nRESULT: centre/edge tt/27 S11+NF met, but corners / S21 / steps "
            "still open — see gate table. Option B not required by S11+NF rule.\n"
        )
        return 1

    print("\nRESULT: full-band S11/NF and other gates met [SCH].")
    return 0


if __name__ == "__main__":
    sys.exit(main())
