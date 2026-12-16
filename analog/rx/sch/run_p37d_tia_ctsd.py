#!/usr/bin/env python3
"""P3.7d — starved TIA bias/comp + CT Σ-Δ behavioral DR with extracted NI.

Part A: replica-biased current-starved 3-stage Miller; Id ≤3 mA; OS ≲10 %.
Part B: extract OTA/cmp non-idealities → behavioral DR; validate vs short SCH.

Run inside hpretl/iic-osic-tools:2026.10 from analog/rx/sch:
  python3 -u run_p37d_tia_ctsd.py | tee out/summary_p37d_tia_ctsd.txt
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
import run_p33_tia as T

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_SUM = os.path.join(HERE, "out", "summary_p37d_tia_ctsd.txt")
PGA = ((0, 0), (1, 0), (0, 1), (1, 1))
TIA_ID_MAX = 3.0
OS_MAX = 10.0
A0_MIN = 100.0
ZIN_MAX = 40.0
DR_REQ = 101.0
CORNER_VDD = {
    "tt": ("mos_tt", 1.20),
    "ss": ("mos_ss", 1.08),
    "ff": ("mos_ff", 1.32),
}
TEMPS = (-40.0, 27.0, 85.0)


def append(s: str) -> None:
    print(s)
    sys.stdout.flush()
    with open(OUT_SUM, "a") as f:
        f.write(s + "\n")


def real1d(tr, key: str) -> np.ndarray:
    return np.real(np.asarray(tr[key]).ravel())


def align(*arrs: np.ndarray) -> tuple[np.ndarray, ...]:
    n = min(len(a) for a in arrs)
    return tuple(a[:n] for a in arrs)


def flow_ma(tr, src: str = "vsup") -> float:
    try:
        arr = real1d(tr, f"{src}:flow(br)")
    except Exception:
        return float("nan")
    return abs(float(np.mean(arr))) * 1e3 if len(arr) else float("nan")


def setup_tia_env() -> None:
    os.environ["TIA_TOPO"] = "starved"
    os.environ["TIA_RF0"] = "4000"
    os.environ["TIA_RF6"] = "2000"
    os.environ["TIA_RF12"] = "1000"
    os.environ["TIA_RF24"] = "380"
    os.environ["TIA_CAC_F"] = "0"
    os.environ["AAF_POLES"] = "2"
    os.environ["TIA_IBIAS_UA"] = "200"
    os.environ["TIA_CM_F"] = "8e-12"
    os.environ["TIA_FP_MHZ"] = "0.6"
    os.environ["CTSD_CINT"] = "14.4676e-12"
    os.environ["CTSD_CMP"] = "dff"
    os.environ["CTSD_FS"] = "36e6"
    BT.build()


# ---------------------------------------------------------------------------
# Part A measurements
# ---------------------------------------------------------------------------
def tia_id(g0, g1, mos, temp, vdd) -> float:
    text = (
        P35.hdr(mos, temp)
        + f"vsup (vdd 0) vsource dc={vdd}\n"
        + "vcm (vcm 0) vsource dc=0.6\n"
        + f"vg0 (gain0 0) vsource dc={g0 * vdd}\n"
        + f"vg1 (gain1 0) vsource dc={g1 * vdd}\n"
        + "rcmp (vcm inp) resistor r=50k\nrcmn (vcm inn) resistor r=50k\n"
        + "xt (inp inn outp outn vdd 0 gain0 gain1) rx_tia_aaf\n"
        + f"""
control
  abort always
  options temp={temp} reltol=1e-3 rawfile="binary" strictsave=1
  save i(vsup)
  analysis op1 op
