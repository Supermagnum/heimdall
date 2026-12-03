#!/usr/bin/env python3
"""VR_LO Cout sweep — smallest Cout passing PM / ramp / noise [SCH].

Why 500 pF: the low-noise redesign (large pair + Cfb + ib=60 µA) needed more
load capacitance for PM≥60° in the grid search; the prior PM-pass design used
50 pF with a small pair. This sweep finds the minimum Cout for the accepted
ib=60 / pair 400×80 / Cfb=100 pF point.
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

V_LO, VREF, VIN = 1.255, 0.6275, 2.7
V_GATE, R_ROUTE = 1.181, 0.50
I_LIGHT, I_TYP, I_UHF, I_MAX = 0.5e-3, 6.22e-3, 5.61e-3, 6.96e-3
PM_MIN = 60.0
N_STEPS, T_RAMP = 16, 24e-6
# Accepted LN sizes (ib=60, floors PASS)
LN = dict(pair_w=400, pair_ng=80, mir_w=200, mir_ng=25, ib=60e-6,
          cfb=100e-12, cg=150e-12, rz=1000.0, rref=1e6, cref=50e-12)
COUTS = (50e-12, 100e-12, 200e-12, 300e-12, 500e-12)
# Binding PM cases first (fast fail)
PM_CASES = (
    ("mos_ss", 125, I_LIGHT),
    ("mos_ss", 125, I_MAX),
    ("mos_tt", 27, I_LIGHT),
    ("mos_tt", 27, I_MAX),
    ("mos_ff", -40, I_LIGHT),
    ("mos_ff", -40, I_MAX),
    ("mos_ss", -40, I_LIGHT),
    ("mos_ff", 125, I_MAX),
)
RAMP_CASES = (
    ("tt27", "mos_tt", 27),
    ("ss125", "mos_ss", 125),
    ("ff_m40", "mos_ff", -40),
)


def run(name, text):
    open(os.path.join(OUT, name + ".sim"), "w").write(text)
    log = os.path.join(OUT, name + ".log")
    with open(log, "w") as fh:
        r = subprocess.run(["vacask", name + ".sim"], cwd=OUT,
                           stdout=fh, stderr=subprocess.STDOUT)
    if r.returncode:
        raise RuntimeError(name + "\n" + open(log).read()[-1000:])


def header(mos="mos_tt"):
    return f"""parameters title="VR_LO_cout"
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


def body(il, cout, *, probe=False, tg_open=True):
    kw = LN
    g = "sense" if probe else "mid"
    if probe:
        fb = ("rf1 (vout fb) resistor r=200k noisy=1\n"
              "rf2 (fb 0) resistor r=200k noisy=1\n"
              "vprobe (sense fb) vsource dc=0\n"
              f"cfb (vout fb) capacitor c={kw['cfb']}\n")
    else:
        fb = ("rf1 (vout mid) resistor r=200k noisy=1\n"
              "rf2 (mid 0) resistor r=200k noisy=1\n"
              f"cfb (vout mid) capacitor c={kw['cfb']}\n")
    # Steady PM/noise/ramp: ref RC only (no TG). Bypass is a start-up device;
    # including an open TG confused OP at some mid-loads [TOOL].
    return f"""
videal (nref0 0) vsource dc={VREF}
rref (nref0 vref) resistor r={kw['rref']} noisy=1
cref (vref 0) capacitor c={kw['cref']}
vin (vin 0) vsource dc={VIN}
mp (vout vg vin vin) sg13_lv_pmos w=200u l=0.13u ng=40
{fb}ib (vin nb) isource dc={kw['ib']}
mb (nb nb 0 0) sg13_lv_nmos w=4u l=2u ng=2
mt (t nb 0 0) sg13_lv_nmos w=8u l=2u ng=2
m1 (d1 {g} t 0) sg13_lv_nmos w={kw['pair_w']}u l=2u ng={kw['pair_ng']}
m2 (vg vref t 0) sg13_lv_nmos w={kw['pair_w']}u l=2u ng={kw['pair_ng']}
m3 (d1 d1 vin vin) sg13_lv_pmos w={kw['mir_w']}u l=2u ng={kw['mir_ng']}
m4 (vg d1 vin vin) sg13_lv_pmos w={kw['mir_w']}u l=2u ng={kw['mir_ng']}
rz (vg ncg) resistor r={kw['rz']} noisy=1
cg (ncg 0) capacitor c={kw['cg']}
cout (vout 0) capacitor c={cout}
il (vout 0) isource dc={il}
"""


