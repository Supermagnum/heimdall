#!/usr/bin/env python3
"""Divider floors with VR_LO supply noise [SCH].

Stiff rail + additive white S_v ≈ 85 nV/√Hz (VR_LO @ 1 MHz [SCH]):
thermal of R = S_v²/(4kT) sensed onto each LO domain through a behavioral
source so load current does not drop across R (series-R alone collapses the
rail). Domains share one noise node (one VR_LO). V_LO = 1.255 V.
UHF ≤ −151; VHF ≤ −150.
"""
from __future__ import annotations

import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)
os.environ["LO_SCH_OUT"] = "out"
sys.path.insert(0, HERE)

import run_stage_noise as SN

SV = 85e-9
KT = 1.380649e-23 * 300.0
R_NOISE = SV * SV / (4.0 * KT)
V_LO = 1.255
SN.CORNER = ("tt", "mos_tt", V_LO, 27)
SN.OUT = OUT
SN.TARGET_UHF = -151.0
VHF_LIMIT = -150.0

_orig_write = SN.write_run


def write_run_noisy(name, mos, temp, hdr_extra, body, probe, f_out, vdd, th=None):
    # Shared Thévenin noise (no DC current through rn).
    noise = (f"rn_vrlo (n_vrlo_n 0) resistor r={R_NOISE:.6g} noisy=1\n")
    for rail in ("vbuf", "vdv", "vcv", "vdg", "vdd"):
        src = f"{rail}s ({rail} 0) vsource dc={vdd}"
        # Stiff DC + additive v(n_vrlo_n); PSD = 4kT·R = S_v².
        rep = (f"{rail}dc ({rail}_dc 0) vsource dc={vdd}\n"
               f"b_{rail} ({rail} 0) v=v({rail}_dc)+v(n_vrlo_n)")
        body = body.replace(src, rep)
    if "rn_vrlo" not in body:
        body = noise + body
    return _orig_write(name, mos, temp, hdr_extra, body, probe, f_out, vdd, th)


SN.write_run = write_run_noisy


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

    tee_path = os.path.join(OUT, "summary_floor_vr_lo_noise.txt")
    sys.stdout = Tee(tee_path)
    try:
        print("# Divider floors with VR_LO noise [SCH]\n")
        print(
            f"V_LO={V_LO} V; stiff + additive S_v≈{SV*1e9:.0f} nV/√Hz "
            f"(R_th={R_NOISE:.1f} Ω, shared, no IR drop) [SCH].\n"
        )
        sys.argv = [sys.argv[0], "uhf", "vhf"]
        rc = SN.main()
        import json
        jp = os.path.join(OUT, "stage_noise.json")
        if os.path.isfile(jp):
            data = json.load(open(jp))
            print("\n## Gate vs limits\n")
            print("| Band | L_sum | limit | gate |")
            print("|---|---:|---:|---|")
            for band, lim in (("uhf", SN.TARGET_UHF), ("vhf", VHF_LIMIT)):
                L = None
                if isinstance(data, dict):
                    if band in data and "L_sum" in data[band]:
                        L = data[band]["L_sum"]
                    elif "bands" in data and band in data["bands"]:
                        L = data["bands"][band].get("L_sum")
                if L is None:
                    print(f"| {band} | (see summary_stage_noise) | {lim} | CHECK |")
                else:
                    ok = "PASS" if L <= lim else "MISS"
                    print(f"| {band} | {L:.1f} | {lim} | {ok} |")
                    if ok == "MISS":
                        # Rough white-supply bound: report S_v that would be
                        # needed if supply dominated the miss (scale √power).
                        # ΔL dB → power ratio; if L_clean≈−154 UHF prior, isolate.
                        print(
                            f"  → need lower VR_LO S_v or isolation; "
                            f"see options below if both miss."
                        )
        print(f"\nDetail also in {OUT}/summary_stage_noise.txt")
        return rc
    finally:
        sys.stdout.f.close()
        sys.stdout = sys.stdout.o


if __name__ == "__main__":
    raise SystemExit(main())
