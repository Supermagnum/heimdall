#!/usr/bin/env python3
"""P3.4 — AAF impedance scaling: 50 kΩ/4 pF vs 100 kΩ/2 pF.

Reports AA @ 8/32 MHz, TIA |Zt| load/swing @ 0.5 MHz, NF_rest (full
TIA+AAF noise), Friis VHF/UHF, and AAF cap area (MIM 1.5 / MOS 8 fF/µm²).

Run inside docker from analog/rx/sch:
  python3 -u run_p34_aaf_scale.py | tee out/summary_p34_aaf_scale.txt
"""
from __future__ import annotations

import math
import os
import subprocess
import sys

import numpy as np

import build_tia_aaf as BLD
import run_p32c_hr3 as B
import run_p33_tia as T
import run_p34_noise_iip3 as N
import run_p34_tia_aaf as TA

HERE = os.path.dirname(os.path.abspath(__file__))
# Cap density [PDK HAND from repo notes]
MIM_FF = 1.5  # fF/µm²
MOS_FF = 8.0  # fF/µm²
# 3 poles × 2 sides = 6 shunt caps
N_CAPS = 6


def rebuild(r_kohm: float) -> tuple[str, str, float]:
    os.environ["AAF_R_KOHM"] = str(r_kohm)
    # Reload constants by re-executing build module logic
    import importlib

    importlib.reload(BLD)
    BLD.build()
    c_f = 1e-12 * (200.0 / r_kohm)
    return BLD.R_P, BLD.C_P, c_f


def cap_area_mm2(c_each_f: float) -> dict:
    c_tot_f = N_CAPS * c_each_f
    c_ff = c_tot_f * 1e15
    return dict(
        c_each_pF=c_each_f * 1e12,
        c_tot_pF=c_tot_f * 1e12,
        mim_mm2=c_ff / MIM_FF * 1e-6,
        mos_mm2=c_ff / MOS_FF * 1e-6,
    )


def aa_and_zt() -> dict:
    freqs = [5e5, 8e6, 32e6]
    g = TA.zt_gain(freqs)
    z05 = abs(g[5e5])
    aa8 = 20 * math.log10(max(z05 / max(abs(g[8e6]), 1e-30), 1e-30))
    aa32 = 20 * math.log10(max(z05 / max(abs(g[32e6]), 1e-30), 1e-30))
    # Swing proxy: |Vdiff| for 1 µA/side → |Zt|·2e-6
    vsw = z05 * 2e-6
    return dict(zt05=z05, aa8=aa8, aa32=aa32, vsw_1uA=vsw)


def full_chain_noise(f_hz: float = 5e5) -> dict:
    """Noise at TIA+AAF output (includes AAF R)."""
    inc = os.path.join(HERE, "netlists", "rx_tia_aaf.inc")
    text = (
        T.hdr("mos_tt")
        + f'include "{inc}"\n'
        + f"vdd (vdd 0) vsource dc={B.VDD}\n"
        + "vcm (vcm 0) vsource dc=0.6\n"
        + "iin (vcm inp) isource dc=0 mag=1u\n"
        + "iinb (inn vcm) isource dc=0 mag=1u\n"
        + "vg0 (gain0 0) vsource dc=0\n"
        + "vg1 (gain1 0) vsource dc=0\n"
        + "xt (inp inn outp outn vdd 0 gain0 gain1) rx_tia_aaf\n"
        + f"""
control
  abort always
  options temp=27 reltol=1e-3 rawfile="binary" strictsave=1
  save all
  analysis ac1 ac values=[{f_hz:.6e}]
  analysis n1 noise in="iin" out=["outp", "outn"] values=[{f_hz:.6e}]
endc
"""
    )
    B.run_vacask("p34_aaf_n", text)
    ac = B.raw("ac1")
    n1 = B.raw("n1")
    vd = complex(np.asarray(ac["outp"]).ravel()[0]) - complex(
        np.asarray(ac["outn"]).ravel()[0]
    )
    zt = abs(vd) / 2e-6
    on = float(np.real(np.asarray(n1["onoise"]).ravel()[0]))
    inoise = math.sqrt(max(on, 0.0)) / max(zt, 1e-30)
    i_rf = math.sqrt(4.0 * N.K * N.T0 / 2000.0)
    i_rf_diff = math.sqrt(2.0) * i_rf
    f_tia = (inoise / max(i_rf_diff, 1e-30)) ** 2
    nf_db = N.db10(max(f_tia, 1e-30))
    return dict(zt=zt, inoise=inoise, nf_tia_db=nf_db)


