#!/usr/bin/env python3
"""Low-noise VR_LO: breakdown → redesign ≤ 7 nV/√Hz @ 1 MHz [SCH].

Baseline noise is dominated by the ÷2 feedback resistors (~71 % at 1 MHz).
True DC unity-gain with an NMOS pair fails at ss/125 (CM at V_LO=1.255 leaves
no stack headroom). Low-noise design keeps DC ÷2 (Vref=V_LO/2) for OP headroom
and adds Cfb across rf1 so at the LO floor band the loop is effectively
unity-gain (noise gain ≈ 1, rf thermal shunted). Plus RC-filtered reference
and a large / higher-gm input pair.

Pick (grid search, PM≥60 and S_v≤7): pair 300u×60, mir 128u×16, ib=60 µA,
Cfb=80 pF, Cout=500 pF, Cg=150 pF, Rz=1 kΩ, Rref=1 MΩ, Cref=50 pF.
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
os.makedirs(OUT, exist_ok=True)

V_LO = 1.255
VREF = V_LO / 2
VIN = 2.7
V_DIV_GATE = 1.181
R_ROUTE = 0.50
I_LIGHT, I_TYP, I_UHF, I_MAX = 0.5e-3, 6.22e-3, 5.61e-3, 6.96e-3
PM_MIN = 60.0
SV_TARGET = 7e-9
MOS_F_PER_UM2 = 8e-15
WP = 200e-6
N_STEPS, T_RAMP = 16, 24e-6
D7_VHF_TYP_NO_IQ = 11.31
D7_LIMIT = 11.5

# Baseline (accepted PM design)
BASE = dict(pair_w=16, pair_ng=4, mir_w=32, mir_ng=4, ib=20e-6,
            cfb=0.0, cout=50e-12, cg=150e-12, rz=750.0,
            rref=None, cref=None)

# Low-noise pick
LN = dict(pair_w=300, pair_ng=60, mir_w=128, mir_ng=16, ib=60e-6,
          cfb=80e-12, cout=500e-12, cg=150e-12, rz=1000.0,
          rref=1e6, cref=50e-12)


def run(name, text):
    open(os.path.join(OUT, name + ".sim"), "w").write(text)
    log = os.path.join(OUT, name + ".log")
    with open(log, "w") as fh:
        r = subprocess.run(["vacask", name + ".sim"], cwd=OUT,
                           stdout=fh, stderr=subprocess.STDOUT)
    if r.returncode:
        raise RuntimeError(name + "\n" + open(log).read()[-1200:])


def header(mos="mos_tt"):
    return f"""parameters title="VR_LO_LN"
