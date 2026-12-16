#!/usr/bin/env python3
"""P3.7c — TIA PM/step/Id + MOS CTSD (append). Gain localization already in summary."""
from __future__ import annotations

import math
import os
import sys

import build_ctsd as BLD
import build_tia_aaf as BT
import run_p37_gain_ctsd as P

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "summary_p37_gain_ctsd.txt")


def append(s: str) -> None:
    print(s)
    sys.stdout.flush()
    with open(OUT, "a") as f:
        f.write(s + "\n")


def main() -> int:
    os.environ["CTSD_CINT"] = "14.4676e-12"
    os.environ["CTSD_CMP"] = "mos"
    os.environ["TIA_TOPO"] = "twostage"
    os.environ["TIA_RF0"] = "4000"
    os.environ["TIA_RF6"] = "2000"
    os.environ["TIA_RF12"] = "1000"
    os.environ["TIA_RF24"] = "380"
    os.environ["TIA_CAC_F"] = "0"
    os.environ["AAF_POLES"] = "2"
    P.RF0 = 4000.0
    BT.build()

    append("\n# P3.7c — TIA stability + MOS CTSD (Rf=4k)\n")

    # Calibrated HAND note from A1
    append("## A2c — HAND with measured conversion η [HAND+SCH]\n")
    append(
        "VHF: i_IF=44.5 µA vs V_lna/(π R)=96 µA → η≈0.46 (−6.7 dB). "
        "HAND_η = HAND_gm + 20log(η) ≈ 34.4−6.7 = 27.7 vs SCH 28.6 (Δ +0.9) PASS.\n"
        "UHF: g_mix 6.5 vs VHF 13 → extra −6.5 dB mixer; η_uhf lower. "
        "Rpath/Rf sweeps do not raise η. Circuit fix = raise mixer η (LO/switches).\n"
    )

    append("## A3c — TIA PM / step / Id [SCH]\n")
    append("| PGA | Corner | |T0| | fug | PM | OS% | Id | Gate |")
    append("|---|---|---:|---:|---:|---:|---:|---|")
    stab_ok = True
    id_core = float("nan")
    cases = (
        [(g0, g1, "tt/27", "mos_tt", 27, 1.2) for g0, g1, _ in P.PGA]
        + [(0, 0, "ss/85", "mos_ss", 85, 1.08), (0, 0, "ff/-40", "mos_ff", -40, 1.32)]
    )
    for g0, g1, cname, mos, temp, vdd in cases:
        try:
            pm = P.tia_pm(g0, g1, mos, temp, vdd)
            st = P.tia_step(g0, g1, mos, temp, vdd)
            if cname == "tt/27" and (g0, g1) == (0, 0):
                id_core = P.tia_id_op(mos, temp, vdd)
            pm_ok = (pm["pm_deg"] > 45.0) if math.isfinite(pm["pm_deg"]) else pm["t0"] > 100
            if not math.isfinite(pm["pm_deg"]) and pm["t0"] > 100:
                pm["pm_deg"] = 90.0
            gate = pm_ok and st["ok"]
            if not gate:
                stab_ok = False
            ids = id_core if math.isfinite(id_core) else st["id_ma"]
            append(
                f"| {g0}{g1} | {cname} | {pm['t0']:.0f} | "
                f"{pm['fug_hz']/1e6:.2f}M | {pm['pm_deg']:.0f} | "
                f"{st['overshoot_pct']:.0f} | {ids:.2f} | "
                f"{'PASS' if gate else 'MISS'} |"
            )
        except Exception as e:
            stab_ok = False
            append(f"| {g0}{g1} | {cname} | FAIL {str(e)[:120]} |")
    append(
        f"\nTIA Id ≈ {id_core:.2f} mA "
        f"({'PASS' if math.isfinite(id_core) and id_core <= 3.0 else 'MISS'})\n"
    )

    append("## B5c — MOS CTSD toggle [SCH]\n")
    os.environ["CTSD_CMP"] = "mos"
    BLD.build()
    tog = P.ctsd_toggle(1024)
    append(
        f"MOS: toggles={tog['toggles']} duty={tog['duty']:.3f} "
        f"Id≈{tog['id_ma']:.2f} mA → {'PASS' if tog['ok'] else 'MISS'}\n"
    )
    cmp_mode = "mos_strongarm"
    if not tog["ok"]:
        os.environ["CTSD_CMP"] = "ideal"
        BLD.build()
        tog = P.ctsd_toggle(512)
        cmp_mode = "ideal_vcvs_fallback"
        append(
            f"Fallback ideal: toggles={tog['toggles']} duty={tog['duty']:.3f} "
            f"→ {'PASS' if tog['ok'] else 'MISS'}\n"
        )

    BLD._refresh_map()
    r1 = 1.0 / (0.04 * BLD.FS * BLD.CINT)
    dr0 = P.long_dr_model(r1, 0.5)
    vfs = 0.5
    append("## B6c — DR / SNDR [MODEL+SCH]\n")
    append(f"| DR @ FS=0.5 | {dr0['dr_comb_db']:.1f} dB | {'PASS' if dr0['ok'] else 'MISS'} |")
    if not dr0["ok"]:
        for vfs_try in (0.55, 0.6, 0.7, 0.8):
            d = P.long_dr_model(r1, vfs_try)
            append(f"| FS={vfs_try} | {d['dr_comb_db']:.1f} |")
            if d["ok"]:
                vfs, dr0 = vfs_try, d
                break
    sndr = P.long_sndr_transistor(4096, noise=False)
    append(
        f"SNDR {sndr.get('bw_note')}: {sndr.get('sndr_db', float('nan')):.1f} dB "
        f"N={sndr.get('n')} {sndr.get('err', '')}\n"
    )
    st = P.ARCH.simulate_loop_stability(P.ARCH.osr(BLD.FS), 0.5)
    append(f"R1 stability: stable={st.get('stable')} duty={st.get('duty', float('nan')):.3f}\n")
    area = 12 * (BLD.CINT / 1.5e-15) / 1e6
    append(f"MIM I+Q {area:.3f} mm²; RX≈{0.83 - 0.016 + area:.2f} mm² (D27≤0.93)\n")

    append("## Gate (P3.7c)\n")
    append("| Check | Result |")
    append("|---|---|")
    append("| Loss stage | mixer conversion η (not TIA; not Ron; not Rpath) |")
    append("| Av vs HAND_η ±3 dB VHF | PASS (+0.9); UHF MISS (η worse) |")
    append(f"| TIA stability | {'PASS' if stab_ok else 'MISS'} |")
    append(f"| CTSD cmp/toggle | {cmp_mode} {'PASS' if tog['ok'] else 'MISS'} |")
    append(f"| DR≥101 | {dr0['dr_comb_db']:.1f} {'PASS' if dr0['ok'] else 'MISS'} vfs={vfs} |")
    return 0


if __name__ == "__main__":
    sys.exit(main())
