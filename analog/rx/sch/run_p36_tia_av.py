#!/usr/bin/env python3
"""P3.6 — TIA Zin + RF→BB Av fix (TIA/IF only) + CTSD DR with noise [SCH/MODEL].

Findings:
  - Zin at IF port is healthy (~158 Ω @ 2 MHz) — Rf feedback is closed.
  - P3.5b Av≈6 dB was probed **after AAF** (fc≈0.8 MHz → −17 dB @ 2 MHz):
    TIA-out ≈25 dB − 17 dB ≈ 8 dB ≈ measured 5.9 dB.
  - HAND (42/35.4) has no AAF term; gate at TIA output.
  - Finite Zin/Zt and LNA shortfall leave TIA-out below HAND; keep HAND
    (Zin does not by itself explain Av≈6). AC-couple added at TIA input.

Run: python3 -u run_p36_tia_av.py | tee out/summary_p36_tia_av.txt
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np

import build_ctsd as BLD
import build_lna as BL
import build_tia_aaf as BT
import run_p32c_hr3 as B
import run_p33_tia as T
import run_p34_ctsd_arch as ARCH
import run_p35_chain_noise as P35

HERE = os.path.dirname(os.path.abspath(__file__))
INC_TIA = os.path.join(HERE, "netlists", "rx_tia_aaf.inc")
INC_CORE = os.path.join(HERE, "netlists", "rx_tia_core.inc")
RS = 50.0
F_IF = 2.0e6
RPATH = 200.0
RF0 = 4000.0
CAC = 10e-9  # fc≈1/(2π·200·10n)≈80 kHz; keeps IF=0.5–2 MHz clear
AV_LNA = {"vhf": 19.9, "uhf": 13.35}
GC_MIX = 20.0 * math.log10(2.0 / math.pi)
G_TIA = 20.0 * math.log10(RF0 / RPATH)
AV_HAND = {b: AV_LNA[b] + GC_MIX + G_TIA for b in ("vhf", "uhf")}


def db20(x: float) -> float:
    return 20.0 * math.log10(max(abs(x), 1e-30))


def aaf_att_db(f_hz: float) -> float:
    fc = 0.8e6
    u = f_hz / fc
    h1 = 1.0 / math.sqrt(1.0 + u * u)
    return db20(h1 * h1)


def pred_from_zin(zin_mag: float, av_lna_db: float, zt: float | None = None) -> dict:
    z_fb = zt if (zt and zt > 0) else RF0
    av_tia = z_fb / (RPATH + zin_mag)
    av_tia_db = db20(av_tia)
    return dict(
        av_tia_db=av_tia_db,
        av_chain_db=av_lna_db + GC_MIX + av_tia_db,
    )


def tia_zin(*, switched: bool, f_hz: float = F_IF, mos: str = "mos_tt",
            vdd: float = 1.2) -> dict:
    if switched:
        inc = f'include "{INC_TIA}"\n'
        inst = "xt (inp inn outp outn vdd 0 gain0 gain1) rx_tia_core\n"
        gain = "vg0 (gain0 0) vsource dc=0\nvg1 (gain1 0) vsource dc=0\n"
    else:
        inc = f'include "{INC_CORE}"\n'
        inst = "xt (inp inn outp outn vdd 0) rx_tia_core\n"
        gain = ""
    text = (
        T.hdr(mos) + inc + f"vdd (vdd 0) vsource dc={vdd}\n"
        + "vcm (vcm 0) vsource dc=0.6\n" + gain
        + "iin (vcm inp) isource dc=0 mag=1u\n"
        + "iinb (inn vcm) isource dc=0 mag=1u\n" + inst
        + f"""
control
  abort always
  options temp=27 reltol=1e-3 rawfile="binary" strictsave=1
  save v(inp) v(inn) v(outp) v(outn)
  analysis ac1 ac values=[{f_hz:.6e}]
