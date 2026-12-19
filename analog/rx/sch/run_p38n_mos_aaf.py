#!/usr/bin/env python3
"""P3.8n — MOS capacitor C-V and AAF linearity versus an ideal capacitor [SCH].

sg13_moscap_n 30 um x 30 um, tt/27. AAF is the 2-pole 2 kohm / 99.47 pF
section. Nine MOS caps stand in for each 99.47 pF capacitor. Drive is
0.20 Vpp differential at 200 kHz around 0.60 V.
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import run_p32c_hr3 as B  # noqa: E402

OUT = os.path.join(HERE, "out", "summary_p38n_mos_aaf.txt")
F_AC = 1.0e6
F_SIG = 200.0e3
VCM = 0.60
VPK = 0.05  # each side; differential 0.20 Vpp


def say(lines: list[str]) -> None:
    text = "\n".join(lines) + "\n"
    open(OUT, "w").write(text)
    print(text, end="", flush=True)


def cv() -> list[tuple[float, float]]:
    rows = []
    for vb in (0.0, 0.2, 0.4, 0.5, 0.6, 0.7, 0.8, 1.0, 1.2):
        text = f"""parameters title="P3.8n moscap cv"
include "sg13g2_vacask_common.lib"
include "cornerMOSCAP.lib" section=moscap_tt
load "resistor.osdi"
load "capacitor.osdi"
model resistor resistor
model capacitor capacitor
model vsource vsource
ground 0
xc (g 0) sg13_moscap_n w=30u l=30u m=1
vb (g 0) vsource dc={vb} mag=1m
control
  abort always
  options temp=27 reltol=1e-6 rawfile="binary" strictsave=1
  save i(vb)
  analysis ac1 ac values=[{F_AC}]
endc
"""
        B.run_vacask("p38n_mos_cv", text)
        raw = B.raw("ac1")
        cur = complex(np.asarray(raw["vb:flow(br)"]).ravel()[0])
        cap = abs(cur.imag) / (2.0 * math.pi * F_AC * 1e-3)
        rows.append((vb, cap * 1e12))
    return rows


def aaf_deck(mos: bool) -> str:
    caps = []
    if mos:
        for name, node in (
            ("c1p", "n1p"), ("c1n", "n1n"), ("c2p", "outp"), ("c2n", "outn"),
        ):
            for i in range(9):
                caps.append(
                    f"x{name}{i} ({node} 0) sg13_moscap_n w=30u l=30u m=1")
    else:
        caps = [
            "c1p (n1p 0) capacitor c=99.47p",
            "c1n (n1n 0) capacitor c=99.47p",
            "c2p (outp 0) capacitor c=99.47p",
            "c2n (outn 0) capacitor c=99.47p",
        ]
    cap_lib = 'include "cornerMOSCAP.lib" section=moscap_tt\n' if mos else ""
    return f"""parameters title="P3.8n aaf {'mos' if mos else 'ideal'}"
include "sg13g2_vacask_common.lib"
include "cornerCAP.lib" section=cap_typ
{cap_lib}load "resistor.osdi"
load "capacitor.osdi"
model resistor resistor
model capacitor capacitor
model vsource vsource
ground 0
vinp (inp 0) vsource type="sine" sinedc={VCM} ampl={VPK} freq={F_SIG}
vinn (inn 0) vsource type="sine" sinedc={VCM} ampl=-{VPK} freq={F_SIG}
r1p (inp n1p) resistor r=2000
r1n (inn n1n) resistor r=2000
r2p (n1p outp) resistor r=2000
r2n (n1n outn) resistor r=2000
""" + "\n".join(caps) + """
control
  abort always
  options temp=27 reltol=1e-4 rawfile="binary" strictsave=1
  save v(outp) v(outn)
  analysis tr1 tran stop=100u step=20n maxstep=50n
endc
"""


def harmonics(mos: bool) -> dict:
    B.run_vacask("p38n_aaf_" + ("mos" if mos else "ideal"), aaf_deck(mos))
    raw = B.raw("tr1")
    t = np.real(np.asarray(raw["time"]).ravel())
    vd = np.real(np.asarray(raw["outp"]).ravel()) - np.real(
        np.asarray(raw["outn"]).ravel())
    n = min(len(t), len(vd))
    t, vd = t[:n], vd[:n]
    # Integer cycles after the first 40 us.
    msk = t >= 40e-6
    t, vd = t[msk], vd[msk]
    # Resample onto a uniform grid for the FFT.
    dt = 20e-9
    tu = np.arange(t[0], t[-1], dt)
    vu = np.interp(tu, t, vd)
    nfft = 1 << int(math.floor(math.log2(len(vu))))
    vu = vu[:nfft] - np.mean(vu[:nfft])
    spec = np.fft.rfft(vu * np.hanning(nfft))
    freq = np.fft.rfftfreq(nfft, dt)
    def bin_at(f0):
        return int(np.argmin(np.abs(freq - f0)))
    h1 = abs(spec[bin_at(F_SIG)])
    h3 = abs(spec[bin_at(3.0 * F_SIG)])
    hd3 = 20.0 * math.log10(max(h3, 1e-30) / max(h1, 1e-30))
    pp = float(np.max(vu) - np.min(vu))
    return dict(h1=h1, h3=h3, hd3=hd3, pp=pp)


def main() -> int:
    lines = [
        "# P3.8n MOS capacitor C-V and AAF linearity",
        "",
        "sg13_moscap_n 30 um x 30 um, tt/27, AC 1 MHz [SCH].",
        "AAF: two 2 kohm poles. MOS case uses 9 x 30x30 per capacitor.",
        "Drive 0.20 Vpp differential at 200 kHz, CM 0.60 V.",
        "",
        "| Vgb V | C pF | Tag |",
        "|---:|---:|---|",
    ]
    for vb, cpf in cv():
        lines.append(f"| {vb:.1f} | {cpf:.3f} | SCH |")
    lines += ["", "| Cap | h1 | h3 | HD3 dB | out pp V | Tag |",
              "|---|---:|---:|---:|---:|---|"]
    for mos, name in ((False, "ideal"), (True, "MOS")):
        h = harmonics(mos)
        lines.append(
            f"| {name} | {h['h1']:.4g} | {h['h3']:.4g} | {h['hd3']:.1f} | "
            f"{h['pp']:.4f} | SCH |"
        )
    say(lines)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
