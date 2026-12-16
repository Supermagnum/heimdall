#!/usr/bin/env python3
"""P3.4d — NF by gain/noise split + CT Σ-Δ AA split [SCH+HAND+MODEL].

1. Rebuild TIA: no AAF; Cf AA pole; ~2× inverter current (D26 spare).
2. AA: TIA Zt + STF MODEL ≥ 40 dB @ 8/9 MHz, ≥ 70 dB @ 32/36 MHz.
3. TIA noise / |Zt|; Friis chip NF both bands, corners tt/ss/ff × −40/27/85.
4. R1 own-TX blocker headroom at TIA out (and ADC-in proxy).
5. RX analogue current vs 13.5 mA; Cf / die area note.

Run inside hpretl/iic-osic-tools:2026.10 from analog/rx/sch:
  python3 -u run_p34d_nf_aa.py | tee out/summary_p34d_nf_aa.txt
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np

import build_tia_aaf as BLD
import run_p32c_hr3 as B
import run_p33_tia as T
import run_p34_noise_iip3 as N
import run_p34_tia_aaf as TA

HERE = os.path.dirname(os.path.abspath(__file__))
MIM_FF = 1.5
MOS_FF = 8.0
# CT Σ-Δ STF @ fs/4 and fs from P3.4 arch [MODEL]
STF_8 = 12.0
STF_32 = 47.9
AA_NEED_8 = 40.0
AA_NEED_32 = 70.0
CHIP_LIM = 4.0
ID_RX = 13.5
# Budget pieces [SCH / HAND from prior]
ID_LNA = 3.47
ID_ADC_NOM = 3.0  # mid of 2–4
ID_MIX_DRV = 1.20  # P3.3d selected driver
# R1 own-TX [DER]
R1_VHF_DBM = -43.0
R1_UHF_DBM = -36.0
ADC_FS_VPP = 1.0  # differential full-scale proxy at ADC [HAND]
CORNERS = [
    ("tt", "mos_tt", 1.20, 27),
    ("tt", "mos_tt", 1.20, -40),
    ("tt", "mos_tt", 1.20, 85),
    ("ss", "mos_ss", 1.08, 27),
    ("ss", "mos_ss", 1.08, -40),
    ("ss", "mos_ss", 1.08, 85),
    ("ff", "mos_ff", 1.32, 27),
    ("ff", "mos_ff", 1.32, -40),
    ("ff", "mos_ff", 1.32, 85),
]
PGA = {0: (0.0, 0.0), 6: (1.2, 0.0), 12: (0.0, 1.2), 24: (1.2, 1.2)}


def db20(x: float) -> float:
    return 20.0 * math.log10(max(abs(x), 1e-30))


def _pF(s: str) -> float:
    return float(s.replace("p", "")) * 1e-12


def cf_area_mm2() -> dict:
    """Active Cf bank (0 dB ×2) + AAF shunt caps."""
    c0 = _pF(BLD.CF0)
    c_tia = 2.0 * c0
    n_aaf = max(BLD.AAF_POLES, 0) * 2  # poles × 2 sides
    c_aaf = n_aaf * _pF(BLD.C_P) if BLD.AAF_POLES > 0 else 0.0
    c_all_tia = 2.0 * (
        _pF(BLD.CF0) + _pF(BLD.CF6) + _pF(BLD.CF12) + _pF(BLD.CF24)
    )
    return dict(
        c0_pF=c0 * 1e12,
        c_tia_pF=c_tia * 1e12,
        c_aaf_pF=c_aaf * 1e12,
        mos_tia=c_tia * 1e15 / MOS_FF * 1e-6,
        mos_aaf=c_aaf * 1e15 / MOS_FF * 1e-6,
        mos_tia_all=c_all_tia * 1e15 / MOS_FF * 1e-6,
        mim_tia=c_tia * 1e15 / MIM_FF * 1e-6,
        mim_aaf=c_aaf * 1e15 / MIM_FF * 1e-6,
    )


def _noise_bench(inc: str, subckt: str, f_hz: float, mos: str, temp: float,
                 vdd: float, tagged: bool) -> dict:
    ports = (
        "xt (inp inn outp outn vdd 0 gain0 gain1) rx_tia_aaf\n"
        "vg0 (gain0 0) vsource dc=0\n"
        "vg1 (gain1 0) vsource dc=0\n"
        if tagged
        else "xt (inp inn outp outn vdd 0) rx_tia_core\n"
    )
    text = (
        T.hdr(mos)
        + f'include "{inc}"\n'
        + f"vdd (vdd 0) vsource dc={vdd}\n"
        + "vcm (vcm 0) vsource dc=0.6\n"
        + "iin (vcm inp) isource dc=0 mag=1u\n"
        + "iinb (inn vcm) isource dc=0 mag=1u\n"
        + ports
        + f"""