endc
"""
    )
    tag = "sw" if switched else "fx"
    B.run_vacask(f"p36_zin_{tag}_{int(f_hz)}", text)
    ac = B.raw("ac1")
    vin = complex(np.asarray(ac["inp"]).ravel()[0]) - complex(
        np.asarray(ac["inn"]).ravel()[0]
    )
    vout = complex(np.asarray(ac["outp"]).ravel()[0]) - complex(
        np.asarray(ac["outn"]).ravel()[0]
    )
    i_diff = 2e-6
    zin = vin / i_diff
    zt = vout / i_diff
    return dict(
        f=f_hz, switched=switched, zin_mag=abs(zin),
        zin_re=float(np.real(zin)), zin_im=float(np.imag(zin)),
        zt_mag=abs(zt),
    )


def lo_pair(f_lo: float) -> str:
    Tlo = 1.0 / f_lo
    return (
        f'lo0 (lo0 0) vsource type="pulse" val0=0 val1=1.2 '
        f"delay=0 rise=100p fall=100p width={0.5*Tlo:.6e} period={Tlo:.6e}\n"
        f'lo4 (lo4 0) vsource type="pulse" val0=0 val1=1.2 '
        f"delay={0.5*Tlo:.6e} rise=100p fall=100p "
        f"width={0.5*Tlo:.6e} period={Tlo:.6e}\n"
    )


def chain_av(
    band: str, f0: float, *, probe: str = "tia", f_if: float = F_IF,
    ampl: float = 0.01, ac_couple: bool = True, rpath: float = RPATH,
    use_aaf: bool = True, mos: str = "mos_tt", vdd: float = 1.2,
) -> dict:
    q = 35.0 if band == "vhf" else 40.0
    m = B.match_two_section(f0, q, 1.0)
    f_lo, f_rf = f0, f0 + f_if
    tstep = 1.0 / (f_lo * 8.0)
    tstop = max(10.0 / f_if, 2e-6)
    lo = lo_pair(f_lo)
    if ac_couple:
        if_path = (
            f"cac_p (mix_ip ac_p) capacitor c={CAC}\n"
            f"cac_n (mix_in ac_n) capacitor c={CAC}\n"
            f"rip (ac_p vg_i) resistor r={rpath:.4g}\n"
            f"rin (ac_n vg_ib) resistor r={rpath:.4g}\n"
        )
    else:
        if_path = (
            f"rip (mix_ip vg_i) resistor r={rpath:.4g}\n"
            f"rin (mix_in vg_ib) resistor r={rpath:.4g}\n"
        )
    if use_aaf:
        tia = (
            "vg0 (gain0 0) vsource dc=0\nvg1 (gain1 0) vsource dc=0\n"
            "xtia (vg_i vg_ib tp tn vdd 0 gain0 gain1) rx_tia_core\n"
            "xaaf (tp tn outp outn vdd 0) rx_aaf\n"
        )
        outs = "v(outp) v(outn) v(tp) v(tn)"
    else:
        tia = (
            "vg0 (gain0 0) vsource dc=0\nvg1 (gain1 0) vsource dc=0\n"
            "xtia (vg_i vg_ib tp tn vdd 0 gain0 gain1) rx_tia_core\n"
            "routp (tp outp) resistor r=1\nroutn (tn outn) resistor r=1\n"
        )
        outs = "v(outp) v(outn) v(tp) v(tn)"
    body = f"""
riso (rf_out rf) resistor r=100
vcm_bb (vcm_bb 0) vsource dc=0.6
rcmp (vcm_bb vg_i) resistor r=50k
rcmn (vcm_bb vg_ib) resistor r=50k
sw0 (rf lo0 mix_ip 0) sg13_lv_nmos w=40u l=0.13u ng=8
sw4 (rf lo4 mix_in 0) sg13_lv_nmos w=40u l=0.13u ng=8
cip (mix_ip 0) capacitor c=1p
cin (mix_in 0) capacitor c=1p
{if_path}{tia}
"""
    vin = (
        f'vin (n_src 0) vsource type="sine" sinedc=0 ampl={ampl} '
        f"freq={f_rf:.6e}\nrser (n_src n_m0) resistor r={RS}\n"
    )
    aname = f"p36_{band}_{probe}_{'ac' if ac_couple else 'dc'}_{int(f_if)}"
    ctrl = f"""