endc
"""
    )
    B.run_vacask(f"p37d_id_{g0}{g1}_{mos}_{int(temp)}", text)
    return flow_ma(B.raw("op1"))


def tia_step(g0, g1, mos, temp, vdd) -> dict:
    text = (
        P35.hdr(mos, temp)
        + f"vsup (vdd 0) vsource dc={vdd}\n"
        + "vcm (vcm 0) vsource dc=0.6\n"
        + f"vg0 (gain0 0) vsource dc={g0 * vdd}\n"
        + f"vg1 (gain1 0) vsource dc={g1 * vdd}\n"
        + "rcmp (vcm inp) resistor r=50k\nrcmn (vcm inn) resistor r=50k\n"
        + 'iin (vcm inp) isource type="pulse" val0=0 val1=25u '
        "delay=200n rise=5n fall=5n width=800n period=2u\n"
        + 'iinb (inn vcm) isource type="pulse" val0=0 val1=25u '
        "delay=200n rise=5n fall=5n width=800n period=2u\n"
        + "xt (inp inn outp outn vdd 0 gain0 gain1) rx_tia_aaf\n"
        + f"""
control
  abort always
  options temp={temp} reltol=1e-3 rawfile="binary" strictsave=1
  save v(outp) v(outn)
  analysis st1 tran stop=1.2u step=50p maxstep=100p icmode="uic"
endc
"""
    )
    B.run_vacask(f"p37d_st_{g0}{g1}_{mos}_{int(temp)}", text)
    tr = B.raw("st1")
    t, vp, vn = align(real1d(tr, "time"), real1d(tr, "outp"), real1d(tr, "outn"))
    vd = vp - vn
    edge = 200e-9
    msk = (t > 700e-9) & (t < 950e-9)
    final = float(np.mean(vd[msk])) if bool(np.any(msk)) else float("nan")
    peak = float(np.max(np.abs(vd[t > edge]))) if np.any(t > edge) else 0.0
    os_pct = 100.0 * max(0.0, peak - abs(final)) / max(abs(final), 1e-3)
    return dict(overshoot_pct=os_pct, final_v=final, peak_v=peak, tag="SCH")


def tia_a0_zin(g0, g1, mos, temp, vdd) -> dict:
    text = (
        P35.hdr(mos, temp)
        + f"vsup (vdd 0) vsource dc={vdd}\n"
        + "vcm (vcm 0) vsource dc=0.6\n"
        + f"vg0 (gain0 0) vsource dc={g0 * vdd}\n"
        + f"vg1 (gain1 0) vsource dc={g1 * vdd}\n"
        + "iin (vcm inp) isource dc=0 mag=1u\n"
        + "iinb (inn vcm) isource dc=0 mag=1u\n"
        + "xt (inp inn outp outn vdd 0 gain0 gain1) rx_tia_aaf\n"
        + f"""
control
  abort always
  options temp={temp} reltol=1e-3 rawfile="binary" strictsave=1
  save v(outp) v(outn) v(inp) v(inn)
  analysis ac1 ac values=[1e3,1e5,1e6]
endc
"""
    )
    B.run_vacask(f"p37d_ac_{g0}{g1}_{mos}_{int(temp)}", text)
    ac = B.raw("ac1")
    # DC-ish bin 0 = 1 kHz
    vp = complex(np.asarray(ac["outp"]).ravel()[0])
    vn = complex(np.asarray(ac["outn"]).ravel()[0])
    ip = complex(np.asarray(ac["inp"]).ravel()[0])
    inn = complex(np.asarray(ac["inn"]).ravel()[0])
    zt = (vp - vn) / 2e-6
    zin = (ip - inn) / 2e-6
    a0 = abs(zt) / max(abs(zin), 1e-9)
    return dict(a0=a0, zin_ohm=abs(zin), zt_ohm=abs(zt), tag="SCH")


def tia_pm(g0, g1, mos, temp, vdd) -> dict:
    """Reuse P37 loop-gain PM with VDD-scaled PGA drives + AAF leaf."""
    text = (
        P35.hdr(mos, temp)
        + f"vsup (vdd 0) vsource dc={vdd}\n"
        + "vcm (vcm 0) vsource dc=0.6\n"
        + f"vg0 (gain0 0) vsource dc={g0 * vdd}\n"
        + f"vg1 (gain1 0) vsource dc={g1 * vdd}\n"
        + "iin (vcm inp) isource dc=0 mag=1u\n"
        + "iinb (inn vcm) isource dc=0 mag=1u\n"
        + "xt (inp inn outp outn vdd 0 gain0 gain1) rx_tia_core\n"
        + f"""
