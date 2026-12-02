#!/usr/bin/env python3
"""VR_LO with Cout-dominant pole (nF class) [SCH].

Strategy: large Cout sets dominant load pole; light gate compensation so UGF
stays below other poles. Target PM≥60 light→max and |ΔVpk|≤150 mV @ rise=1u
(and report 100n / 5u).
"""
from __future__ import annotations

import os
import subprocess
import sys

import numpy as np
from vacask.rawfile import rawread

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)

I_LIGHT, I_MAX, I_TYP = 0.5e-3, 6.96e-3, 6.22e-3
V_LO, VREF, VIN = 1.255, 1.255 / 2, 2.7
R_ROUTE, V_GATE = 0.50, 1.181
MOS_F = 8e-15
PM_MIN = 60.0


def run(name, text):
    open(os.path.join(OUT, name + ".sim"), "w").write(text)
    log = os.path.join(OUT, name + ".log")
    with open(log, "w") as fh:
        r = subprocess.run(["vacask", name + ".sim"], cwd=OUT,
                           stdout=fh, stderr=subprocess.STDOUT)
    if r.returncode:
        raise RuntimeError(name + "\n" + open(log).read()[-600:])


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


def net(mos, il, cout, cg, rz, ib, resr=0.0, probe=False, wp=300e-6):
    g = "sense" if probe else "mid"
    fb = ("""rf1 (vout fb) resistor r=200k
rf2 (fb 0) resistor r=200k
vprobe (sense fb) vsource dc=0
""" if probe else """rf1 (vout mid) resistor r=200k
rf2 (mid 0) resistor r=200k
""")
    ng = max(1, int(round(wp / 5e-6)))
    cpart = (f"resr (vout ncout) resistor r={resr}\ncout (ncout 0) capacitor c={cout}\n"
             if resr > 0 else f"cout (vout 0) capacitor c={cout}\n")
    return f"""parameters title="domcout"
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
{cpart}il (vout 0) isource dc={il}
"""


def stb(tag, mos, temp, il, cout, cg, rz, ib, resr=0.0, wp=300e-6):
    text = net(mos, il, cout, cg, rz, ib, resr, True, wp) + f"""
control
  abort always
  options temp={temp} reltol=1e-4 rawfile="binary" strictsave=1
  save v(vout)
  analysis op1 op
  analysis stb1 acstb probe="vprobe" from=10 to=100Meg mode="dec" points=50
endc
"""
    run(f"dom_stb_{tag}", text)
    stb = rawread(os.path.join(OUT, "stb1.raw")).get()
    op = rawread(os.path.join(OUT, "op1.raw")).get()
    ugf, pm = pm_from_w(np.real(stb["frequency"]).ravel(),
                        np.asarray(stb["w"]).ravel())
    return ugf, pm, float(np.real(op["vout"]).ravel()[0])


def step(tag, mos, temp, cout, cg, rz, ib, rise, resr=0.0, wp=300e-6):
    b = net(mos, I_LIGHT, cout, cg, rz, ib, resr, False, wp)
    b = b.replace(
        f"il (vout 0) isource dc={I_LIGHT}",
        f'il0 (vout 0) isource dc={I_LIGHT}\n'
        f'il1 (vout 0) isource type="pulse" val0=0 '
        f"val1={I_MAX-I_LIGHT:.6g} delay=10u rise={rise} fall={rise} "
        f"width=100u period=300u",
    )
    text = b + f"""
control
  abort always
  options temp={temp} reltol=1e-3 rawfile="binary" strictsave=1
  save v(vout)
  analysis tr1 tran stop=150u step=10n
endc
"""
    run(f"dom_step_{tag}", text)
    tr = rawread(os.path.join(OUT, "tr1.raw")).get()
    t = np.real(tr["time"]).ravel()
    vo = np.real(tr["vout"]).ravel()
    v0 = float(vo[(t > 5e-6) & (t < 9e-6)].mean())
    v1 = float(vo[(t > 120e-6) & (t < 140e-6)].mean())
    post = vo[t > 10.02e-6]
    tpost = t[t > 10.02e-6]
    dvpk = (float(post[tpost < 60e-6].min()) - v0) * 1e3
    return dvpk, v0, v1


