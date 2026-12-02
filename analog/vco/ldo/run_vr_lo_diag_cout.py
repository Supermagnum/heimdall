#!/usr/bin/env python3
"""Diagnose PM vs Cout for VR_LO [SCH]."""
import os
import subprocess

import numpy as np
from vacask.rawfile import rawread

OUT = os.path.join(os.path.dirname(__file__), "out")
VREF = 1.255 / 2


def run(name, text):
    open(os.path.join(OUT, name + ".sim"), "w").write(text)
    log = os.path.join(OUT, name + ".log")
    with open(log, "w") as fh:
        r = subprocess.run(["vacask", name + ".sim"], cwd=OUT,
                           stdout=fh, stderr=subprocess.STDOUT)
    if r.returncode:
        raise RuntimeError(open(log).read()[-500:])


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


def one(cout, cg, rz, ib, il, resr=0.0):
    if resr:
        cpart = (f"resr (vout ncout) resistor r={resr}\n"
                 f"cout (ncout 0) capacitor c={cout}\n")
    else:
        cpart = f"cout (vout 0) capacitor c={cout}\n"
    text = f"""parameters title="d"
include "sg13g2_vacask_common.lib"
include "cornerMOSlv.lib" section=mos_tt
include "cornerCAP.lib" section=cap_typ
include "cornerRES.lib" section=res_typ
load "resistor.osdi"
load "capacitor.osdi"
model resistor resistor
model capacitor capacitor
model vsource vsource
model isource isource
vref (vref 0) vsource dc={VREF}
vin (vin 0) vsource dc=2.7
mp (vout vg vin vin) sg13_lv_pmos w=300u l=0.13u ng=60
rf1 (vout fb) resistor r=200k
rf2 (fb 0) resistor r=200k
vprobe (sense fb) vsource dc=0
ib (vin nb) isource dc={ib}
mb (nb nb 0 0) sg13_lv_nmos w=4u l=2u ng=2
mt (t nb 0 0) sg13_lv_nmos w=8u l=2u ng=2
m1 (d1 sense t 0) sg13_lv_nmos w=16u l=2u ng=4
m2 (vg vref t 0) sg13_lv_nmos w=16u l=2u ng=4
m3 (d1 d1 vin vin) sg13_lv_pmos w=32u l=2u ng=4
m4 (vg d1 vin vin) sg13_lv_pmos w=32u l=2u ng=4
rz (vg ncg) resistor r={rz}
cg (ncg 0) capacitor c={cg}
{cpart}il (vout 0) isource dc={il}
control
  abort always
  options temp=27 reltol=1e-4 rawfile="binary" strictsave=1
  save v(vout)
  analysis op1 op
  analysis stb1 acstb probe="vprobe" from=10 to=100Meg mode="dec" points=50
endc
"""
    run("diag", text)
    stb = rawread(os.path.join(OUT, "stb1.raw")).get()
    op = rawread(os.path.join(OUT, "op1.raw")).get()
    ugf, pm = pm_from_w(np.real(stb["frequency"]).ravel(),
                        np.asarray(stb["w"]).ravel())
    vo = float(np.real(op["vout"]).ravel()[0])
    wdc = abs(complex(np.asarray(stb["w"]).ravel()[0]))
    print(f"C={cout*1e9:.2f}n Cg={cg*1e12:.0f}p Rz={rz} ib={ib*1e6:.0f}u "
          f"Resr={resr} I={il*1e3:.1f} -> V={vo:.3f} "
          f"UGF={(ugf or 0)/1e6:.3f} PM={pm} |W|={wdc:.0f}")
    return pm


print("# PM vs Cout diagnostic\n")
print("## 50p baseline")
one(50e-12, 150e-12, 750, 20e-6, 6.96e-3)
one(50e-12, 150e-12, 750, 20e-6, 0.5e-3)
print("\n## 1 nF grid")
for cg in (10e-12, 50e-12, 150e-12):
    for rz in (100, 500, 750):
        for ib in (10e-6, 20e-6):
            for resr in (0.0, 2.0):
                try:
                    one(1e-9, cg, rz, ib, 6.96e-3, resr)
                    one(1e-9, cg, rz, ib, 0.5e-3, resr)
                except Exception as e:
                    print("fail", cg, rz, ib, resr, str(e)[:80])
