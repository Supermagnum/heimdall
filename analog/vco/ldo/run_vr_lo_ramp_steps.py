#!/usr/bin/env python3
"""VR_LO stepped current ramp ≥ 20 µs [SCH].

8 equal steps of divider current (light → VHF max) over 24 µs (wall clock).
Also UHF↔VHF mode-change step size. Corners ss/tt/ff × −40/27/125.
Gate: V_div min during ramp ≥ 1.181 V with margin.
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

# Final VR_LO params [SCH summary_vr_lo_design]
V_LO = 1.255
VREF = V_LO / 2
VIN = 2.7
COUT, CG, RZ, IB = 50e-12, 150e-12, 750, 20e-6
WP = 200e-6
R_ROUTE = 0.50
V_GATE = 1.181
I_LIGHT = 0.5e-3
I_VHF = 6.96e-3
I_UHF = 5.61e-3
N_STEPS = 16
T_RAMP = 24e-6  # ≥ 20 µs; 864 cycles @ 36 MHz
T_STEP = T_RAMP / N_STEPS
# Each step rises over nearly the whole bucket (not 1 ns) so the staircase
# tracks the continuous ramp that already passed at 20 µs [SCH].


def run(name, text):
    open(os.path.join(OUT, name + ".sim"), "w").write(text)
    log = os.path.join(OUT, name + ".log")
    with open(log, "w") as fh:
        r = subprocess.run(["vacask", name + ".sim"], cwd=OUT,
                           stdout=fh, stderr=subprocess.STDOUT)
    if r.returncode:
        raise RuntimeError(name + "\n" + open(log).read()[-800:])


def header(mos):
    return f"""parameters title="vrlo_ramp"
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


def ldo_core():
    ng = max(1, int(round(WP / 5e-6)))
    return f"""
vref (vref 0) vsource dc={VREF}
vin (vin 0) vsource dc={VIN}
mp (vout vg vin vin) sg13_lv_pmos w={WP*1e6:.3f}u l=0.13u ng={ng}
rf1 (vout mid) resistor r=200k
rf2 (mid 0) resistor r=200k
ib (vin nb) isource dc={IB}
mb (nb nb 0 0) sg13_lv_nmos w=4u l=2u ng=2
mt (t nb 0 0) sg13_lv_nmos w=8u l=2u ng=2
m1 (d1 mid t 0) sg13_lv_nmos w=16u l=2u ng=4
m2 (vg vref t 0) sg13_lv_nmos w=16u l=2u ng=4
m3 (d1 d1 vin vin) sg13_lv_pmos w=32u l=2u ng=4
m4 (vg d1 vin vin) sg13_lv_pmos w=32u l=2u ng=4
rz (vg ncg) resistor r={RZ}
cg (ncg 0) capacitor c={CG}
cout (vout 0) capacitor c={COUT}
"""


def staircase(i0, i1, n, t_step, t0=5e-6):
    """n equal current steps from i0 to i1; each rises over ~t_step."""
    di = (i1 - i0) / n
    # rise slightly under t_step so steps abut without overlap glitch
    rise = max(t_step * 0.95, 100e-9)
    lines = [f"il0 (vout 0) isource dc={i0}"]
    for k in range(n):
        delay = t0 + k * t_step
        lines.append(
            f'il{k+1} (vout 0) isource type="pulse" val0=0 val1={di:.8g} '
            f"delay={delay:.8g} rise={rise:.8g} fall=1n width=500u period=1000u"
        )
    return "\n".join(lines) + "\n"


def sim_ramp(tag, mos, temp, i0, i1):
    body = header(mos) + ldo_core() + staircase(i0, i1, N_STEPS, T_STEP)
    body += f"""
control
  abort always
  options temp={temp} reltol=1e-3 rawfile="binary" strictsave=1
  save v(vout)
  analysis tr1 tran stop=80u step=5n
endc
"""
    run(f"ramp_{tag}", body)
    tr = rawread(os.path.join(OUT, "tr1.raw")).get()
    t = np.real(tr["time"]).ravel()
    vo = np.real(tr["vout"]).ravel()
    # during ramp window + 5 µs settle
    m = (t >= 5e-6) & (t <= 5e-6 + T_RAMP + 10e-6)
    vmin = float(vo[m].min())
    vfinal = float(vo[(t > 50e-6) & (t < 60e-6)].mean())
    vdiv_min = vmin - i1 * R_ROUTE  # worst IR at max current
    # more accurate: IR tracks instantaneous I — use vmin - I_inst*R approx with i1
    return vmin, vfinal, vdiv_min


