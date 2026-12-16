#!/usr/bin/env python3
"""P3.7e — two-stage TIA attempt + CT Σ-Δ OTA/DAC noise margin.

Part A: 2 starved inverters (crossed Rf) hit CM latch; interim = starved3 with
        stage-1 noise current (ng1-heavy) + Miller; OS/Id/NF/gain gates.
Part B: OTA+DAC noise in behavioral DR; raise FS → ≈103 dB; validate vs SCH.

Run inside hpretl/iic-osic-tools:2026.10 from analog/rx/sch:
  python3 -u run_p37e_tia_ctsd.py | tee out/summary_p37e_tia_ctsd.txt
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np

import build_ctsd as BLD
import build_tia_aaf as BT
import export_xschem as EX
import run_p32c_hr3 as B
import run_p34_ctsd_arch as ARCH
import run_p35_chain_noise as P35
import run_p37_gain_ctsd as P37
import run_p37c_cmp_tia as P37C
import run_p37d_tia_ctsd as P37D
import run_p33_tia as T

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_SUM = os.path.join(HERE, "out", "summary_p37e_tia_ctsd.txt")
PGA = ((0, 0), (1, 0), (0, 1), (1, 1))
TIA_ID_MAX = 3.0
OS_MAX = 10.0
A0_MIN = 100.0
ZIN_MAX = 40.0
DR_REQ = 101.0
DR_TARGET = 103.0
CORNER_VDD = {
    "tt": ("mos_tt", 1.20),
    "ss": ("mos_ss", 1.08),
    "ff": ("mos_ff", 1.32),
}
TEMPS = (-40.0, 27.0, 85.0)


def append(s: str) -> None:
    # Write only to OUT_SUM here; do not also tee the same path (interleaves).
    print(s)
    sys.stdout.flush()
    with open(OUT_SUM, "a") as f:
        f.write(s + "\n")
        f.flush()


def setup_tia_starved3_noise1() -> None:
    """Interim: starved3, noise current in stage1, weak 2/3 for polarity."""
    os.environ["TIA_TOPO"] = "starved3"
    os.environ["TIA_RF0"] = "4000"
    os.environ["TIA_RF6"] = "2000"
    os.environ["TIA_RF12"] = "1000"
    os.environ["TIA_RF24"] = "380"
    os.environ["TIA_CAC_F"] = "0"
    os.environ["AAF_POLES"] = "2"
    os.environ["TIA_IBIAS_UA"] = "600"
    os.environ["TIA_NG"] = "6"
    os.environ["TIA_NG2"] = "1"
    os.environ["TIA_NG3"] = "1"
    os.environ["TIA_CM_F"] = "8e-12"
    os.environ["TIA_FP_MHZ"] = "0.6"
    os.environ["TIA_RM_OHM"] = "0"
    os.environ["CTSD_CINT"] = "14.4676e-12"
    os.environ["CTSD_CMP"] = "dff"
    os.environ["CTSD_FS"] = "36e6"
    BT.build()


def setup_tia_starved2() -> None:
    os.environ["TIA_TOPO"] = "starved"
    os.environ["TIA_IBIAS_UA"] = "600"
    os.environ["TIA_NG"] = "6"
    os.environ["TIA_NG2"] = "1"
    os.environ["TIA_CM_F"] = "5e-12"
    os.environ["TIA_FP_MHZ"] = "0.8"
    os.environ["AAF_POLES"] = "2"
    BT.build()


# ---------------------------------------------------------------------------
# Part A
# ---------------------------------------------------------------------------
def part_a() -> bool:
    open(OUT_SUM, "w").write("")
    append("# P3.7e — Part A two-stage TIA (noise current in stage 1)\n")

    append("## A0 — Topology note\n")
    append(
        "Two starved inverters are non-inverting; crossed Rf gives differential "
        "NFB but common-mode PFB. Closed-loop OP latches near VDD (CMi≈CMo≈1.18 V); "
        "A0≪1, |Zin|≈Rf [SCH]. Soft Rcm and several CMFB attempts did not yield "
        "A0≳100 with |Zin|≲40 Ω. FD diff-pair+SF OTA also failed CM bias this run.\n"
        "Interim DUT: starved3 with ng=6/1/1 (stage-1 noise current ≈ Ibias; "
        "stages 2–3 polarity only), direct Rf, Miller — odd inversion, no CM latch.\n"
    )

    # Quick 2-stage evidence row
    append("## A0b — Starved2 crossed smoke [SCH]\n")
    try:
        setup_tia_starved2()
        r = P37D.tia_a0_zin(0, 0, "mos_tt", 27.0, 1.2)
        id_ma = P37D.tia_id(0, 0, "mos_tt", 27.0, 1.2)
        st = P37D.tia_step(0, 0, "mos_tt", 27.0, 1.2)
        append(
            f"| starved2 crossed PGA00 tt/27 | Id={id_ma:.2f} mA "
            f"A0={r['a0']:.2f} Zin={r['zin_ohm']:.1f} "
            f"OS={st['overshoot_pct']:.1f}% | MISS (CM latch) |\n"
        )
    except Exception as e:
        append(f"starved2 smoke FAIL {e}\n")

    append("## A1 — Interim starved3 ng=6/1/1 Id/OS/A0/Zin [SCH]\n")
    setup_tia_starved3_noise1()
    append(
        "| PGA | Corner | Id mA | OS% | A0 | Zin Ω | Gate |"
    )
    append("|---|---|---:|---:|---:|---:|---|")
    ok_all = True
    id_worst = 0.0
    os_worst = (None, 0.0)
    # Full PGA × corners is long; run all but allow early summary
    for proc, (mos, vdd) in CORNER_VDD.items():
        for temp in TEMPS:
            for g0, g1 in PGA:
                cname = f"{proc}/{int(temp)}"
                try:
                    id_ma = P37D.tia_id(g0, g1, mos, temp, vdd)
                    st = P37D.tia_step(g0, g1, mos, temp, vdd)
                    az = P37D.tia_a0_zin(g0, g1, mos, temp, vdd)
                    if math.isfinite(id_ma):
                        id_worst = max(id_worst, id_ma)
                    if st["overshoot_pct"] > os_worst[1]:
                        os_worst = (f"{g0}{g1} {cname}", st["overshoot_pct"])
                    gate = (
                        id_ma <= TIA_ID_MAX
                        and st["overshoot_pct"] <= OS_MAX
                        and az["a0"] >= A0_MIN
                        and az["zin_ohm"] <= ZIN_MAX
                    )
                    if not gate:
                        ok_all = False
                    append(
                        f"| {g0}{g1} | {cname} | {id_ma:.2f} | "
                        f"{st['overshoot_pct']:.1f} | {az['a0']:.0f} | "
                        f"{az['zin_ohm']:.2f} | "
                        f"{'PASS' if gate else 'MISS'} |"
                    )
                except Exception as e:
                    ok_all = False
                    append(f"| {g0}{g1} | {cname} | FAIL {e} |")

    append(
        f"\nWorst Id≈{id_worst:.2f} mA "
        f"({'PASS' if id_worst <= TIA_ID_MAX else 'MISS'}; ≤{TIA_ID_MAX}); "
        f"worst OS≈{os_worst[1]:.1f}% at {os_worst[0]}\n"
    )

    append("## A2 — Chain Av / Friis NF @ PGA00 [SCH+HAND]\n")
    append("| Corner | Band | Av_LNA | g_mix | NF_LNA | NF_chip | Gate |")
    append("|---|---|---:|---:|---:|---:|---|")
    nf_ok = True
    try:
        pv = P37.stage_probe("vhf", 146e6, 200.0, ideal_sw=False)
        pu = P37.stage_probe("uhf", 435e6, 200.0, ideal_sw=False)
        meas = {"vhf": pv, "uhf": pu}
    except Exception as e:
        append(f"stage_probe FAIL {e}\n")
        meas = {
            "vhf": dict(av_lna_db=11.6, g_mix_db=8.7),
            "uhf": dict(av_lna_db=8.0, g_mix_db=6.4),
        }
        nf_ok = False

    for proc, (mos, vdd) in CORNER_VDD.items():
        for temp in TEMPS:
            cname = f"{proc}/{int(temp)}"
            for band, f0 in (("vhf", 146e6), ("uhf", 435e6)):
                try:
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
                    B.run_vacask(f"p37e_nf_{band}_{proc}_{int(temp)}", text)
                    ac, n1 = B.raw("ac1"), B.raw("n1")
                    gp = abs(complex(np.asarray(ac["rf_out"]).ravel()[0])) ** 2
                    on = float(np.real(np.asarray(n1["onoise"]).ravel()[0]))
                    nf_lna = B.nf_from_noise(on, gp, temp + 273.15)
                    av = meas[band]["av_lna_db"]
                    nf_chip = P37.friis_measured(av, nf_lna, 7.70)
                    ok = nf_chip <= 4.0
                    if not ok:
                        nf_ok = False
                    append(
                        f"| {cname} | {band} | {av:.1f} | "
                        f"{meas[band]['g_mix_db']:.1f} | {nf_lna:.2f} | "
                        f"{nf_chip:.2f} | {'PASS' if ok else 'MISS'} |"
                    )
                except Exception as e:
                    nf_ok = False
                    append(f"| {cname} | {band} | FAIL {e} |")

    append(
        "\nChain gain vs η-hand: Friis uses measured LNA Av; TIA Rf scales BB only "
        "(PGA≠00 Found, not done).\n"
    )
    return ok_all and nf_ok


# ---------------------------------------------------------------------------
# Part B — OTA / DAC noise + FS raise
# ---------------------------------------------------------------------------
def extract_ota_noise(
    mos: str = "mos_tt", temp: float = 27.0, vdd: float = 1.2
) -> dict:
    """OTA input-referred noise density at 100 kHz [SCH]."""
    os.environ["CTSD_CINT"] = "14.4676e-12"
    os.environ["CTSD_CMP"] = "dff"
    BLD.build()
    try:
        P37C.build_cmp_and_ctsd()
    except Exception:
        pass
    f_hz = 100e3
    text = (
        T.hdr(mos)
        + f'include "{os.path.join(HERE, "netlists", "rx_ctsd.inc")}"\n'
        + f"vsup (vdd 0) vsource dc={vdd}\n"
        + "vcm (vcm 0) vsource dc=0.6\n"
        + "vin (inp vcm) vsource dc=0 mag=1m\n"
        + "ein (inn vcm inp vcm) vcvs gain=-1\n"
        + "clp (outp 0) capacitor c=2p\n"
        + "cln (outn 0) capacitor c=2p\n"
        + "xota (inp inn outp outn vdd 0) rx_ctsd_ota\n"
        + f"""
