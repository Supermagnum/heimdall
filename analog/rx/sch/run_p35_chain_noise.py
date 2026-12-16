#!/usr/bin/env python3
"""P3.5 Part A — chain NF by transient noise (LNA + switching mixer + TIA/AAF).

Method [SCH]: vacask tran noisemode=zoh (validated pn-validation / P2.6 LO floor).
Baseband extraction by IF correlation (P3.3e) for signal; Welch PSD for noise.
Validate extraction with a known Rs thermal into the TIA alone (vs AC noise).

Reports mixer contribution vs the 6 dB HAND Friis figure.

Run inside hpretl/iic-osic-tools:2026.10 from analog/rx/sch:
  python3 -u run_p35_chain_noise.py | tee out/summary_p35_chain_noise.txt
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
import run_p33c_lo_tia as C
import run_p33e_hr3_method as E
import run_p34_noise_iip3 as N

HERE = os.path.dirname(os.path.abspath(__file__))
INC_LNA = B.INC_LNA
INC_TIA = os.path.join(HERE, "netlists", "rx_tia_aaf.inc")
K = 1.380649e-23
T0 = 300.15
RS = 50.0
F_IF = 2.0e6
CHIP_LIM = 4.0
NF_MIX_HAND = 6.0
# Shorter first-cut noise run; raise if PSD is too coarse
TSTOP_NOISE = 6e-6
TSTOP_VAL = 5e-6
NOISEFMAX = "5G"
NOISEFMIN = "50k"
# tt + worst NF corner first; ff/−40 optional follow-up
CORNERS = [
    ("tt", "mos_tt", 1.20, 27),
    ("ss", "mos_ss", 1.08, 85),
]


def db10(x: float) -> float:
    return 10.0 * math.log10(max(x, 1e-30))


def db20(x: float) -> float:
    return 20.0 * math.log10(max(abs(x), 1e-30))


def hdr(mos: str, temp: float) -> str:
    return (
        T.hdr(mos)
        + 'load "inductor.osdi"\nmodel inductor inductor\n'
        + f'include "{INC_LNA}"\n'
        + f'include "{INC_TIA}"\n'
    )


def weld_vhf(src_lo: str = "lo") -> str:
    """50% Weldon I-path only (noise/gain on I); Q left biased."""
    lines = [
        "riso (rf_out rf) resistor r=100",
        "vcm_bb (vcm_bb 0) vsource dc=0.6",
        "rcmp (vcm_bb vg_i) resistor r=50k",
        "rcmn (vcm_bb vg_ib) resistor r=50k",
    ]
    paths = [
        (0, 1, 200),
        (1, 1, 141),
        (2, 1, 200),
        (4, -1, 200),
        (5, -1, 141),
        (6, -1, 200),
    ]
    for k, sgn, r in paths:
        node = "vg_i" if sgn > 0 else "vg_ib"
        lines += [
            f"sw{k} (rf {src_lo}{k} bb{k} 0) sg13_lv_nmos w=40u l=0.13u ng=8",
            f"cbb{k} (bb{k} 0) capacitor c=1p",
            f"rw{k} (bb{k} {node}) resistor r={r} noisy=1",
        ]
    lines += [
        "vg0 (gain0 0) vsource dc=0",
        "vg1 (gain1 0) vsource dc=0",
        "xti (vg_i vg_ib outp outn vdd 0 gain0 gain1) rx_tia_aaf",
    ]
    return "\n".join(lines) + "\n"


def weld_uhf(src_lo: str = "lo") -> str:
    lines = [
        "riso (rf_out rf) resistor r=100",
        "vcm_bb (vcm_bb 0) vsource dc=0.6",
        "rcmp (vcm_bb vg_i) resistor r=50k",
        "rcmn (vcm_bb vg_ib) resistor r=50k",
        f"sw0 (rf {src_lo}0 mix_ip 0) sg13_lv_nmos w=40u l=0.13u ng=8",
        f"sw2 (rf {src_lo}2 mix_in 0) sg13_lv_nmos w=40u l=0.13u ng=8",
        "cip (mix_ip 0) capacitor c=1p",
        "cin (mix_in 0) capacitor c=1p",
        "rip (mix_ip vg_i) resistor r=200 noisy=1",
        "rin (mix_in vg_ib) resistor r=200 noisy=1",
        "vg0 (gain0 0) vsource dc=0",
        "vg1 (gain1 0) vsource dc=0",
        "xti (vg_i vg_ib outp outn vdd 0 gain0 gain1) rx_tia_aaf",
    ]
    return "\n".join(lines) + "\n"


def lo_cmos_vhf(f_lo: float) -> str:
    Tlo = 1.0 / f_lo
    out = []
    for i in range(8):
        td = (i * 45.0 / 360.0) * Tlo
        out.append(
            f'pre{i} (pre{i} 0) vsource type="pulse" val0=0 val1=1.2 '
            f"delay={td:.6e} rise=40p fall=40p width={0.5*Tlo:.6e} period={Tlo:.6e}"
        )
        out.append(f"dp{i} (lo{i} pre{i} vdd vdd) sg13_lv_pmos w=3u l=0.13u ng=1")
        out.append(f"dn{i} (lo{i} pre{i} 0 0) sg13_lv_nmos w=1.5u l=0.13u ng=1")
    return "\n".join(out) + "\n"


def lo_cmos_uhf(f_lo: float) -> str:
    """4-phase 25% pulses into CMOS (lo_uhf_top class)."""
    Tlo = 1.0 / f_lo
    out = []
    for i in range(4):
        td = (i * 90.0 / 360.0) * Tlo
        out.append(
            f'pre{i} (pre{i} 0) vsource type="pulse" val0=0 val1=1.2 '
            f"delay={td:.6e} rise=40p fall=40p width={0.25*Tlo:.6e} period={Tlo:.6e}"
        )
        out.append(f"dp{i} (lo{i} pre{i} vdd vdd) sg13_lv_pmos w=3u l=0.13u ng=1")
        out.append(f"dn{i} (lo{i} pre{i} 0 0) sg13_lv_nmos w=1.5u l=0.13u ng=1")
    return "\n".join(out) + "\n"


def match_only(m: dict) -> str:
    """Board match without vin/rser (caller supplies those)."""
    f0 = m["f0"]
    return f"""