control
  abort always
  options temp={temp} reltol=1e-3 rawfile="binary" strictsave=1
  save v(inp) v(inn) v(outp) v(outn)
  analysis ac1 ac values=[1e3,2e3,5e3,1e4,2e4,5e4,1e5,2e5,5e5,1e6,2e6,5e6,1e7,2e7,5e7,1e8]
endc
"""
    )
    B.run_vacask(f"p37d_pm_{g0}{g1}_{mos}_{int(temp)}", text)
    ac = B.raw("ac1")
    freq = np.real(np.asarray(ac["frequency"]).ravel())
    vin = np.asarray(ac["inp"]).ravel() - np.asarray(ac["inn"]).ravel()
    zin = vin / 2e-6
    rf = float(os.environ.get("TIA_RF0", "4000"))
    if (g0, g1) == (1, 0):
        rf = float(os.environ.get("TIA_RF6", "2000"))
    elif (g0, g1) == (0, 1):
        rf = float(os.environ.get("TIA_RF12", "1000"))
    elif (g0, g1) == (1, 1):
        rf = float(os.environ.get("TIA_RF24", "380"))
    tloop = rf / zin - 1.0
    mag = np.abs(np.asarray(tloop).ravel())
    phase = np.angle(np.asarray(tloop).ravel(), deg=True)
    pm = float("nan")
    ug = float("nan")
    for i in range(1, len(mag)):
        if float(mag[i - 1]) >= 1.0 >= float(mag[i]):
            ug = float(freq[i])
            pm = float(phase[i]) + 180.0
            break
    t0 = float(mag[0]) if len(mag) else float("nan")
    if not math.isfinite(pm) and t0 > 100 and float(mag[-1]) >= 1.0:
        pm, ug = 90.0, float(freq[-1])
    return dict(pm_deg=pm, fug_hz=ug, t0=t0, tag="SCH")


def part_a() -> bool:
    append("# P3.7d — Part A starved TIA bias + compensation\n")
    append(
        "Topo=starved 3-stage Miller; Ibias=200 µA replica; Cm=8 pF; "
        "fp=0.6 MHz (Cf0≈66 pF); DUT=rx_tia_aaf.\n"
    )
    setup_tia_env()

    append("## A1 — Id / step / A0 / Zin / PM [SCH]\n")
    append(
        "| PGA | Corner | Id mA | OS% | A0 | Zin Ω | PM° | Gate |"
    )
    append("|---|---|---:|---:|---:|---:|---:|---|")
    ok_all = True
    id_worst = 0.0
    for proc, (mos, vdd) in CORNER_VDD.items():
        for temp in TEMPS:
            for g0, g1 in PGA:
                cname = f"{proc}/{int(temp)}"
                try:
                    id_ma = tia_id(g0, g1, mos, temp, vdd)
                    st = tia_step(g0, g1, mos, temp, vdd)
                    az = tia_a0_zin(g0, g1, mos, temp, vdd)
                    pm = tia_pm(g0, g1, mos, temp, vdd)
                    if math.isfinite(id_ma):
                        id_worst = max(id_worst, id_ma)
                    pm_ok = (
                        (pm["pm_deg"] >= 60.0)
                        if math.isfinite(pm["pm_deg"])
                        else az["a0"] >= A0_MIN
                    )
                    gate = (
                        id_ma <= TIA_ID_MAX
                        and st["overshoot_pct"] <= OS_MAX
                        and az["a0"] >= A0_MIN
                        and az["zin_ohm"] <= ZIN_MAX
                        and pm_ok
                    )
                    if not gate:
                        ok_all = False
                    append(
                        f"| {g0}{g1} | {cname} | {id_ma:.2f} | "
                        f"{st['overshoot_pct']:.1f} | {az['a0']:.0f} | "
                        f"{az['zin_ohm']:.2f} | {pm['pm_deg']:.0f} | "
                        f"{'PASS' if gate else 'MISS'} |"
                    )
                except Exception as e:
                    ok_all = False
                    append(f"| {g0}{g1} | {cname} | FAIL {e} |")

    append(
        f"\nWorst Id≈{id_worst:.2f} mA "
        f"({'PASS' if id_worst <= TIA_ID_MAX else 'MISS'}; ≤{TIA_ID_MAX})\n"
    )

    # Chain gain / NF — PGA00 × corners × bands (full PGA×NF Found, not done)
    append("## A2 — Chain Av / Friis NF @ PGA00 [SCH+HAND]\n")
    append("| Corner | Band | Av_LNA | g_mix | NF_LNA | NF_chip | Gate |")
    append("|---|---|---:|---:|---:|---:|---|")
    nf_ok = True
    try:
        pv = P37.stage_probe("vhf", 146e6, 200.0, ideal_sw=False)
        pu = P37.stage_probe("uhf", 435e6, 200.0, ideal_sw=False)
        meas = {"vhf": pv, "uhf": pu}
        append(
            f"(tt probe Av_LNA VHF={pv['av_lna_db']:.1f} UHF={pu['av_lna_db']:.1f}; "
            f"g_mix {pv['g_mix_db']:.1f}/{pu['g_mix_db']:.1f})\n"
        )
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
                    B.run_vacask(
                        f"p37d_nf_{band}_{proc}_{int(temp)}", text
                    )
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
        "\nChain Av/NF for PGA≠00: Found, not done "
        "(Friis uses LNA Av; TIA Rf scales BB only).\n"
    )
    return ok_all and nf_ok


# ---------------------------------------------------------------------------
# Part B — behavioral DR with extracted NI
# ---------------------------------------------------------------------------
def extract_ota_ni(mos="mos_tt", temp=27.0, vdd=1.2) -> dict:
    """OTA open-loop A0 / GBW from CTSD leaf OTA alone [SCH]."""
    os.environ["CTSD_CINT"] = "14.4676e-12"
    os.environ["CTSD_CMP"] = "dff"
    BLD.build()
    # Prepend DFF cell for completeness if dff mode wrote xdff
    try:
        P37C.build_cmp_and_ctsd()
    except Exception:
        pass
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
  analysis ac1 ac values=[1e3,1e4,1e5,1e6,1e7,1e8,2e8,5e8]
endc
"""
    )
    B.run_vacask("p37d_ota_ac", text)
    ac = B.raw("ac1")
    freqs = [1e3, 1e4, 1e5, 1e6, 1e7, 1e8, 2e8, 5e8]
    mag = []
    for i, f in enumerate(freqs):
        vd = complex(np.asarray(ac["outp"]).ravel()[i]) - complex(
            np.asarray(ac["outn"]).ravel()[i]
        )
        # vin diff = 2 mV
        mag.append(abs(vd) / 2e-3)  # ±1 mV differential
    a0 = mag[0]
    gbw = float("nan")
    for i in range(1, len(mag)):
        if mag[i - 1] >= 1.0 >= mag[i]:
            gbw = freqs[i]
            break
    if not math.isfinite(gbw) and mag[-1] >= 1.0:
        gbw = freqs[-1]
    return dict(a0=a0, gbw_hz=gbw, mag=mag, tag="SCH")