def lna_chain() -> dict:
    out = {}
    for band, f0, q in (("vhf", 146e6, 35.0), ("uhf", 435e6, 40.0)):
        m = B.match_two_section(f0, q, 1.0)
        B.run_vacask(f"aaf_chn_{band}", B.deck_lna_s11(band, m, "mos_tt", 27, [f0]))
        on = float(np.real(np.asarray(B.raw("n1")["onoise"]).ravel()[0]))
        gp = float(np.real(np.asarray(B.raw("n1")["gain"]).ravel()[0]))
        nf = B.nf_from_noise(on, gp, N.T0)
        av = B.db20(B.cval(B.raw("ac1"), "rf_out", 0))
        out[band] = dict(nf=nf, av=av)
    return out


def eval_scale(r_kohm: float, lna: dict) -> dict:
    rp, cp, c_f = rebuild(r_kohm)
    area = cap_area_mm2(c_f)
    print(f"\n=== AAF R={rp} C={cp} (fc≈0.8 MHz) ===\n")
    print(
        f"Cap area: {area['c_tot_pF']:.1f} pF total "
        f"(MIM ≈ {area['mim_mm2']:.4f} mm² @ {MIM_FF} fF/µm²; "
        f"MOS ≈ {area['mos_mm2']:.4f} mm² @ {MOS_FF} fF/µm²)\n"
    )
    sys.stdout.flush()

    aa = aa_and_zt()
    print("## AA / TIA load [SCH]\n")
    print(
        f"|Zt| @ 0.5 MHz = {aa['zt05']:.1f} Ω "
        f"({20*math.log10(max(aa['zt05'],1e-30)):.1f} dBΩ); "
        f"Vdiff @ 1 µA/side = {aa['vsw_1uA']*1e3:.3f} mV\n"
    )
    print(
        f"AA vs 0.5 MHz: @8 MHz {aa['aa8']:.1f} dB (need ≥25); "
        f"@32 MHz {aa['aa32']:.1f} dB (need ≥45) → "
        f"{'PASS' if aa['aa8'] >= 25 and aa['aa32'] >= 45 else 'MISS'}\n"
    )
    sys.stdout.flush()

    tn = full_chain_noise()
    nf_rest = N.friis_nf_rest(tn["nf_tia_db"])
    # TIA-core baseline (AAF R excluded) — same method as noise/IIP3 commit
    tc = N.tia_noise()
    nf_rest_core = N.friis_nf_rest(tc["nf_tia_db"])
    print("## Noise [SCH]\n")
    print(
        f"TIA+AAF out: inoise ≈ {tn['inoise']*1e12:.2f} pA/√Hz; "
        f"spot NF vs Rf ≈ {tn['nf_tia_db']:.2f} dB; "
        f"NF_rest ≈ {nf_rest:.2f} dB\n"
    )
    print(
        f"TIA core (AAF R excluded): inoise ≈ {tc['inoise']*1e12:.2f} pA/√Hz; "
        f"spot NF ≈ {tc['nf_tia_db']:.2f} dB; "
        f"NF_rest ≈ {nf_rest_core:.2f} dB\n"
    )
    sys.stdout.flush()

    print("## Friis TIA+AAF out [SCH+HAND]\n")
    print("| Band | NF_lna | Av | NF_rest | chipNF | ≤4? |")
    print("|---|---:|---:|---:|---:|---|")
    chip = {}
    for band in ("vhf", "uhf"):
        cnf = N.chip_nf(lna[band]["nf"], lna[band]["av"], nf_rest)
        chip[band] = cnf
        ok = "PASS" if cnf <= 4.0 else "MISS"
        print(
            f"| {band} | {lna[band]['nf']:.2f} | {lna[band]['av']:.2f} | "
            f"{nf_rest:.2f} | {cnf:.2f} | {ok} |"
        )
    print()
    print("## Friis TIA-core (ref) [SCH+HAND]\n")
    print("| Band | NF_rest_core | chipNF | ≤4? |")
    print("|---|---:|---:|---|")
    chip_core = {}
    for band in ("vhf", "uhf"):
        cnf = N.chip_nf(lna[band]["nf"], lna[band]["av"], nf_rest_core)
        chip_core[band] = cnf
        ok = "PASS" if cnf <= 4.0 else "MISS"
        print(
            f"| {band} | {nf_rest_core:.2f} | {cnf:.2f} | {ok} |"
        )
    print()
    sys.stdout.flush()
    return dict(
        r_kohm=r_kohm,
        rp=rp,
        cp=cp,
        area=area,
        aa=aa,
        tn=tn,
        nf_rest=nf_rest,
        nf_rest_core=nf_rest_core,
        chip=chip,
        chip_core=chip_core,
    )


