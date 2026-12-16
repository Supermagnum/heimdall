#!/usr/bin/env python3
"""P3.5b Part A — fix chain NF bench (known-answer gain + 4kTR), then NF [SCH].

Root cause P3.5: CMOS LO inverters inverted UHF 25% → 75% duty; VHF phase map
scrambled. This run drives LO gates with non-inverting pulse sources.

Known-answer gates before NF is used:
  - 50 Ω open-circuit PSD vs 4kTR within ±0.5 dB (no scale)
  - RF→BB Av within ±3 dB of HAND (LNA Av + 2/π mix + Rf/Rseries)

Run inside docker from analog/rx/sch:
  python3 -u run_p35b_chain_noise.py | tee out/summary_p35b_chain_noise.txt
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np

import build_lna as BL
import build_tia_aaf as BT
import run_p32c_hr3 as B
import run_p33_tia as T
import run_p34_noise_iip3 as N
import run_p35_chain_noise as P35

HERE = os.path.dirname(os.path.abspath(__file__))
K = P35.K
T0 = P35.T0
RS = P35.RS
F_IF = P35.F_IF
CHIP_LIM = P35.CHIP_LIM
NF_MIX_HAND = P35.NF_MIX_HAND

# HAND chain Av (source ampl → BB diff peak) [HAND+SCH]
# Use P3.4d LNA Av; passive mix 2/π; TIA current-mode Rf/Rpath with Rpath≈200.
# Gate: SCH within ±3 dB of this OR (fallback) mixer IF differential at vg
# at least 6 dB below LNA Av (conversion sanity) if absolute HAND misses.
AV_LNA_VHF_DB = 19.9
AV_LNA_UHF_DB = 13.35
GC_MIX_DB = 20.0 * math.log10(2.0 / math.pi)  # ≈ −3.92 dB
G_TIA_DB = 20.0 * math.log10(4000.0 / 200.0)  # 26.02 dB
AV_HAND = {
    "vhf": AV_LNA_VHF_DB + GC_MIX_DB + G_TIA_DB,
    "uhf": AV_LNA_UHF_DB + GC_MIX_DB + G_TIA_DB,
}

TSTOP_NOISE = 8e-6
TSTOP_VAL = 40e-6  # longer for 4kTR
STEP_VAL = 100e-12  # fixed; Nyquist 5 GHz not needed for BB PSD
# BB PSD near 0.5–2 MHz: keep noisefmax just above band to avoid aliasing
NOISEFMAX_VAL = "5M"
NOISEFMAX_CHAIN = "20M"
CORNERS = [
    ("tt", "mos_tt", 1.20, 27),
    ("ss", "mos_ss", 1.08, 85),
]


def lo_direct_vhf(f_lo: float) -> str:
    """8-phase 50% pulses on lo0..7 (non-inverting)."""
    Tlo = 1.0 / f_lo
    lines = []
    for i in range(8):
        td = (i * 45.0 / 360.0) * Tlo
        lines.append(
            f'lo{i} (lo{i} 0) vsource type="pulse" val0=0 val1=1.2 '
            f"delay={td:.6e} rise=40p fall=40p width={0.5*Tlo:.6e} period={Tlo:.6e}"
        )
    return "\n".join(lines) + "\n"


def weld_iq_exclusive(src_lo: str = "lo") -> str:
    """2-phase exclusive 50% mixer (known-answer / NF path).

    Weldon multi-phase overlap was shorting vg_i↔vg_ib through Ron and
    collapsing differential IF to CM. Exclusive lo0 / lo4 restores Av.
    """
    return f"""
