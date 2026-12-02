#!/usr/bin/env python3
"""Quick Cg/Rz/ib sweep to recover PM≥60 with pre-R divider load [SCH]."""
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

R_SER = 10.0
I_VCO = 5.09e-3
I_DIV = 6.96e-3
V_LDO = 1.2509
VREF = V_LDO / 2
VIN = 2.7


def run(name, text):
    open(os.path.join(OUT, name + ".sim"), "w").write(text)
    log = os.path.join(OUT, name + ".log")
    with open(log, "w") as fh:
        r = subprocess.run(["vacask", name + ".sim"], cwd=OUT,
                           stdout=fh, stderr=subprocess.STDOUT)
    if r.returncode:
        raise RuntimeError(name + "\n" + open(log).read()[-800:])


def sc(c):
    return math.sqrt(c * 1e15 / 1.5)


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


def stb(tag, mos, temp, cboard, cg, rz, ib, c_div=100e-12):
    cb = ""
    if cboard:
        cb = ("resr (pin cbot) resistor r=0.05\n"
              f"cboard (cbot 0) capacitor c={cboard}\n")
    s = sc(100e-12)
    text = f"""parameters title="preR comp"
include "sg13g2_vacask_common.lib"
include "cornerMOSlv.lib" section={mos}
include "cornerCAP.lib" section=cap_typ
include "cornerRES.lib" section=res_typ
load "resistor.osdi"
load "capacitor.osdi"
load "inductor.osdi"
model resistor resistor
model capacitor capacitor
model inductor inductor
model vsource vsource
model isource isource
vref (vref 0) vsource dc={VREF}
vin (vin 0) vsource dc={VIN}
mp (vout vg vin vin) sg13_lv_pmos w=400u l=0.13u ng=80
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
xout (vout 0 0) cap_rfcmim w={s:.3f}u l={s:.3f}u
cdiv (vout 0) capacitor c={c_div}
rser (vout pad) resistor r={R_SER}
cpad (pad 0) capacitor c=2p
cesd (pad 0) capacitor c=1p
lbond (pad pin) inductor l=1.5n
{cb}il_vco (pad 0) isource dc={I_VCO}
il_div (vout 0) isource dc={I_DIV}
control
  abort always
  options temp={temp} reltol=1e-4 rawfile="binary" strictsave=1
  save v(vout) v(pad)
  analysis op1 op
  analysis stb1 acstb probe="vprobe" from=100 to=100Meg mode="dec" points=40
endc
"""
    run(f"tune_{tag}", text)
    stb = rawread(os.path.join(OUT, "stb1.raw")).get()
    w = np.asarray(stb["w"]).ravel()
    f = np.real(stb["frequency"]).ravel()
    return pm_from_w(f, w)


def main():
    print("# Pre-R compensation tune [SCH]\n")
    print("| Cg | Rz | ib | case | UGF | PM |")
    print("|---:|---:|---:|---|---:|---:|")
    # Critical cases from prior FAIL
    crit = [
        ("ss_rlc", "mos_ss", 125, 100e-9),
        ("tt_noc", "mos_tt", 27, 0.0),
        ("tt_light", "mos_tt", 27, 100e-9),  # will override I later — use light via I_DIV
    ]
    # For light load, temporarily monkey — just use I_DIV=0.5m in a separate call
    best = None
    for cg in (100e-12, 150e-12, 200e-12, 300e-12):
        for rz in (500, 750, 1000):
            for ib in (40e-6, 60e-6, 80e-6):
                pms = []
                ok_all = True
                # ss rlc max
                ugf, pm = stb(f"ss_{cg}_{rz}_{ib}", "mos_ss", 125, 100e-9,
                              cg, rz, ib)
                pms.append(("ss_rlc", ugf, pm))
                if pm is None or pm < 60:
                    ok_all = False
                # tt noc
                ugf2, pm2 = stb(f"noc_{cg}_{rz}_{ib}", "mos_tt", 27, 0.0,
                                cg, rz, ib)
                pms.append(("tt_noc", ugf2, pm2))
                if pm2 is None or pm2 < 60:
                    ok_all = False
                # light: patch by reusing with note — call with c_div same,
                # but need I_DIV=0.5m: hack via global
                global I_DIV
                old = I_DIV
                I_DIV = 0.5e-3
                ugf3, pm3 = stb(f"lt_{cg}_{rz}_{ib}", "mos_tt", 27, 100e-9,
                                cg, rz, ib)
                I_DIV = old
                pms.append(("tt_light", ugf3, pm3))
                if pm3 is None or pm3 < 60:
                    ok_all = False
                # also tt max rlc baseline
                ugf4, pm4 = stb(f"tt_{cg}_{rz}_{ib}", "mos_tt", 27, 100e-9,
                                cg, rz, ib)
                pms.append(("tt_rlc", ugf4, pm4))
                if pm4 is None or pm4 < 60:
                    ok_all = False
                for name, ugf, pm in pms:
                    print(f"| {cg*1e12:.0f}p | {rz} | {ib*1e6:.0f}u | {name} | "
                          f"{(ugf or 0)/1e6:.3f} | "
                          f"{pm if pm is not None else float('nan'):.1f} |")
                if ok_all:
                    best = (cg, rz, ib, pms)
                    print(f"\n**FOUND** Cg={cg*1e12:.0f}p Rz={rz} ib={ib*1e6:.0f}u\n")
                    break
            if best:
                break
        if best:
            break
    if not best:
        print("\nNo (Cg, Rz, ib) in sweep recovers all four cases to PM≥60.\n")
        print("GATE=FAIL_TUNE")
        return 1
    print("GATE=PASS_TUNE")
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
    sys.stdout = Tee(os.path.join(OUT, "summary_d21_preR_comp_tune.txt"))
    try:
        raise SystemExit(main())
    finally:
        sys.stdout.f.close()
        sys.stdout = sys.stdout.o
