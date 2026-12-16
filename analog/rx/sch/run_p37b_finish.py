#!/usr/bin/env python3
"""P3.7b finish — revert Rload 280; TIA step/Id; StrongARM KA + loop; export."""
from __future__ import annotations

import math
import os
import sys

import numpy as np

import build_ctsd as BLD
import build_lna as BL
import build_mixer as BM
import build_tia_aaf as BT
import run_p32c_hr3 as B
import run_p34_ctsd_arch as ARCH
import run_p35_chain_noise as P35
import run_p37_gain_ctsd as P37
import run_p37b_uhf_cmp as U

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "summary_p37b_uhf_cmp.txt")


def append(s: str) -> None:
    print(s)
    sys.stdout.flush()
    with open(OUT, "a") as f:
        f.write(s + "\n")


def main() -> int:
    os.environ["CTSD_CINT"] = "14.4676e-12"
    os.environ["LNA_RLOAD"] = "280"  # revert — 400 hurt UHF NF
    os.environ["MIX_UHF_W"] = "40u"
    os.environ["MIX_UHF_NG"] = "8"
    os.environ["TIA_TOPO"] = "twostage"
    os.environ["TIA_RF0"] = "4000"
    os.environ["TIA_CAC_F"] = "0"
    os.environ["AAF_POLES"] = "2"
    BL.build()
    BM.W_SW, BM.NG_SW = "40u", 8
    BM.build_uhf()
    BT.build()

    append("\n# P3.7b finish — Rload=280 keep; TIA; StrongARM\n")
    append(
        "A1 note: Rload 280→560 raises η 0.25→0.37 but drops Av_LNA 8.0→3.8; "
        "g_mix stays ~6 dB. Selected keep Rload=280 (NF). Switch W no help.\n"
    )

    # UHF/VHF NF at 280
    append("## A2b — Friis NF @ Rload=280 [SCH+HAND]\n")
    append("| Corner | Band | NF_LNA | Av_LNA | NF_chip | Gate |")
    append("|---|---|---:|---:|---:|---|")
    # quick probe gains
    pu = U._uhf_probe_simple(280.0, "40u", 8, 435e6, 0.01)
    pv = P37.stage_probe("vhf", 146e6, 200.0, ideal_sw=False)
    meas = {"vhf": pv["av_lna_db"], "uhf": pu["av_lna_db"]}
    append(
        f"(meas Av_LNA VHF={meas['vhf']:.1f} UHF={meas['uhf']:.1f} "
        f"g_mix UHF={pu['g_mix_db']:.1f})\n"
    )
    nf_ok = True
    for cname, mos, temp, vdd in (("tt/27", "mos_tt", 27, 1.2), ("ss/85", "mos_ss", 85, 1.08)):
        for band, f0 in (("vhf", 146e6), ("uhf", 435e6)):
            q = 35.0 if band == "vhf" else 40.0
            m = B.match_two_section(f0, q, 1.0)
            text = (
                P35.hdr(mos, temp)
                + f"""
vana (vr_ana2 0) vsource dc={vdd}
vdd (vdd 0) vsource dc={vdd}
i_ref_src (vr_ana2 iref) isource dc={B.IREF}
vc (vcas 0) vsource dc=0.95
vgl0 (g0 0) vsource dc=0
vgl1 (g1 0) vsource dc=0
vin (n_src 0) vsource dc=0 mag=1
rser (n_src n_m0) resistor r=50
"""
                + P35.match_only(m)
                + "xlna (rf_in rf_out vr_ana2 iref vcas g0 g1) rx_lna\n"
                + f"""
rl (rf_out 0) resistor r=100k
control
  abort always
  options temp={temp} reltol=1e-3 rawfile="binary" strictsave=1
  save v(rf_out)
  analysis ac1 ac values=[{f0:.6e}]
  analysis n1 noise in="vin" out=["rf_out"] values=[{f0:.6e}]
endc
"""
            )
            B.run_vacask(f"p37bf_nf_{band}_{cname.replace('/','_')}", text)
            ac, n1 = B.raw("ac1"), B.raw("n1")
            gp = abs(complex(np.asarray(ac["rf_out"]).ravel()[0])) ** 2
            on = float(np.real(np.asarray(n1["onoise"]).ravel()[0]))
            nf_lna = B.nf_from_noise(on, gp, temp + 273.15)
            nf_chip = P37.friis_measured(meas[band], nf_lna, 7.70)
            ok = nf_chip <= 4.0
            if not ok:
                nf_ok = False
            append(
                f"| {cname} | {band} | {nf_lna:.2f} | {meas[band]:.1f} | "
                f"{nf_chip:.2f} | {'PASS' if ok else 'MISS'} |"
            )

    append("\n## A3b — TIA step + Id [SCH]\n")
    append("| PGA | Corner | OS% | final | Id mA | Gate |")
    append("|---|---|---:|---:|---:|---|")
    stab_ok = True
    id_tt = float("nan")
    cases = [(g0, g1, "tt/27", "mos_tt", 27, 1.2) for g0, g1 in U.PGA]
    cases += [(0, 0, "ss/85", "mos_ss", 85, 1.08), (0, 0, "ff/-40", "mos_ff", -40, 1.32)]
    for g0, g1, cname, mos, temp, vdd in cases:
        try:
            st = U.tia_step_hold(g0, g1, mos, temp, vdd)
            if cname == "tt/27" and (g0, g1) == (0, 0):
                id_tt = st["id_ma"]
            ok = st["ok"]
            if not ok:
                stab_ok = False
            append(
                f"| {g0}{g1} | {cname} | {st['overshoot_pct']:.1f} | "
                f"{st['final_v']:.4f} | {st['id_ma']:.2f} | "
                f"{'PASS' if ok else 'MISS'} |"
            )
        except Exception as e:
            stab_ok = False
            append(f"| {g0}{g1} | {cname} | FAIL {e} |")
    append(
        f"\nTIA Id≈{id_tt:.2f} mA "
        f"({'PASS' if math.isfinite(id_tt) and id_tt<=3 else 'MISS/open'})\n"
    )

    append("## B5b — StrongARM KA [SCH]\n")
    U.patch_leaf_mos_ac()
    ka = U.cmp_ka_ramp()
    append(
        f"offset≈{ka['offset_v']*1e3:.1f} mV hyst≈{ka.get('hyst_v', float('nan'))*1e3:.1f} mV "
        f"toggles={ka['toggles']} → {'PASS' if ka['ok'] else 'MISS'}\n"
    )

    append("## B6b — Loop + DR [SCH+MODEL]\n")
    if ka["ok"]:
        tog = P37.ctsd_toggle(1024)
        mode = "mos_ac"
    else:
        tog = P37.ctsd_toggle(512)
        mode = "mos_try"
        if not tog["ok"]:
            os.environ["CTSD_CMP"] = "ideal"
            BLD.build()
            tog = P37.ctsd_toggle(512)
            mode = "ideal_fallback"
    append(
        f"Toggle [{mode}]: toggles={tog['toggles']} duty={tog['duty']:.3f} "
        f"→ {'PASS' if tog['ok'] else 'MISS'}\n"
    )
    BLD._refresh_map()
    r1 = 1.0 / (0.04 * BLD.FS * BLD.CINT)
    dr = P37.long_dr_model(r1, 0.5)
    append(f"DR [MODEL]={dr['dr_comb_db']:.1f} {'PASS' if dr['ok'] else 'MISS'}\n")
    st = ARCH.simulate_loop_stability(ARCH.osr(BLD.FS), 0.5)
    append(f"R1 stable={st.get('stable')}\n")

    append("## Gate (P3.7b)\n")
    append("| Check | Result |")
    append("|---|---|")
    append("| UHF g_mix vs 6.5 | ~6.4–6.7 (R/W no real gain) MISS |")
    append("| Keep Rload=280 | yes (400 broke UHF NF) |")
    append(f"| Friis NF @280 | {'PASS' if nf_ok else 'MISS'} |")
    append(f"| TIA step | {'PASS' if stab_ok else 'MISS'} |")
    append(f"| StrongARM KA | {'PASS' if ka['ok'] else 'MISS'} |")
    append(f"| Loop / DR101 | {mode} / {dr['dr_comb_db']:.1f} |")
    return 0


if __name__ == "__main__":
    sys.exit(main())