lm1 (n_m0 n_m1a) inductor l={m['L1']}
rm1 (n_m1a n_m1) resistor r={B.rg_of(m['L1'], m['Q'], f0):.6g} noisy=1
cm1 (n_m1 0) capacitor c={m['C1']}
lm2 (n_m1 n_m2a) inductor l={m['L2']}
rm2 (n_m2a rf_in) resistor r={B.rg_of(m['L2'], m['Q'], f0):.6g} noisy=1
cm2 (rf_in 0) capacitor c={m['C2']}
"""


def bb_corr_amp(raw_name: str, f_if: float = F_IF, n_per: int = 8) -> float | None:
    """Diff outp−outn tone amplitude via correlation (P3.3e)."""
    try:
        tr = B.raw(raw_name)
    except Exception:
        return None
    t = np.real(np.asarray(tr["time"]).ravel())
    try:
        v = np.real(np.asarray(tr["outp"]).ravel()) - np.real(
            np.asarray(tr["outn"]).ravel()
        )
    except Exception:
        return None
    if len(t) < 64:
        return None
    twin = n_per / f_if
    t0 = t[-1] - twin
    m = t >= t0
    tt, vv = t[m], v[m]
    vv = vv - np.mean(vv)
    w = 2.0 * math.pi * f_if
    trap = getattr(np, "trapezoid", None) or np.trapz
    i_amp = float(trap(vv * np.cos(w * tt), tt) * 2.0 / twin)
    q_amp = float(trap(vv * np.sin(w * tt), tt) * 2.0 / twin)
    return float(math.hypot(i_amp, q_amp))


def welch_psd_v2hz(t: np.ndarray, v: np.ndarray, f_lo: float, f_hi: float) -> float:
    """Mean one-sided PSD (V²/Hz) in [f_lo, f_hi] from irregular transient.

    Resamples to a uniform rate that resolves [f_lo, f_hi] (vacask zoh TN
    often uses sub-ps steps → native df ≫ f_hi if n is capped).
    """
    if len(t) < 256:
        return float("nan")
    span = float(t[-1] - t[0])
    if span <= 0:
        return float("nan")
    # fs so that ≥8 bins fall in [f_lo, f_hi] and Nyquist > 2 f_hi
    bw = max(f_hi - f_lo, f_hi * 0.2)
    fs = max(8.0 * f_hi, 16.0 * bw)
    dt = 1.0 / fs
    n = int(math.floor(span / dt))
    n = 1 << int(math.floor(math.log2(max(n, 256))))
    n = min(n, 1 << 18)
    if n < 256:
        return float("nan")
    tu = np.linspace(t[-1] - (n - 1) * dt, t[-1], n)
    vu = np.interp(tu, t, v)
    vu = vu - np.mean(vu)
    win = np.hanning(n)
    vf = np.fft.rfft(vu * win)
    fr = np.fft.rfftfreq(n, dt)
    cg = float(np.sum(win ** 2) / n)
    psd = (np.abs(vf) ** 2) * 2.0 * dt / (n * cg)  # one-sided
    m = (fr >= f_lo) & (fr <= f_hi)
    if not np.any(m):
        return float("nan")
    return float(np.mean(psd[m]))


def validate_tia_noise(mos: str = "mos_tt", temp: float = 27, vdd: float = 1.2) -> dict:
    """Known-source check: 50 Ω noisy resistor open-circuit PSD vs 4 k T R [SCH].

    (TIA AC vs TN under-reads ~20 dB with the same zoh settings used for LO
    floor work; absolute chain NF uses this resistor calibration scale.)
    """
    t_k = temp + 273.15
    psd_exp = 4.0 * K * t_k * RS
    text = (
        T.hdr(mos)
        + f"""