include "sg13g2_vacask_common.lib"
include "cornerMOSlv.lib" section={mos}
include "cornerCAP.lib" section=cap_typ
include "cornerRES.lib" section=res_typ
load "resistor.osdi"
load "capacitor.osdi"
model resistor resistor
model capacitor capacitor
model vsource vsource
model isource isource
"""


def pm_from_w(freq, w):
    mag = np.abs(w)
    ang = np.unwrap(np.angle(w)) * 180 / np.pi
    ugf = pm = None
    for i in range(len(mag) - 1):
        if (mag[i] - 1) * (mag[i + 1] - 1) <= 0 and mag[i] >= mag[i + 1]:
            t = (1 - mag[i]) / (mag[i + 1] - mag[i] + 1e-30)
            f = freq[i] + t * (freq[i + 1] - freq[i])
            a = ang[i] + t * (ang[i + 1] - ang[i])
            aa = ((a + 180) % 360) - 180
            p = 180.0 - abs(aa)
            if ugf is None or f > ugf:
                ugf, pm = f, p
    return ugf, pm


def sv(v2):
    return math.sqrt(abs(v2))


def body(il, *, pair_w, pair_ng, mir_w, mir_ng, ib, cfb, cout, cg, rz,
         rref=None, cref=None, probe=False, noisy_r=True, ref_rth=None):
    ngp = max(1, int(round(WP / 5e-6)))
    nflag = "noisy=1" if noisy_r else "noisy=0"
    if ref_rth is not None:
        ref = (f"vth (vth 0) vsource dc={VREF:.8g}\n"
               f"rth (vth nref0) resistor r={ref_rth:.6g} {nflag}\n")
        src = "nref0"
    else:
        ref = f"videal (nref0 0) vsource dc={VREF:.8g}\n"
        src = "nref0"
    if rref is not None and cref is not None:
        ref += (f"rref ({src} vref) resistor r={rref:.6g} {nflag}\n"
                f"cref (vref 0) capacitor c={cref:.6g}\n")
    else:
        ref += f"rshort ({src} vref) resistor r=1 {nflag}\n"

    g = "sense" if probe else "mid"
    if probe:
        fb = (f"rf1 (vout fb) resistor r=200k {nflag}\n"
              f"rf2 (fb 0) resistor r=200k {nflag}\n")
        if cfb and cfb > 0:
            fb += f"cfb (vout fb) capacitor c={cfb:.6g}\n"
        fb += "vprobe (sense fb) vsource dc=0\n"
    else:
        fb = (f"rf1 (vout mid) resistor r=200k {nflag}\n"
              f"rf2 (mid 0) resistor r=200k {nflag}\n")
        if cfb and cfb > 0:
            fb += f"cfb (vout mid) capacitor c={cfb:.6g}\n"
    return f"""
{ref}vin (vin 0) vsource dc={VIN}
mp (vout vg vin vin) sg13_lv_pmos w={WP*1e6:.3f}u l=0.13u ng={ngp}
{fb}ib (vin nb) isource dc={ib}
mb (nb nb 0 0) sg13_lv_nmos w=4u l=2u ng=2
mt (t nb 0 0) sg13_lv_nmos w=8u l=2u ng=2
m1 (d1 {g} t 0) sg13_lv_nmos w={pair_w}u l=2u ng={pair_ng}
m2 (vg vref t 0) sg13_lv_nmos w={pair_w}u l=2u ng={pair_ng}
m3 (d1 d1 vin vin) sg13_lv_pmos w={mir_w}u l=2u ng={mir_ng}
m4 (vg d1 vin vin) sg13_lv_pmos w={mir_w}u l=2u ng={mir_ng}
rz (vg ncg) resistor r={rz} {nflag}
cg (ncg 0) capacitor c={cg}
cout (vout 0) capacitor c={cout}
il (vout 0) isource dc={il}
"""


def classify(contrib):
    buckets = dict(reference=0.0, pair=0.0, mirrors=0.0, pass_dev=0.0,
                   feedback=0.0, bias=0.0, comp=0.0, other=0.0)
    rows = []
    for k, v in sorted(contrib.items(), key=lambda kv: -abs(kv[1])):
        kl = k.lower()
        if any(x in kl for x in ("rth", "vth", "videal", "rref", "cref", "rshort")):
            cat = "reference"
        elif any(x in kl for x in ("m1:", "m2:")):
            cat = "pair"
        elif any(x in kl for x in ("m3:", "m4:")):
            cat = "mirrors"
        elif "mp:" in kl or ".mp" in kl:
            cat = "pass_dev"
        elif any(x in kl for x in ("rf1", "rf2", "cfb")):
            cat = "feedback"
        elif any(x in kl for x in ("mb:", "mt:", "ib")):
            cat = "bias"
        elif any(x in kl for x in ("rz", "cg", "cout", "ncg")):
            cat = "comp"
        else:
            cat = "other"
        buckets[cat] += v
        rows.append((k, v, cat))
    return buckets, rows


def noise_at(tag, il, freqs, mos="mos_tt", temp=27, **kw):
    vals = ",".join(f"{f:.6g}" for f in freqs)
    b = body(il, **kw) + 'iin (0 vout) isource dc=0\n'
    text = header(mos) + b + f"""
control
  abort always
  options temp={temp} reltol=1e-6 rawfile="binary" strictsave=1
  save v(vout)
  analysis op1 op
  analysis n1 noise in="iin" out=["vout"] values=[{vals}]