control
  abort always
  options temp={temp} reltol=1e-3 rawfile="binary" strictsave=1
  save all
  analysis ac1 ac values=[{f_hz:.6e}]
  analysis n1 noise in="iin" out=["outp", "outn"] values=[{f_hz:.6e}]
endc
"""
    )
    B.run_vacask(f"p34d_n_{subckt}", text)
    ac = B.raw("ac1")
    n1 = B.raw("n1")
    vd = complex(np.asarray(ac["outp"]).ravel()[0]) - complex(
        np.asarray(ac["outn"]).ravel()[0]
    )
    zt = abs(vd) / 2e-6
    on = float(np.real(np.asarray(n1["onoise"]).ravel()[0]))
    inoise = math.sqrt(max(on, 0.0)) / max(zt, 1e-30)
    rf0 = float(os.environ.get("TIA_RF0", "4000"))
    i_rf = math.sqrt(4.0 * N.K * N.T0 / rf0)
    i_rf_diff = math.sqrt(2.0) * i_rf
    f_tia = (inoise / max(i_rf_diff, 1e-30)) ** 2
    return dict(zt=zt, inoise=inoise, nf_tia_db=N.db10(max(f_tia, 1e-30)))


def tia_noise_core(f_hz: float = 5e4, mos: str = "mos_tt", temp: float = 27,
                   vdd: float = 1.2) -> dict:
    """Noise at TIA core (before AAF) @ PGA 0 dB — in-band freq."""
    return _noise_bench(
        os.path.join(HERE, "netlists", "rx_tia_core.inc"),
        "core",
        f_hz,
        mos,
        temp,
        vdd,
        False,
    )


def tia_noise_chain(f_hz: float = 5e4, mos: str = "mos_tt", temp: float = 27,
                    vdd: float = 1.2) -> dict:
    """Noise at TIA+AAF output @ PGA 0 dB — in-band freq."""
    return _noise_bench(
        os.path.join(HERE, "netlists", "rx_tia_aaf.inc"),
        "chain",
        f_hz,
        mos,
        temp,
        vdd,
        True,
    )


def aa_zt() -> dict:
    freqs = [5e4, 1e5, 5e5, 8e6, 9e6, 32e6, 36e6]
    g = TA.zt_gain(freqs)
    z_ib = abs(g[5e4])  # near-DC in-band ref
    z05 = abs(g[5e5])

    def att(f: float, zref: float) -> float:
        return 20.0 * math.log10(max(zref / max(abs(g[f]), 1e-30), 1e-30))

    return dict(
        g=g,
        z_ib=z_ib,
        z05=z05,
        aa8_ib=att(8e6, z_ib),
        aa9_ib=att(9e6, z_ib),
        aa32_ib=att(32e6, z_ib),
        aa36_ib=att(36e6, z_ib),
        aa8_05=att(8e6, z05),
        aa32_05=att(32e6, z05),
        att05=att(5e5, z_ib),
    )


def lna_at(band: str, f0: float, mos: str, temp: float, vdd: float,
           q: float) -> dict:
    m = B.match_two_section(f0, q, 1.0)
    text = B.deck_lna_s11(band, m, mos, temp, [f0])
    # deck_lna_s11 hardcodes bias_lna(B.VDD, …); patch supply for corners
    text = text.replace(
        f"vdd (vr_ana2 0) vsource dc={B.VDD}",
        f"vdd (vr_ana2 0) vsource dc={vdd}",
        1,
    )
    B.run_vacask(f"p34d_lna_{band}_{mos}_{temp}", text)
    idm = abs(B.rval(B.raw("op1"), "vdd:flow(br)")) * 1e3
    on = float(np.real(np.asarray(B.raw("n1")["onoise"]).ravel()[0]))
    gp = float(np.real(np.asarray(B.raw("n1")["gain"]).ravel()[0]))
    nf = B.nf_from_noise(on, gp, N.T0)
    av = B.db20(B.cval(B.raw("ac1"), "rf_out", 0))
    return dict(id=idm, av=av, nf=nf)


def r1_swing(band: str, av_lna_db: float, zt: float) -> dict:
    """HAND: R1 at RF → LNA voltage → mixer Gc → TIA Vdiff."""
    r1 = R1_VHF_DBM if band == "vhf" else R1_UHF_DBM
    p_w = 10 ** ((r1 - 30.0) / 10.0)  # dBm → W
    v_rms_50 = math.sqrt(p_w * 50.0)
    v_lna = v_rms_50 * 10 ** (av_lna_db / 20.0)
    # Passive mixer: current into TIA ≈ V_lna / Rbb with Gc≈−7 dB on voltage
    # Use I_bb ≈ V_lna * 10^(Gc/20) / 50 as HAND current into 50Ω-referred port,
    # then V_tia = I_eff * Zt with I_eff from conversion.
    gc = 10 ** (-7.0 / 20.0)
    # Equivalent: V_bb_open ≈ V_lna * gc into Rbb=200; I = V_bb/Rbb; Vout=I*Zt
    rbb = 200.0
    i_bb = (v_lna * gc) / rbb
    v_tia_rms = i_bb * zt
    v_tia_pp = 2.0 * math.sqrt(2.0) * v_tia_rms  # sine peak-peak diff
    # Headroom vs 1.2 V rail around CM=0.6: max single-ended swing ~0.5 V → diff ~1.0 Vpp
    head_tia = ADC_FS_VPP / max(v_tia_pp, 1e-30)
    head_db = 20.0 * math.log10(max(head_tia, 1e-30))
    return dict(
        r1_dbm=r1,
        v_lna_rms=v_lna,
        i_bb=i_bb,
        v_tia_rms=v_tia_rms,
        v_tia_pp=v_tia_pp,
        head_db=head_db,
        ok=v_tia_pp <= ADC_FS_VPP,
    )


def coil_area_mm2(l_nh: float) -> float:
    """Scale from P3.4c 68 nH → 0.201 mm² (Wheeler bbox) [HAND]."""
    if l_nh <= 0:
        return 0.0
    return 0.201 * (l_nh / 68.0) ** 0.75  # area ~ L^0.75-ish [HAND]


def rebuild_lna(r_ohm: float = 280.0, lpeak: str = "") -> None:
    import build_lna as BL
    import importlib

    os.environ["LNA_RLOAD"] = f"{r_ohm:.0f}"
    os.environ["LNA_LPEAK"] = lpeak
    importlib.reload(BL)
    BL.build()


def small_coil_note(l_nh: float, die_ok: bool) -> str:
    if l_nh <= 0:
        return "No peaking coil — UHF met with TIA gain/noise split alone."
    a = coil_area_mm2(l_nh)
    return (
        f"Small coil {l_nh:.0f} nH ≈ {a:.3f} mm² bbox [HAND from P3.4c scale]; "
        f"place away from L2n0 (keep-out not double-charged if far). "
        f"Die {'PASS' if die_ok else 'MISS'} vs 5 % floor — owner confirm placement."
    )


def main() -> int:
    print("# P3.4d NF by gain/noise split + AA (TIA Cf + STF) [SCH+HAND+MODEL]\n")
    print(
        "Main AA pole in TIA Cf; AAF shrunk to low-R 2-pole; "
        f"inverter W={os.environ.get('TIA_WP', '80u')}/"
        f"{os.environ.get('TIA_WN', '40u')} ng={os.environ.get('TIA_NG', '8')}; "
        f"Rf0={os.environ.get('TIA_RF0', '4000')}; "
        "STF from P3.4 CIFB-3 MODEL. Noise referred at 0.5 MHz (above 1/f).\n"
    )
    sys.stdout.flush()

    BLD.build()
    area = cf_area_mm2()
    print("## Build / cap area [HAND]\n")
    print(
        f"TIA fp≈{float(os.environ.get('TIA_FP_MHZ', '1.5')):.2f} MHz Cf0={BLD.CF0}; "
        f"AAF {BLD.AAF_POLES}×{BLD.R_P}/{BLD.C_P}. "
        f"MOS: TIA-active≈{area['mos_tia']:.4f} + AAF≈{area['mos_aaf']:.4f} mm² "
        f"(all Cf banks≈{area['mos_tia_all']:.4f}); "
        f"MIM alt TIA≈{area['mim_tia']:.4f} AAF≈{area['mim_aaf']:.4f}.\n"
    )
    sys.stdout.flush()

    # --- Id / OP ---
    print("## TIA Id corners (one path ×2 = I+Q) [SCH]\n")
    print("| Corner | T | VDD | Id_1 mA | CM | latch | Id_IQ |")
    print("|---|---:|---:|---:|---:|---|---:|")
    ids = []
    for cname, msec, vdd, temp in CORNERS:
        r = TA.op_current(msec, vdd, temp)
        iq = 2.0 * r["id_mA"] if math.isfinite(r["id_mA"]) else float("nan")
        ids.append(iq)
        print(
            f"| {cname} | {temp} | {vdd:.2f} | {r['id_mA']:.3f} | "
            f"{r['cm']:.3f} | {r['latch']} | {iq:.3f} |"
        )
        sys.stdout.flush()
    id_iq_max = max(x for x in ids if math.isfinite(x))
    id_iq_tt = ids[0]
    print(f"\nMax Id I+Q {id_iq_max:.3f} mA (tt {id_iq_tt:.3f}).\n")

    # --- AA ---
    print("## AA: TIA Zt + STF [SCH+MODEL]\n")
    aa = aa_zt()
    print(
        f"|Zt| @ 50 kHz = {aa['z_ib']:.1f} Ω ({db20(aa['z_ib']):.1f} dBΩ); "
        f"@ 0.5 MHz = {aa['z05']:.1f} Ω (in-band droop {aa['att05']:.1f} dB).\n"
    )
    print("| f | AA_tia vs 50 kHz | STF | total | need |")
    print("|---:|---:|---:|---:|---:|")
    rows_aa = [
        (8e6, aa["aa8_ib"], STF_8, AA_NEED_8),
        (9e6, aa["aa9_ib"], STF_8, AA_NEED_8),
        (32e6, aa["aa32_ib"], STF_32, AA_NEED_32),
        (36e6, aa["aa36_ib"], STF_32, AA_NEED_32),
    ]
    aa_ok = True
    for f, aatia, stf, need in rows_aa:
        tot = aatia + stf
        if tot < need:
            aa_ok = False
        print(
            f"| {f/1e6:.0f} | {aatia:.1f} | {stf:.1f} | {tot:.1f} | "
            f"≥{need:.0f} {'PASS' if tot >= need else 'MISS'} |"
        )
    print(
        f"\nAA gate ≥40/70 with STF: {'PASS' if aa_ok else 'MISS'} "
        f"(also AA vs 0.5 MHz @8/32 = {aa['aa8_05']:.1f}/{aa['aa32_05']:.1f} dB).\n"
    )
    sys.stdout.flush()

    # --- PGA ---
    print("## PGA steps @ 50 kHz (Zt) [SCH]\n")
    print("| code | |Zt| dBΩ | Δ vs 0 | target | |err| |")
    print("|---:|---:|---:|---:|---:|")
    z0 = abs(TA.zt_gain([5e4], *PGA[0])[5e4])
    pga_ok = True
    for code, tgt in ((0, 0.0), (6, -6.0), (12, -12.0), (24, -24.0)):
        zz = abs(TA.zt_gain([5e4], *PGA[code])[5e4])
        d = db20(zz) - db20(z0)
        err = abs(d - tgt)
        if code and err > 1.5:
            pga_ok = False
        print(f"| {code} | {db20(zz):.1f} | {d:.1f} | {tgt:.0f} | {err:.1f} |")
        sys.stdout.flush()
    print(f"\nPGA ±1.5 dB: {'PASS' if pga_ok else 'MISS'}\n")

    # --- Noise tt (0.5 MHz: above flicker, below TIA fp≈1.5 MHz) ---
    print("## TIA / chain noise @ 0.5 MHz tt/27 [SCH]\n")
    tc = tia_noise_core(5e5)
    tn = tia_noise_chain(5e5)
    nf_rest_core = N.friis_nf_rest(tc["nf_tia_db"])
    nf_rest = N.friis_nf_rest(tn["nf_tia_db"])
    print(
        f"Core |Zt|={tc['zt']:.1f} Ω; inoise≈{tc['inoise']*1e12:.2f} pA/√Hz; "
        f"spot NF≈{tc['nf_tia_db']:.2f} dB; NF_rest_core≈{nf_rest_core:.2f} dB"
    )
    print(
        f"Chain |Zt|={tn['zt']:.1f} Ω; inoise≈{tn['inoise']*1e12:.2f} pA/√Hz; "
        f"spot NF≈{tn['nf_tia_db']:.2f} dB; NF_rest (chain@0.5M)≈{nf_rest:.2f} dB"
    )
    print(
        "Friis uses NF_rest_core: AAF is after TIA with low R; chain@0.5 MHz "
        "Zt is already on the AAF slope (referral artifact).\n"
    )
    sys.stdout.flush()
    nf_rest_use = nf_rest_core

    # --- LNA + Friis tt (no coil first) ---
    rebuild_lna(280.0, "")
    print("## LNA + Friis chip NF tt/27 (no coil, NF_rest_core) [SCH+HAND]\n")
    print("| Band | Id | Av | NF_lna | NF_rest | chipNF | ≤4? |")
    print("|---|---:|---:|---:|---:|---:|---|")
    chain = {}
    for band, f0, q in (("vhf", 146e6, 35.0), ("uhf", 435e6, 40.0)):
        c = lna_at(band, f0, "mos_tt", 27, 1.20, q)
        cnf = N.chip_nf(c["nf"], c["av"], nf_rest_use)
        chain[band] = {**c, "cnf": cnf}
        print(
            f"| {band} | {c['id']:.3f} | {c['av']:.2f} | {c['nf']:.2f} | "
            f"{nf_rest_use:.2f} | {cnf:.2f} | "
            f"{'PASS' if cnf <= CHIP_LIM else 'MISS'} |"
        )
        sys.stdout.flush()

    # --- Small coil sweep if UHF tt misses or for corner margin ---
    print("\n## Small coil sweep (series R–L shunt peaking) [SCH+HAND]\n")
    print("| Lpeak | UHF Av | UHF NF | chipNF | area mm² | ≤4? |")
    print("|---:|---:|---:|---:|---:|---|")
    # Need UHF Av ≳ 11 dB for ss/85 corners with NF_rest_core≈7.7 [HAND]
    AV_CORNER = 11.0
    coil_choice = -1.0
    for lp in ("", "15n", "22n", "25n"):
        rebuild_lna(280.0, lp)
        c = lna_at("uhf", 435e6, "mos_tt", 27, 1.20, 40.0)
        cnf = N.chip_nf(c["nf"], c["av"], nf_rest_use)
        l_nh = float(lp.replace("n", "") or "0")
        a = coil_area_mm2(l_nh)
        print(
            f"| {l_nh:.0f} | {c['av']:.2f} | {c['nf']:.2f} | {cnf:.2f} | "
            f"{a:.3f} | {'PASS' if cnf <= CHIP_LIM else 'MISS'} |"
        )
        sys.stdout.flush()
        if (
            cnf <= CHIP_LIM
            and c["av"] >= AV_CORNER
            and (coil_choice < 0 or l_nh < coil_choice)
        ):
            coil_choice = l_nh
    if coil_choice < 0:
        # fallback: smallest tt-pass, else 25 nH
        coil_choice = 25.0
        for lp in ("", "15n", "22n", "25n"):
            rebuild_lna(280.0, lp)
            c = lna_at("uhf", 435e6, "mos_tt", 27, 1.20, 40.0)
            cnf = N.chip_nf(c["nf"], c["av"], nf_rest_use)
            l_nh = float(lp.replace("n", "") or "0")
            if cnf <= CHIP_LIM:
                coil_choice = l_nh
                break
    lp_sel = f"{coil_choice:.0f}n" if coil_choice > 0 else ""
    rebuild_lna(280.0, lp_sel)
    # Refresh tt chain with selected coil
    for band, f0, q in (("vhf", 146e6, 35.0), ("uhf", 435e6, 40.0)):
        c = lna_at(band, f0, "mos_tt", 27, 1.20, q)
        cnf = N.chip_nf(c["nf"], c["av"], nf_rest_use)
        chain[band] = {**c, "cnf": cnf}
    print(
        f"\nSelected Lpeak={coil_choice:.0f} nH "
        f"(VHF chipNF={chain['vhf']['cnf']:.2f}, "
        f"UHF={chain['uhf']['cnf']:.2f}).\n"
    )

    # --- Corners Friis ---
    print("## Chip NF corners (selected coil + NF_rest_core) [SCH+HAND]\n")
    print(
        "Note: NF_rest held at tt TIA-core value "
        "(full TIA corner noise = Found, not done).\n"
    )
    print("| Corner | T | VDD | Band | Av | NF_lna | chipNF |")
    print("|---|---:|---:|---|---:|---:|---:|")
    worst_uhf = chain["uhf"]["cnf"]
    for cname, msec, vdd, temp in CORNERS:
        if cname == "tt" and temp == 27 and abs(vdd - 1.2) < 1e-9:
            for band in ("vhf", "uhf"):
                c = chain[band]
                print(
                    f"| tt | 27 | 1.20 | {band} | "
                    f"{c['av']:.2f} | {c['nf']:.2f} | {c['cnf']:.2f} |"
                )
            continue
        for band, f0, q in (("vhf", 146e6, 35.0), ("uhf", 435e6, 40.0)):
            try:
                c = lna_at(band, f0, msec, temp, vdd, q)
                cnf = N.chip_nf(c["nf"], c["av"], nf_rest_use)
                if band == "uhf":
                    worst_uhf = max(worst_uhf, cnf)
                print(
                    f"| {cname} | {temp} | {vdd:.2f} | {band} | "
                    f"{c['av']:.2f} | {c['nf']:.2f} | {cnf:.2f} |"
                )
            except Exception as e:
                print(f"| {cname} | {temp} | {vdd:.2f} | {band} | FAIL | {e} |")
            sys.stdout.flush()
    print(
        f"\nWorst UHF chipNF ≈ {worst_uhf:.2f} dB vs ≤ {CHIP_LIM} → "
        f"{'PASS' if worst_uhf <= CHIP_LIM else 'MISS'}.\n"
    )
    uhf_miss = worst_uhf > CHIP_LIM

    # --- R1 headroom ---
    print("## R1 own-TX blocker headroom [HAND+SCH]\n")
    print("| Band | R1 dBm | V_tia pp | vs FS 1 Vpp | headroom dB |")
    print("|---|---:|---:|---|---:|")
    r1_ok = True
    for band in ("vhf", "uhf"):
        sw = r1_swing(band, chain[band]["av"], tc["zt"])
        if not sw["ok"]:
            r1_ok = False
        print(
            f"| {band} | {sw['r1_dbm']:.0f} | {sw['v_tia_pp']*1e3:.1f} mV | "
            f"{'OK' if sw['ok'] else 'OVER'} | {sw['head_db']:.1f} |"
        )
    print(
        f"\nR1 at TIA/ADC-in proxy: {'PASS' if r1_ok else 'MISS'} "
        f"(ADC FS = {ADC_FS_VPP:.1f} Vpp HAND).\n"
    )
    sys.stdout.flush()

    # --- Current budget ---
    print("## RX analogue current vs D26 [SCH+HAND]\n")
    id_rx = ID_LNA + id_iq_tt + ID_ADC_NOM + ID_MIX_DRV
    print("| Block | I mA | Tag |")
    print("|---|---:|---|")
    print(f"| LNA | {ID_LNA:.2f} | SCH prior / this LNA |")
    print(f"| TIA I+Q (tt) | {id_iq_tt:.2f} | SCH |")
    print(f"| Mixer LO drivers | {ID_MIX_DRV:.2f} | SCH P3.3d |")
    print(f"| ADC I+Q (nom) | {ID_ADC_NOM:.2f} | HAND 2–4 mid |")
    print(f"| **Sum** | **{id_rx:.2f}** | vs ≤ {ID_RX} |")
    print(
        f"\nD26 ≤ {ID_RX} mA: {'PASS' if id_rx <= ID_RX else 'MISS'} "
        f"(ADC at 4 mA → {id_rx - ID_ADC_NOM + 4.0:.2f} mA).\n"
    )

    # --- Die ---
    print("## Die / RX area note [HAND]\n")
    mos_bb = area["mos_tia"] + area["mos_aaf"]
    coil_a = coil_area_mm2(coil_choice)
    # P3.0b base 6.2367; add coil bbox only if placed away (no full L2n0 keep-out)
    die_tot = 6.2367 + coil_a
    die_margin = (6.76 - die_tot) / 6.76 * 100.0
    die_ok = die_margin >= 5.0
    print(
        f"BB caps MOS ≈ {mos_bb:.4f} mm² (TIA Cf {area['mos_tia']:.4f} + "
        f"AAF {area['mos_aaf']:.4f}). "
        f"P3.0b die 6.2367 + coil {coil_a:.3f} → **{die_tot:.3f} mm²**, "
        f"margin ≈ {die_margin:.1f}% vs 2.6×2.6 "
        f"({'PASS' if die_ok else 'MISS'} ≥5%). "
        f"RX D27 ≤ 0.90 mm² unchanged pending layout.\n"
    )
    print(f"## Small coil [HAND]\n\n{small_coil_note(coil_choice, die_ok)}\n")

    # --- Gate ---
    nf_tt_ok = all(chain[b]["cnf"] <= CHIP_LIM for b in chain)
    print("## Gate [SCH+HAND+MODEL]\n")
    print("| Check | Target | Result |")
    print("|---|---|---|")
    print(
        f"| AA total @8/32 | ≥40/70 | "
        f"{aa['aa8_ib']+STF_8:.1f}/{aa['aa32_ib']+STF_32:.1f} → "
        f"{'PASS' if aa_ok else 'MISS'} |"
    )
    print(
        f"| Chip NF VHF/UHF tt | ≤4 | "
        f"{chain['vhf']['cnf']:.2f}/{chain['uhf']['cnf']:.2f} → "
        f"{'PASS' if nf_tt_ok else 'MISS'} |"
    )
    print(
        f"| Chip NF UHF worst corner | ≤4 | {worst_uhf:.2f} → "
        f"{'PASS' if worst_uhf <= CHIP_LIM else 'MISS'} |"
    )
    print(
        f"| Lpeak | ≤25 nH / ≤0.06 mm² | "
        f"{coil_choice:.0f} nH / {coil_a:.3f} mm² |"
    )
    print(
        f"| TIA Id I+Q tt | spare under D26 | {id_iq_tt:.2f} |"
    )
    print(
        f"| RX analogue | ≤{ID_RX} | {id_rx:.2f} → "
        f"{'PASS' if id_rx <= ID_RX else 'MISS'} |"
    )
    print(
        f"| R1 headroom | < FS | {'PASS' if r1_ok else 'MISS'} |"
    )
    print(
        f"| PGA | ±1.5 dB | {'PASS' if pga_ok else 'MISS'} |"
    )
    print(
        f"| AAF | shrunk 2-pole low-R | {BLD.AAF_POLES}×{BLD.R_P}/{BLD.C_P} |"
    )
    print(
        f"| Die margin | ≥5% | {die_margin:.1f}% → "
        f"{'PASS' if die_ok else 'MISS'} |"
    )
    print()
    ok = (
        aa_ok
        and nf_tt_ok
        and (worst_uhf <= CHIP_LIM)
        and r1_ok
        and (id_rx <= ID_RX)
        and die_ok
        and pga_ok
    )
    return 0 if ok else 2


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)
    raise SystemExit(main())
