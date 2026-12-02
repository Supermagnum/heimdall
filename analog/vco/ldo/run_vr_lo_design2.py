#!/usr/bin/env python3
"""VR_LO redesign — larger Cout so LO-enable step does not collapse [SCH].

Prior Cout=50 pF: ΔVpk ≈ −4.7 V [SCH] (loop too slow vs I·t/C).
Search Cout ∈ {0.2, 0.5, 1, 2} nF MOS + comp; step rise 1 ns and 100 ns.
V_LO = 1.255 V so HAND ε V_div ≥ 1.181.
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

R_ROUTE_SS = 0.50
I_MAX = 6.96e-3
I_TYP = 6.22e-3
I_LIGHT = 0.5e-3
V_GATE = 1.181
V_LO = 1.255
VREF = V_LO / 2
VIN = 2.7
PM_MIN = 60.0
DROOP_MAX_MV = 150.0  # peak droop gate for 100 ns rise [HAND]
MOS_F = 8e-15


def run(name, text):
    open(os.path.join(OUT, name + ".sim"), "w").write(text)
    log = os.path.join(OUT, name + ".log")
    with open(log, "w") as fh:
        r = subprocess.run(["vacask", name + ".sim"], cwd=OUT,
                           stdout=fh, stderr=subprocess.STDOUT)
    if r.returncode:
        raise RuntimeError(name + "\n" + open(log).read()[-800:])


def header(mos="mos_tt"):
    return f"""parameters title="VR_LO2"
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


def body(il, cout, cg, rz, ib, wp=200e-6, probe=False):
    g = "sense" if probe else "mid"
    fb = ("""rf1 (vout fb) resistor r=200k
rf2 (fb 0) resistor r=200k
vprobe (sense fb) vsource dc=0
""" if probe else """rf1 (vout mid) resistor r=200k
rf2 (mid 0) resistor r=200k
""")
    ng = max(1, int(round(wp / 5e-6)))
    return f"""
vref (vref 0) vsource dc={VREF}
vin (vin 0) vsource dc={VIN}
mp (vout vg vin vin) sg13_lv_pmos w={wp*1e6:.3f}u l=0.13u ng={ng}
{fb}ib (vin nb) isource dc={ib}
mb (nb nb 0 0) sg13_lv_nmos w=4u l=2u ng=2
mt (t nb 0 0) sg13_lv_nmos w=8u l=2u ng=2
m1 (d1 {g} t 0) sg13_lv_nmos w=16u l=2u ng=4
m2 (vg vref t 0) sg13_lv_nmos w=16u l=2u ng=4
m3 (d1 d1 vin vin) sg13_lv_pmos w=32u l=2u ng=4
m4 (vg d1 vin vin) sg13_lv_pmos w=32u l=2u ng=4
rz (vg ncg) resistor r={rz}
cg (ncg 0) capacitor c={cg}
cout (vout 0) capacitor c={cout}
il (vout 0) isource dc={il}
"""


def stb(tag, mos, temp, il, cout, cg, rz, ib):
    text = header(mos) + body(il, cout, cg, rz, ib, probe=True) + f"""
control
  abort always
  options temp={temp} reltol=1e-4 rawfile="binary" strictsave=1
  save v(vout)
  analysis op1 op
  analysis stb1 acstb probe="vprobe" from=100 to=100Meg mode="dec" points=40
endc
"""
    run(f"vr2_stb_{tag}", text)
    stb = rawread(os.path.join(OUT, "stb1.raw")).get()
    op = rawread(os.path.join(OUT, "op1.raw")).get()
    w = np.asarray(stb["w"]).ravel()
    f = np.real(stb["frequency"]).ravel()
    return (*pm_from_w(f, w), float(np.real(op["vout"]).ravel()[0]))


def step(tag, mos, temp, cout, cg, rz, ib, rise):
    b = body(I_LIGHT, cout, cg, rz, ib)
    b = b.replace(
        f"il (vout 0) isource dc={I_LIGHT}",
        f'il0 (vout 0) isource dc={I_LIGHT}\n'
        f'il1 (vout 0) isource type="pulse" val0=0 '
        f"val1={I_MAX - I_LIGHT:.6g} delay=5u rise={rise} fall={rise} "
        f"width=40u period=100u",
    )
    text = header(mos) + b + f"""
control
  abort always
  options temp={temp} reltol=1e-3 rawfile="binary" strictsave=1
  save v(vout)
  analysis tr1 tran stop=50u step=2n
endc
"""
    run(f"vr2_step_{tag}", text)
    tr = rawread(os.path.join(OUT, "tr1.raw")).get()
    t = np.real(tr["time"]).ravel()
    vo = np.real(tr["vout"]).ravel()
    v0 = float(vo[(t > 3e-6) & (t < 4.5e-6)].mean())
    v1 = float(vo[(t > 35e-6) & (t < 40e-6)].mean())
    post_m = t > 5.002e-6
    post, tpost = vo[post_m], t[post_m]
    dvpk = (float(post[tpost < 20e-6].min()) - v0) * 1e3
    band = 0.01 * abs(v1 - v0) + 1e-4
    settle = float("nan")
    for i in range(len(tpost)):
        if tpost[i] < 5.1e-6:
            continue
        if abs(post[i] - v1) < band:
            j = np.searchsorted(tpost, tpost[i] + 2e-6)
            if j < len(post) and np.all(np.abs(post[i:j] - v1) < band):
                settle = (tpost[i] - 5e-6) * 1e6
                break
    return dvpk, settle, v0, v1


