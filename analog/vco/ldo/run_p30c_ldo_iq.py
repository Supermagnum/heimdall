#!/usr/bin/env python3
"""P3.0c — LDO quiescent current at light load [SCH].

VR_ANA1: accepted D21 verify topology (ib=40 µA, pair 16u×4, Cg/Rz).
VR_LO: accepted params (ib=60 µA, large pair, Cfb).
Others: not designed — report class estimate from VR_ANA1 basis only.
"""
from __future__ import annotations

import math
import os
import subprocess

import numpy as np
from vacask.rawfile import rawread

OUT = os.path.join(os.path.dirname(__file__), "out")
os.makedirs(OUT, exist_ok=True)
SUM = os.path.join(OUT, "summary_p30c_ldo_iq.txt")

HDR = """parameters title="p30c_ldo_iq"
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
"""


def run(name: str, text: str) -> None:
    open(os.path.join(OUT, name + ".sim"), "w").write(text)
    log = os.path.join(OUT, name + ".log")
    with open(log, "w") as fh:
        r = subprocess.run(
            ["vacask", name + ".sim"], cwd=OUT, stdout=fh, stderr=subprocess.STDOUT
        )
    if r.returncode:
        raise RuntimeError(name + "\n" + open(log).read()[-1200:])


def measure_iq(name: str, body: str, vin: float = 2.7) -> float:
    # Light load 1 µA — quiescent dominated by bias / mirrors / FB.
    # Sense supply current with a 0 V series source (vacask i() on that).
    text = f"""{HDR}
vin (vinx 0) vsource dc={vin}
vs (vinx vin) vsource dc=0
{body}
il (vout 0) isource dc=1u
control
  abort always
  options temp=27 reltol=1e-6 rawfile="binary" strictsave=1
  save i(vs) v(vout)
  analysis op1 op
endc
"""
    run(name, text)
    d = rawread(os.path.join(OUT, "op1.raw")).get()
    for k in d.names:
        kl = k.lower()
        if kl.startswith("i(") or "vs" in kl:
            return abs(float(np.real(np.asarray(d[k]).ravel()[0])))
    raise RuntimeError(f"{name}: no i(vs) in raw keys={list(d.names)[:40]}")


def vr_ana1_body() -> str:
    # Matches fix_ldo_verify.py accepted core (ib=40u).
    return """
vref (vref 0) vsource dc=0.65
mp (vout vg vin vin) sg13_lv_pmos w=400u l=0.13u ng=80
rf1 (vout mid) resistor r=200k
rf2 (mid 0) resistor r=200k
ib (vin nb) isource dc=40u
mb (nb nb 0 0) sg13_lv_nmos w=4u l=2u ng=2
mt (t nb 0 0) sg13_lv_nmos w=8u l=2u ng=2
m1 (d1 mid t 0) sg13_lv_nmos w=16u l=2u ng=4
m2 (d2 vref t 0) sg13_lv_nmos w=16u l=2u ng=4
m3 (d1 d1 vin vin) sg13_lv_pmos w=16u l=2u ng=4
m4 (vg d1 vin vin) sg13_lv_pmos w=16u l=2u ng=4
rz (vg ncg) resistor r=500
cg (ncg 0) capacitor c=100p
cout (vout 0) capacitor c=100p
"""


def vr_lo_body() -> str:
    # Accepted low-noise VR_LO (out/vr_lo_accepted_params.txt).
    return """
vref (vref 0) vsource dc=0.6275
mp (vout vg vin vin) sg13_lv_pmos w=400u l=0.13u ng=80
rf1 (vout mid) resistor r=200k
rf2 (mid 0) resistor r=200k
cfb (vout mid) capacitor c=100p
ib (vin nb) isource dc=60u
mb (nb nb 0 0) sg13_lv_nmos w=4u l=2u ng=2
mt (t nb 0 0) sg13_lv_nmos w=8u l=2u ng=2
m1 (d1 mid t 0) sg13_lv_nmos w=400u l=2u ng=80
m2 (d2 vref t 0) sg13_lv_nmos w=400u l=2u ng=80
m3 (d1 d1 vin vin) sg13_lv_pmos w=200u l=2u ng=25
m4 (vg d1 vin vin) sg13_lv_pmos w=200u l=2u ng=25
rz (vg ncg) resistor r=250
cg (ncg 0) capacitor c=300p
cout (vout 0) capacitor c=100p
"""


def main() -> None:
    lines = [
        "# P3.0c LDO quiescent at I_load = 1 µA, tt/27 °C, Vin=2.7 V [SCH]\n",
        "| Rail | I_q (µA) | Basis |\n|---|---:|---|\n",
    ]
    iq_a = measure_iq("iq_vr_ana1", vr_ana1_body())
    iq_l = measure_iq("iq_vr_lo", vr_lo_body())
    lines.append(f"| VR_ANA1 | **{iq_a*1e6:.1f}** | D21 verify core, ib=40 µA [SCH] |\n")
    lines.append(f"| VR_LO | **{iq_l*1e6:.1f}** | accepted params ib=60 µA [SCH] |\n")
    # Undesigned rails: same class as VR_ANA1 unless noted.
    lines.append(
        f"| VR_ANA2 / VR_DIG / VR_PA (each) | ≈ **{iq_a*1e6:.0f}** | same class as VR_ANA1 until designed [HAND] |\n"
    )
    lines.append(
        f"\nSum estimate RX mode (PA idle ≈ same Iq): "
        f"ANA1+LO+ANA2+DIG+PA ≈ "
        f"{(iq_a + iq_l + 3 * iq_a)*1e6:.0f} µA [SCH+HAND]\n"
    )
    open(SUM, "w").writelines(lines)
    print("".join(lines))


if __name__ == "__main__":
    main()