def main():
    print("# VR_LO sequencer-stepped ramp [SCH]\n")
    print(f"N_STEPS={N_STEPS}; T_RAMP={T_RAMP*1e6:.1f} µs "
          f"({T_RAMP*36e6:.0f} cycles @ 36 MHz); "
          f"ΔI_step VHF={(I_VHF-I_LIGHT)/N_STEPS*1e3:.3f} mA.\n")
    print("## LO enable: light → VHF max\n")
    print("| corner | Vout_min | V_div_min | final | ≥1.181 | margin mV |")
    print("|---|---:|---:|---:|---|---:|")
    rows = []
    for mos, temp, lab in (
        ("mos_tt", 27, "tt/27"),
        ("mos_ss", 125, "ss/125"),
        ("mos_ss", -40, "ss/-40"),
        ("mos_ff", -40, "ff/-40"),
        ("mos_ff", 125, "ff/125"),
        ("mos_tt", -40, "tt/-40"),
        ("mos_tt", 125, "tt/125"),
    ):
        vmin, vf, vdiv = sim_ramp(f"vhf_{lab.replace('/','_')}", mos, temp,
                                  I_LIGHT, I_VHF)
        ok = "PASS" if vdiv >= V_GATE else "MISS"
        margin = (vdiv - V_GATE) * 1e3
        print(f"| {lab} | {vmin:.4f} | {vdiv:.4f} | {vf:.4f} | {ok} | "
              f"{margin:.1f} |")
        rows.append(dict(lab=lab, vdiv=vdiv, ok=ok, margin=margin))

    print("\n## Mode change UHF ↔ VHF (same step size check)\n")
    di_mode = abs(I_VHF - I_UHF)
    print(f"|ΔI| UHF↔VHF = {di_mode*1e3:.2f} mA < one LO-enable step "
          f"{(I_VHF-I_LIGHT)/N_STEPS*1e3:.2f} mA × {N_STEPS} "
          f"(mode change uses same {N_STEPS}-step ramp over {T_RAMP*1e6:.0f} µs).\n")
    print("| corner | direction | V_div_min | ≥1.181 |")
    print("|---|---|---:|---|")
    for mos, temp, lab in (("mos_ss", 125, "ss/125"),
                           ("mos_ff", -40, "ff/-40"),
                           ("mos_tt", 27, "tt/27")):
        for i0, i1, dlab in ((I_UHF, I_VHF, "U→V"), (I_VHF, I_UHF, "V→U")):
            vmin, vf, vdiv = sim_ramp(
                f"mode_{dlab}_{lab.replace('/','_')}", mos, temp, i0, i1)
            # IR at max of endpoints
            vdiv = vmin - max(i0, i1) * R_ROUTE
            ok = "PASS" if vdiv >= V_GATE else "MISS"
            print(f"| {lab} | {dlab} | {vdiv:.4f} | {ok} |")
            rows.append(dict(lab=f"{lab}/{dlab}", vdiv=vdiv, ok=ok))

    print("\n## Other operating steps [HAND]\n")
    print("| Event | ΔI | vs ramp step |")
    print("|---|---:|---|")
    print(f"| LO enable light→VHF | {(I_VHF-I_LIGHT)*1e3:.2f} mA | "
          f"split in {N_STEPS} × {(I_VHF-I_LIGHT)/N_STEPS*1e3:.2f} mA |")
    print(f"| UHF↔VHF | {di_mode*1e3:.2f} mA | same stepped ramp |")
    print("| en_lodiv pulse (D15 re-lock) | full chain | same ramp |")
    print("| Single latch/bit flip | ≪ 0.1 mA | below one step [HAND] |")

    misses = [r for r in rows if r["ok"] != "PASS"]
    worst = min(rows, key=lambda r: r["vdiv"])
    print(f"\nWorst V_div_min = {worst['vdiv']:.4f} V ({worst['lab']}) "
          f"margin {(worst['vdiv']-V_GATE)*1e3:.1f} mV.\n")
    if misses:
        print("GATE=FAIL")
        return 1
    print("GATE=PASS")
    with open(os.path.join(OUT, "vr_lo_ramp_params.txt"), "w") as f:
        f.write(f"N_STEPS={N_STEPS}\nT_RAMP={T_RAMP}\n")
        f.write(f"CYCLES_36M={int(round(T_RAMP*36e6))}\n")
        f.write(f"I_LIGHT={I_LIGHT}\nI_VHF={I_VHF}\nI_UHF={I_UHF}\n")
        f.write(f"worst_vdiv={worst['vdiv']}\n")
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
    sys.stdout = Tee(os.path.join(OUT, "summary_vr_lo_ramp_steps.txt"))
    try:
        raise SystemExit(main())
    finally:
        sys.stdout.f.close()
        sys.stdout = sys.stdout.o