endc
"""
    run(tag, text)
    op = rawread(os.path.join(OUT, "op1.raw")).get()
    vo = float(np.real(op["vout"]).ravel()[0])
    n = rawread(os.path.join(OUT, "n1.raw")).get()
    on = np.real(n["onoise"]).ravel()
    per = []
    for i, f in enumerate(freqs):
        tot = float(on[i] if on.size > i else on[0])
        c_i = {}
        for k in n.names:
            if not k.startswith("n("):
                continue
            arr = np.real(n[k]).ravel()
            c_i[k] = float(arr[i] if arr.size > i else arr[0])
        per.append((f, tot, c_i))
    return vo, per


def stb_one(tag, mos, temp, il, **kw):
    kw = dict(kw)
    kw["probe"] = True
    b = body(il, **kw)
    text = header(mos) + b + f"""
control
  abort always
  options temp={temp} reltol=1e-4 rawfile="binary" strictsave=1
  save v(vout) v(vg)
  analysis op1 op
  analysis stb1 acstb probe="vprobe" from=100 to=100Meg mode="dec" points=40
endc
"""
    run(tag, text)
    stb = rawread(os.path.join(OUT, "stb1.raw")).get()
    op = rawread(os.path.join(OUT, "op1.raw")).get()
    w = np.asarray(stb["w"]).ravel()
    f = np.real(stb["frequency"]).ravel()
    ugf, pm = pm_from_w(f, w)
    vo = float(np.real(op["vout"]).ravel()[0])
    return ugf, pm, vo


def section_breakdown():
    print("# 1) Baseline VR_LO noise breakdown [SCH]\n")
    print("Cout=50p Cg=150p Rz=750 ib=20µA; ÷2 FB 200k/200k; pair 16u×4; "
          f"I_max={I_MAX*1e3:.2f} mA.\n")
    vo, per = noise_at("ln_base", I_MAX, (100e3, 1e6), **BASE)
    print(f"Vout={vo:.4f} V (ideal Vref)\n")
    s1m = None
    for f, tot, c in per:
        buckets, rows = classify(c)
        print(f"## @ {f/1e3:.0f} kHz — S_v = **{sv(tot)*1e9:.1f} nV/√Hz**\n")
        print("| Bucket | V²/Hz | nV/√Hz | % power |")
        print("|---|---:|---:|---:|")
        t = abs(tot) if tot else 1.0
        for name in ("reference", "pair", "mirrors", "pass_dev", "feedback",
                     "bias", "comp", "other"):
            v = buckets[name]
            print(f"| {name} | {v:.3e} | {sv(v)*1e9:.1f} | {100*v/t:.1f} |")
        print(f"| **total** | {tot:.3e} | **{sv(tot)*1e9:.1f}** | 100 |\n")
        print("| Device | nV | bucket |")
        print("|---|---:|---|")
        for k, v, cat in rows[:8]:
            print(f"| {k} | {sv(v)*1e9:.1f} | {cat} |")
        print()
        if abs(f - 1e6) < 1:
            s1m = sv(tot)
    vo2, per2 = noise_at("ln_base_rth", I_MAX, (1e6,), **{**BASE, "ref_rth": 10e3})
    print(f"With noisy Thévenin Rth=10 kΩ (no RC): "
          f"S_v @ 1 MHz = **{sv(per2[0][1])*1e9:.1f} nV/√Hz** [SCH].\n")
    return s1m


def verify_full(kw):
    print("# 3) Full corner PM × load [SCH]\n")
    print("| mos | T | I | UGF_MHz | PM | Vout | gate |")
    print("|---|---:|---:|---:|---:|---:|---|")
    misses = 0
    worst_pm = 999.0
    for mos, temp in (("mos_tt", 27), ("mos_ss", 125), ("mos_ss", -40),
                      ("mos_ff", -40), ("mos_ff", 125)):
        for il, lab in ((I_LIGHT, "light"), (I_TYP, "typ"),
                        (I_MAX, "max"), (I_UHF, "uhf")):
            ugf, pm, vo = stb_one(f"ln_pm_{mos}_{temp}_{lab}", mos, temp, il,
                                  **kw)
            ok = pm is not None and pm >= PM_MIN and abs(vo - V_LO) < 0.08
            if not ok:
                misses += 1
            if pm is not None:
                worst_pm = min(worst_pm, pm)
            print(f"| {mos} | {temp} | {il*1e3:.2f} | {(ugf or 0)/1e6:.3f} | "
                  f"{pm if pm else float('nan'):.1f} | {vo:.4f} | "
                  f"{'PASS' if ok else 'MISS'} |")
    print(f"\nWorst PM={worst_pm:.1f}°; misses={misses}\n")

    print("# 4) Noise corners @ I_max [SCH]\n")
    print("| mos | T | S_v 100k | S_v 1M | ≤7@1M |")
    print("|---|---:|---:|---:|---|")
    noise_rows = []
    for mos, temp in (("mos_tt", 27), ("mos_ss", 125), ("mos_ss", -40),
                      ("mos_ff", -40), ("mos_ff", 125), ("mos_tt", -40),
                      ("mos_tt", 125), ("mos_ff", 27), ("mos_ss", 27)):
        vo, per = noise_at(f"ln_nc_{mos}_{temp}", I_MAX, (100e3, 1e6),
                           mos=mos, temp=temp, **kw)
        s100, s1m = sv(per[0][1]), sv(per[1][1])
        ok = s1m <= SV_TARGET
        print(f"| {mos} | {temp} | {s100*1e9:.2f} | {s1m*1e9:.2f} | "
              f"{'PASS' if ok else 'MISS'} |")
        noise_rows.append((mos, temp, s100, s1m, ok))
    print()

    print("# 5) Stepped ramp Vmin [SCH]\n")
    print("| corner | Vout_min | V_div_min | final | ≥1.181 | margin_mV |")
    print("|---|---:|---:|---:|---|---:|")
    ramp_rows = []
    t_step = T_RAMP / N_STEPS
    for tag, mos, temp in (("tt27", "mos_tt", 27), ("ss125", "mos_ss", 125),
                           ("ss_m40", "mos_ss", -40), ("ff_m40", "mos_ff", -40),
                           ("ff125", "mos_ff", 125), ("tt_m40", "mos_tt", -40),
                           ("tt125", "mos_tt", 125)):
        di = (I_MAX - I_LIGHT) / N_STEPS
        rise = max(t_step * 0.95, 100e-9)
        lines = [f"il0 (vout 0) isource dc={I_LIGHT}"]
        for k in range(N_STEPS):
            delay = 5e-6 + k * t_step
            lines.append(
                f'il{k+1} (vout 0) isource type="pulse" val0=0 val1={di:.8g} '
                f"delay={delay:.8g} rise={rise:.8g} fall=1n width=500u period=1000u"
            )
        b = body(I_LIGHT, **kw)
        b = b.replace(f"il (vout 0) isource dc={I_LIGHT}\n", "")
        b += "\n".join(lines) + "\n"
        text = header(mos) + b + f"""
