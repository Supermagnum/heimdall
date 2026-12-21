#!/usr/bin/env python3
"""P3.9k — post-layout I+Q TIA current, gain and noise [PEX-RC].

Both channels of rx_tia_aaf_iq. PGA00. tt/27 and ss/85.
Current is the parent supply current. Zt and noise are the I channel.

Run inside the container from analog/rx/sch:
  python3 -u run_p39k_tia_iq_pex.py
"""
from __future__ import annotations

import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import run_p32c_hr3 as B  # noqa: E402
import run_p38n_tia_pex as T  # noqa: E402

PEX = os.path.abspath(os.path.join(
    HERE, "..", "layout", "p38", "out", "pex_rx_tia_aaf_iq",
    "rx_tia_aaf_iq.pex.spice"))
INC = os.path.join(HERE, "netlists", "rx_tia_aaf_iq_pex.inc")
OUT = os.path.join(HERE, "out", "summary_p39k_tia_iq_pex.txt")
PORTS = (
    "inpi inni outpi outni inpq innq outpq outnq vdd vss gain0 gain1"
)


def say(s: str = "") -> None:
    print(s, flush=True)
    with open(OUT, "a") as fh:
        fh.write(s + "\n")


def convert() -> None:
    T.PEX = PEX
    T.INC = INC
    # Reuse the P3.8n converter, then rename the subcircuit and ports.
    T.convert()
    text = open(INC).read()
    text = text.replace(
        "subckt rx_tia_aaf_pex (inp inn outp outn vdd vss gain0 gain1)",
        f"subckt rx_tia_aaf_iq_pex ({PORTS})",
    )
    text = text.replace("rx_tia_aaf PEX-RC", "rx_tia_aaf_iq PEX-RC")
    open(INC, "w").write(text)


def header(mos: str) -> str:
    return f"""parameters title="P3.9k tia iq pex"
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
ground 0
include "{INC}"
"""


def bias(vdd: float) -> str:
    return (
        f"vsup (vdd 0) vsource dc={vdd}\n"
        "vcm (vcm 0) vsource dc=0.44\n"
        "vg0 (gain0 0) vsource dc=0\n"
        "vg1 (gain1 0) vsource dc=0\n"
        "rcip (vcm inpi) resistor r=50k\n"
        "rcin (vcm inni) resistor r=50k\n"
        "rcqp (vcm inpq) resistor r=50k\n"
        "rcqn (vcm innq) resistor r=50k\n"
    )


def inst() -> str:
    return (
        "xt (inpi inni outpi outni inpq innq outpq outnq "
        "vdd 0 gain0 gain1) rx_tia_aaf_iq_pex\n"
    )


def meas_id(mos: str, temp: float, vdd: float) -> float:
    text = (
        header(mos) + bias(vdd) + inst()
        + f"""
control
  abort always
  options temp={temp} reltol=1e-3 rawfile="binary" strictsave=1
  save i(vsup)
  analysis op1 op
endc
"""
    )
    B.run_vacask(f"p39k_iq_id_{mos}_{int(temp)}", text)
    return abs(float(np.mean(np.real(np.asarray(
        B.raw("op1")["vsup:flow(br)"]).ravel())))) * 1e3


def meas_ac(mos: str, temp: float, vdd: float) -> dict:
    text = (
        header(mos) + bias(vdd)
        + "iin (vcm inpi) isource dc=0 mag=1u\n"
        + "iinb (inni vcm) isource dc=0 mag=1u\n"
        + inst()
        + f"""
control
  abort always
  options temp={temp} reltol=1e-3 rawfile="binary" strictsave=1
  save v(outpi) v(outni)
  analysis ac1 ac values=[1e4, 1e5, 1.5e6, 2e6]
  analysis n1 noise in="iin" out=["outpi", "outni"] values=[1e5]
endc
"""
    )
    B.run_vacask(f"p39k_iq_ac_{mos}_{int(temp)}", text)
    ac = B.raw("ac1")
    vp = np.asarray(ac["outpi"])
    vn = np.asarray(ac["outni"])
    zt = np.abs(vp - vn) / 2e-6
    n1 = B.raw("n1")
    on = float(np.real(np.asarray(n1["onoise"]).ravel()[0]))
    return dict(zt=zt, onoise=on)


def main() -> int:
    open(OUT, "w").write(
        "# P3.9k post-layout I+Q TIA\n\n"
        "rx_tia_aaf_iq with the core supply strap. PGA00. "
        "Input CM 0.44 V. Id is the parent current. "
        "Zt is the I-channel differential |vout|/|iin|. "
        "Noise is onoise at 100 kHz.\n\n"
    )
    if not os.path.isfile(PEX):
        say(f"missing {PEX}")
        return 1
    convert()
    say("| Corner | Id mA | Zt 10k | Zt 100k | Zt 1.5M | Zt 2M | onoise |")
    say("|---|---:|---:|---:|---:|---:|---:|")
    ok = True
    for tag, mos, vdd, temp in T.CORNERS:
        try:
            id_ma = meas_id(mos, temp, vdd)
            ac = meas_ac(mos, temp, vdd)
            zt = ac["zt"]
            say(
                f"| {tag}/{int(temp)} | {id_ma:.3f} | "
                f"{zt[0]:.1f} | {zt[1]:.1f} | {zt[2]:.1f} | {zt[3]:.1f} | "
                f"{ac['onoise']:.3e} |"
            )
        except Exception as exc:
            say(f"| {tag}/{int(temp)} | FAIL | {exc} |")
            print(exc, flush=True)
            ok = False
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