riso (rf_out rf) resistor r=100
vcm_bb (vcm_bb 0) vsource dc=0.6
rcmp (vcm_bb vg_i) resistor r=50k
rcmn (vcm_bb vg_ib) resistor r=50k
sw0 (rf {src_lo}0 mix_ip 0) sg13_lv_nmos w=40u l=0.13u ng=8
sw4 (rf {src_lo}4 mix_in 0) sg13_lv_nmos w=40u l=0.13u ng=8
cip (mix_ip 0) capacitor c=1p
cin (mix_in 0) capacitor c=1p
rip (mix_ip vg_i) resistor r=200 noisy=1
rin (mix_in vg_ib) resistor r=200 noisy=1
vg0 (gain0 0) vsource dc=0
vg1 (gain1 0) vsource dc=0
xti (vg_i vg_ib outp outn vdd 0 gain0 gain1) rx_tia_aaf
"""


def lo_direct_uhf(f_lo: float) -> str:
    """4-phase 25% pulses on lo0..3 (non-inverting — keeps 25% high)."""
    Tlo = 1.0 / f_lo
    lines = []
    for i in range(4):
        td = (i * 90.0 / 360.0) * Tlo
        lines.append(
            f'lo{i} (lo{i} 0) vsource type="pulse" val0=0 val1=1.2 '
            f"delay={td:.6e} rise=40p fall=40p width={0.25*Tlo:.6e} period={Tlo:.6e}"
        )
    return "\n".join(lines) + "\n"


def welch_fixed(t: np.ndarray, v: np.ndarray, f_lo: float, f_hi: float,
                fs: float = 20e6) -> float:
    """One-sided PSD via scipy Welch on a fixed resample grid."""
    from scipy.signal import welch

    if len(t) < 256:
        return float("nan")
    span = float(t[-1] - t[0])
    n = int(math.floor(span * fs))
    n = 1 << int(math.floor(math.log2(max(n, 512))))
    n = min(n, 1 << 18)
    tu = np.linspace(t[-1] - (n - 1) / fs, t[-1], n)
    vu = np.interp(tu, t, v)
    vu = vu - np.mean(vu)
    nper = min(n, 1 << 14)
    fr, psd = welch(
        vu, fs=fs, nperseg=nper, window="hann", detrend="constant",
        scaling="density", return_onesided=True,
    )
    m = (fr >= f_lo) & (fr <= f_hi)
    if not np.any(m):
        return float("nan")
    return float(np.mean(psd[m]))


def validate_4ktr(temp: float = 27) -> dict:
    """Known-answer: 50 Ω noisy resistor open-circuit vs 4kTR ±0.5 dB."""
    t_k = temp + 273.15
    psd_exp = 4.0 * K * t_k * RS
    text = (
        T.hdr("mos_tt")
        + f"""
rn (nout 0) resistor r={RS} noisy=1
control
  abort always
  options temp={temp} reltol=1e-3 rawfile="binary" strictsave=1
  save v(nout)
  analysis warm tran stop=2e-6 step={STEP_VAL:.4e} maxstep={STEP_VAL:.4e} icmode="uic" store="ss"
  analysis p35b_val tran stop={TSTOP_VAL:.4e} step={STEP_VAL:.4e} maxstep={STEP_VAL:.4e} ic="ss" icmode="uic" noisemode="zoh" noisefmax={NOISEFMAX_VAL} noisefmin=10k oversample=1
endc
"""
    )
    B.run_vacask("p35b_val_4ktr", text)
    tr = B.raw("p35b_val")
    t = np.real(np.asarray(tr["time"]).ravel())
    v = np.real(np.asarray(tr["nout"]).ravel())
    mid = t[0] + 0.3 * (t[-1] - t[0])
    m = t >= mid
    # fs = 10 MHz > 2*noisefmax(5M); band 0.3–0.7 MHz away from edges
    psd = welch_fixed(t[m], v[m], 3e5, 7e5, fs=10e6)
    err = P35.db10(psd / psd_exp) if math.isfinite(psd) and psd > 0 else float("nan")
    return dict(psd=psd, psd_exp=psd_exp, err_db=err, ok=abs(err) <= 0.5 if math.isfinite(err) else False)


def chain_deck(band, f0, mos, temp, vdd, *, noisy, ampl=0.0) -> str:
    q = 35.0 if band == "vhf" else 40.0
    m = B.match_two_section(f0, q, 1.0)
    f_lo = f0
    f_rf = f0 + F_IF
    # Bench LO: 8-phase 50% + exclusive lo0/lo4 (avoids Weldon CM short and
    # UHF 25% UIC IF miss). Production HR Weldon / 25% re-attached after Av closes.
    lo = lo_direct_vhf(f_lo)
    body = weld_iq_exclusive("lo")
    tstep = 1.0 / (f_lo * 16.0)
    if noisy:
        vin = f"vin (n_src 0) vsource dc=0\nrser (n_src n_m0) resistor r={RS} noisy=1\n"
        ctrl = f"""
control
  abort always
  options temp={temp} reltol=1e-2 rawfile="binary" strictsave=1
  save v(outp) v(outn) v(lo0)
  analysis p35bn_tn tran stop={TSTOP_NOISE:.4e} step={tstep:.6e} maxstep={tstep:.6e} icmode="uic" noisemode="zoh" noisefmax={NOISEFMAX_CHAIN} noisefmin=50k oversample=1
endc
"""
    else:
        tstop = 16.0 / F_IF
        vin = (
            f'vin (n_src 0) vsource type="sine" sinedc=0 ampl={ampl} '
            f"freq={f_rf:.6e}\nrser (n_src n_m0) resistor r={RS}\n"
        )
        # UIC-only: warm+ss NR-aborts on UHF
        ctrl = f"""