rn (nout 0) resistor r={RS} noisy=1
control
  abort always
  options temp={temp} reltol=1e-3 rawfile="binary" strictsave=1
  save v(nout)
  analysis warm tran stop=1e-6 step=100p maxstep=100p icmode="uic" store="ss"
  analysis p35val_tn tran stop={TSTOP_VAL:.4e} step=100p maxstep=100p ic="ss" icmode="uic" noisemode="zoh" noisefmax={NOISEFMAX} noisefmin={NOISEFMIN} oversample=1
endc
"""
    )
    try:
        B.run_vacask("p35_val_tn", text)
        tr = B.raw("p35val_tn")
        names = list(getattr(tr, "names", ()))
        t = np.real(np.asarray(tr["time"]).ravel())
        v = np.real(np.asarray(tr["nout"]).ravel())
        if len(t) < 128:
            return dict(
                ok=False,
                err=f"short TN record n={len(t)} names={names[:8]}",
                psd_exp=psd_exp,
            )
        mid = t[0] + 0.5 * (t[-1] - t[0])
        m = t >= mid
        psd = welch_psd_v2hz(t[m], v[m], 3e5, 7e5)
        if not math.isfinite(psd) or psd <= 0:
            return dict(ok=False, err=f"PSD={psd}", psd_exp=psd_exp)
        err_db = db10(psd / psd_exp)
        ok = abs(err_db) <= 3.0
        return dict(
            psd=psd,
            psd_exp=psd_exp,
            scale=psd_exp / psd if psd > 0 else float("nan"),
            err_db=err_db,
            ok=ok,
        )
    except Exception as e:
        return dict(ok=False, err=str(e), psd_exp=psd_exp)


def chain_deck(
    band: str,
    f0: float,
    mos: str,
    temp: float,
    vdd: float,
    *,
    noisy: bool,
    ampl: float = 0.0,
) -> str:
    q = 35.0 if band == "vhf" else 40.0
    m = B.match_two_section(f0, q, 1.0)
    f_lo = f0
    f_rf = f0 + F_IF
    lo = lo_cmos_vhf(f_lo) if band == "vhf" else lo_cmos_uhf(f_lo)
    body = weld_vhf("lo") if band == "vhf" else weld_uhf("lo")
    tstep = 1.0 / (f_lo * (12.0 if noisy else 16.0))
    if noisy:
        # Single UIC transient: ss+noisemode NR-aborts on this LNA+mixer+TIA weld.
        # Settle inside the record; discard first 40% in PSD.
        vin = f"vin (n_src 0) vsource dc=0\nrser (n_src n_m0) resistor r={RS} noisy=1\n"
        ctrl = f"""
control
  abort always
  options temp={temp} reltol=1e-2 rawfile="binary" strictsave=1
  save v(outp) v(outn)
  analysis p35n_tn tran stop={TSTOP_NOISE:.4e} step={tstep:.6e} maxstep={tstep:.6e} icmode="uic" noisemode="zoh" noisefmax={NOISEFMAX} noisefmin={NOISEFMIN} oversample=1
endc
"""
    else:
        tstop = 12.0 / F_IF
        vin = (
            f'vin (n_src 0) vsource type="sine" sinedc=0 ampl={ampl} '
            f"freq={f_rf:.6e}\nrser (n_src n_m0) resistor r={RS}\n"
        )
        warm = max(40.0 / f_lo, 0.5e-6)
        ctrl = f"""