control
  abort always
  options temp={temp} reltol=1e-3 rawfile="binary" strictsave=1
  save v(vout)
  analysis tr1 tran stop=80u step=5n
endc
"""
        run(f"ln_ramp_{tag}", text)
        tr = rawread(os.path.join(OUT, "tr1.raw")).get()
        t = np.real(tr["time"]).ravel()
        vo = np.real(tr["vout"]).ravel()
        m = (t >= 5e-6) & (t <= 5e-6 + T_RAMP + 10e-6)
        vmin = float(vo[m].min())
        vfinal = float(vo[(t > 50e-6) & (t < 60e-6)].mean())
        vdiv = vmin - I_MAX * R_ROUTE
        ok = vdiv >= V_DIV_GATE
        marg = (vdiv - V_DIV_GATE) * 1e3
        print(f"| {tag} | {vmin:.4f} | {vdiv:.4f} | {vfinal:.4f} | "
              f"{'PASS' if ok else 'MISS'} | {marg:.1f} |")
        ramp_rows.append((tag, vmin, vdiv, vfinal, ok, marg))
    print()

    print("# 6) Start-up with reference RC [SCH]\n")
    b = body(I_TYP, **kw)
    b = b.replace(
        f"videal (nref0 0) vsource dc={VREF:.8g}",
        f'videal (nref0 0) vsource type="pulse" val0=0 val1={VREF:.8g} '
        f"delay=1u rise=0.1u fall=1n width=400u period=800u",
    )
    text = header() + b + """
