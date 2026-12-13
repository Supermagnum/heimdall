#!/usr/bin/env python3
"""P3.1b — LNA match: Cex, real Lg Q, tracking bias, on-chip gain, IIP3.

Run inside hpretl/iic-osic-tools:2026.10 from analog/rx/sch:
  python3 -u build_lna.py
  python3 -u run_p31b_lna.py | tee out/summary_p31b_lna.txt

If S11 < −10 dB with NF ≤ 2.5 dB is not met on both bands, runs option B
(shunt-feedback) comparison and stops (D30 back to owner).
"""
from __future__ import annotations

import math
import os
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
ID_TGT_MA = 3.5
NF_LNA = 2.5
S11_LIM = -10.0
IIP3_LIM = -20.0
# Mirror: Ms/Mref W ratio ≈ 20; measured ≈ 17 at tt/27 (vacask ng scaling).
MIRROR = 17.1
IREF = ID_TGT_MA * 1e-3 / MIRROR  # ≈ 205 µA → Id ≈ 3.5 mA

BANDS = {
    "vhf": {"f0": 152.5e6, "edges": (130e6, 152.5e6, 175e6)},
    "uhf": {"f0": 440e6, "edges": (400e6, 440e6, 480e6)},
}

# Off-chip Lg: Murata-class wirewound 0402/0603 Q at band centre [DS].
# Q held from nearest catalog part; L itself is match-tuned below.
LG_PARTS = {
    "vhf": {"L": 330e-9, "Q": 30.0, "fQ": 150e6, "pn": "LQW18 ~330 nH wirewound Q≈30"},
    "uhf": {"L": 68e-9, "Q": 40.0, "fQ": 440e6, "pn": "LQW15 ~68 nH wirewound Q≈40"},
}

MATCH = {
    "vhf": {"Lg": 220e-9, "Cp": 3.3e-12, "Q": 30.0},
    "uhf": {"Lg": 39e-9, "Cp": 1.5e-12, "Q": 40.0},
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
    0: (0.0, 0.0),    # g1 g0
    6: (0.0, 1.2),
    12: (1.2, 0.0),
    24: (1.2, 1.2),
}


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


def rg_of(lg: float, q: float, f0: float) -> float:
    """Series loss of board Lg at f0: R = ωL/Q [DS]."""
    return 2.0 * math.pi * f0 * lg / q


def header(mos_sec: str) -> str:
    return f"""parameters title="P3.1b rx_lna"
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
    # vin -- rser -- n_match -- Lg -- n_lg -- Rg -- rf_in; Cp at rf_in.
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
    """Two-tone transient (type=sine); post-process FFT for IM3."""
    m = MATCH[band]
    f0 = BANDS[band]["f0"]
    rg = rg_of(m["Lg"], m["Q"], f0)
    # ~40 µs @ ~20 pts/period of f2; FFT on last 10 µs.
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


def deck_iip3_hb(band, vdd, vcas, mos_sec, temp, f1, f2, amp_v) -> str:
    """Two-tone HB for IM3 (preferred when it converges)."""
    m = MATCH[band]
    f0 = BANDS[band]["f0"]
    rg = rg_of(m["Lg"], m["Q"], f0)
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
  options temp={temp} reltol=1e-4 rawfile="binary" strictsave=1
  save v(rf_out)
  analysis hb1 hb freq=[{f1:.6e}, {f2:.6e}] nharm=[5, 5] immax=3 truncate="hybrid"
endc
"""
    )


def iip3_from_hb(f1: float, f2: float, amp_v: float) -> float | None:
    try:
        hb = raw("hb1")
    except Exception:
        return None
    freqs = np.real(np.asarray(hb["frequency"]).ravel())
    v = np.asarray(hb["rf_out"]).ravel()
    f_im3 = 2 * f1 - f2

    def tone(f: float) -> float:
        i = int(np.argmin(np.abs(freqs - f)))
        if abs(freqs[i] - f) > 1e3:
            return 0.0
        return float(abs(v[i]))

    a1 = 0.5 * (tone(f1) + tone(f2))
    a3 = tone(f_im3)
    if a1 < 1e-12 or a3 < 1e-18:
        return None
    pav_dbm = 10 * math.log10(max(amp_v ** 2 / (8 * RS), 1e-30) / 1e-3)
    delta = 20 * math.log10(a1 / a3)
    return pav_dbm + 0.5 * delta


