#!/usr/bin/env python3
"""VR_LO step droop vs enable ramp; optional Resr on Cout [SCH].

Baseline PM-pass: Cout=50p Cg=150p Rz=750 ib=20u V_LO=1.255.
Also try Cout=200p + Resr zero, and Cout=50p with rise 1n…5u.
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

I_LIGHT, I_MAX = 0.5e-3, 6.96e-3
VREF = 1.255 / 2
VIN = 2.7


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


def net(il, cout, cg, rz, ib, resr=0.0, probe=False):
    g = "sense" if probe else "mid"
    fb = ("""rf1 (vout fb) resistor r=200k
rf2 (fb 0) resistor r=200k
vprobe (sense fb) vsource dc=0
""" if probe else """rf1 (vout mid) resistor r=200k
rf2 (mid 0) resistor r=200k
""")
    if resr > 0:
        cpart = f"resr (vout ncout) resistor r={resr}\ncout (ncout 0) capacitor c={cout}\n"
    else:
        cpart = f"cout (vout 0) capacitor c={cout}\n"
    return f"""parameters title="vrlo_ramp"
include "sg13g2_vacask_common.lib"
include "cornerMOSlv.lib" section=mos_ss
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
mp (vout vg vin vin) sg13_lv_pmos w=200u l=0.13u ng=40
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


def do_stb(tag, cout, cg, rz, ib, resr, il):
    text = net(il, cout, cg, rz, ib, resr, probe=True) + """
control
  abort always
  options temp=125 reltol=1e-4 rawfile="binary" strictsave=1
  save v(vout)
  analysis op1 op
  analysis stb1 acstb probe="vprobe" from=100 to=100Meg mode="dec" points=40
endc
"""
    run(f"ramp_stb_{tag}", text)
    stb = rawread(os.path.join(OUT, "stb1.raw")).get()
    return pm_from_w(np.real(stb["frequency"]).ravel(),
                     np.asarray(stb["w"]).ravel())


def do_step(tag, cout, cg, rz, ib, resr, rise):
    b = net(I_LIGHT, cout, cg, rz, ib, resr)
    b = b.replace(
        f"il (vout 0) isource dc={I_LIGHT}",
        f'il0 (vout 0) isource dc={I_LIGHT}\n'
        f'il1 (vout 0) isource type="pulse" val0=0 '
        f"val1={I_MAX-I_LIGHT:.6g} delay=5u rise={rise} fall={rise} "
        f"width=80u period=200u",
    )
    text = b + """
control
  abort always
  options temp=125 reltol=1e-3 rawfile="binary" strictsave=1
  save v(vout)
  analysis tr1 tran stop=100u step=5n
endc
"""
    run(f"ramp_step_{tag}", text)
    tr = rawread(os.path.join(OUT, "tr1.raw")).get()
    t = np.real(tr["time"]).ravel()
    vo = np.real(tr["vout"]).ravel()
    v0 = float(vo[(t > 3e-6) & (t < 4.5e-6)].mean())
    v1 = float(vo[(t > 70e-6) & (t < 80e-6)].mean())
    post = vo[t > 5.002e-6]
    tpost = t[t > 5.002e-6]
    dvpk = (float(post[tpost < 40e-6].min()) - v0) * 1e3
    return dvpk, v0, v1


def main():
    print("# VR_LO droop vs ramp / Resr [SCH] ss/125\n")
    base = dict(cout=50e-12, cg=150e-12, rz=750, ib=20e-6, resr=0.0)

    print("## A) Baseline Cout=50p — rise sweep\n")
    print("| rise | ΔVpk mV | V0→V1 |")
    print("|---|---:|---|")
    for rise in ("1n", "10n", "100n", "500n", "1u", "2u", "5u"):
        d, v0, v1 = do_step(f"r{rise}", **base, rise=rise)
        print(f"| {rise} | {d:.1f} | {v0:.3f}→{v1:.3f} |")

    print("\n## B) Cout + Resr for PM and droop @ rise=100n / 1u\n")
    print("| Cout | Resr | Cg | PM max | PM light | d100n | d1u |")
    print("|---:|---:|---:|---:|---:|---:|---:|")
    for cout in (50e-12, 100e-12, 200e-12, 500e-12, 1e-9):
        for resr in (0.0, 0.5, 1.0, 2.0, 5.0):
            for cg, rz, ib in ((150e-12, 750, 20e-6), (100e-12, 500, 20e-6),
                               (50e-12, 500, 40e-6)):
                try:
                    _, pm_m = do_stb(f"m{cout}_{resr}_{cg}", cout, cg, rz, ib,
                                     resr, I_MAX)
                    _, pm_l = do_stb(f"l{cout}_{resr}_{cg}", cout, cg, rz, ib,
                                     resr, I_LIGHT)
                except Exception:
                    continue
                if pm_m is None or pm_l is None or pm_m < 60 or pm_l < 60:
                    continue
                d100, _, _ = do_step(f"d100_{cout}_{resr}_{cg}", cout, cg, rz,
                                     ib, resr, "100n")
                d1u, _, _ = do_step(f"d1u_{cout}_{resr}_{cg}", cout, cg, rz,
                                    ib, resr, "1u")
                print(f"| {cout*1e12:.0f}p | {resr} | {cg*1e12:.0f}p | "
                      f"{pm_m:.1f} | {pm_l:.1f} | {d100:.1f} | {d1u:.1f} |")
                if abs(d1u) <= 100 and abs(d100) <= 200:
                    print(f"\n**CANDIDATE** Cout={cout*1e12:.0f}p Resr={resr} "
                          f"Cg={cg*1e12:.0f}p Rz={rz} ib={ib*1e6:.0f}u\n")
                    with open(os.path.join(OUT, "vr_lo_params.txt"), "w") as f:
                        f.write(f"V_LO_NOM=1.255\nVREF={VREF}\n")
                        f.write(f"Cout={cout}\nResr={resr}\nCg={cg}\n")
                        f.write(f"Rz={rz}\nib={ib}\nWp=200e-6\n")
                        f.write(f"d100={d100}\nd1u={d1u}\n")
                    print("GATE=CANDIDATE")
                    return 0
    print("\nGATE=FAIL — no Resr/Cout candidate with PM≥60 and |d1u|≤100 mV")
    return 1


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
    sys.stdout = Tee(os.path.join(OUT, "summary_vr_lo_step_ramps.txt"))
    try:
        raise SystemExit(main())
    finally:
        sys.stdout.f.close()
        sys.stdout = sys.stdout.o