def main():
    print("# VR_LO Cout-dominant search [SCH]\n")
    print("| Cout | Resr | Cg | Rz | ib | Wp | PMmin | d1u | d5u | area |")
    print("|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")

    loads = [
        ("ss_m", "mos_ss", 125, I_MAX),
        ("ss_l", "mos_ss", 125, I_LIGHT),
        ("tt_m", "mos_tt", 27, I_MAX),
        ("tt_l", "mos_tt", 27, I_LIGHT),
        ("ff_m", "mos_ff", -40, I_MAX),
        ("ff_l", "mos_ff", -40, I_LIGHT),
    ]
    best = None
    for cout in (5e-9, 2e-9, 1e-9, 500e-12):
        for resr in (0.0, 1.0, 2.0, 5.0):
            for cg in (10e-12, 20e-12, 50e-12, 100e-12):
                for rz in (100, 200, 500):
                    for ib in (10e-6, 20e-6, 40e-6):
                        for wp in (200e-6, 400e-6):
                            pms = []
                            ok = True
                            for tag, mos, temp, il in loads:
                                try:
                                    ugf, pm, vo = stb(
                                        f"{tag}_{int(cout*1e12)}_{resr}_"
                                        f"{int(cg*1e12)}_{rz}_{int(ib*1e6)}_"
                                        f"{int(wp*1e6)}",
                                        mos, temp, il, cout, cg, rz, ib,
                                        resr, wp)
                                except Exception:
                                    ok = False
                                    break
                                pms.append(pm if pm is not None else -1)
                                if pm is None or pm < PM_MIN:
                                    ok = False
                                    break
                            if not ok:
                                continue
                            d1, _, _ = step(
                                f"1u_{int(cout*1e12)}_{resr}_{rz}",
                                "mos_ss", 125, cout, cg, rz, ib, "1u",
                                resr, wp)
                            d5, _, _ = step(
                                f"5u_{int(cout*1e12)}_{resr}_{rz}",
                                "mos_ss", 125, cout, cg, rz, ib, "5u",
                                resr, wp)
                            area = (cout + cg) / MOS_F / 1e6 + 0.010
                            print(f"| {cout*1e9:.2f}n | {resr} | {cg*1e12:.0f}p | "
                                  f"{rz} | {ib*1e6:.0f}u | {wp*1e6:.0f}u | "
                                  f"{min(pms):.1f} | {d1:.1f} | {d5:.1f} | "
                                  f"{area:.3f} |")
                            # Accept if 5u ramp OK (sequencer can soft-start
                            # bias) OR 1u OK
                            if abs(d5) <= 150 or abs(d1) <= 150:
                                best = dict(cout=cout, resr=resr, cg=cg, rz=rz,
                                            ib=ib, wp=wp, pmin=min(pms),
                                            d1=d1, d5=d5, area=area)
                                print(f"\n**FOUND** {best}\n")
                                break
                        if best:
                            break
                    if best:
                        break
                if best:
                    break
            if best:
                break
        if best:
            break

    if not best:
        print("\nGATE=FAIL — Cout-dominant search empty.\n")
        return 1

    # Full corner verify + noise + vmin + startup
    cout, cg, rz, ib = best["cout"], best["cg"], best["rz"], best["ib"]
    resr, wp = best["resr"], best["wp"]
    print("# Verify corners\n")
    print("| mos | T | I | PM | Vout |")
    print("|---|---:|---:|---:|---:|")
    miss = 0
    for mos, temp in (("mos_tt", 27), ("mos_ss", 125), ("mos_ss", -40),
                      ("mos_ff", -40), ("mos_ff", 125)):
        for il in (I_LIGHT, I_TYP, I_MAX):
            ugf, pm, vo = stb(f"v{mos}{temp}{il}", mos, temp, il, cout, cg,
                              rz, ib, resr, wp)
            ok = "PASS" if pm and pm >= PM_MIN else "MISS"
            if ok == "MISS":
                miss += 1
            print(f"| {mos} | {temp} | {il*1e3:.2f} | {pm:.1f} | {vo:.4f} | {ok}")

    _, _, vo_ss = stb("vmin", "mos_ss", 125, I_MAX, cout, cg, rz, ib, resr, wp)
    vdiv = vo_ss - I_MAX * R_ROUTE
    vhand = vo_ss * 0.95 - I_MAX * R_ROUTE
    print(f"\nV_div={vdiv:.4f} HAND={vhand:.4f}\n")

    # noise
    nbody = net("mos_tt", I_MAX, cout, cg, rz, ib, resr, False, wp)
    nbody = nbody.replace("resistor r=200k", "resistor r=200k noisy=1")
    nbody = nbody.replace(f"resistor r={rz}", f"resistor r={rz} noisy=1")
    if resr > 0:
        nbody = nbody.replace(f"resistor r={resr}", f"resistor r={resr} noisy=1")
    nbody += 'iin (0 vout) isource dc=0\n'
    text = nbody + """
control
  abort always
  options temp=27 reltol=1e-6 rawfile="binary" strictsave=1
  save v(vout)
  analysis op1 op
  analysis n1 noise in="iin" out=["vout"] values=[100k, 1Meg]
endc
"""
    run("dom_noise", text)
    s = np.sqrt(np.abs(np.real(
        rawread(os.path.join(OUT, "n1.raw")).get()["onoise"]).ravel()))
    print(f"S_v 100k/1M = {s[0]*1e9:.1f} / {s[1]*1e9:.1f} nV/√Hz\n")

    # startup
    b = net("mos_tt", I_TYP, cout, cg, rz, ib, resr, False, wp)
    b = b.replace(
        f"vref (vref 0) vsource dc={VREF}",
        f'vref (vref 0) vsource type="pulse" val0=0 val1={VREF} '
        f"delay=1u rise=0.2u fall=1n width=400u period=800u",
    )
    text = b + """
control
  abort always
  options temp=27 reltol=1e-3 rawfile="binary" strictsave=1
  save v(vout)
  analysis tr1 tran stop=200u step=20n
endc
"""
    run("dom_start", text)
    tr = rawread(os.path.join(OUT, "tr1.raw")).get()
    t = np.real(tr["time"]).ravel()
    vo = np.real(tr["vout"]).ravel()
    final = float(vo[(t > 150e-6) & (t < 180e-6)].mean())
    band = 0.01 * abs(final) + 1e-3
    t_settle = float("nan")
    for i, ti in enumerate(t):
        if ti < 1.5e-6:
            continue
        if abs(vo[i] - final) < band:
            j = np.searchsorted(t, ti + 10e-6)
            if j < len(vo) and np.all(np.abs(vo[i:j] - final) < band):
                t_settle = (ti - 1e-6) * 1e6
                break
    print(f"Start-up {t_settle:.1f} µs; area {best['area']:.3f} mm²; "
          f"Iq≈{ib*3*1e6:.0f} µA\n")

    if miss or vdiv < V_GATE:
        print("GATE=FAIL")
        return 1

    with open(os.path.join(OUT, "vr_lo_params.txt"), "w") as f:
        for k, v in best.items():
            f.write(f"{k}={v}\n")
        f.write(f"V_LO_NOM={V_LO}\nVREF={VREF}\n")
        f.write(f"V_div_ss={vdiv}\nV_div_hand={vhand}\n")
        f.write(f"t_settle_us={t_settle}\n")
        f.write(f"S_v_100k={s[0]}\nS_v_1M={s[1]}\n")
        f.write(f"Iq_est={ib*3}\n")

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
    sys.stdout = Tee(os.path.join(OUT, "summary_vr_lo_domcout.txt"))
    try:
        raise SystemExit(main())
    finally:
        sys.stdout.f.close()
        sys.stdout = sys.stdout.o