control
  abort always
  options temp=27 reltol=1e-3 rawfile="binary" strictsave=1
  save v(vout) v(vref)
  analysis tr1 tran stop=200u step=20n
endc
"""
    run("ln_startup", text)
    tr = rawread(os.path.join(OUT, "tr1.raw")).get()
    t = np.real(tr["time"]).ravel()
    vo = np.real(tr["vout"]).ravel()
    final = float(vo[(t > 150e-6) & (t < 180e-6)].mean())
    band = 0.01 * abs(final) + 1e-3
    t_settle = float("nan")
    for i, ti in enumerate(t):
        if ti < 1.2e-6:
            continue
        if abs(vo[i] - final) < band:
            j = np.searchsorted(t, ti + 10e-6)
            if j < len(vo) and np.all(np.abs(vo[i:j] - final) < band):
                t_settle = (ti - 1e-6) * 1e6
                break
    rref = kw.get("rref") or 0
    cref = kw.get("cref") or 0
    tau = (rref * cref) if (rref and cref) else 0.0
    fcorn = (1 / (2 * math.pi * rref * cref)) if (rref and cref) else float("nan")
    print(f"Rref={rref*1e-6:.2f} MΩ × Cref={cref*1e12:.0f} pF → "
          f"τ={tau*1e6:.1f} µs, f_c≈{fcorn/1e3:.2f} kHz [HAND].")
    print(f"Cfb={kw.get('cfb', 0)*1e12:.0f} pF across rf1 → HF unity-gain "
          f"(f_z≈{1/(2*math.pi*200e3*kw['cfb'])/1e3:.1f} kHz) [HAND].")
    print(f"Start-up to 1% of {final:.3f} V: **{t_settle:.1f} µs** [SCH].")
    wake_ok = t_settle == t_settle and t_settle < 50
    print(f"Fits wake ≤150 µs (enable with pll_on, before ramp): "
          f"{'OK' if wake_ok else 'CHECK'} [MODEL+SCH].\n")

    print("# 7) I_q / area / D7 [SCH+HAND]\n")
    ib = kw["ib"]
    iq_est = ib * 3
    ctot = kw["cout"] + kw["cg"] + (kw.get("cref") or 0) + (kw.get("cfb") or 0)
    a_c = ctot / MOS_F_PER_UM2 / 1e6
    pw = kw["pair_w"] * kw["pair_ng"]
    mw = kw["mir_w"] * kw["mir_ng"]
    a_mos = 0.008 + (pw + mw) * 2e-6 * 2 / 1e6
    a_tot = a_c + a_mos
    d7 = D7_VHF_TYP_NO_IQ + iq_est * 1e3
    print(f"ib={ib*1e6:.0f} µA → I_q≈{iq_est*1e6:.0f} µA [HAND ×3]")
    print(f"Area C+active ≈ **{a_tot:.4f} mm²** [HAND]")
    print(f"D7 VHF typ: {D7_VHF_TYP_NO_IQ:.2f} + {iq_est*1e3:.3f} = "
          f"**{d7:.3f} mA** "
          f"({'≤' if d7 <= D7_LIMIT else '>'} {D7_LIMIT})\n")

    return dict(misses=misses, worst_pm=worst_pm, noise_rows=noise_rows,
                ramp_rows=ramp_rows, t_settle=t_settle, iq_est=iq_est,
                a_tot=a_tot, d7=d7, fcorn=fcorn, tau=tau, wake_ok=wake_ok)


def main():
    print("# Low-noise VR_LO [SCH + HAND]\n")
    print("decisions.md **2026-12-03 — VR_LO noise**.\n")
    print(f"Target S_v ≤ {SV_TARGET*1e9:.0f} nV/√Hz @ 1 MHz; PM≥{PM_MIN:.0f}°; "
          f"V_div≥{V_DIV_GATE}; D7≤{D7_LIMIT} mA.\n")

    s_base = section_breakdown()
    print(f"Baseline S_v @ 1 MHz = {s_base*1e9:.1f} nV/√Hz [SCH].\n")

    print("# 2) Low-noise pick [SCH]\n")
    print("DC ÷2 kept (NMOS CM). Cfb across rf1 → HF unity-gain. "
          "Large pair + ref RC.\n")
    print("| param | value |")
    print("|---|---|")
    for k, v in LN.items():
        print(f"| {k} | {v} |")
    print()

    vo, per = noise_at("ln_pick_bd", I_MAX, (100e3, 1e6), **LN)
    print(f"Vout={vo:.4f} V\n")
    for f, tot, c in per:
        buckets, rows = classify(c)
        print(f"## {f/1e3:.0f} kHz — S_v=**{sv(tot)*1e9:.2f}** nV/√Hz\n")
        print("| Bucket | nV/√Hz | % |")
        print("|---|---:|---:|")
        t = abs(tot) or 1
        for name in ("reference", "pair", "mirrors", "pass_dev", "feedback",
                     "bias", "comp", "other"):
            v = buckets[name]
            print(f"| {name} | {sv(v)*1e9:.2f} | {100*v/t:.1f} |")
        print()
    s_tt = sv(per[1][1])
    if s_tt > SV_TARGET:
        print(f"GATE=STOP_NOISE — tt S_v={s_tt*1e9:.1f} > 7 nV.\n")
        return 1

    res = verify_full(LN)
    noise_ok = all(r[4] for r in res["noise_rows"])
    ramp_ok = all(r[4] for r in res["ramp_rows"])
    d7_ok = res["d7"] <= D7_LIMIT
    pm_ok = res["misses"] == 0

    # Worst-corner S_v for floor inject
    s_worst = max(r[3] for r in res["noise_rows"])
    s_tt_1m = next(r[3] for r in res["noise_rows"]
                   if r[0] == "mos_tt" and r[1] == 27)

    print("# Gate\n")
    print("| Check | Result |")
    print("|---|---|")
    print(f"| S_v ≤ 7 nV @ 1 MHz all corners | "
          f"{'PASS' if noise_ok else 'MISS'} (worst {s_worst*1e9:.2f}) [SCH] |")
    print(f"| PM ≥ 60° | {'PASS' if pm_ok else 'MISS'} "
          f"(worst {res['worst_pm']:.1f}°) |")
    print(f"| Ramp V_div ≥ 1.181 | {'PASS' if ramp_ok else 'MISS'} |")
    print(f"| Start-up {res['t_settle']:.1f} µs | "
          f"{'PASS' if res['wake_ok'] else 'MISS'} [SCH] |")
    print(f"| D7 {res['d7']:.3f} ≤ {D7_LIMIT} | "
          f"{'PASS' if d7_ok else 'MISS'} [HAND] |")

    with open(os.path.join(OUT, "vr_lo_lownoise_params.txt"), "w") as f:
        for k, v in LN.items():
            f.write(f"{k}={v}\n")
        f.write(f"S_v_1M_tt={s_tt_1m}\n")
        f.write(f"S_v_1M_worst={s_worst}\n")
        f.write(f"t_settle_us={res['t_settle']}\n")
        f.write(f"Iq_est={res['iq_est']}\n")
        f.write(f"area_mm2={res['a_tot']}\n")
        f.write(f"D7_mA={res['d7']}\n")
        f.write(f"V_LO={V_LO}\n")
        f.write(f"VREF={VREF}\n")

    if not (noise_ok and pm_ok and ramp_ok and d7_ok and res["wake_ok"]):
        print("\nGATE=FAIL — stop before floors.\n")
        return 1
    print("\nGATE=PASS — proceed to floors with simulated S_v "
          f"(use worst-corner {s_worst*1e9:.2f} nV/√Hz).\n")
    return 0


if __name__ == "__main__":
    class Tee:
        def __init__(self, path):
            self.f = open(path, "w")
            self.o = sys.stdout

        def write(self, x):
            self.o.write(x)
            self.f.write(x)

        def flush(self):
            self.o.flush()
            self.f.flush()

    sys.stdout = Tee(os.path.join(OUT, "summary_vr_lo_lownoise.txt"))
    try:
        raise SystemExit(main())
    finally:
        sys.stdout.f.close()
        sys.stdout = sys.stdout.o