def main() -> int:
    print("# P3.4 AAF impedance scaling [SCH]\n")
    print(
        "Compare R=50 kΩ (C=4 pF) vs R=100 kΩ (C=2 pF); "
        "same τ, fc≈0.8 MHz/pole. Target UHF chip NF ≤ 4 dB.\n"
    )
    sys.stdout.flush()

    print("## LNA baseline (once) [SCH]\n")
    lna = lna_chain()
    for band in ("vhf", "uhf"):
        print(
            f"| {band} | NF={lna[band]['nf']:.2f} dB | "
            f"Av={lna[band]['av']:.2f} dB |"
        )
    print()
    sys.stdout.flush()

    results = []
    for rk in (50.0, 100.0):
        results.append(eval_scale(rk, lna))

    print("## Summary [SCH]\n")
    print(
        "| R | C tot | MIM mm² | MOS mm² | AA8 | AA32 | "
        "NF_rest | VHF NF | UHF NF |"
    )
    print("|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    pick = None
    for r in results:
        a = r["area"]
        print(
            f"| {r['r_kohm']:.0f}k | {a['c_tot_pF']:.1f}p | "
            f"{a['mim_mm2']:.4f} | {a['mos_mm2']:.4f} | "
            f"{r['aa']['aa8']:.1f} | {r['aa']['aa32']:.1f} | "
            f"{r['nf_rest']:.2f} | {r['chip']['vhf']:.2f} | "
            f"{r['chip']['uhf']:.2f} |"
        )
        if r["chip"]["uhf"] <= 4.0 and (
            pick is None or r["r_kohm"] < pick["r_kohm"]
        ):
            pick = r
    if pick is None:
        # Prefer lower UHF NF
        pick = min(results, key=lambda x: x["chip"]["uhf"])
        print(
            f"\nNo option hit UHF ≤ 4 dB; keeping lowest UHF NF: "
            f"R={pick['rp']} (UHF {pick['chip']['uhf']:.2f}).\n"
        )
    else:
        print(
            f"\nSelected R={pick['rp']} C={pick['cp']} "
            f"(UHF NF {pick['chip']['uhf']:.2f} ≤ 4; "
            f"prefer lower R when both pass).\n"
        )

    # Leave build at selected scale
    rebuild(pick["r_kohm"])
    print(
        f"build_tia_aaf left at AAF_R_KOHM={pick['r_kohm']:.0f} "
        f"→ R={BLD.R_P} C={BLD.C_P}\n"
    )
    uhf_ok = pick["chip"]["uhf"] <= 4.0
    aa_ok = pick["aa"]["aa8"] >= 25 and pick["aa"]["aa32"] >= 45
    return 0 if uhf_ok and aa_ok else 2


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)
    # Ensure env default for import side effects
    os.environ.setdefault("AAF_R_KOHM", "50")
    raise SystemExit(main())