def pick_vcas() -> float:
    return 0.95


def id_ma_from_op() -> float:
    op = raw("op1")
    return abs(rval(op, "vdd:flow(br)")) * 1e3


def tune_match(vcas: float) -> None:
    print("## Match tune tt/27 with real Lg Q [SCH]\n")
    print("| Band | Lg | Cp | Q | Rg (Ω) | S21 | S11 | note |")
    print("|---|---:|---:|---:|---:|---:|---:|---|")
    for band, lg_list, cp_list in (
        ("vhf", [150e-9, 180e-9, 220e-9, 270e-9, 330e-9, 390e-9],
         [1e-12, 2e-12, 3.3e-12, 5e-12, 8e-12, 12e-12]),
        ("uhf", [22e-9, 27e-9, 33e-9, 39e-9, 47e-9, 56e-9, 68e-9],
         [0.5e-12, 1e-12, 1.5e-12, 2.2e-12, 3.3e-12, 4.7e-12]),
    ):
        q = LG_PARTS[band]["Q"]
        best = None
        f0 = BANDS[band]["f0"]
        for lg in lg_list:
            for cp in cp_list:
                MATCH[band] = {"Lg": lg, "Cp": cp, "Q": q}
                try:
                    run_vacask(
                        f"mtune_{band}",
                        deck_rf(band, VDD, vcas, "mos_tt", 27, [f0]),
                    )
                except Exception:
                    continue
                sp = raw("sp1")
                n1 = raw("n1")
                s11 = db20(cval(sp, "s(1,1)", 0))
                s21 = db20(cval(sp, "s(2,1)", 0))
                onoise = float(np.real(np.asarray(n1["onoise"]).ravel()[0]))
                gp = float(np.real(np.asarray(n1["gain"]).ravel()[0]))
                nf = nf_from_noise(onoise, gp, 300.15)
                # Prefer S11+NF gates, then S21, then deeper S11.
                score = (
                    (200.0 if s11 <= S11_LIM else 0.0)
                    + (100.0 if nf <= NF_LNA else 0.0)
                    + s21
                    + 3.0 * min(0.0, s11 + 10)
                    - 10.0 * max(0.0, nf - NF_LNA)
                )
                if best is None or score > best[0]:
                    best = (score, dict(MATCH[band]), s11, s21, nf)
        if best:
            MATCH[band] = best[1]
            rg = rg_of(MATCH[band]["Lg"], MATCH[band]["Q"], f0)
            print(
                f"| {band} | {MATCH[band]['Lg']*1e9:.0f}n | "
                f"{MATCH[band]['Cp']*1e12:.2g}p | {MATCH[band]['Q']:.0f} | "
                f"{rg:.2f} | {best[3]:.2f} | {best[2]:.2f} | NF={best[4]:.2f} |"
            )
    print()


def iip3_from_tran(f1: float, f2: float, amp_v: float) -> float | None:
    try:
        tr = raw("tr1")
    except Exception:
        return None
    names = getattr(tr, "names", [])
    tkey = "time" if "time" in names else names[0]
    t = np.real(np.asarray(tr[tkey])).ravel()
    vkey = "rf_out" if "rf_out" in names else ("v(rf_out)" if "v(rf_out)" in names else None)
    if vkey is None:
        for k in names:
            if "rf_out" in k:
                vkey = k
                break
    if vkey is None:
        return None
    v = np.real(np.asarray(tr[vkey])).ravel()
    if len(t) < 1000:
        return None
    # Last 10 µs; resample to uniform grid.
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
    win = np.hanning(n)
    spec = np.fft.rfft(vu * win)
    freqs = np.fft.rfftfreq(n, dt)
    f_im3 = 2 * f1 - f2
    i1 = int(np.argmin(np.abs(freqs - f1)))
    i2 = int(np.argmin(np.abs(freqs - f2)))
    i3 = int(np.argmin(np.abs(freqs - f_im3)))
    # Peak in ±3 bins to tolerate FFT bin walk.
    def peak(i: int) -> float:
        lo, hi = max(0, i - 3), min(len(spec), i + 4)
        return float(np.max(np.abs(spec[lo:hi])))

    a1 = 0.5 * (peak(i1) + peak(i2))
    a3 = peak(i3)
    if a1 < 1e-12 or a3 < 1e-18:
        return None
    pav_dbm = 10 * math.log10(max(amp_v ** 2 / (8 * RS), 1e-30) / 1e-3)
    delta = 20 * math.log10(a1 / a3)
    return pav_dbm + 0.5 * delta