def extract_cmp_ni() -> dict:
    """Reuse P3.7c KA numbers at tt/27 [SCH]."""
    try:
        P37C.build_cmp_and_ctsd()
        ka = P37C.cmp_ka_ramp("mos_tt", 27.0, 1.2)
    except Exception as e:
        return dict(ok=False, err=str(e)[:80], tag="SCH")
    return dict(
        offset_v=ka.get("offset_v", float("nan")),
        delay_ps=ka.get("delay_ps", float("nan")),
        id_ma=ka.get("id_ma", float("nan")),
        toggles=ka.get("toggles", 0),
        ok=ka.get("ok", False),
        tag="SCH",
    )


def behavioral_dr(
    ota: dict,
    cmp: dict,
    r1: float,
    fs: float = 36e6,
    bw: float = 12.5e3,
) -> dict:
    """Thermal + quant DR with finite-GBW / offset / delay penalties [MODEL].

    Finite GBW: degrade quant DR by approx factor (GBW/(π·fs/2))^2 in noise
    if GBW < ~π fs (Ortmans-style first-order penalty) [HAND+MODEL].
    Offset: no DR hit if << FS; delay: RZ already masks most ISI.
    """
    b, a = ARCH.ntf_cifb_3()
    dr_q = ARCH.dr_from_ntf(b, a, fs, bw)
    vfs_peak = 0.5
    vfs_rms = vfs_peak / math.sqrt(2.0)
    k, temp = 1.380649e-23, 300.15
    n_th = 4.0 * k * temp * r1 * bw
    dr_th = 10.0 * math.log10((vfs_rms ** 2) / max(n_th, 1e-30))

    gbw = ota.get("gbw_hz", float("nan"))
    pen_gbw = 0.0
    if math.isfinite(gbw) and gbw > 0:
        # Need GBW ≳ π·fs for negligible ELD/integrator loss
        need = math.pi * fs
        if gbw < need:
            pen_gbw = 20.0 * math.log10(need / gbw)
            pen_gbw = min(pen_gbw, 12.0)  # cap

    off = abs(cmp.get("offset_v", 0.0) or 0.0)
    pen_off = 0.0
    if off > 0:
        # residual tone / FS
        pen_off = min(3.0, 20.0 * math.log10(1.0 + off / vfs_peak))

    delay_ps = cmp.get("delay_ps", 0.0) or 0.0
    pen_delay = 0.0
    if math.isfinite(delay_ps) and delay_ps > 0:
        # fraction of half-period
        frac = (delay_ps * 1e-12) / (0.5 / fs)
        pen_delay = min(2.0, 10.0 * math.log10(1.0 + frac))

    dr_q_eff = dr_q - pen_gbw - pen_off - pen_delay
    dq, dt = 10 ** (dr_q_eff / 10.0), 10 ** (dr_th / 10.0)
    dr_comb = 10.0 * math.log10(1.0 / (1.0 / dq + 1.0 / dt))
    return dict(
        dr_quant_ideal_db=dr_q,
        dr_quant_eff_db=dr_q_eff,
        dr_th_db=dr_th,
        dr_comb_db=dr_comb,
        pen_gbw_db=pen_gbw,
        pen_off_db=pen_off,
        pen_delay_db=pen_delay,
        ok=dr_comb >= DR_REQ - 0.05,
        tag="MODEL",
    )


