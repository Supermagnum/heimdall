#!/usr/bin/env python3
"""Verify retuned Cout / Cg / Rz (smallest PM+ramp+floors PASS) [SCH].

Default pick from retune: Cout=100 pF, Cg=300 pF, Rz=250 Ω (binding PM≥60
on light–max, all corners). Override via env COUT_PF / CG_PF / RZ.
"""
from __future__ import annotations

import math
import os
import sys

import run_vr_lo_cout_sweep as S

OUT = S.OUT
COUT = float(os.environ.get("COUT_PF", "100")) * 1e-12
CG = float(os.environ.get("CG_PF", "300")) * 1e-12
RZ = float(os.environ.get("RZ", "250"))
S.LN = dict(S.LN, cg=CG, rz=RZ)
SUMMARY = (f"summary_vr_lo_cout{int(round(COUT*1e12))}"
           f"_cg{int(round(CG*1e12))}_verify.txt")
PARAMS = "vr_lo_cout_params.txt"

PM_FULL = []
for mos in ("mos_tt", "mos_ss", "mos_ff"):
    for temp in (-40, 27, 125):
        for il in (S.I_LIGHT, S.I_TYP, S.I_UHF, S.I_MAX):
            PM_FULL.append((mos, temp, il))


def main():
    print(f"# Verify Cout={COUT*1e12:.0f} pF, Cg={CG*1e12:.0f} pF, "
          f"Rz={RZ:.0f} Ω [SCH]\n")
    print("| mos | T | I_mA | PM | Vout | gate |")
    print("|---|---:|---:|---:|---:|---|")
    worst_pm = 999.0
    misses = 0
    for mos, temp, il in PM_FULL:
        ugf, pm, vo = S.stb(COUT, mos, temp, il)
        ok = pm is not None and pm >= S.PM_MIN and abs(vo - S.V_LO) < 0.08
        if not ok:
            misses += 1
        if pm is not None:
            worst_pm = min(worst_pm, pm)
        print(f"| {mos} | {temp} | {il*1e3:.2f} | "
              f"{pm if pm else float('nan'):.1f} | {vo:.4f} | "
              f"{'PASS' if ok else 'MISS'} |", flush=True)
    print(f"\nWorst PM={worst_pm:.1f}°; misses={misses}\n")

    print("| corner | V_div | gate |")
    print("|---|---:|---|")
    ramp_ok = True
    worst_v = 99.0
    for tag, mos, temp in S.RAMP_CASES:
        vdiv = S.ramp(COUT, mos, temp)
        ok = vdiv >= S.V_GATE
        ramp_ok = ramp_ok and ok
        worst_v = min(worst_v, vdiv)
        print(f"| {tag} | {vdiv:.4f} | {'PASS' if ok else 'MISS'} |")
    print()

    print("| mos | T | S_v@1M nV |")
    print("|---|---:|---:|")
    noises = {}
    for mos, temp in (("mos_tt", 27), ("mos_ss", 125), ("mos_ff", -40),
                      ("mos_ss", -40), ("mos_ff", 125)):
        vo, s = S.noise(COUT, mos, temp)
        noises[(mos, temp)] = s
        print(f"| {mos} | {temp} | {s*1e9:.2f} |")
    print()

    s_ss = noises[("mos_ss", 125)]
    # HAND scale from prior floors at 9.93 nV → UHF −154.4 (3.4 dB margin)
    # Limit ≈ −151 → room 3.4 dB → Sv_max ≈ 9.93 * 10^(3.4/20) ≈ 14.7 nV
    sv_lim = 14.7e-9
    floor_ok = s_ss <= sv_lim
    d_db = 20 * math.log10(s_ss / 9.93e-9) if s_ss > 0 else 0
    print(f"ss/125 S_v={s_ss*1e9:.2f} nV; vs prior 9.93 → ΔL≈{d_db:+.2f} dB; "
          f"UHF expected ≈ {-154.4 + d_db:.1f} (≤ −151). "
          f"{'PASS' if floor_ok else 'MISS'} [HAND×SCH].\n")

    pm_ok = misses == 0
    ok = pm_ok and ramp_ok and floor_ok
    print("# Gate\n")
    print("| Check | Result |")
    print("|---|---|")
    print(f"| PM ≥ 60 all cases | {'PASS' if pm_ok else 'MISS'} "
          f"(worst {worst_pm:.1f}°) |")
    print(f"| Ramp Vdiv ≥ 1.181 | {'PASS' if ramp_ok else 'MISS'} "
          f"(worst {worst_v:.4f}) |")
    print(f"| Floors via S_v | {'PASS' if floor_ok else 'MISS'} "
          f"(ss {s_ss*1e9:.2f} nV ≤ {sv_lim*1e9:.1f}) |")
    print(f"\nGATE={'PASS' if ok else 'FAIL'}\n")

    open(os.path.join(OUT, PARAMS), "w").write(
        f"cout={COUT}\ncg={S.LN['cg']}\nrz={S.LN['rz']}\n"
        f"worst_pm={worst_pm}\nworst_vdiv={worst_v}\n"
        f"s_tt={noises[('mos_tt', 27)]}\ns_ss={s_ss}\n"
        f"pair_w={S.LN['pair_w']}\npair_ng={S.LN['pair_ng']}\n"
        f"mir_w={S.LN['mir_w']}\nmir_ng={S.LN['mir_ng']}\n"
        f"ib={S.LN['ib']}\ncfb={S.LN['cfb']}\n"
        f"rref={S.LN['rref']}\ncref={S.LN['cref']}\n"
    )
    open(os.path.join(OUT, "vr_lo_cout_pick.txt"), "w").write(
        f"cout={COUT}\ncg={S.LN['cg']}\nrz={S.LN['rz']}\n"
        f"worst_pm={worst_pm}\nworst_vdiv={worst_v}\n"
        f"s_tt={noises[('mos_tt', 27)]}\ns_ss={s_ss}\n"
    )
    return 0 if ok else 1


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

    sys.stdout = Tee(os.path.join(OUT, SUMMARY))
    try:
        raise SystemExit(main())
    finally:
        sys.stdout.f.close()
        sys.stdout = sys.stdout.o