def main():
    print("# VR_LO redesign — Cout for step droop [SCH]\n")
    print(f"V_LO={V_LO} V; droop gate |ΔVpk|≤{DROOP_MAX_MV:.0f} mV @ rise=100 ns.\n")

    loads = [
        ("ss_max", "mos_ss", 125, I_MAX),
        ("ss_lt", "mos_ss", 125, I_LIGHT),
        ("tt_max", "mos_tt", 27, I_MAX),
        ("tt_lt", "mos_tt", 27, I_LIGHT),
        ("ff_max", "mos_ff", -40, I_MAX),
        ("ff_lt", "mos_ff", -40, I_LIGHT),
    ]

    print("| Cout | Cg | Rz | ib | PM_min | step1n | step100n | area |")
    print("|---:|---:|---:|---:|---:|---:|---:|---:|")

    best = None
    # Prefer larger Cout first for droop; modest Cg
    for cout in (2e-9, 1e-9, 500e-12, 200e-12):
        for cg in (50e-12, 100e-12, 150e-12, 200e-12):
            for rz in (300, 500, 750):
                for ib in (20e-6, 40e-6, 60e-6):
                    pms = []
                    ok_pm = True
                    for tag, mos, temp, il in loads:
                        try:
                            ugf, pm, vo = stb(
                                f"{tag}_{int(cout*1e12)}_{int(cg*1e12)}_"
                                f"{rz}_{int(ib*1e6)}",
                                mos, temp, il, cout, cg, rz, ib)
                        except Exception:
                            ok_pm = False
                            break
                        pms.append(pm)
                        if pm is None or pm < PM_MIN:
                            ok_pm = False
                            break
                    if not ok_pm:
                        continue
                    # step at ss (worst) 1 ns and 100 ns
                    try:
                        d1, s1, _, _ = step(
                            f"1n_{int(cout*1e12)}_{rz}_{int(ib*1e6)}",
                            "mos_ss", 125, cout, cg, rz, ib, "1n")
                        d100, s100, v0, v1 = step(
                            f"100n_{int(cout*1e12)}_{rz}_{int(ib*1e6)}",
                            "mos_ss", 125, cout, cg, rz, ib, "100n")
                    except Exception as e:
                        print(f"| {cout*1e9:.2f}n | {cg*1e12:.0f}p | {rz} | "
                              f"{ib*1e6:.0f}u | {min(pms):.1f} | FAIL | "
                              f"{str(e)[:30]} | |")
                        continue
                    area = (cout + cg) / MOS_F / 1e6 + 0.008
                    print(f"| {cout*1e9:.2f}n | {cg*1e12:.0f}p | {rz} | "
                          f"{ib*1e6:.0f}u | {min(pms):.1f} | {d1:.1f} | "
                          f"{d100:.1f} | {area:.3f} |")
                    if abs(d100) <= DROOP_MAX_MV and abs(d1) <= 500:
                        # allow worse 1ns if 100ns OK (real en_lodiv ~bias ramp)
                        best = dict(cout=cout, cg=cg, rz=rz, ib=ib,
                                    pmin=min(pms), d1=d1, d100=d100,
                                    s100=s100, area=area, pms=pms)
                        print(f"\n**FOUND** Cout={cout*1e9:.2f}nF Cg={cg*1e12:.0f}p "
                              f"Rz={rz} ib={ib*1e6:.0f}u "
                              f"d100={d100:.1f} mV area={area:.3f} mm²\n")
                        break
                if best:
                    break
            if best:
                break
        if best:
            break

    if not best:
        print("\nGATE=FAIL — no design with PM≥60 and droop≤150 mV @100 ns.\n")
        return 1

    cout, cg, rz, ib = best["cout"], best["cg"], best["rz"], best["ib"]
    print("# Full verify\n")
    print("| mos | T | I | PM | Vout |")
    print("|---|---:|---:|---:|---:|")
    corners = []
    for mos, temp in (("mos_tt", 27), ("mos_ss", 125), ("mos_ss", -40),
                      ("mos_ff", -40), ("mos_ff", 125)):
        for il, lab in ((I_LIGHT, "lt"), (I_TYP, "typ"), (I_MAX, "max")):
            ugf, pm, vo = stb(f"v_{mos}_{temp}_{lab}", mos, temp, il,
                              cout, cg, rz, ib)
            ok = "PASS" if pm >= PM_MIN else "MISS"
            print(f"| {mos} | {temp} | {il*1e3:.2f} | {pm:.1f} | {vo:.4f} | {ok}")
            corners.append(dict(pm=pm, vo=vo, ok=ok, mos=mos, temp=temp, il=il))

    print("\n| corner | rise | ΔVpk | settle |")
    print("|---|---|---:|---:|")
    for tag, mos, temp in (("tt", "mos_tt", 27), ("ss", "mos_ss", 125),
                           ("ff", "mos_ff", -40)):
        for rise in ("1n", "100n"):
            d, s, v0, v1 = step(f"vf_{tag}_{rise}", mos, temp, cout, cg, rz, ib,
                                rise)
            print(f"| {tag}/{temp} | {rise} | {d:.1f} | {s:.2f} |")

    # vmin
    _, _, vo_ss = stb("vmin", "mos_ss", 125, I_MAX, cout, cg, rz, ib)
    ir = I_MAX * R_ROUTE_SS
    vdiv = vo_ss - ir
    vhand = vo_ss * 0.95 - ir
    print(f"\nV_div ss = {vdiv:.4f} V; HAND = {vhand:.4f} V "
          f"(gate {V_GATE})\n")

    # noise
    print("| I | offset | S_v nV |")
    b = body(I_MAX, cout, cg, rz, ib).replace(
        "resistor r=200k", "resistor r=200k noisy=1").replace(
        f"resistor r={rz}", f"resistor r={rz} noisy=1")
    b += 'iin (0 vout) isource dc=0\n'
    text = header() + b + """
control
  abort always
  options temp=27 reltol=1e-6 rawfile="binary" strictsave=1
  save v(vout)
  analysis op1 op
  analysis n1 noise in="iin" out=["vout"] values=[100k, 1Meg]
endc
"""
    run("vr2_noise", text)
    n = rawread(os.path.join(OUT, "n1.raw")).get()
    s = np.sqrt(np.abs(np.real(n["onoise"]).ravel()))
    print(f"| max | 100k | {s[0]*1e9:.2f} |")
    print(f"| max | 1M | {s[1]*1e9:.2f} |")

    # startup
    b = body(I_TYP, cout, cg, rz, ib)
    b = b.replace(
        f"vref (vref 0) vsource dc={VREF}",
        f'vref (vref 0) vsource type="pulse" val0=0 val1={VREF} '
        f"delay=1u rise=0.1u fall=1n width=200u period=400u",
    )
    text = header() + b + """
control
  abort always
  options temp=27 reltol=1e-3 rawfile="binary" strictsave=1
  save v(vout)
  analysis tr1 tran stop=100u step=5n
endc
"""
    run("vr2_start", text)
    tr = rawread(os.path.join(OUT, "tr1.raw")).get()
    t = np.real(tr["time"]).ravel()
    vo = np.real(tr["vout"]).ravel()
    final = float(vo[(t > 80e-6) & (t < 90e-6)].mean())
    band = 0.01 * abs(final) + 1e-3
    t_settle = float("nan")
    for i, ti in enumerate(t):
        if ti < 1.2e-6:
            continue
        if abs(vo[i] - final) < band:
            j = np.searchsorted(t, ti + 5e-6)
            if j < len(vo) and np.all(np.abs(vo[i:j] - final) < band):
                t_settle = (ti - 1e-6) * 1e6
                break
    print(f"\nStart-up: {t_settle:.2f} µs; area={best['area']:.4f} mm²; "
          f"Iq≈{ib*3*1e6:.0f} µA\n")

    misses = [c for c in corners if c["ok"] != "PASS"]
    if misses or vdiv < V_GATE:
        print("GATE=FAIL")
        return 1
    if vhand < V_GATE:
        print(f"Note: HAND ε {vhand:.4f} < {V_GATE} — divider gates at SCH "
              f"Vmin {vdiv:.4f} or raise V_LO further.\n")

    with open(os.path.join(OUT, "vr_lo_params.txt"), "w") as f:
        f.write(f"V_LO_NOM={V_LO}\nVREF={VREF}\n")
        f.write(f"Cout={cout}\nCg={cg}\nRz={rz}\nib={ib}\nWp=200e-6\n")
        f.write(f"V_div_ss={vdiv}\nV_div_hand={vhand}\n")
        f.write(f"t_settle_us={t_settle}\narea_mm2={best['area']}\n")
        f.write(f"Iq_est={ib*3}\n")
        f.write(f"S_v_100k={s[0]}\nS_v_1M={s[1]}\n")
        f.write(f"d100_ss={best['d100']}\n")

    print("GATE=PASS")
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
    sys.stdout = Tee(os.path.join(OUT, "summary_vr_lo_design2.txt"))
    try:
        raise SystemExit(main())
    finally:
        sys.stdout.f.close()
        sys.stdout = sys.stdout.o