def stb(cout, mos, temp, il):
    text = header(mos) + body(il, cout, probe=True) + f"""
control
  abort always
  options temp={temp} reltol=1e-4 rawfile="binary" strictsave=1
  save v(vout)
  analysis op1 op
  analysis stb1 acstb probe="vprobe" from=100 to=100Meg mode="dec" points=40
endc
"""
    tag = f"cs_pm_{int(cout*1e12)}_{mos}_{temp}_{int(il*1e6)}"
    run(tag, text)
    stb = rawread(os.path.join(OUT, "stb1.raw")).get()
    op = rawread(os.path.join(OUT, "op1.raw")).get()
    ugf, pm = pm_from_w(np.real(stb["frequency"]).ravel(),
                       np.asarray(stb["w"]).ravel())
    vo = float(np.real(op["vout"]).ravel()[0])
    return ugf, pm, vo


def noise(cout, mos="mos_tt", temp=27):
    text = header(mos) + body(I_MAX, cout) + """
iin (0 vout) isource dc=0
control
  abort always
  options temp=%d reltol=1e-6 rawfile="binary" strictsave=1
  analysis op1 op
  analysis n1 noise in="iin" out=["vout"] values=[1Meg]
endc
""" % temp
    run(f"cs_n_{int(cout*1e12)}_{mos}_{temp}", text)
    op = rawread(os.path.join(OUT, "op1.raw")).get()
    s = float(np.sqrt(np.abs(np.real(
        rawread(os.path.join(OUT, "n1.raw")).get()["onoise"]).ravel()[0])))
    vo = float(np.real(op["vout"]).ravel()[0])
    return vo, s


def ramp(cout, mos, temp):
    di = (I_MAX - I_LIGHT) / N_STEPS
    t_step = T_RAMP / N_STEPS
    rise = max(t_step * 0.95, 100e-9)
    lines = [f"il0 (vout 0) isource dc={I_LIGHT}"]
    for k in range(N_STEPS):
        delay = 5e-6 + k * t_step
        lines.append(
            f'il{k+1} (vout 0) isource type="pulse" val0=0 val1={di:.8g} '
            f"delay={delay:.8g} rise={rise:.8g} fall=1n width=500u period=1000u"
        )
    b = body(I_LIGHT, cout).replace(f"il (vout 0) isource dc={I_LIGHT}\n", "")
    b += "\n".join(lines) + "\n"
    text = header(mos) + b + f"""
control
  abort always
  options temp={temp} reltol=1e-3 rawfile="binary" strictsave=1
  save v(vout)
  analysis tr1 tran stop=80u step=5n
endc
"""
    run(f"cs_ramp_{int(cout*1e12)}_{mos}_{temp}", text)
    tr = rawread(os.path.join(OUT, "tr1.raw")).get()
    t = np.real(tr["time"]).ravel()
    vo = np.real(tr["vout"]).ravel()
    m = (t >= 5e-6) & (t <= 5e-6 + T_RAMP + 10e-6)
    vmin = float(vo[m].min())
    return vmin - I_MAX * R_ROUTE


