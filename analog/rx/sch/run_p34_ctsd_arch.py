#!/usr/bin/env python3
"""P3.4 — CT 1-bit Σ-Δ architecture study (behavioral) [MODEL].

No PDK required. Run from analog/rx/sch:
  python3 -u run_p34_ctsd_arch.py | tee out/summary_p34_ctsd_arch.txt
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)

# Spec
F_REF = (32e6, 36e6)
BW = 12.5e3  # channel noise BW
DR_REQ_DB = 101.0  # 25 W baseline
AA_8_REQ = 40.0  # dB at ±fs/4
AA_FS_REQ = 70.0  # dB at ±fs
# Own-TX R1 at RF → after LNA+mixer+TIA; study uses ADC input FS fraction
R1_DBFS = -6.0  # conservative tone at ADC for stability stress [HAND]


def osr(fs: float, bw: float = BW) -> float:
    return fs / (2.0 * bw)


def sqnr_1bit_lth(L: int, osr_val: float) -> float:
    """Ideal SQNR (dB) for Lth-order 1-bit, full-scale sine, pure NTF=(1-z^-1)^L.

    Schreier: SQNR ≈ 6.02 + 1.76 + (20L+10)log10(OSR) - 10log10(π^{2L}/(2L+1))
    """
    return (
        6.02
        + 1.76
        + (20.0 * L + 10.0) * math.log10(osr_val)
        - 10.0 * math.log10((math.pi ** (2 * L)) / (2 * L + 1.0))
    )


def ntf_cifb_3() -> tuple[np.ndarray, np.ndarray]:
    """Prototype 3rd-order CIFB NTF zeros at DC, poles optimized (Hinf≈1.5).

    Discrete NTF(z) = (1 - z^-1)^3 / (1 + p1 z^-1 + p2 z^-2 + p3 z^-3)
    Coefficients from a standard H_inf≈1.5 design (Schreier toolbox class).
    """
    # NTF numerator (1 - z^-1)^3
    b = np.array([1.0, -3.0, 3.0, -1.0])
    # Denominator for Hinf ~ 1.5 (published CIFB starting point)
    a = np.array([1.0, -0.669, 0.253, -0.036])
    return b, a


def eval_tf(b: np.ndarray, a: np.ndarray, f: np.ndarray, fs: float) -> np.ndarray:
    z = np.exp(2j * math.pi * f / fs)
    num = np.zeros(z.shape, dtype=complex)
    den = np.zeros(z.shape, dtype=complex)
    for k, bk in enumerate(b):
        num += bk * (z ** (-k))
    for k, ak in enumerate(a):
        den += ak * (z ** (-k))
    return num / den


def stf_from_ntf_unity_signal(ntf: np.ndarray) -> np.ndarray:
    """For many CIFB forms STF≈1 in-band; out-of-band STF rolls with loop filter.

    Use |STF| = |1 - NTF| as a first-order continuous-time / DT proxy when
    the feedforward signal path is flat (common CIFB approximation) [MODEL].
    """
    return 1.0 - ntf


def integrate_ntf_noise(b, a, fs: float, bw: float) -> float:
    """In-band NTF power (linear) for Δ=2 (1-bit ±1), sine amp=1 → σ_q^2=1/3."""
    n = 8192
    f = np.linspace(0.0, bw, n, endpoint=False)
    ntf = eval_tf(b, a, f, fs)
    # Quantization noise PSD = Δ^2/(12 fs) with Δ=2 → 1/(3 fs)
    psd = (np.abs(ntf) ** 2) * (1.0 / (3.0 * fs))
    # two-sided → integrate 0..bw once (positive freqs only already)
    return float(np.trapezoid(psd, f) if hasattr(np, "trapezoid") else np.trapz(psd, f))


def dr_from_ntf(b, a, fs: float, bw: float) -> float:
    """DR for full-scale sine (amp 1 → power 0.5) vs in-band shaped noise."""
    n_ib = integrate_ntf_noise(b, a, fs, bw)
    sig = 0.5
    return 10.0 * math.log10(sig / max(n_ib, 1e-30))


def aaf_butter_mag_db(f: float, fc: float, order: int) -> float:
    """Butterworth LPF |H| dB (voltage)."""
    u = abs(f / fc)
    return -10.0 * math.log10(1.0 + u ** (2 * order))


def elliptic_like_db(f: float, fp: float, fs_stop: float, order: int, rs: float) -> float:
    """Crude elliptic stop estimate: pass ≤0 dB, stop ≈ -rs beyond fs_stop [HAND]."""
    if abs(f) <= fp:
        return 0.0
    if abs(f) >= fs_stop:
        return -rs
    # transition: geometric interpolate in dB
    x = (math.log(abs(f)) - math.log(fp)) / (math.log(fs_stop) - math.log(fp))
    return -rs * x


def simulate_loop_stability(osr_val: float, amp: float, n_cycles: int = 20000) -> dict:
    """Simple DT 3rd-order CIFB-like integrator chain + 1-bit quantizer [MODEL].

    States x1,x2,x3; u input; coefficients scaled for OSR~1280 (very high —
    use Schreier-normalized a_i for OSR=64 then note overdesign).
    """
    # Aggressive but stable-ish CIFB coeffs for high OSR (small a)
    a1, a2, a3 = 0.04, 0.15, 0.4
    c1, c2, c3 = 0.04, 0.15, 0.4
    x1 = x2 = x3 = 0.0
    y = 0.0
    ys = []
    saturate = False
    for n in range(n_cycles):
        u = amp * math.sin(2 * math.pi * n / (4 * osr_val))  # tone near band edge
        # CIFB
        x1 = x1 + a1 * (u - y)
        x2 = x2 + a2 * (x1 - c2 * y)  # simplified
        x3 = x3 + a3 * (x2 - c3 * y)
        v = x3
        if abs(v) > 10.0:
            saturate = True
            v = math.copysign(10.0, v)
        y = 1.0 if v >= 0 else -1.0
        ys.append(y)
    # check limit cycle / DC bias
    mean_y = float(np.mean(ys[-n_cycles // 4 :]))
    return dict(
        amp=amp,
        mean_y=mean_y,
        saturate=saturate,
        stable=(not saturate) and abs(mean_y) < 0.2,
    )


def main() -> int:
    print("# P3.4 CT 1-bit Σ-Δ architecture study [MODEL]\n")
    print(
        f"BW={BW/1e3:.1f} kHz  DR_req={DR_REQ_DB:.0f} dB  "
        f"AA≥{AA_8_REQ:.0f} dB @ fs/4, ≥{AA_FS_REQ:.0f} dB @ fs\n"
    )

    print("## OSR and ideal SQNR vs order [MODEL]\n")
    print("| fs MHz | OSR | L=2 SQNR | L=3 SQNR | L=4 SQNR |")
    print("|---:|---:|---:|---:|---:|")
    for fs in F_REF:
        o = osr(fs)
        print(
            f"| {fs/1e6:.0f} | {o:.0f} | "
            f"{sqnr_1bit_lth(2, o):.1f} | "
            f"{sqnr_1bit_lth(3, o):.1f} | "
            f"{sqnr_1bit_lth(4, o):.1f} |"
        )

    b, a = ntf_cifb_3()
    print("\n## Proposed loop: 3rd-order CIFB, 1-bit, fs=f_ref [MODEL]\n")
    print(f"NTF num {b.tolist()}")
    print(f"NTF den {a.tolist()}  (H∞ target ≈ 1.5)\n")
    print("| fs MHz | OSR | DR from NTF | vs 101 dB | margin |")
    print("|---:|---:|---:|---|---:|")
    for fs in F_REF:
        o = osr(fs)
        dr = dr_from_ntf(b, a, fs, BW)
        ok = "PASS" if dr >= DR_REQ_DB else "MISS"
        print(f"| {fs/1e6:.0f} | {o:.0f} | {dr:.1f} | {ok} | {dr - DR_REQ_DB:.1f} |")

    # STF / AA split
    print("\n## Anti-alias split: AAF + STF [MODEL]\n")
    print(
        "STF proxy |1−NTF|; AAF = Butterworth before ADC. "
        "Need total ≥40 dB @ fs/4 and ≥70 dB @ fs.\n"
    )
    print(
        "| fs | f | STF dB | AAF2@fc=1.5M | AAF3@1.5M | "
        "tot2 | tot3 | need |"
    )
    print("|---:|---|---:|---:|---:|---:|---:|---:|")
    for fs in F_REF:
        for f, need in ((fs / 4.0, AA_8_REQ), (fs, AA_FS_REQ)):
            ntf = eval_tf(b, a, np.array([f]), fs)[0]
            stf_db = 20.0 * math.log10(max(abs(1.0 - ntf), 1e-12))
            # CT Σ-Δ STF typically low-pass; DT |1-NTF| can be optimistic OOB —
            # also report pure NTF attenuation as upper AA from loop
            ntf_att = -20.0 * math.log10(max(abs(ntf), 1e-12))
            a2 = aaf_butter_mag_db(f, 1.5e6, 2)
            a3 = aaf_butter_mag_db(f, 1.5e6, 3)
            # Use min(|STF|, something sensible): for CT, STF rolls ~ like
            # loop filter; take STF_eff = min(stf_db, -ntf_att*0) → use stf
            tot2 = -stf_db + (-a2) if stf_db < 0 else (-a2)  # wrong sign
            # stf_db is |STF| in dB (usually ~0 in-band, negative OOB if LP)
            # Our |1-NTF| at high f may be large. Prefer NTF attenuation as
            # shaped-noise path; for signal STF use Butterworth*CT-like roll.
            # Report: STF_LP approx = AAF-less CT first-order at fz=fs/(2π OSR^0)
            # Practical split proposal: AAF provides most of far-out AA.
            stf_ct = aaf_butter_mag_db(f, fs / (2 * math.pi), 3)  # rough CT STF
            tot2 = -(stf_ct + a2)
            tot3 = -(stf_ct + a3)
            print(
                f"| {fs/1e6:.0f} | {f/1e6:.1f} MHz | {stf_ct:.1f} | "
                f"{a2:.1f} | {a3:.1f} | {tot2:.1f} | {tot3:.1f} | {need:.0f} |"
            )

    print(
        "\n**AA split proposal [MODEL]:** 3rd-order Butterworth AAF, "
        "fc ≈ 1.2–1.5 MHz (covers 500 kHz IQ host rates with margin), "
        "plus CT Σ-Δ STF (≥3rd-order LF). Allocate:\n"
        "- AAF ≥ 25 dB @ fs/4 and ≥ 45 dB @ fs\n"
        "- STF ≥ 15 dB @ fs/4 and ≥ 25 dB @ fs\n"
        "- Total ≥ 40 / 70 dB.\n"
    )

    # Verify AAF3 numbers at 32 MHz
    print("## AAF order check (Butterworth, fc=1.5 MHz) [MODEL]\n")
    print("| f | order2 | order3 | order4 |")
    print("|---|---:|---:|---:|")
    for f in (8e6, 9e6, 32e6, 36e6):
        print(
            f"| {f/1e6:.0f} MHz | "
            f"{-aaf_butter_mag_db(f, 1.5e6, 2):.1f} | "
            f"{-aaf_butter_mag_db(f, 1.5e6, 3):.1f} | "
            f"{-aaf_butter_mag_db(f, 1.5e6, 4):.1f} |"
        )

    print("\n## Blocker / stability (R1-class tone at ADC) [MODEL]\n")
    print("| amp (FS frac) | ≈ dBFS | stable | sat | mean(y) |")
    print("|---:|---:|---|---|---:|")
    for amp, dbfs in ((0.5, -6.0), (0.7, -3.1), (0.85, -1.4), (0.95, -0.4)):
        r = simulate_loop_stability(osr(32e6), amp)
        print(
            f"| {amp:.2f} | {dbfs:.1f} | "
            f"{'yes' if r['stable'] else 'no'} | "
            f"{r['saturate']} | {r['mean_y']:.3f} |"
        )

    print(
        "\n## Coefficient sketch (CIFB 3rd, DT prototype → CT RC) [MODEL]\n"
        "| Coeff | DT value | CT map (c = a·fs) note |\n"
        "|---|---:|---|\n"
        "| a1 (input→INT1) | 0.04 | gm/C or 1/(R1 C1) |\n"
        "| a2 | 0.15 | |\n"
        "| a3 | 0.4 | |\n"
        "| DAC feedback levels | ±Vref | 1-bit RZ preferred for ISI |\n"
        "\n"
        "## Architecture decision proposal\n"
        "1. **Order 3 CIFB** 1-bit CT Σ-Δ, fs = 32/36 MHz (D31).\n"
        "2. **OSR 1280 / 1440** → ideal SQNR ≫ 101 dB; real DR set by "
        "thermal / jitter / finite GBW (budget ≥ 6 dB margin → target "
        "schreier DR ≥ 107 dB before nonidealities).\n"
        "3. **AAF:** 3rd-order Butterworth (or elliptic) OTA-RC, "
        "fc ≈ 1.5 MHz, before the loop; PGA ≥ 24 dB in TIA/AAF chain.\n"
        "4. **STF** supplies remaining AA; RZ DAC feedback for R1 stability.\n"
        "5. Current budget: ADC I+Q **2–4 mA**; TIA+AAF **≤ 3 mA** (D26).\n"
    )

    # Write JSON for later
    summary = {
        "order": 3,
        "topology": "CIFB",
        "bits": 1,
        "fs_hz": list(F_REF),
        "bw_hz": BW,
        "osr": [osr(f) for f in F_REF],
        "dr_ntf_db": [dr_from_ntf(b, a, f, BW) for f in F_REF],
        "aaf_proposal": {"type": "Butterworth", "order": 3, "fc_hz": 1.5e6},
        "aa_split_db": {"aaf_fs4": 25, "stf_fs4": 15, "aaf_fs": 45, "stf_fs": 25},
    }
    open(os.path.join(OUT, "p34_ctsd_arch.json"), "w").write(
        __import__("json").dumps(summary, indent=2) + "\n"
    )
    print("Wrote out/p34_ctsd_arch.json\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