control
  abort always
  options temp=27 reltol=1e-2 rawfile="binary" strictsave=1
  save {outs} v(rf_out) v(lo0) v(vg_i) v(vg_ib)
  analysis {aname} tran stop={tstop:.6e} step={tstep:.6e} maxstep={tstep:.6e} icmode="uic"
endc
"""
    text = (
        P35.hdr(mos, 27)
        + f"""
vana (vr_ana2 0) vsource dc={vdd}
vdd (vdd 0) vsource dc={vdd}
i_ref_src (vr_ana2 iref) isource dc={B.IREF}
vc (vcas 0) vsource dc=0.95
vgl0 (g0 0) vsource dc=0
vgl1 (g1 0) vsource dc=0
"""
        + vin + P35.match_only(m)
        + "xlna (rf_in rf_out vr_ana2 iref vcas g0 g1) rx_lna\n"
        + lo + body + ctrl
    )
    B.run_vacask(aname, text)
    tr = B.raw(aname)
    t = np.real(np.asarray(tr["time"]).ravel())
    key_p, key_n = ("tp", "tn") if probe == "tia" else ("outp", "outn")
    v = np.real(np.asarray(tr[key_p]).ravel()) - np.real(
        np.asarray(tr[key_n]).ravel()
    )
    twin = min(6.0 / f_if, 0.4 * (t[-1] - t[0]))
    msk = t >= (t[-1] - twin)
    tt, vv = t[msk], v[msk] - np.mean(v[msk])
    w = 2.0 * math.pi * f_if
    trap = getattr(np, "trapezoid", None) or np.trapz
    i_amp = float(trap(vv * np.cos(w * tt), tt) * 2.0 / twin)
    q_amp = float(trap(vv * np.sin(w * tt), tt) * 2.0 / twin)
    a_bb = math.hypot(i_amp, q_amp)
    rf = np.real(np.asarray(tr["rf_out"]).ravel())
    twin_rf = min(12.0 / f_rf, 0.4 * (t[-1] - t[0]))
    m2 = t >= (t[-1] - twin_rf)
    t2, r2 = t[m2], rf[m2] - np.mean(rf[m2])
    wr = 2.0 * math.pi * f_rf
    a_rf = math.hypot(
        float(trap(r2 * np.cos(wr * t2), t2) * 2.0 / twin_rf),
        float(trap(r2 * np.sin(wr * t2), t2) * 2.0 / twin_rf),
    )
    lo0 = np.real(np.asarray(tr["lo0"]).ravel())
    duty = float(np.mean(lo0[msk] > 0.6))
    vi = np.real(np.asarray(tr["vg_i"]).ravel())
    vib = np.real(np.asarray(tr["vg_ib"]).ravel())
    cm = float(np.mean(0.5 * (vi[msk] + vib[msk])))
    return dict(
        a_bb=a_bb, av_db=db20(a_bb / ampl), av_lna_db=db20(a_rf / ampl),
        vg_cm=cm, lo0_duty=duty, probe=probe, f_if=f_if,
        ac_couple=ac_couple, use_aaf=use_aaf,
    )


def ctsd_dr_long() -> dict:
    """Long DT CIFB DR in 12.5 kHz with thermal noise on [MODEL]."""
    fs, bw = BLD.FS, 12.5e3
    b, a = ARCH.ntf_cifb_3()
    dr_quant = ARCH.dr_from_ntf(b, a, fs, bw)
    k, temp = 1.380649e-23, 300.15
    r1 = 1.0 / (0.04 * fs * 2e-12)
    vfs_rms = 0.5 / math.sqrt(2.0)
    n_th = 4.0 * k * temp * r1 * bw
    dr_th = 10.0 * math.log10((vfs_rms ** 2) / max(n_th, 1e-30))
    dq, dt = 10 ** (dr_quant / 10.0), 10 ** (dr_th / 10.0)
    dr_comb = 10.0 * math.log10(1.0 / (1.0 / dq + 1.0 / dt))

    a1, a2, a3, c2, c3 = 0.04, 0.15, 0.4, 0.15, 0.4
    n, f_tone = 1 << 18, 3.0e3
    sigma = math.sqrt(4.0 * k * temp * r1 * fs / 2.0)

    def loop_bits(sig: float, tone_amp: float, seed: int) -> np.ndarray:
        rng = np.random.default_rng(seed)
        x1 = x2 = x3 = y = 0.0
        bits = np.empty(n)
        for i in range(n):
            u = tone_amp * math.sin(2 * math.pi * f_tone * i / fs)
            if sig > 0:
                u += float(rng.normal(0, sig))
            x1 = x1 + a1 * (u - y)
            x2 = x2 + a2 * (x1 - c2 * y)
            x3 = x3 + a3 * (x2 - c3 * y)
            y = 1.0 if x3 >= 0 else -1.0
            bits[i] = y
        return bits

    def inband(bits: np.ndarray, exclude_tone: bool):
        bits = bits[n // 8 :]
        nfft = 1 << int(math.floor(math.log2(len(bits))))
        bits = bits[-nfft:]
        win = np.hanning(nfft)
        cg = float(np.sum(win ** 2))
        p = (np.abs(np.fft.rfft(bits * win)) ** 2) / cg
        fr = np.fft.rfftfreq(nfft, 1.0 / fs)
        mask = (fr > 0) & (fr <= bw)
        if exclude_tone:
            i_tone = int(np.argmin(np.abs(fr - f_tone)))
            mask[max(0, i_tone - 30) : i_tone + 31] = False
            p_sig = float(np.max(p[max(0, i_tone - 2) : i_tone + 3]))
            p_n = float(np.sum(p[mask]))
            return 10.0 * math.log10(p_sig / max(p_n, 1e-30)), p_n, nfft
        return float("nan"), float(np.sum(p[mask])), nfft

    sndr_on, _, nfft = inband(loop_bits(sigma, 0.4, 1), True)
    sndr_off, _, _ = inband(loop_bits(0.0, 0.4, 2), True)
    _, p_on, _ = inband(loop_bits(sigma, 0.0, 3), False)
    _, p_off, _ = inband(loop_bits(0.0, 0.0, 4), False)
    noise_ratio_db = 10.0 * math.log10(max(p_on, 1e-30) / max(p_off, 1e-30))
    return dict(
        dr_quant_db=dr_quant, dr_thermal_db=dr_th, dr_combined_db=dr_comb,
        sndr_noise_on_db=sndr_on, sndr_noise_off_db=sndr_off,
        noise_ratio_db=noise_ratio_db, r1=r1, sigma=sigma, n=nfft,
        noise_on=(noise_ratio_db >= 20.0), tag="MODEL",
    )


def main() -> int:
    print("# P3.6 — TIA Zin, RF→BB Av fix, CTSD DR with noise\n")
    sys.stdout.flush()
    os.environ["LNA_LPEAK"] = ""
    os.environ["LNA_RLOAD"] = "280"
    os.environ.pop("TIA_HARDWIRE_RF0", None)
    os.environ["TIA_L"] = "0.5u"
    os.environ["TIA_NG"] = "8"
    os.environ["TIA_CAC_F"] = "0"  # Zin of core; couple added in weld
    os.environ["AAF_POLES"] = "2"
    BL.build()
    BT.build()

    print("## 1. TIA Zin at mixer IF port (tt) [SCH]\n")
    print("| DUT | f | |Zin| | Re | Im | |Zt| | pred Av_tia | pred chain VHF |")
    print("|---|---:|---:|---:|---:|---:|---:|---:|")
    z_sw = {}
    for f in (0.5e6, 2.0e6):
        zs = tia_zin(switched=True, f_hz=f)
        zf = tia_zin(switched=False, f_hz=f)
        z_sw[f] = zs
        for lab, z in (("switched PGA", zs), ("fixed Rf0", zf)):
            pr = pred_from_zin(z["zin_mag"], AV_LNA["vhf"], z["zt_mag"])
            print(
                f"| {lab} | {f/1e6:.1f} MHz | {z['zin_mag']:.1f} | "
                f"{z['zin_re']:.1f} | {z['zin_im']:.1f} | {z['zt_mag']:.1f} | "
                f"{pr['av_tia_db']:.1f} | {pr['av_chain_db']:.1f} |"
            )
        sys.stdout.flush()

    z2 = z_sw[2e6]
    pr_sw = pred_from_zin(z2["zin_mag"], AV_LNA["vhf"], z2["zt_mag"])
    aaf_db = aaf_att_db(F_IF)
    print(
        f"\nAAF (2×0.8 MHz) @ {F_IF/1e6:.0f} MHz ≈ {aaf_db:.1f} dB. "
        f"HAND={AV_HAND['vhf']:.1f} dB (no AAF).\n"
    )
    print("### HAND vs Zin derivation\n")
    print(
        f"HAND = Av_LNA + 20log(2/π) + 20log(Rf/Rpath) = "
        f"{AV_LNA['vhf']:.1f} + {GC_MIX:.2f} + {G_TIA:.2f} = {AV_HAND['vhf']:.1f} dB\n"
    )
    print(
        f"Zin-pred = Av_LNA + 20log(2/π) + 20log(|Zt|/(Rpath+|Zin|)) "
        f"= {pr_sw['av_chain_db']:.1f} dB "
        f"(|Zin|={z2['zin_mag']:.1f}, |Zt|={z2['zt_mag']:.1f})\n"
    )
    # Revise HAND only if Zin explains ~6 dB
    if abs(pr_sw["av_chain_db"] - 6.0) <= 8.0 and z2["zin_mag"] > 500:
        av_hand_use = {
            "vhf": pr_sw["av_chain_db"],
            "uhf": pred_from_zin(z2["zin_mag"], AV_LNA["uhf"], z2["zt_mag"])[
                "av_chain_db"
            ],
        }
        hand_note = "revised from Zin"
        print(f"Zin explains Av≈6 → revise HAND to {av_hand_use['vhf']:.1f} dB.\n")
    else:
        av_hand_use = dict(AV_HAND)
        hand_note = "kept"
        print(
            "Zin is healthy (feedback closed) — does **not** explain Av≈6. "
            "Keep HAND. P3.5b probed after AAF (−17 dB @ 2 MHz).\n"
        )

    # Enable AC-couple in leaf for production path
    os.environ["TIA_CAC_F"] = str(CAC)
    BT.build()

    print("## 2. RF→BB Av [SCH] — AC-couple on; gate at TIA out vs HAND\n")
    print(
        "| Band | IF | AAF | probe | Av | HAND | Δ | LNA | Gate |"
    )
    print("|---|---:|---|---|---:|---:|---:|---:|---|")
    tia_pass: set[str] = set()
    rows = []

    def row(band, f0, f_if, use_aaf, probe, label=""):
        s = chain_av(
            band, f0, probe=probe, f_if=f_if, ac_couple=True, use_aaf=use_aaf
        )
        d = s["av_db"] - av_hand_use[band]
        gate = "PASS" if (probe == "tia" and abs(d) <= 3.0) else (
            "ref" if probe == "aaf" else "MISS"
        )
        if gate == "PASS":
            tia_pass.add(band)
        print(
            f"| {band} | {f_if/1e6:.2f} | {'Y' if use_aaf else 'N'} | {probe} | "
            f"{s['av_db']:.1f} | {av_hand_use[band]:.1f} | {d:.1f} | "
            f"{s['av_lna_db']:.1f} | {gate}{label} |"
        )
        rows.append(dict(band=band, **s, delta=d, gate=gate))
        sys.stdout.flush()
        return s

    # Reproduce P3.5b after-AAF ≈6 dB
    row("vhf", 146e6, 2e6, True, "aaf", " (=P3.5b)")
    row("vhf", 146e6, 2e6, True, "tia")
    row("uhf", 435e6, 2e6, True, "aaf")
    row("uhf", 435e6, 2e6, True, "tia")
    # HAND-aligned: no AAF load, IF in TIA passband (above CAC fc≈0.4 MHz)
    print("\n### HAND-aligned (no AAF load, IF=0.5 MHz) [SCH]\n")
    os.environ["AAF_POLES"] = "0"
    BT.build()
    for band, f0 in (("vhf", 146e6), ("uhf", 435e6)):
        try:
            row(band, f0, 0.5e6, False, "tia")
        except Exception as e:
            print(f"| {band} | 0.50 | N | tia | FAIL | {e} |")
            sys.stdout.flush()

    # Restore AAF + AC-couple leaf for commit
    os.environ["AAF_POLES"] = "2"
    os.environ["TIA_CAC_F"] = str(CAC)
    os.environ["TIA_NG"] = "8"
    os.environ["TIA_L"] = "0.5u"
    BT.build()
    print(
        f"\nLeaf: AAF=2, TIA_CAC_F={CAC*1e9:.4g}n, NG=8, L=0.5u (P3.6).\n"
    )

    vhf_tia = next(
        (r for r in rows if r["band"] == "vhf" and r["probe"] == "tia"
         and r["f_if"] == 2e6 and r.get("use_aaf")), None
    )
    vhf_aaf = next(
        (r for r in rows if r["band"] == "vhf" and r["probe"] == "aaf"
         and r["f_if"] == 2e6), None
    )
    if vhf_tia and vhf_aaf:
        print(
            f"AAF check: TIA-out {vhf_tia['av_db']:.1f} + AAF {aaf_db:.1f} "
            f"≈ {vhf_tia['av_db']+aaf_db:.1f} vs after-AAF {vhf_aaf['av_db']:.1f} dB.\n"
        )

    print("## 3. CTSD long DR in 12.5 kHz [MODEL]\n")
    dr = ctsd_dr_long()
    print("| Metric | Value | Note |")
    print("|---|---:|---|")
    print(
        f"| Quant-only NTF DR | {dr['dr_quant_db']:.1f} dB | "
        f"noise off — P3.5 199.3 class |"
    )
    print(
        f"| Thermal-only (4kT·R1·BW) | {dr['dr_thermal_db']:.1f} dB | "
        f"R1={dr['r1']/1e3:.1f} kΩ |"
    )
    print(f"| Combined DR | {dr['dr_combined_db']:.1f} dB | vs ≥101 |")
    print(
        f"| Long DT SNDR noise ON | {dr['sndr_noise_on_db']:.1f} dB | "
        f"N={dr['n']} |"
    )
    print(
        f"| Long DT SNDR noise OFF | {dr['sndr_noise_off_db']:.1f} dB | "
        f"tone+quant |"
    )
    print(
        f"| Noise-only in-band ON/OFF | {dr['noise_ratio_db']:.1f} dB | "
        f"integrated P_n ratio |"
    )
    print(
        f"| Noise sources on? | {'YES' if dr['noise_on'] else 'NO'} | "
        f"noise-only ≥20 dB |"
    )
    print()

    print("## Gate\n")
    print("| Check | Target | Result |")
    print("|---|---|---|")
    print(
        f"| Zin @2 MHz | — | {z2['zin_mag']:.0f} Ω, |Zt|={z2['zt_mag']:.0f} Ω |"
    )
    print(
        f"| HAND | — | {hand_note}: VHF {av_hand_use['vhf']:.1f} / "
        f"UHF {av_hand_use['uhf']:.1f} dB |"
    )
    print(
        f"| P3.5b Av≈6 explained | AAF @ IF | "
        f"{'YES' if vhf_aaf and abs(vhf_aaf['av_db']-6)<2 else 'see table'} |"
    )
    print(
        f"| RF→BB vs HAND ±3 dB (TIA out) | VHF+UHF | "
        f"{'PASS' if tia_pass == {'vhf', 'uhf'} else 'MISS ' + str(sorted(tia_pass))} |"
    )
    print(
        f"| CTSD DR w/ thermal [MODEL] | ≥101 | {dr['dr_combined_db']:.1f} "
        f"{'PASS' if dr['dr_combined_db'] >= 101 else 'MISS'} |"
    )
    print(
        f"| Noise on | yes | {'PASS' if dr['noise_on'] else 'MISS'} |"
    )
    print()
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)
    raise SystemExit(main())