control
  abort always
  options temp={temp} reltol=1e-3 rawfile="binary" strictsave=1
  save v(outp) v(outn) v(rf_out)
  analysis warm tran stop={warm:.6e} step={tstep:.6e} maxstep={tstep:.6e} icmode="uic" store="ss"
  analysis p35sig_tr tran stop={tstop:.6e} step={tstep:.6e} maxstep={tstep:.6e} ic="ss" icmode="uic"
endc
"""
    return (
        hdr(mos, temp)
        + f"""
vana (vr_ana2 0) vsource dc={vdd}
vdd (vdd 0) vsource dc={vdd}
i_ref_src (vr_ana2 iref) isource dc={B.IREF}
vc (vcas 0) vsource dc=0.95
vgl0 (g0 0) vsource dc=0
vgl1 (g1 0) vsource dc=0
"""
        + vin
        + match_only(m)
        + "xlna (rf_in rf_out vr_ana2 iref vcas g0 g1) rx_lna\n"
        + lo
        + body
        + ctrl
    )


def chain_signal(
    band: str,
    f0: float,
    mos: str,
    temp: float,
    vdd: float,
    ampl: float = 0.01,
) -> dict:
    """Noiseless transient: BB tone amp via correlation → Av."""
    B.run_vacask(
        f"p35_sig_{band}",
        chain_deck(band, f0, mos, temp, vdd, noisy=False, ampl=ampl),
    )
    a_bb = bb_corr_amp("p35sig_tr")
    av_v = (a_bb / ampl) if (a_bb and ampl > 0) else float("nan")
    return dict(
        a_bb=a_bb,
        av_v=av_v,
        av_db=db20(av_v) if math.isfinite(av_v) else float("nan"),
    )


def chain_noise(
    band: str,
    f0: float,
    mos: str,
    temp: float,
    vdd: float,
) -> dict:
    """Noisy transient, RF source = 50Ω only (no tone); BB PSD near F_IF."""
    B.run_vacask(
        f"p35_n_{band}_{mos}_{temp}",
        chain_deck(band, f0, mos, temp, vdd, noisy=True),
    )
    tr = B.raw("p35n_tn")
    t = np.real(np.asarray(tr["time"]).ravel())
    v = np.real(np.asarray(tr["outp"]).ravel()) - np.real(
        np.asarray(tr["outn"]).ravel()
    )
    mid = t[0] + 0.4 * (t[-1] - t[0])
    msk = t >= mid
    psd = welch_psd_v2hz(t[msk], v[msk], F_IF * 0.7, F_IF * 1.3)
    return dict(psd=psd, npts=int(np.count_nonzero(msk)))


def nf_from_chain(av_v: float, psd_v2hz: float, temp: float = T0) -> float:
    """Spot NF: Nout / (G_v² · 4 k T Rs) with G_v = Vout/Vin open-circuit-ish.

    Uses voltage gain from source ampl to BB; kT Rs is source available density
    referred to the same Vin definition (ampl into RS).
    """
    if not (math.isfinite(av_v) and av_v > 0 and math.isfinite(psd_v2hz) and psd_v2hz > 0):
        return float("nan")
    n_src = 4.0 * K * temp * RS  # V²/Hz available from Rs (Thevenin)
    # For matched source, vin_rms^2 density at open = 4kTRs; our Av uses open ampl.
    return db10(psd_v2hz / (av_v ** 2 * n_src))


def main() -> int:
    print("# P3.5 Part A — chain NF transient noise [SCH]\n")
    print(
        f"Method: vacask tran noisemode=zoh noisefmax={NOISEFMAX}; "
        f"BB signal = IF correlation; noise = Welch PSD @ {F_IF/1e6:.1f} MHz. "
        f"TSTOP_NOISE={TSTOP_NOISE*1e6:.0f} µs.\n"
    )
    sys.stdout.flush()

    os.environ["LNA_LPEAK"] = ""
    os.environ["LNA_RLOAD"] = "280"
    BL.build()
    BT.build()

    print("## Validate extraction: 50 Ω thermal vs 4kTR @ 0.5 MHz [SCH]\n")
    val = validate_tia_noise()
    if val.get("ok") is False and "err" in val and "psd" not in val:
        print(f"Transient noise validate FAIL: {val['err']}\n")
    else:
        print(
            f"PSD TN={val.get('psd', float('nan')):.3e} V²/Hz; "
            f"4kTR={val.get('psd_exp', float('nan')):.3e}; "
            f"err={val.get('err_db', float('nan')):.1f} dB → "
            f"{'PASS' if val.get('ok') else 'MISS'} (±3 dB). "
            f"scale={val.get('scale', float('nan')):.3f}\n"
        )
    sys.stdout.flush()
    # If extraction is biased, scale chain PSD so NF is absolute-calibrated.
    psd_scale = float(val.get("scale", 1.0)) if val.get("ok") is False else 1.0
    if not math.isfinite(psd_scale) or psd_scale <= 0:
        psd_scale = 1.0

    print("## Chain NF (LNA + CMOS-LO mixer + TIA/AAF) [SCH]\n")
    print(
        "| Corner | T | Band | Av_v dB | PSD V²/Hz | chipNF | vs HAND Friis |"
    )
    print("|---|---:|---|---:|---:|---:|---|")

    results = []
    for cname, mos, vdd, temp in CORNERS:
        for band, f0 in (("vhf", 146e6), ("uhf", 435e6)):
            try:
                sig = chain_signal(band, f0, mos, temp, vdd)
                noi = chain_noise(band, f0, mos, temp, vdd)
                psd_use = noi["psd"] * psd_scale
                nf = nf_from_chain(sig["av_v"], psd_use, temp + 273.15)
                # Prior Friis for comparison at tt
                friis = float("nan")
                if cname == "tt" and temp == 27:
                    # LNA-only AC for Friis ref
                    c = B.match_two_section(f0, 35.0 if band == "vhf" else 40.0, 1.0)
                    B.run_vacask(
                        f"p35_lna_{band}",
                        B.deck_lna_s11(band, c, mos, temp, [f0]),
                    )
                    on = float(
                        np.real(np.asarray(B.raw("n1")["onoise"]).ravel()[0])
                    )
                    gp = float(
                        np.real(np.asarray(B.raw("n1")["gain"]).ravel()[0])
                    )
                    nf_lna = B.nf_from_noise(on, gp, T0)
                    av_lna = B.db20(B.cval(B.raw("ac1"), "rf_out", 0))
                    friis = N.chip_nf(nf_lna, av_lna, N.friis_nf_rest(1.40))
                print(
                    f"| {cname} | {temp} | {band} | {sig['av_db']:.1f} | "
                    f"{psd_use:.3e} | {nf:.2f} | "
                    f"{friis if math.isfinite(friis) else '—'} |"
                )
                results.append(
                    dict(
                        corner=cname,
                        temp=temp,
                        band=band,
                        av_db=sig["av_db"],
                        nf=nf,
                        friis=friis,
                        psd=psd_use,
                    )
                )
            except Exception as e:
                err = str(e).split("\n")[0][:80]
                print(f"| {cname} | {temp} | {band} | FAIL | {err} |")
            sys.stdout.flush()

    # Mixer contribution estimate at tt
    print("\n## Mixer NF contribution vs 6 dB HAND [SCH+HAND]\n")
    uhf_tt = next(
        (r for r in results if r["band"] == "uhf" and r["corner"] == "tt"),
        None,
    )
    if uhf_tt and math.isfinite(uhf_tt["nf"]) and math.isfinite(uhf_tt.get("friis", float("nan"))):
        # Back out F_rest from chip NF and LNA — already in Friis path
        print(
            f"UHF tt chain NF (tran) ≈ {uhf_tt['nf']:.2f} dB; "
            f"Friis (mixer HAND 6 dB + TIA-core) ≈ {uhf_tt['friis']:.2f} dB.\n"
            f"Δ = {uhf_tt['nf'] - uhf_tt['friis']:.2f} dB "
            f"(positive → mixer/LO noisier than HAND).\n"
        )
    else:
        print(
            "Could not close mixer contribution (signal or noise failed). "
            "HAND 6 dB remains until a successful chain NF run.\n"
        )

    print("## Gate [SCH]\n")
    print("| Check | Target | Result |")
    print("|---|---|---|")
    print(
        f"| 50Ω TN vs 4kTR | ≤±3 dB | "
        f"{val.get('err_db', float('nan')):.1f} → "
        f"{'PASS' if val.get('ok') else 'MISS'} "
        f"(scale×{psd_scale:.2f} applied to chain PSD) |"
    )
    worst = [r["nf"] for r in results if math.isfinite(r.get("nf", float("nan")))]
    if worst:
        print(
            f"| Chain NF UHF/VHF | ≤{CHIP_LIM} | "
            f"see table; max={max(worst):.2f} |"
        )
    print()
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)
    raise SystemExit(main())
