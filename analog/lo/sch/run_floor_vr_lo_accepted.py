#!/usr/bin/env python3
"""Divider floors with accepted VR_LO (ib=60 µA) noise per corner [SCH].

S_v @ 1 MHz from `analog/vco/ldo` accepted design (Cfb HF unity-gain, large
pair, ref RC). Stiff additive inject (shared across domains).
UHF ≤ −151; VHF ≤ −150. Corners: ss/125, tt/27, ff/125 (and ff/−40).
"""
from __future__ import annotations

import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)
os.environ["LO_SCH_OUT"] = "out"
sys.path.insert(0, HERE)

import run_stage_noise as SN

V_LO = 1.255
KT = 1.380649e-23 * 300.0
SN.TARGET_UHF = -151.0
VHF_LIMIT = -150.0
SN.OUT = OUT

# Measured S_v @ 1 MHz for accepted ib=60 design [SCH]
# pair 400×80, mir 200×25, Cfb=100p, Cout=500p, Cg=150p, Rz=1k, Rref=1M, Cref=50p
CORNERS = [
    # (label, mos, temp, S_v_1M)
    ("ss125", "mos_ss", 125, 9.93e-9),
    ("tt27", "mos_tt", 27, 6.67e-9),
    ("ff125", "mos_ff", 125, 9.39e-9),
    ("ff_m40", "mos_ff", -40, 4.84e-9),
]

_orig_write = SN.write_run
_current_sv = 6.67e-9


def write_run_noisy(name, mos, temp, hdr_extra, body, probe, f_out, vdd, th=None):
    r_noise = _current_sv * _current_sv / (4.0 * KT)
    noise = f"rn_vrlo (n_vrlo_n 0) resistor r={r_noise:.6g} noisy=1\n"
    for rail in ("vbuf", "vdv", "vcv", "vdg", "vdd"):
        src = f"{rail}s ({rail} 0) vsource dc={vdd}"
        rep = (f"{rail}dc ({rail}_dc 0) vsource dc={vdd}\n"
               f"b_{rail} ({rail} 0) v=v({rail}_dc)+v(n_vrlo_n)")
        body = body.replace(src, rep)
    if "rn_vrlo" not in body:
        body = noise + body
    return _orig_write(name, mos, temp, hdr_extra, body, probe, f_out, vdd, th)


SN.write_run = write_run_noisy


def run_one(label, mos, temp, sv):
    global _current_sv
    _current_sv = sv
    SN.CORNER = (label, mos, V_LO, temp)
    # Isolate JSON per corner
    print(f"\n# Corner {label} ({mos} / {temp} °C), "
          f"S_v={sv*1e9:.2f} nV/√Hz @ 1 MHz [SCH]\n")
    sys.argv = [sys.argv[0], "uhf", "vhf"]
    rc = SN.main()
    jp = os.path.join(OUT, "stage_noise.json")
    data = json.load(open(jp)) if os.path.isfile(jp) else {}
    # stash
    open(os.path.join(OUT, f"stage_noise_{label}.json"), "w").write(
        json.dumps(data, indent=2))
    open(os.path.join(OUT, f"summary_stage_noise_{label}.txt"), "w").write(
        open(os.path.join(OUT, "summary_stage_noise.txt")).read()
        if os.path.isfile(os.path.join(OUT, "summary_stage_noise.txt")) else "")
    return data


def main():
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

    tee = os.path.join(OUT, "summary_floor_vr_lo_accepted.txt")
    sys.stdout = Tee(tee)
    try:
        print("# Divider floors with accepted VR_LO noise [SCH]\n")
        print("Design: ib=60 µA, pair 400u×80, mir 200u×25, Cfb=100 pF, "
              "Cout=500 pF, Cg=150 pF, Rz=1 kΩ, Rref=1 MΩ, Cref=50 pF.\n")
        print("Method: stiff additive white S_v (shared) + device noise at "
              "corner MOS / temp. UHF ≤ −151; VHF ≤ −150.\n")
        print("| Corner | S_v nV | UHF L_sum | UHF gate | VHF L_sum | VHF gate |")
        print("|---|---:|---:|---|---:|---|")
        any_fail = False
        rows = []
        for label, mos, temp, sv in CORNERS:
            data = run_one(label, mos, temp, sv)
            uhf = data.get("uhf", {}).get("L_sum", float("nan"))
            vhf = data.get("vhf", {}).get("L_sum", float("nan"))
            uok = uhf == uhf and uhf <= SN.TARGET_UHF
            vok = vhf == vhf and vhf <= VHF_LIMIT
            if not (uok and vok):
                any_fail = True
            print(f"| {label} | {sv*1e9:.2f} | {uhf:.1f} | "
                  f"{'PASS' if uok else 'MISS'} | {vhf:.1f} | "
                  f"{'PASS' if vok else 'MISS'} |")
            rows.append((label, sv, uhf, uok, vhf, vok))
        print()
        if any_fail:
            print("GATE=FAIL — stop before bypass / layout.\n")
            for label, sv, uhf, uok, vhf, vok in rows:
                if not uok:
                    print(f"  {label} UHF {uhf:.1f} vs ≤ {SN.TARGET_UHF:.0f} "
                          f"(miss {uhf - SN.TARGET_UHF:+.1f} dB)")
                if not vok:
                    print(f"  {label} VHF {vhf:.1f} vs ≤ {VHF_LIMIT:.0f} "
                          f"(miss {vhf - VHF_LIMIT:+.1f} dB)")
            return 1
        print("GATE=PASS — floors OK with accepted VR_LO noise.\n")
        return 0
    finally:
        sys.stdout.f.close()
        sys.stdout = sys.stdout.o


if __name__ == "__main__":
    raise SystemExit(main())
