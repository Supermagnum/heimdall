#!/usr/bin/env python3
"""P3.1d — LNA directed full-band: C_eff, two-section match, mixer load.

Run inside hpretl/iic-osic-tools:2026.10 from analog/rx/sch:
  python3 -u build_lna.py
  python3 -u run_p31d_lna.py | tee out/summary_p31d_lna.txt

No SF. C_eff≈5–6 pF + Ls for Re(Zin)=50. Two-section board match with
real inductor Q (no Q lowering). Gain into mixer/TIA load [HAND], not 50 Ω.
If full band fails, report best coverage per band and stop.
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
ID_TGT_MA = 3.5
NF_LNA = 2.5
S11_LIM = -10.0
IIP3_LIM = -20.0
CHIP_NF_LIM = 4.0
# Mixer switch Ron + TIA RF input equivalent [HAND] (§3.2–3.3).
RMIX = 100.0      # effective ON-switch Ron (quad / IQ)
RTIA = 400.0      # TIA looking in at RF (virtual-ground / Rf transform)
CTIA = 0.25e-12
NF_REST_DB = 8.0  # mixer+TIA NF referred to LNA output [HAND]

MIRROR = 17.1
IREF = ID_TGT_MA * 1e-3 / MIRROR

BANDS = {
    "vhf": {"f0": 152.5e6, "edges": (130e6, 152.5e6, 175e6),
            "fmin": 130e6, "fmax": 175e6},
    "uhf": {"f0": 440e6, "edges": (400e6, 440e6, 480e6),
            "fmin": 400e6, "fmax": 480e6},
}

# Real wirewound Q 30–50 [DS-class]; two-section L1/L2.
LG_PARTS = {
    "vhf": {"Q": 35.0, "fQ": 150e6, "pn": "LQW18 wirewound Q≈35"},
    "uhf": {"Q": 40.0, "fQ": 440e6, "pn": "LQW15 wirewound Q≈40"},
}

# Two-section: series L1 — shunt C1 — series L2 — (C2 at rf_in).
MATCH = {
    "vhf": {"L1": 68e-9, "C1": 8e-12, "L2": 100e-9, "C2": 3.3e-12, "Q": 35.0},
    "uhf": {"L1": 15e-9, "C1": 2.2e-12, "L2": 22e-9, "C2": 1.0e-12, "Q": 40.0},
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

GAIN_CODES = {0: (0.0, 0.0), 6: (0.0, 1.2), 12: (1.2, 0.0), 24: (1.2, 1.2)}
ATT_TARGET = {0: 0.0, 6: -6.0, 12: -12.0, 24: -24.0}


def run_vacask(name: str, text: str) -> None:
    path = os.path.join(OUT, name + ".sim")
    open(path, "w").write(text)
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


def patch_inc(**kwargs) -> None:
    text = open(INC).read()
    for key, val in kwargs.items():
        if key == "ls":
            text = re.sub(r"ls \(src 0\) inductor l=[^\n]+",
                          f"ls (src 0) inductor l={val}", text)
        elif key == "cex":
            text = re.sub(r"cex \(gate src\) capacitor c=[^\n]+",
                          f"cex (gate src) capacitor c={val}", text)
        elif key == "rload":
            text = re.sub(r"rload \(vr_ana2 drain\) resistor r=[^\n]+",
                          f"rload (vr_ana2 drain) resistor r={val}", text)
        elif key in ("rs6", "rs12", "rs24"):
            text = re.sub(
                rf"{key} \([^)]+\) resistor r=[^\n]+",
                lambda m, v=val: re.sub(r"r=[^\n]+", f"r={v}", m.group(0)),
                text,
                count=1,
            )
    open(INC, "w").write(text)


def header(mos_sec: str) -> str:
    return f"""parameters title="P3.1d rx_lna"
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
    """Two-section: L1–C1–L2–C2 with real series R of each L [DS]."""
    m = MATCH[band]
    f0 = BANDS[band]["f0"]
    r1 = rg_of(m["L1"], m["Q"], f0)
    r2 = rg_of(m["L2"], m["Q"], f0)
    c2 = "" if m["C2"] == 0.0 else f"c2 (rf_in 0) capacitor c={m['C2']}\n"
    return f"""
vin (n_src 0) vsource dc=0 mag=1
rser (n_src n_m0) resistor r={RS}
l1 (n_m0 n_m1a) inductor l={m['L1']}
r1 (n_m1a n_m1) resistor r={r1:.6g} noisy=1
c1 (n_m1 0) capacitor c={m['C1']}
l2 (n_m1 n_m2a) inductor l={m['L2']}
r2 (n_m2a rf_in) resistor r={r2:.6g} noisy=1
""" + c2