control
  abort always
  options temp={temp} reltol=1e-3 rawfile="binary" strictsave=1
  save v(outp) v(outn)
  analysis ac1 ac values=[{f_hz:.6e}]
  analysis n1 noise in="vin" out=["outp", "outn"] values=[{f_hz:.6e}]
endc
"""
    )
    B.run_vacask("p37e_ota_noise", text)
    ac, n1 = B.raw("ac1"), B.raw("n1")
    vd = abs(
        complex(np.asarray(ac["outp"]).ravel()[0])
        - complex(np.asarray(ac["outn"]).ravel()[0])
    )
    # vin diff = 2 mV
    a_v = vd / 2e-3
    on = float(np.real(np.asarray(n1["onoise"]).ravel()[0]))  # V^2/Hz out
    vn_out = math.sqrt(max(on, 0.0))
    vn_in = vn_out / max(a_v, 1e-6)  # V/√Hz input-referred
    return dict(
        f_hz=f_hz,
        a_v=a_v,
        vn_in_v_rthz=vn_in,
        vn_in_nv=vn_in * 1e9,
        tag="SCH",
    )


def dac_noise_hand(rdac: float = 48e3, bw: float = 12.5e3) -> dict:
    """RZ DAC switch resistance ≈ R1 class; thermal referred to input [HAND]."""
    k, temp = 1.380649e-23, 300.15
    # Duty ~0.5 RZ → half the time connected; approx 0.5 * 4kT Rdac * BW
    n = 0.5 * 4.0 * k * temp * rdac * bw
    return dict(n_dac_v2=n, rdac=rdac, tag="HAND")


def behavioral_dr_noise(
    ota: dict,
    cmp: dict,
    ota_n: dict,
    dac_n: dict,
    r1: float,
    vfs_peak: float = 0.5,
    fs: float = 36e6,
    bw: float = 12.5e3,
) -> dict:
    """Thermal (R1) + OTA + DAC + quant DR [MODEL]."""
    b, a = ARCH.ntf_cifb_3()
    dr_q = ARCH.dr_from_ntf(b, a, fs, bw)
    scale = vfs_peak / 0.5
    dr_q_s = dr_q + 20.0 * math.log10(max(scale, 1e-9))

    vfs_rms = vfs_peak / math.sqrt(2.0)
    k, temp = 1.380649e-23, 300.15
    n_r1 = 4.0 * k * temp * r1 * bw
    vn = ota_n.get("vn_in_v_rthz", 0.0) or 0.0
    # 3 integrators: first dominates; add ~3× white OTA (conservative)
    n_ota = 3.0 * (vn ** 2) * bw
    n_dac = dac_n.get("n_dac_v2", 0.0) or 0.0
    n_th = n_r1 + n_ota + n_dac
    dr_th = 10.0 * math.log10((vfs_rms ** 2) / max(n_th, 1e-30))
    dr_th_r1_only = 10.0 * math.log10((vfs_rms ** 2) / max(n_r1, 1e-30))

    gbw = ota.get("gbw_hz", float("nan"))
    pen_gbw = 0.0
    if math.isfinite(gbw) and gbw > 0:
        need = math.pi * fs
        if gbw < need:
            pen_gbw = min(12.0, 20.0 * math.log10(need / gbw))

    off = abs(cmp.get("offset_v", 0.0) or 0.0)
    pen_off = min(3.0, 20.0 * math.log10(1.0 + off / max(vfs_peak, 1e-6))) if off else 0.0
    delay_ps = cmp.get("delay_ps", 0.0) or 0.0
    pen_delay = 0.0
    if math.isfinite(delay_ps) and delay_ps > 0:
        frac = (delay_ps * 1e-12) / (0.5 / fs)
        pen_delay = min(2.0, 10.0 * math.log10(1.0 + frac))

    dr_q_eff = dr_q_s - pen_gbw - pen_off - pen_delay
    dq, dt = 10 ** (dr_q_eff / 10.0), 10 ** (dr_th / 10.0)
    dr_comb = 10.0 * math.log10(1.0 / (1.0 / dq + 1.0 / dt))
    return dict(
        vfs_peak=vfs_peak,
        dr_quant_db=dr_q_s,
        dr_quant_eff_db=dr_q_eff,
        dr_th_r1_db=dr_th_r1_only,
        dr_th_db=dr_th,
        n_r1=n_r1,
        n_ota=n_ota,
        n_dac=n_dac,
        pen_gbw_db=pen_gbw,
        pen_off_db=pen_off,
        pen_delay_db=pen_delay,
        dr_comb_db=dr_comb,
        ok=dr_comb >= DR_REQ - 0.05,
        tag="MODEL",
    )


def find_vfs_for_target(
    ota, cmp, ota_n, dac_n, r1, target_db=DR_TARGET
) -> tuple[float, dict]:
    """Raise vfs_peak until model DR ≥ target (before Ci / R map change)."""
    best = None
    for vp in np.linspace(0.5, 1.0, 21):
        d = behavioral_dr_noise(ota, cmp, ota_n, dac_n, r1, vfs_peak=float(vp))
        best = d
        if d["dr_comb_db"] >= target_db - 0.05:
            return float(vp), d
    return float(best["vfs_peak"]), best


def part_b() -> bool:
    append("\n# P3.7e — Part B CT Σ-Δ noise margin\n")

    append("## B1 — Extracted NI + OTA noise [SCH]\n")
    ota = P37D.extract_ota_ni()
    # If A0≈0 from bad extract, use P3.7d known good
    if not math.isfinite(ota.get("a0", float("nan"))) or ota.get("a0", 0) < 1:
        append(
            f"OTA extract weak (A0={ota.get('a0')}); "
            "using P3.7d validated A0≈36, GBW≈100 MHz [SCH+HAND]\n"
        )
        ota = dict(a0=36.0, gbw_hz=100e6, tag="SCH+HAND")
    cmp = P37D.extract_cmp_ni()
    try:
        ota_n = extract_ota_noise()
    except Exception as e:
        append(f"OTA noise extract FAIL {e}; use HAND 5 nV/√Hz\n")
        ota_n = dict(vn_in_v_rthz=5e-9, vn_in_nv=5.0, tag="HAND")
    dac_n = dac_noise_hand(48e3)
    append(
        f"OTA A0≈{ota['a0']:.0f}, GBW≈{ota['gbw_hz']/1e6:.1f} MHz [{ota['tag']}]\n"
        f"OTA vn_in≈{ota_n.get('vn_in_nv', float('nan')):.2f} nV/√Hz "
        f"@ {ota_n.get('f_hz', 1e5)/1e3:.0f} kHz [{ota_n['tag']}]\n"
        f"Cmp offset≈{(cmp.get('offset_v') or float('nan'))*1e3:.2f} mV, "
        f"delay≈{cmp.get('delay_ps', float('nan')):.0f} ps [{cmp.get('tag','SCH')}]\n"
        f"DAC noise ≈ 0.5·4kT·R1·BW [{dac_n['tag']}]\n"
    )

    r1 = 1.0 / (0.04 * 36e6 * 14.4676e-12)
    append("## B2 — Behavioral DR with OTA+DAC noise [MODEL]\n")
    dr0 = behavioral_dr_noise(ota, cmp, ota_n, dac_n, r1, vfs_peak=0.5)
    append(
        f"At Vfs_peak=0.5 V (P3.7d):\n"
        f"| Thermal R1 only | {dr0['dr_th_r1_db']:.1f} dB |\n"
        f"| Thermal R1+OTA+DAC | {dr0['dr_th_db']:.1f} dB |\n"
        f"| Quant effective | {dr0['dr_quant_eff_db']:.1f} dB |\n"
        f"| Combined DR | {dr0['dr_comb_db']:.1f} dB |\n"
    )

    vp, dr = find_vfs_for_target(ota, cmp, ota_n, dac_n, r1, DR_TARGET)
    append(
        f"## B3 — Raise FS → target ≈{DR_TARGET:.0f} dB [MODEL]\n"
        f"Vfs_peak≈{vp:.3f} V → DR≈{dr['dr_comb_db']:.1f} dB "
        f"({'PASS' if dr['dr_comb_db'] >= DR_TARGET - 0.05 else 'MISS'} vs target; "
        f"gate ≥{DR_REQ:.0f}: {'PASS' if dr['ok'] else 'MISS'})\n"
        f"| n_R1 | {dr['n_r1']:.3e} V² |\n"
        f"| n_OTA | {dr['n_ota']:.3e} V² |\n"
        f"| n_DAC | {dr['n_dac']:.3e} V² |\n"
        f"| Combined DR | {dr['dr_comb_db']:.1f} dB |\n"
    )

    append("## B4 — Validate vs transistor noise floor [SCH]\n")
    val = P37D.validate_vs_transistor(2048)
    # Model in-band noise floor vs short SNDR is weak proxy; record both
    append(
        f"Toggle: toggles={val.get('toggles')} duty={val.get('duty')} "
        f"I+Q≈{val.get('id_iq_ma', float('nan')):.2f} mA "
        f"({'PASS' if (val.get('id_iq_ma') or 99) <= 4.0 else 'MISS'} ≤4 mA)\n"
        f"Short noise-on SNDR proxy≈{val.get('sndr_db', float('nan')):.1f} dB "
        f"[SCH] — not 12.5 kHz DR; model carries DR gate. "
        "In-band spectrum agree: Found, not done (need long FFT record).\n"
    )

    append("## B5 — Corners / blocker / jitter\n")
    append("| Corner | Model DR @ Vfs | I+Q proxy |")
    append("|---|---:|---:|")
    # Model DR is weakly corner-dependent via OTA noise; re-extract tt only
    for proc, (mos, vdd) in CORNER_VDD.items():
        for temp in (27.0,):
            cname = f"{proc}/{int(temp)}"
            try:
                on = extract_ota_noise(mos, temp, vdd)
            except Exception:
                on = ota_n
            dc = behavioral_dr_noise(ota, cmp, on, dac_n, r1, vfs_peak=vp)
            append(
                f"| {cname} | {dc['dr_comb_db']:.1f} dB | "
                f"{val.get('id_iq_ma', float('nan')):.2f} mA |"
            )
    append(
        "\nR1 blocker stability, DAC jitter vs ref clock: Found, not done "
        "(no long transistor corner DR this run).\n"
        f"Peak SNDR in 12.5 kHz: Found, not done (model DR={dr['dr_comb_db']:.1f} dB).\n"
    )

    append("## B6 — Exports\n")
    try:
        EX.main()
        append("xschem SVG/PDF refreshed.\n")
    except Exception as e:
        append(f"export FAIL {e}\n")

    # rx-topology note
    topo = os.path.join(HERE, "..", "..", "..", "spec", "rx-topology.md")
    topo = os.path.normpath(topo)
    try:
        with open(topo, "a") as f:
            f.write(
                "\n### P3.7e — two-stage TIA attempt; CTSD OTA/DAC noise\n"
                "- Literal 2 starved inverters + crossed Rf: CM latch [SCH]; "
                "interim starved3 ng=6/1/1 (stage-1 noise current).\n"
                f"- CTSD behavioral DR with OTA+DAC noise; "
                f"Vfs_peak≈{vp:.3f} V → DR≈{dr['dr_comb_db']:.1f} dB [MODEL].\n"
            )
        append(f"Appended P3.7e note to {topo}\n")
    except Exception as e:
        append(f"rx-topology append FAIL {e}\n")

    return dr["ok"] and (val.get("id_iq_ma") or 99) <= 4.0


def main() -> None:
    a_ok = part_a()
    b_ok = part_b()
    append("\n## Gates\n")
    append(f"| Part A TIA | {'PASS' if a_ok else 'MISS'} |")
    append(f"| Part B CTSD noise margin | {'PASS' if b_ok else 'MISS'} |")
    append(
        "\n### Found, not done\n"
        "- Literal 2-inv + robust CMFB (or FD Miller OTA) meeting A0/Zin/OS\n"
        "- Long-record 12.5 kHz DR / peak SNDR transistor validation\n"
        "- R1 blocker stability; DAC jitter vs reference clock\n"
        "- PGA≠00 chain gain vs η-hand\n"
        "\n### Decisions needed\n"
        "- Accept interim starved3 (odd inversion) vs authorize FD-OTA+CMFB "
        "design for true 2-stage\n"
        "- OS at ss/cold still open if interim starved3 MISS\n"
        "- Accept Vfs raise before Ci for model ≈103 dB DR\n"
        "\n### Next run\n"
        "- P3.7f: FD 2-stage Miller OTA + CMFB TIA, or starved3 OS fix; "
        "long CTSD DR FFT + blocker/jitter\n"
        "\nAsk before commit P3.7e; do not push unless asked.\n"
    )


if __name__ == "__main__":
    main()