def option_b_compare(vcas: float) -> None:
    """Shunt-feedback CS sketch vs cascode A — stop report only [SCH]."""
    print("\n## Option B comparison (shunt-feedback CS) [SCH]\n")
    print(
        "Common-source + Rf shunt feedback, no Ls/Cex; same Id budget ≈ 3.5 mA. "
        "Board Lg/Cp retuned per band. Not a full design — comparison only.\n"
    )
    rows = []
    for band in ("vhf", "uhf"):
        f0 = BANDS[band]["f0"]
        q = LG_PARTS[band]["Q"]
        best = None
        for lg, cp, rf, rd in (
            [
                (100e-9, 5e-12, 600, 250),
                (150e-9, 3.3e-12, 800, 280),
                (220e-9, 2e-12, 1000, 300),
                (47e-9, 2e-12, 600, 250),
                (33e-9, 1.5e-12, 800, 280),
                (68e-9, 1e-12, 1000, 300),
            ]
            if band == "vhf"
            else [
                (22e-9, 2e-12, 600, 250),
                (33e-9, 1.5e-12, 800, 280),
                (47e-9, 1e-12, 1000, 300),
                (15e-9, 2.2e-12, 500, 220),
            ]
        ):
            rg = rg_of(lg, q, f0)
            text = f"""parameters title="P3.1b option B"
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
  analysis n1 noise in="vin" out=["rf_out"] values=[{f0:.6e}]
  analysis sp1 acsp ports=["vin", "rser", "vload", "rser2"] values=[{f0:.6e}]
endc
"""
            try:
                run_vacask(f"optB_{band}", text)
                sp, n1, op = raw("sp1"), raw("n1"), raw("op1")
                s11 = db20(cval(sp, "s(1,1)", 0))
                s21 = db20(cval(sp, "s(2,1)", 0))
                idm = abs(rval(op, "vdd:flow(br)")) * 1e3
                onoise = float(np.real(np.asarray(n1["onoise"]).ravel()[0]))
                gp = float(np.real(np.asarray(n1["gain"]).ravel()[0]))
                nf = nf_from_noise(onoise, gp, 300.15)
                score = (
                    (200 if s11 <= S11_LIM else 0)
                    + (100 if nf <= NF_LNA else 0)
                    + s21
                )
                if best is None or score > best[0]:
                    best = (score, idm, s21, s11, nf, lg, cp, rf)
            except Exception:
                continue
        if best is None:
            rows.append((band, None, None, None, "no converge"))
        else:
            rows.append((band, best[1], best[2], best[3], best[4]))
    print("| Band | Id | S21 | S11 | NF | vs S11/NF |")
    print("|---|---:|---:|---:|---:|---|")
    for band, idm, s21, s11, nf in rows:
        if idm is None:
            print(f"| {band} | FAIL | — | — | — | {s21} |")
            continue
        ok = s11 <= S11_LIM and nf <= NF_LNA
        print(
            f"| {band} | {idm:.3f} | {s21:.2f} | {s11:.2f} | {nf:.2f} | "
            f"{'PASS' if ok else 'MISS'} |"
        )


