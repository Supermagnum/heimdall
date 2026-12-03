#!/usr/bin/env python3
"""Retune Cg/Rz so a smaller Cout still hits PM≥60° [SCH].

Binding from cout sweep: ff/−40 @ I_max and tt/27 @ I_max are the hardest.
"""
from __future__ import annotations

import os
import sys

import run_vr_lo_cout_sweep as S

OUT = S.OUT
COUTS = (100e-12, 200e-12, 300e-12)
CGS = (50e-12, 100e-12, 150e-12, 200e-12, 300e-12)
RZS = (500.0, 750.0, 1000.0, 1500.0, 2000.0)
BIND = (
    ("mos_ff", -40, S.I_MAX),
    ("mos_tt", 27, S.I_MAX),
    ("mos_ss", 125, S.I_MAX),
    ("mos_ss", 125, S.I_LIGHT),
    ("mos_ff", -40, S.I_LIGHT),
)


def stb_comp(cout, cg, rz, mos, temp, il):
    # Temporarily patch LN cg/rz via body by overriding module LN
    old = dict(S.LN)
    S.LN = dict(old, cg=cg, rz=rz)
    try:
        return S.stb(cout, mos, temp, il)
    finally:
        S.LN = old


def main():
    print("# Cout + Cg/Rz retune for smaller Cout [SCH]\n")
    print("| Cout_pF | Cg_pF | Rz | worst_PM | ok |")
    print("|---:|---:|---:|---:|---|")
    best = None
    for cout in COUTS:
        for cg in CGS:
            for rz in RZS:
                worst = 999.0
                ok = True
                for mos, temp, il in BIND:
                    ugf, pm, vo = stb_comp(cout, cg, rz, mos, temp, il)
                    if pm is None or pm < S.PM_MIN or abs(vo - S.V_LO) > 0.08:
                        ok = False
                    if pm is not None:
                        worst = min(worst, pm)
                cp, cgp = int(cout * 1e12), int(cg * 1e12)
                if ok or worst > 55:  # print near misses too
                    print(f"| {cp} | {cgp} | {rz:.0f} | {worst:.1f} | "
                          f"{'PASS' if ok else 'MISS'} |", flush=True)
                if ok and (best is None or cout < best["cout"] or
                           (cout == best["cout"] and worst > best["pm"])):
                    best = dict(cout=cout, cg=cg, rz=rz, pm=worst)
                    print(f"  **new best** Cout={cp}p Cg={cgp}p Rz={rz} "
                          f"PM={worst:.1f}", flush=True)

    print()
    if best is None:
        print("No smaller Cout found with Cg/Rz retune. Keep Cout=500 pF "
              "[SCH].\nGATE=KEEP_500\n")
        return 1
    print(f"**Retuned pick:** Cout={best['cout']*1e12:.0f} pF, "
          f"Cg={best['cg']*1e12:.0f} pF, Rz={best['rz']:.0f} Ω, "
          f"worst PM={best['pm']:.1f}° [SCH].\n")
    open(os.path.join(OUT, "vr_lo_cout_retune.txt"), "w").write(
        f"cout={best['cout']}\ncg={best['cg']}\nrz={best['rz']}\n"
        f"worst_pm={best['pm']}\n")
    print("GATE=PASS_RETUNE\n")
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

    sys.stdout = Tee(os.path.join(OUT, "summary_vr_lo_cout_retune.txt"))
    try:
        raise SystemExit(main())
    finally:
        sys.stdout.f.close()
        sys.stdout = sys.stdout.o