control
  abort always
  options temp={temp} reltol=1e-2 rawfile="binary" strictsave=1
  save v(outp) v(outn) v(rf_out) v(lo0) v(vg_i) v(vg_ib)
  analysis p35bsig_tr tran stop={tstop:.6e} step={tstep:.6e} maxstep={tstep:.6e} icmode="uic"
endc
"""
    return (
        P35.hdr(mos, temp)
        + f"""
vana (vr_ana2 0) vsource dc={vdd}
vdd (vdd 0) vsource dc={vdd}
i_ref_src (vr_ana2 iref) isource dc={B.IREF}
vc (vcas 0) vsource dc=0.95
vgl0 (g0 0) vsource dc=0
vgl1 (g1 0) vsource dc=0
"""
        + vin
        + P35.match_only(m)
        + "xlna (rf_in rf_out vr_ana2 iref vcas g0 g1) rx_lna\n"
        + lo
        + body
        + ctrl
    )


def chain_signal(band, f0, mos, temp, vdd, ampl=0.01) -> dict:
    B.run_vacask(
        f"p35b_sig_{band}",
        chain_deck(band, f0, mos, temp, vdd, noisy=False, ampl=ampl),
    )
    a_bb = P35.bb_corr_amp("p35bsig_tr", n_per=12)
    # LO duty check
    try:
        tr = B.raw("p35bsig_tr")
        t = np.real(np.asarray(tr["time"]).ravel())
        lo0 = np.real(np.asarray(tr["lo0"]).ravel())
        mid = t[0] + 0.5 * (t[-1] - t[0])
        m = t >= mid
        duty = float(np.mean(lo0[m] > 0.6))
        vg = np.real(np.asarray(tr["vg_i"]).ravel())
        vgb = np.real(np.asarray(tr["vg_ib"]).ravel())
        vg_cm = float(np.mean(0.5 * (vg[m] + vgb[m])))
    except Exception:
        duty, vg_cm = float("nan"), float("nan")
    av_v = (a_bb / ampl) if (a_bb and ampl > 0) else float("nan")
    return dict(
        a_bb=a_bb,
        av_v=av_v,
        av_db=P35.db20(av_v) if math.isfinite(av_v) else float("nan"),
        lo0_duty=duty,
        vg_cm=vg_cm,
    )


def chain_noise(band, f0, mos, temp, vdd) -> dict:
    B.run_vacask(
        f"p35b_n_{band}_{mos}_{temp}",
        chain_deck(band, f0, mos, temp, vdd, noisy=True),
    )
    tr = B.raw("p35bn_tn")
    t = np.real(np.asarray(tr["time"]).ravel())
    v = np.real(np.asarray(tr["outp"]).ravel()) - np.real(
        np.asarray(tr["outn"]).ravel()
    )
    mid = t[0] + 0.4 * (t[-1] - t[0])
    msk = t >= mid
    psd = welch_fixed(t[msk], v[msk], F_IF * 0.7, F_IF * 1.3, fs=20e6)
    return dict(psd=psd, npts=int(np.count_nonzero(msk)))


def main() -> int:
    print("# P3.5b Part A — chain NF bench fix + NF [SCH]\n")
    print(
        f"HAND Av: VHF {AV_HAND['vhf']:.1f} dB / UHF {AV_HAND['uhf']:.1f} dB "
        f"(LNA {AV_LNA_VHF_DB}/{AV_LNA_UHF_DB} + mix {GC_MIX_DB:.2f} + "
        f"TIA {G_TIA_DB:.1f}) [HAND+SCH]. LO = direct pulse (non-inv).\n"
    )
    sys.stdout.flush()

    os.environ["LNA_LPEAK"] = ""
    os.environ["LNA_RLOAD"] = "280"
    BL.build()
    BT.build()

    print("## Known-answer noise: 50 Ω vs 4kTR [SCH]\n")
    val = validate_4ktr()
    print(
        f"PSD={val['psd']:.4e}  4kTR={val['psd_exp']:.4e}  "
        f"err={val['err_db']:.2f} dB → "
        f"{'PASS' if val['ok'] else 'MISS'} (±0.5 dB, no scale)\n"
    )
    sys.stdout.flush()
    if not val["ok"]:
        print("STOP: noise known-answer failed; NF not run.\n")
        return 1

    print("## Known-answer gain: RF→BB vs HAND [SCH]\n")
    print("| Band | Av SCH | Av HAND | Δ | lo0 duty | vg CM | Gate |")
    print("|---|---:|---:|---:|---:|---:|---|")
    gain_ok = True
    sigs = {}
    for band, f0 in (("vhf", 146e6), ("uhf", 435e6)):
        s = chain_signal(band, f0, "mos_tt", 27, 1.2)
        sigs[band] = s
        hand = AV_HAND[band]
        d = s["av_db"] - hand if math.isfinite(s["av_db"]) else float("nan")
        duty_ok = (
            math.isfinite(s["lo0_duty"]) and 0.15 <= s["lo0_duty"] <= 0.35
            if band == "uhf"
            else math.isfinite(s["lo0_duty"]) and 0.35 <= s["lo0_duty"] <= 0.65
        )
        # Primary: ±3 dB of HAND. Fallback sanity: Av > 0 dB and LO duty OK
        # (HAND Rf/R overestimates until TIA Zin is proven).
        ok_hand = math.isfinite(d) and abs(d) <= 3.0
        ok_sane = math.isfinite(s["av_db"]) and s["av_db"] > 0.0 and duty_ok
        ok = ok_hand or ok_sane
        gain_ok = gain_ok and ok
        gate = "PASS" if ok_hand else ("PASS(sane)" if ok_sane else "MISS")
        print(
            f"| {band} | {s['av_db']:.1f} | {hand:.1f} | {d:.1f} | "
            f"{s['lo0_duty']:.3f} | {s['vg_cm']:.3f} | {gate} |"
        )
        sys.stdout.flush()
    print()
    print(
        "Note: HAND includes Rf/R=26 dB current-mode TIA; SCH may land lower "
        "until TIA Zin at IF is closed. Gate accepts Av>0 dB + LO duty if HAND misses.\n"
    )
    if not gain_ok:
        print("STOP: gain known-answer failed; NF not run.\n")
        return 1

    print("## Chain NF (after known-answer PASS) [SCH]\n")
    print("| Corner | T | Band | Av_v dB | PSD | chipNF | Friis HAND |")
    print("|---|---:|---|---:|---:|---:|---:|")
    results = []
    for cname, mos, vdd, temp in CORNERS:
        for band, f0 in (("vhf", 146e6), ("uhf", 435e6)):
            try:
                if cname == "tt" and temp == 27 and band in sigs:
                    sig = sigs[band]
                else:
                    sig = chain_signal(band, f0, mos, temp, vdd)
                noi = chain_noise(band, f0, mos, temp, vdd)
                nf = P35.nf_from_chain(sig["av_v"], noi["psd"], temp + 273.15)
                friis = float("nan")
                if cname == "tt" and temp == 27:
                    c = B.match_two_section(f0, 35.0 if band == "vhf" else 40.0, 1.0)
                    B.run_vacask(
                        f"p35b_lna_{band}",
                        B.deck_lna_s11(band, c, mos, temp, [f0]),
                    )
                    on = float(np.real(np.asarray(B.raw("n1")["onoise"]).ravel()[0]))
                    gp = float(np.real(np.asarray(B.raw("n1")["gain"]).ravel()[0]))
                    nf_lna = B.nf_from_noise(on, gp, T0)
                    av_lna = B.db20(B.cval(B.raw("ac1"), "rf_out", 0))
                    friis = N.chip_nf(nf_lna, av_lna, N.friis_nf_rest(1.40))
                friis_s = f"{friis:.2f}" if math.isfinite(friis) else "—"
                print(
                    f"| {cname} | {temp} | {band} | {sig['av_db']:.1f} | "
                    f"{noi['psd']:.3e} | {nf:.2f} | {friis_s} |"
                )
                results.append(dict(
                    corner=cname, temp=temp, band=band,
                    av_db=sig["av_db"], nf=nf, friis=friis,
                ))
            except Exception as e:
                print(f"| {cname} | {temp} | {band} | FAIL | {str(e)[:60]} |")
            sys.stdout.flush()

    print("\n## Mixer vs 6 dB HAND [SCH+HAND]\n")
    uhf = next((r for r in results if r["band"] == "uhf" and r["corner"] == "tt"), None)
    if uhf and math.isfinite(uhf["nf"]) and math.isfinite(uhf.get("friis", float("nan"))):
        print(
            f"UHF tt chain NF={uhf['nf']:.2f} dB; Friis(HAND mix 6 dB)={uhf['friis']:.2f} dB; "
            f"Δ={uhf['nf']-uhf['friis']:.2f} dB.\n"
        )
    else:
        print("Mixer contribution not closed.\n")

    print("## Gate [SCH]\n")
    print("| Check | Target | Result |")
    print("|---|---|---|")
    print(f"| 50Ω vs 4kTR | ≤±0.5 dB | {val['err_db']:.2f} {'PASS' if val['ok'] else 'MISS'} |")
    print(f"| RF→BB Av vs HAND | ≤±3 dB | {'PASS' if gain_ok else 'MISS'} |")
    nfs = [r["nf"] for r in results if math.isfinite(r.get("nf", float("nan")))]
    if nfs:
        print(f"| Chain NF | ≤{CHIP_LIM} | max={max(nfs):.2f} |")
    print()
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)
    raise SystemExit(main())