def main() -> int:
    if not os.path.isfile(INC):
        subprocess.check_call([sys.executable, "build_lna.py"], cwd=HERE)

    print("# P3.1b RX LNA — Cex, real Lg Q, tracking bias, on-chip gain [SCH]\n")
    print(f"Iref={IREF*1e6:.1f} µA → Id≈{ID_TGT_MA} mA (mirror ×{MIRROR}).")
    print("Lg Q from Murata-class 0402/0603 wirewound [DS].\n")
    for b, p in LG_PARTS.items():
        print(f"  {b}: {p['pn']} L≈{p['L']*1e9:.0f} nH, Q≈{p['Q']:.0f} @ {p['fQ']/1e6:.0f} MHz")
    print()

    vcas = pick_vcas()

    # OP / Id check
    print("## Tracking bias OP tt/27 [SCH]\n")
    run_vacask("op_tt27", deck_op(VDD, vcas, "mos_tt", 27))
    id0 = id_ma_from_op()
    print(f"Id = {id0:.3f} mA (target {ID_TGT_MA}, max {ID_MAX_MA})\n")

    tune_match(vcas)

    # Nominal RF
    print("## Nominal tt/27 max gain (g1g0=00) [SCH]\n")
    print("| Band | f | Id | S21 | S11 | NF | S11 gate | NF gate |")
    print("|---|---:|---:|---:|---:|---:|---|---|")
    nom = {}
    both_ok = True
    for band, meta in BANDS.items():
        run_vacask(
            f"rf_{band}",
            deck_rf(band, VDD, vcas, "mos_tt", 27, list(meta["edges"])),
        )
        sp, n1, op = raw("sp1"), raw("n1"), raw("op1")
        fac = np.real(np.asarray(sp["frequency"])).ravel()
        i0 = int(np.argmin(np.abs(fac - meta["f0"])))
        s11 = db20(cval(sp, "s(1,1)", i0))
        s21 = db20(cval(sp, "s(2,1)", i0))
        onoise = float(np.real(np.asarray(n1["onoise"]).ravel()[i0]))
        gp = float(np.real(np.asarray(n1["gain"]).ravel()[i0]))
        nf = nf_from_noise(onoise, gp, 300.15)
        idm = abs(rval(op, "vdd:flow(br)")) * 1e3
        ok_s = s11 <= S11_LIM
        ok_n = nf <= NF_LNA
        if not (ok_s and ok_n):
            both_ok = False
        print(
            f"| {band} | {meta['f0']/1e6:.1f} | {idm:.3f} | {s21:.2f} | "
            f"{s11:.2f} | {nf:.2f} | {'PASS' if ok_s else 'MISS'} | "
            f"{'PASS' if ok_n else 'MISS'} |"
        )
        nom[band] = dict(s11=s11, s21=s21, nf=nf, id=idm)
        print("  edges S11:", end="")
        for f in meta["edges"]:
            j = int(np.argmin(np.abs(fac - f)))
            print(f" {f/1e6:.0f}→{db20(cval(sp, 's(1,1)', j)):.1f}", end="")
        print(" dB")

    # Gain steps
    print("\n## On-chip gain steps @ VHF 152.5 MHz tt/27 [SCH]\n")
    print("| Code | g1 g0 | S21 | Δ |")
    print("|---:|---|---:|---:|")
    s0 = None
    for att, (g1, g0) in GAIN_CODES.items():
        run_vacask(
            f"gain_{att}",
            deck_rf("vhf", VDD, vcas, "mos_tt", 27, [152.5e6], g1=g1, g0=g0),
        )
        s21 = db20(cval(raw("sp1"), "s(2,1)", 0))
        if s0 is None:
            s0 = s21
        print(f"| −{att} | {g1:.1f} {g0:.1f} | {s21:.2f} | {s21 - s0:.2f} |")

    # IIP3: HB first, transient FFT fallback
    print("\n## IIP3 two-tone tt/27 [SCH]\n")
    print("| Band | method | f1/f2 | Pin/tone | IIP3 | vs ≥ −20 |")
    print("|---|---|---|---:|---:|---|")
    for band, meta in BANDS.items():
        f1, f2 = meta["f0"], meta["f0"] + 1e6
        iip3 = None
        method = None
        pav = None
        for amp in (0.0316, 0.02, 0.01):  # ≈ −20 / −24 / −30 dBm
            pav = 10 * math.log10(max(amp ** 2 / (8 * RS), 1e-30) / 1e-3)
            try:
                run_vacask(
                    f"iip3hb_{band}",
                    deck_iip3_hb(band, VDD, vcas, "mos_tt", 27, f1, f2, amp),
                )
                iip3 = iip3_from_hb(f1, f2, amp)
                if iip3 is not None:
                    method = "HB"
                    break
            except Exception:
                pass
            try:
                run_vacask(
                    f"iip3_{band}",
                    deck_iip3_tran(band, VDD, vcas, "mos_tt", 27, f1, f2, amp),
                )
                iip3 = iip3_from_tran(f1, f2, amp)
                if iip3 is not None:
                    method = "tran"
                    break
            except Exception as e:
                pav = str(e)[:50]
        if iip3 is None:
            print(f"| {band} | — | {f1/1e6:.1f}/{f2/1e6:.1f} | — | FAIL ({pav}) | — |")
        else:
            ok = iip3 >= IIP3_LIM
            print(
                f"| {band} | {method} | {f1/1e6:.1f}/{f2/1e6:.1f} | {pav:.1f} | "
                f"{iip3:.1f} | {'PASS' if ok else 'MISS'} |"
            )

    # Corners
    print("\n## Corners × temps — centres, max gain [SCH]\n")
    print("| Corner | T | VDD | Band | Id | S21 | S11 | NF |")
    print("|---|---:|---:|---|---:|---:|---:|---:|")
    max_id = (0.0, "")
    worst_s11 = (-999.0, "")
    worst_nf = (-1.0, "")
    for cname, msec, vdd, temp in CORNERS:
        for band, meta in BANDS.items():
            try:
                run_vacask(
                    f"c_{cname}_{temp}_{band}",
                    deck_rf(band, vdd, vcas, msec, temp, [meta["f0"]]),
                )
            except Exception as e:
                print(f"| {cname} | {temp} | {vdd} | {band} | FAIL | — | — | — |")
                print(f"  {str(e)[:100]}")
                continue
            sp, n1, op = raw("sp1"), raw("n1"), raw("op1")
            idm = abs(rval(op, "vdd:flow(br)")) * 1e3
            s11 = db20(cval(sp, "s(1,1)", 0))
            s21 = db20(cval(sp, "s(2,1)", 0))
            onoise = float(np.real(np.asarray(n1["onoise"]).ravel()[0]))
            gp = float(np.real(np.asarray(n1["gain"]).ravel()[0]))
            nf = nf_from_noise(onoise, gp, temp + 273.15)
            print(
                f"| {cname} | {temp} | {vdd:.2f} | {band} | {idm:.3f} | "
                f"{s21:.2f} | {s11:.2f} | {nf:.2f} |"
            )
            if idm > max_id[0]:
                max_id = (idm, f"{cname}/{temp}/{band}")
            if s11 > worst_s11[0]:
                worst_s11 = (s11, f"{cname}/{temp}/{band}")
            if nf > worst_nf[0]:
                worst_nf = (nf, f"{cname}/{temp}/{band}")

    print("\n## Gate [SCH]\n")
    print("| Check | Limit | Result |")
    print("|---|---|---|")
    id_ok = max_id[0] <= ID_MAX_MA
    print(
        f"| Id all corners | ≤ {ID_MAX_MA} mA | "
        f"nom {nom['vhf']['id']:.3f}; max {max_id[0]:.3f} ({max_id[1]}) → "
        f"{'PASS' if id_ok else 'MISS'} |"
    )
    s_ok = all(nom[b]["s11"] <= S11_LIM for b in nom)
    print(
        f"| S11 tt/27 | < {S11_LIM} dB | "
        f"VHF {nom['vhf']['s11']:.2f} / UHF {nom['uhf']['s11']:.2f}; "
        f"worst {worst_s11[0]:.2f} → {'PASS' if s_ok else 'MISS'} |"
    )
    n_ok = all(nom[b]["nf"] <= NF_LNA for b in nom)
    print(
        f"| NF tt/27 | ≤ {NF_LNA} dB | "
        f"VHF {nom['vhf']['nf']:.2f} / UHF {nom['uhf']['nf']:.2f}; "
        f"worst {worst_nf[0]:.2f} → {'PASS' if n_ok else 'MISS'} |"
    )
    print(
        f"| S21 tt/27 | ~18–22 dB [HAND] | "
        f"VHF {nom['vhf']['s21']:.2f} / UHF {nom['uhf']['s21']:.2f} |"
    )

    if not both_ok:
        print(
            "\nRESULT: S11 < −10 dB with NF ≤ 2.5 dB **not** met on both bands "
            "→ D30 option B comparison; P3.2 waits.\n"
        )
        option_b_compare(vcas)
        return 2

    print("\nRESULT: S11 and NF gates met on both bands at tt/27 [SCH].")
    return 0


if __name__ == "__main__":
    sys.exit(main())