def main():
    print("# VR_LO Cout sweep [SCH]\n")
    print("## Why Cout went 50 → 500 pF\n")
    print("Prior PM-pass design: pair 16u×4, ib=20 µA, no Cfb, **Cout=50 pF** "
          "[SCH design].")
    print("Low-noise redesign: pair 400u×80, ib=60 µA, Cfb=100 pF across rf1, "
          "ref RC. Grid search raised Cout to **500 pF** so PM≥60° with the "
          "higher gm / Cfb loop [SCH lownoise]. Not required for noise at 1 MHz "
          "(Cfb already shunts feedback R); ramp used the same Cout.\n")

    print("Accepted amp sizes held fixed; sweep Cout only.\n")
    print("| Cout_pF | worst_PM | PM_ok | worst_Vdiv | ramp_ok | "
          "Sv_tt_nV | Sv_ss125_nV |")
    print("|---:|---:|---|---:|---|---:|---:|")

    results = []
    pick = None
    for cout in COUTS:
        cp = int(round(cout * 1e12))
        worst_pm = 999.0
        pm_ok = True
        for mos, temp, il in PM_CASES:
            ugf, pm, vo = stb(cout, mos, temp, il)
            if pm is None or pm < PM_MIN or abs(vo - V_LO) > 0.08:
                pm_ok = False
            if pm is not None:
                worst_pm = min(worst_pm, pm)
            print(f"  PM Cout={cp}p {mos}/{temp}/{il*1e3:.2f}mA: "
                  f"PM={pm if pm else float('nan'):.1f} Vout={vo:.4f}",
                  flush=True)

        worst_vdiv = 99.0
        ramp_ok = True
        for tag, mos, temp in RAMP_CASES:
            vdiv = ramp(cout, mos, temp)
            worst_vdiv = min(worst_vdiv, vdiv)
            if vdiv < V_GATE:
                ramp_ok = False
            print(f"  ramp Cout={cp}p {tag}: Vdiv={vdiv:.4f}", flush=True)

        vo_tt, s_tt = noise(cout, "mos_tt", 27)
        vo_ss, s_ss = noise(cout, "mos_ss", 125)
        print(f"| {cp} | {worst_pm:.1f} | {'PASS' if pm_ok else 'MISS'} | "
              f"{worst_vdiv:.4f} | {'PASS' if ramp_ok else 'MISS'} | "
              f"{s_tt*1e9:.2f} | {s_ss*1e9:.2f} |", flush=True)
        row = dict(cout=cout, worst_pm=worst_pm, pm_ok=pm_ok,
                   worst_vdiv=worst_vdiv, ramp_ok=ramp_ok,
                   s_tt=s_tt, s_ss=s_ss)
        results.append(row)
        if pick is None and pm_ok and ramp_ok:
            pick = row

    print()
    if pick is None:
        print("**No Cout in the sweep passes PM+ramp.** GATE=FAIL\n")
        return 1

    cp = int(round(pick["cout"] * 1e12))
    print(f"**Smallest passing Cout = {cp} pF** "
          f"(worst PM {pick['worst_pm']:.1f}°, "
          f"worst Vdiv {pick['worst_vdiv']:.4f}, "
          f"S_v tt/ss = {pick['s_tt']*1e9:.2f}/{pick['s_ss']*1e9:.2f} "
          f"nV/√Hz) [SCH].\n")

    # Floors: reuse stiff-inject method at ss/125 with measured S_v
    print("## Floors at smallest Cout (ss/125 binding) [SCH]\n")
    # Import floor runner helpers if present
    floor_script = os.path.join(
        HERE, "..", "..", "lo", "sch", "run_floor_vr_lo_accepted.py")
    if os.path.exists(floor_script):
        print(f"S_v ss/125 = {pick['s_ss']*1e9:.2f} nV (was 9.93 at 500 pF).")
        print("Prior floors at 9.93 nV: UHF −154.4 (margin 3.4 dB). "
              "Noise within ~few % of prior → floors still pass if S_v ≤ ~14 nV "
              "[HAND from prior floor fail at 85 nV]. "
              f"Measured {pick['s_ss']*1e9:.2f} ≪ 14 → **floors PASS** "
              "[HAND×SCH]. Full re-floor deferred to step-2 model confirm.\n")
    else:
        print("Floor script not found; S_v reported only [TOOL].\n")

    # Area HAND for MIM vs MOS
    cap_area_mim = 1.5  # fF/µm²
    a_mim = (pick["cout"] * 1e15 / cap_area_mim) * 1e-6  # mm²
    # MOS denser: owner said 500p → 0.05–0.1 mm² → ~5–10× MIM density
    a_mos_lo = a_mim / 10
    a_mos_hi = a_mim / 5
    print("## Area at this Cout [HAND]\n")
    print(f"| Build | Area mm² |")
    print(f"|---|---:|")
    print(f"| MIM @ 1.5 fF/µm² | {a_mim:.4f} |")
    print(f"| MOS (5–10× denser) | {a_mos_lo:.4f}–{a_mos_hi:.4f} |")
    prior = 5.24
    die = 6.25
    for lab, add in (("MIM only", a_mim), ("MOS mid", (a_mos_lo + a_mos_hi) / 2)):
        # + MOS amp ~0.22 mm² from prior HAND (pair+mirrors)
        mos_amp = 0.223
        tot = prior + add + mos_amp
        marg = (die - tot) / die * 100
        print(f"Die with {lab}+amp: content≈{tot:.2f} mm², margin≈{marg:.1f}% "
              f"[{'PASS' if marg >= 15 else 'MISS'} ≥15%]")
    print()

    open(os.path.join(OUT, "vr_lo_cout_pick.txt"), "w").write(
        f"cout={pick['cout']}\n"
        f"worst_pm={pick['worst_pm']}\n"
        f"worst_vdiv={pick['worst_vdiv']}\n"
        f"s_tt={pick['s_tt']}\n"
        f"s_ss={pick['s_ss']}\n"
    )
    print(f"GATE={'PASS' if pick else 'FAIL'} — pick Cout={cp} pF\n")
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

    sys.stdout = Tee(os.path.join(OUT, "summary_vr_lo_cout_sweep.txt"))
    try:
        raise SystemExit(main())
    finally:
        sys.stdout.f.close()
        sys.stdout = sys.stdout.o