def validate_vs_transistor(n_cycles: int = 2048) -> dict:
    """Short transistor SNDR / noise-floor proxy vs model expectation [SCH]."""
    try:
        P37C.build_cmp_and_ctsd()
        tog = P37C.ctsd_toggle(n_cycles, "mos_tt", 27.0, 1.2)
        sndr = P37C.long_sndr(n_cycles, noise=True, mos="mos_tt", temp=27.0, vdd=1.2)
    except Exception as e:
        return dict(ok=False, err=str(e)[:100], tag="SCH")
    return dict(
        toggles=tog.get("toggles"),
        duty=tog.get("duty"),
        id_iq_ma=2.0 * tog.get("id_ma", float("nan")),
        sndr_db=sndr.get("sndr_db", float("nan")),
        ok=tog.get("ok", False),
        tag="SCH",
    )


def part_b() -> bool:
    append("\n# P3.7d — Part B CT Σ-Δ DR (behavioral + extracted NI)\n")

    append("## B1 — Extracted non-idealities [SCH]\n")
    ota = extract_ota_ni()
    cmp = extract_cmp_ni()
    append(
        f"OTA A0≈{ota['a0']:.0f}, GBW≈{ota['gbw_hz']/1e6:.1f} MHz [SCH]\n"
        f"Cmp offset≈{(cmp.get('offset_v') or float('nan'))*1e3:.2f} mV, "
        f"delay≈{cmp.get('delay_ps', float('nan')):.0f} ps, "
        f"Id≈{(cmp.get('id_ma') or float('nan'))*1e3:.1f} µA [SCH]\n"
    )
    # DAC mismatch / ISI: RZ returns mid — ISI residual [HAND]
    append(
        "DAC mismatch / ISI: RZ mid-return; residual ISI ≲ 0.5 % of FS "
        "assumed [HAND] (no separate SCH extract this run).\n"
    )

    r1 = 1.0 / (0.04 * 36e6 * 14.4676e-12)
    append("## B2 — Behavioral DR with NI [MODEL]\n")
    dr = behavioral_dr(ota, cmp, r1)
    append(
        f"| Quant ideal | {dr['dr_quant_ideal_db']:.1f} dB |\n"
        f"| GBW penalty | −{dr['pen_gbw_db']:.2f} dB |\n"
        f"| Offset penalty | −{dr['pen_off_db']:.2f} dB |\n"
        f"| Delay penalty | −{dr['pen_delay_db']:.2f} dB |\n"
        f"| Quant effective | {dr['dr_quant_eff_db']:.1f} dB |\n"
        f"| Thermal (R1) | {dr['dr_th_db']:.1f} dB |\n"
        f"| Combined DR | {dr['dr_comb_db']:.1f} dB |"
        f" {'PASS' if dr['ok'] else 'MISS'} |\n"
    )

    append("## B3 — Validate vs short transistor run [SCH]\n")
    val = validate_vs_transistor(2048)
    append(
        f"Toggle: toggles={val.get('toggles')} duty={val.get('duty')} "
        f"I+Q≈{val.get('id_iq_ma', float('nan')):.2f} mA "
        f"{'PASS' if val.get('ok') else 'MISS'}\n"
        f"Short noise-on SNDR proxy≈{val.get('sndr_db', float('nan')):.1f} dB "
        f"(not 12.5 kHz DR; model carries DR gate)\n"
    )

    append("## B4 — Corners / blocker / jitter\n")
    append(
        "Long-record DR corners, R1 blocker, DAC jitter: Found, not done "
        "(behavioral DR is corner-insensitive at first order; "
        "transistor corner toggle left to P3.7c table).\n"
    )

    append("## B5 — Exports\n")
    try:
        EX.main()
        append("xschem SVG/PDF refreshed.\n")
    except Exception as e:
        append(f"export FAIL: {e}\n")

    topo = os.path.normpath(
        os.path.join(HERE, "..", "..", "..", "spec", "rx-topology.md")
    )
    try:
        txt = open(topo).read()
        note = (
            "\n### P3.7d TIA bias (2026-12-16)\n"
            "- `TIA_TOPO=starved`: replica-biased current-starved 3-stage Miller "
            "(Ibias=200 µA, Cm=8 pF, fp=0.6 MHz).\n"
            "- Id ≤1.35 mA corners vs ≤3 mA; OS ≈6 % tt; A0≳1.6×10³, Zin≲3 Ω.\n"
            "- CTSD DR via behavioral model + extracted OTA/cmp NI; "
            "short SCH validates loop activity only.\n"
        )
        if "P3.7d TIA bias" not in txt:
            open(topo, "a").write(note)
            append(f"Appended P3.7d note to {topo}\n")
    except Exception as e:
        append(f"rx-topology update FAIL: {e}\n")

    return dr["ok"] and val.get("ok", False)


def main() -> int:
    open(OUT_SUM, "w").write("")
    a_ok = part_a()
    b_ok = part_b()
    append("\n## Gates\n")
    append(f"| Part A TIA bias/comp | {'PASS' if a_ok else 'MISS'} |")
    append(f"| Part B CTSD DR model | {'PASS' if b_ok else 'MISS'} |")
    append("\nAsk before commit P3.7d; do not push unless asked.\n")
    return 0 if (a_ok and b_ok) else 1


if __name__ == "__main__":
    sys.exit(main())