def mixer_load() -> str:
    """Passive mixer Ron + TIA RF input [HAND]."""
    return f"""
rmix (rf_out n_tia) resistor r={RMIX}
rtia (n_tia 0) resistor r={RTIA} noisy=1
ctia (n_tia 0) capacitor c={CTIA}
"""


def deck_op(vdd, vcas, mos_sec, temp, g1=0.0, g0=0.0) -> str:
    return (
        header(mos_sec)
        + bias_sources(vdd, vcas, g1, g0)
        + f"""
xlna (rf_in rf_out vr_ana2 iref vcas g0 g1) rx_lna
rfin_dc (rf_in 0) resistor r=1Meg
"""
        + mixer_load()
        + f"""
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
"""
        + mixer_load()
        + f"""
// Port 2 = mixer/TIA load for acsp (not 50 Ω).
vload (n_p2 0) vsource dc=0
rser2 (n_p2 rf_out) resistor r={RMIX + RTIA}
control
  abort always
  options temp={temp} reltol=1e-6 rawfile="binary" strictsave=1
  save v(rf_out) v(rf_in) v(n_tia) i(vdd)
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
    r1 = rg_of(m["L1"], m["Q"], f0)
    r2 = rg_of(m["L2"], m["Q"], f0)
    tstep = 1.0 / (f2 * 20.0)
    tstop = 40e-6
    return (
        header(mos_sec)
        + bias_sources(vdd, vcas, 0.0, 0.0)
        + f"""
vin1 (n_a 0) vsource type="sine" sinedc=0 ampl={amp_v} freq={f1:.6e}
vin2 (n_src n_a) vsource type="sine" sinedc=0 ampl={amp_v} freq={f2:.6e}
rser (n_src n_m0) resistor r={RS}
l1 (n_m0 n_m1a) inductor l={m['L1']}
r1 (n_m1a n_m1) resistor r={r1:.6g}
c1 (n_m1 0) capacitor c={m['C1']}
l2 (n_m1 n_m2a) inductor l={m['L2']}
r2 (n_m2a rf_in) resistor r={r2:.6g}
c2 (rf_in 0) capacitor c={m['C2']}
xlna (rf_in rf_out vr_ana2 iref vcas g0 g1) rx_lna
"""
        + mixer_load()
        + f"""
control
  abort always
  options temp={temp} reltol=1e-3 rawfile="binary" strictsave=1
  save v(rf_out)
  analysis tr1 tran stop={tstop} step={tstep}
endc
"""
    )


def pick_vcas() -> float:
    return 0.95


def id_ma_from_op() -> float:
    return abs(rval(raw("op1"), "vdd:flow(br)")) * 1e3


def band_metrics(band, vdd, vcas, mos_sec, temp) -> dict:
    freqs = list(BANDS[band]["edges"])
    run_vacask(
        f"bm_{band}_{mos_sec}_{temp}",
        deck_rf(band, vdd, vcas, mos_sec, temp, freqs),
    )
    sp, n1, ac, op = raw("sp1"), raw("n1"), raw("ac1"), raw("op1")
    fac = np.real(np.asarray(sp["frequency"]).ravel())
    idm = abs(rval(op, "vdd:flow(br)")) * 1e3
    s11s, avs, nfs = [], [], []
    for f in freqs:
        i = int(np.argmin(np.abs(fac - f)))
        s11s.append(db20(cval(sp, "s(1,1)", i)))
        # Voltage gain into mixer node rf_out (AC from vin mag=1 via rser).
        avs.append(db20(cval(ac, "rf_out", i)))
        onoise = float(np.real(np.asarray(n1["onoise"]).ravel()[i]))
        gp = float(np.real(np.asarray(n1["gain"]).ravel()[i]))
        nfs.append(nf_from_noise(onoise, gp, temp + 273.15))
    return dict(
        id=idm,
        s11_worst=max(s11s),
        av_ctr=avs[1],
        nf_worst=max(nfs),
        s11s=s11s,
        avs=avs,
        nfs=nfs,
        freqs=freqs,
    )


def score_fb(s11_w, nf_w, av) -> float:
    return (
        (300.0 if s11_w <= S11_LIM else 0.0)
        + (150.0 if nf_w <= NF_LNA else 0.0)
        + av
        + 5.0 * min(0.0, s11_w + 10)
        - 15.0 * max(0.0, nf_w - NF_LNA)
    )


def tune_core_and_match(vcas: float) -> bool:
    print("## C_eff / Ls + two-section match (full-band edges) tt/27 [SCH]\n")
    print("| Ls | Cex | VHF worstS11/NF/Av | UHF worstS11/NF/Av | ok |")
    print("|---:|---:|---|---|---|")
    best = None
    for ls in (5.6e-9, 6.8e-9, 7.5e-9, 8.2e-9, 10e-9):
        for cex in (3.3e-12, 4.0e-12, 4.7e-12, 5.6e-12, 6.8e-12):
            patch_inc(ls=f"{ls}", cex=f"{cex}")
            band_best = {}
            for band in ("vhf", "uhf"):
                q = LG_PARTS[band]["Q"]
                if band == "vhf":
                    grid = [
                        (l1, c1, l2, c2)
                        for l1 in (47e-9, 68e-9, 100e-9)
                        for c1 in (3.3e-12, 6.8e-12, 10e-12, 15e-12)
                        for l2 in (68e-9, 100e-9, 150e-9, 220e-9)
                        for c2 in (1e-12, 2.2e-12, 3.3e-12, 5e-12)
                    ]
                else:
                    grid = [
                        (l1, c1, l2, c2)
                        for l1 in (10e-9, 15e-9, 22e-9)
                        for c1 in (1e-12, 1.5e-12, 2.2e-12, 3.3e-12)
                        for l2 in (15e-9, 22e-9, 33e-9, 47e-9)
                        for c2 in (0.5e-12, 1e-12, 1.5e-12, 2.2e-12)
                    ]
                # subsample grid for runtime
                grid = grid[::3]
                local = None
                for l1, c1, l2, c2 in grid:
                    MATCH[band] = {"L1": l1, "C1": c1, "L2": l2, "C2": c2, "Q": q}
                    try:
                        m = band_metrics(band, VDD, vcas, "mos_tt", 27)
                    except Exception:
                        continue
                    sc = score_fb(m["s11_worst"], m["nf_worst"], m["av_ctr"])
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
            print(
                f"| {ls*1e9:.1f}n | {cex*1e12:.1f}p | "
                f"{v[2]['s11_worst']:.1f}/{v[2]['nf_worst']:.2f}/{v[2]['av_ctr']:.1f} | "
                f"{u[2]['s11_worst']:.1f}/{u[2]['nf_worst']:.2f}/{u[2]['av_ctr']:.1f} | "
                f"{'YES' if ok else 'no'} |",
                flush=True,
            )
            joint = v[0] + u[0] + (500.0 if ok else 0.0)
            if best is None or joint > best[0]:
                best = (joint, ls, cex, v, u, ok)
    if best is None:
        print("No tune point.\n")
        return False
    _, ls, cex, v, u, ok = best
    patch_inc(ls=f"{ls}", cex=f"{cex}")
    MATCH["vhf"], MATCH["uhf"] = v[1], u[1]
    print(
        f"\nSelected Ls={ls*1e9:.1f}n Cex={cex*1e12:.1f}p; "
        f"VHF L1={MATCH['vhf']['L1']*1e9:.0f}n C1={MATCH['vhf']['C1']*1e12:.2g}p "
        f"L2={MATCH['vhf']['L2']*1e9:.0f}n C2={MATCH['vhf']['C2']*1e12:.2g}p; "
        f"UHF L1={MATCH['uhf']['L1']*1e9:.0f}n C1={MATCH['uhf']['C1']*1e12:.2g}p "
        f"L2={MATCH['uhf']['L2']*1e9:.0f}n C2={MATCH['uhf']['C2']*1e12:.2g}p; "
        f"fullband={'PASS' if ok else 'MISS'}\n"
    )
    return ok


def tune_attenuator(vcas: float) -> bool:
    print("## Attenuator retune into mixer load @ VHF 152.5 MHz tt/27 [SCH]\n")
    best = None
    for rs6 in (47, 68, 80, 100, 120):
        for rs12 in (150, 180, 220, 270, 330):
            for rs24 in (680, 820, 1000, 1200, 1500):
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
                        av = db20(cval(raw("ac1"), "rf_out", 0))
                    except Exception:
                        ok_steps = False
                        break
                    if s0 is None:
                        s0 = av
                    d = av - s0
                    deltas[att] = d
                    if abs(d - ATT_TARGET[att]) > 1.5 and att != 0:
                        ok_steps = False
                if s0 is None:
                    continue
                err = sum((deltas[a] - ATT_TARGET[a]) ** 2 for a in deltas)
                if best is None or err < best[0]:
                    best = (err, rs6, rs12, rs24, dict(deltas), ok_steps)
    if not best:
        print("Attenuator tune failed.\n")
        return False
    _, rs6, rs12, rs24, deltas, ok_steps = best
    patch_inc(rs6=str(rs6), rs12=str(rs12), rs24=str(rs24))
    print(f"Selected rs6={rs6} rs12={rs12} rs24={rs24}")
    print("| Code | ΔAv | target |")
    print("|---:|---:|---:|")
    for a in (0, 6, 12, 24):
        print(f"| −{a} | {deltas[a]:.2f} | {ATT_TARGET[a]:.1f} |")
    print(f"Within ±1.5 dB: {'YES' if ok_steps else 'no'}\n")
    return ok_steps


def iip3_from_tran(f1, f2, amp_v) -> float | None:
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

    def peak(f):
        i = int(np.argmin(np.abs(freqs - f)))
        lo, hi = max(0, i - 3), min(len(spec), i + 4)
        return float(np.max(np.abs(spec[lo:hi])))

    a1 = 0.5 * (peak(f1) + peak(f2))
    a3 = peak(2 * f1 - f2)
    if a1 < 1e-12 or a3 < 1e-18:
        return None
    pav = 10 * math.log10(max(amp_v ** 2 / (8 * RS), 1e-30) / 1e-3)
    return pav + 0.5 * (20 * math.log10(a1 / a3))


def coverage_report(vcas: float) -> None:
    """Best contiguous coverage per band at S11<−10 and NF≤2.5 [SCH]."""
    print("\n## Best band coverage @ S11 < −10 dB and NF ≤ 2.5 dB tt/27 [SCH]\n")
    print("| Band | f points | pass span | note |")
    print("|---|---|---|---|")
    for band, meta in BANDS.items():
        freqs = np.linspace(meta["fmin"], meta["fmax"], 13)
        try:
            run_vacask(
                f"cov_{band}",
                deck_rf(band, VDD, vcas, "mos_tt", 27, list(freqs)),
            )
        except Exception as e:
            print(f"| {band} | FAIL | — | {str(e)[:40]} |")
            continue
        sp, n1 = raw("sp1"), raw("n1")
        fac = np.real(np.asarray(sp["frequency"]).ravel())
        ok_f = []
        for i, f in enumerate(fac):
            s11 = db20(cval(sp, "s(1,1)", i))
            on = float(np.real(np.asarray(n1["onoise"]).ravel()[i]))
            gp = float(np.real(np.asarray(n1["gain"]).ravel()[i]))
            nf = nf_from_noise(on, gp, 300.15)
            if s11 <= S11_LIM and nf <= NF_LNA:
                ok_f.append(f)
        if not ok_f:
            print(f"| {band} | 0/{len(fac)} | none | no point meets both |")
        else:
            print(
                f"| {band} | {len(ok_f)}/{len(fac)} | "
                f"{ok_f[0]/1e6:.1f}–{ok_f[-1]/1e6:.1f} MHz | "
                f"contiguous check is first–last pass point |"
            )


def main() -> int:
    if not os.path.isfile(INC):
        subprocess.check_call([sys.executable, "build_lna.py"], cwd=HERE)

    print("# P3.1d RX LNA — directed full-band (no SF, C_eff, 2-sec match) [SCH]\n")
    print(f"Iref={IREF*1e6:.1f} µA → Id≈{ID_TGT_MA} mA.")
    print(f"Mixer/TIA load: Rmix={RMIX:.0f} Ω, Rtia={RTIA:.0f} Ω, Ctia={CTIA*1e12:.2f} pF [HAND].")
    print("Board L Q from wirewound 0402/0603 [DS-class]; no Q lowering.\n")
    for b, p in LG_PARTS.items():
        print(f"  {b}: {p['pn']} @ {p['fQ']/1e6:.0f} MHz")
    print()

    vcas = pick_vcas()
    print("## Tracking bias OP tt/27 [SCH]\n")
    run_vacask("op_tt27", deck_op(VDD, vcas, "mos_tt", 27))
    print(f"Id = {id_ma_from_op():.3f} mA (max {ID_MAX_MA}); vcas={vcas}\n")

    full_ok = tune_core_and_match(vcas)
    att_ok = tune_attenuator(vcas)

    print("## Nominal tt/27 full-band max gain into mixer/TIA [SCH]\n")
    print("| Band | f | Id | Av | S11 | NF | chipNF |")
    print("|---|---:|---:|---:|---:|---:|---:|")
    nom = {}
    both_ok = True
    for band in ("vhf", "uhf"):
        m = band_metrics(band, VDD, vcas, "mos_tt", 27)
        for f, s11, av, nf in zip(m["freqs"], m["s11s"], m["avs"], m["nfs"]):
            print(
                f"| {band} | {f/1e6:.1f} | {m['id']:.3f} | {av:.2f} | "
                f"{s11:.2f} | {nf:.2f} | {chip_nf(nf, av):.2f} |"
            )
        ok = m["s11_worst"] <= S11_LIM and m["nf_worst"] <= NF_LNA
        if not ok:
            both_ok = False
        nom[band] = m
        print(
            f"  → worst S11={m['s11_worst']:.2f} NF={m['nf_worst']:.2f} "
            f"Av_ctr={m['av_ctr']:.2f} [{'PASS' if ok else 'MISS'}]"
        )

    print("\n## Gain steps @ VHF 152.5 MHz into mixer/TIA tt/27 [SCH]\n")
    print("| Code | Av | Δ | target |")
    print("|---:|---:|---:|---:|")
    s0 = None
    step_ok = True
    for att, (g1, g0) in GAIN_CODES.items():
        run_vacask(
            f"gain_{att}",
            deck_rf("vhf", VDD, vcas, "mos_tt", 27, [152.5e6], g1=g1, g0=g0),
        )
        av = db20(cval(raw("ac1"), "rf_out", 0))
        if s0 is None:
            s0 = av
        d = av - s0
        if abs(d - ATT_TARGET[att]) > 1.5 and att != 0:
            step_ok = False
        print(f"| −{att} | {av:.2f} | {d:.2f} | {ATT_TARGET[att]:.1f} |")
    print(f"Steps ±1.5 dB: {'PASS' if step_ok else 'MISS'}\n")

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

    print("\n## Corners × temps — full-band edges [SCH]\n")
    print("| Corner | T | VDD | Band | Id | Av_ctr | worstS11 | worstNF |")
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
                f"{m['av_ctr']:.2f} | {m['s11_worst']:.2f} | {m['nf_worst']:.2f} |"
            )
            if m["id"] > max_id[0]:
                max_id = (m["id"], f"{cname}/{temp}/{band}")
            if m["s11_worst"] > worst_s11[0]:
                worst_s11 = (m["s11_worst"], f"{cname}/{temp}/{band}")
            if m["nf_worst"] > worst_nf[0]:
                worst_nf = (m["nf_worst"], f"{cname}/{temp}/{band}")
            if (
                m["s11_worst"] > S11_LIM
                or m["nf_worst"] > NF_LNA
                or m["id"] > ID_MAX_MA
            ):
                corners_ok = False

    print("\n## Gate [SCH]\n")
    print("| Check | Limit | Result |")
    print("|---|---|---|")
    id_ok = max_id[0] <= ID_MAX_MA
    print(
        f"| Id all corners | ≤ {ID_MAX_MA} mA | "
        f"max {max_id[0]:.3f} ({max_id[1]}) → {'PASS' if id_ok else 'MISS'} |"
    )
    print(
        f"| S11 full-band tt/27 | < {S11_LIM} dB | "
        f"VHF {nom['vhf']['s11_worst']:.2f} / UHF {nom['uhf']['s11_worst']:.2f}; "
        f"corner worst {worst_s11[0]:.2f} → "
        f"{'PASS' if both_ok and corners_ok else 'MISS'} |"
    )
    print(
        f"| NF full-band tt/27 | ≤ {NF_LNA} dB | "
        f"VHF {nom['vhf']['nf_worst']:.2f} / UHF {nom['uhf']['nf_worst']:.2f}; "
        f"corner worst {worst_nf[0]:.2f} → "
        f"{'PASS' if both_ok and corners_ok else 'MISS'} |"
    )
    print(
        f"| Av into mixer/TIA | report [SCH] | "
        f"VHF {nom['vhf']['av_ctr']:.2f} / UHF {nom['uhf']['av_ctr']:.2f} dB |"
    )
    print(f"| Gain steps ±1.5 dB | 0/−6/−12/−24 | {'PASS' if step_ok else 'MISS'} |")
    cnf_v = chip_nf(nom["vhf"]["nfs"][1], nom["vhf"]["av_ctr"])
    cnf_u = chip_nf(nom["uhf"]["nfs"][1], nom["uhf"]["av_ctr"])
    print(
        f"| Chip NF est. [HAND] | ≤ {CHIP_NF_LIM} dB | "
        f"VHF {cnf_v:.2f} / UHF {cnf_u:.2f} → "
        f"{'PASS' if cnf_v <= CHIP_NF_LIM and cnf_u <= CHIP_NF_LIM else 'MISS'} |"
    )

    if not (both_ok and full_ok):
        print(
            "\nRESULT: full-band S11 < −10 dB with NF ≤ 2.5 dB **not** met. "
            "Coverage report for owner (narrower bands vs relaxed gates).\n"
        )
        coverage_report(vcas)
        return 2

    if not (corners_ok and step_ok and id_ok):
        print("\nRESULT: tt/27 full-band S11+NF met; corners/steps/Id still open.\n")
        return 1

    print("\nRESULT: full-band gates met [SCH].")
    return 0


if __name__ == "__main__":
    sys.exit(main())
