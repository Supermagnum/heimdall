#!/usr/bin/env python3
"""P3.4 — noise / IIP3 / Friis NF update after inverter switched-Rf TIA.

Re-runs LNA NF + Av, LNA IIP3, TIA AC noise (inoise), and refreshes
Friis chip NF with an updated NF_rest that folds in measured TIA noise.

Run inside hpretl/iic-osic-tools:2026.10 from analog/rx/sch:
  python3 -u run_p34_noise_iip3.py | tee out/summary_p34_noise_iip3.txt
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np

import run_p32c_hr3 as B
import run_p33_tia as T

HERE = os.path.dirname(os.path.abspath(__file__))
INC_TIA = os.path.join(HERE, "netlists", "rx_tia_aaf.inc")
INC_LNA = B.INC_LNA
IIP3_LIM = -20.0
# Prior HAND mixer NF @ LNA out (without TIA detail)
NF_MIX_HAND_DB = 6.0
K = 1.380649e-23
T0 = 300.15
RS = 50.0


def db10(x: float) -> float:
    return 10.0 * math.log10(max(x, 1e-30))


def db20(x: float) -> float:
    return 20.0 * math.log10(max(abs(x), 1e-30))


def tia_noise(f_hz: float = 5e5) -> dict:
    """AC noise on TIA core (before AAF) @ PGA 0 dB; current-driven."""
    # Use fixed-Rf leaf so noise is at the TIA port (no 200k AAF R).
    inc_core = os.path.join(HERE, "netlists", "rx_tia_core.inc")
    text = (
        T.hdr("mos_tt")
        + f'include "{inc_core}"\n'
        + f"vdd (vdd 0) vsource dc={B.VDD}\n"
        + "vcm (vcm 0) vsource dc=0.6\n"
        + "iin (vcm inp) isource dc=0 mag=1u\n"
        + "iinb (inn vcm) isource dc=0 mag=1u\n"
        + "xt (inp inn outp outn vdd 0) rx_tia_core\n"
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
    B.run_vacask("p34_tia_n", text)
    ac = B.raw("ac1")
    n1 = B.raw("n1")
    vd = complex(np.asarray(ac["outp"]).ravel()[0]) - complex(
        np.asarray(ac["outn"]).ravel()[0]
    )
    zt = abs(vd) / 2e-6
    on = float(np.real(np.asarray(n1["onoise"]).ravel()[0]))
    try:
        gp = float(np.real(np.asarray(n1["gain"]).ravel()[0]))
    except Exception:
        gp = zt ** 2
    inoise = math.sqrt(max(on, 0.0)) / max(zt, 1e-30)
    i_rf = math.sqrt(4.0 * K * T0 / 2000.0)
    # Spot NF vs Rf thermal (diff): F ≈ (inoise/i_rf_diff)^2
    i_rf_diff = math.sqrt(2.0) * i_rf
    f_tia = (inoise / max(i_rf_diff, 1e-30)) ** 2
    return dict(
        zt=zt,
        onoise=on,
        gain=gp,
        inoise=inoise,
        i_rf=i_rf,
        nf_tia_db=db10(max(f_tia, 1e-30)),
    )


def friis_nf_rest(nf_tia_db: float, gc_db: float = -7.0) -> float:
    """F_rest at LNA output: mixer HAND + TIA spot NF through Gc.

    F_rest = F_mix + (F_tia - 1) / Gc
    with Gc = passive-mixer conversion [HAND].
    """
    f_mix = 10 ** (NF_MIX_HAND_DB / 10.0)
    f_tia = 10 ** (nf_tia_db / 10.0)
    gc = 10 ** (gc_db / 10.0)
    f_rest = f_mix + (f_tia - 1.0) / max(gc, 1e-6)
    return db10(f_rest)


def chip_nf(nf_lna_db: float, av_db: float, nf_rest_db: float) -> float:
    f_lna = 10 ** (nf_lna_db / 10.0)
    f_rest = 10 ** (nf_rest_db / 10.0)
    g = 10 ** (av_db / 10.0)
    return db10(f_lna + (f_rest - 1.0) / max(g, 1e-6))


def main() -> int:
    if not os.path.isfile(INC_TIA):
        import subprocess

        subprocess.check_call([sys.executable, "build_tia_aaf.py"], cwd=HERE)

    print("# P3.4 noise / IIP3 / Friis [SCH]\n")
    print(
        "After inverter switched-Rf TIA (PGA PASS). "
        "LNA NF method = P3.2c; IIP3 = P3.3; TIA noise = vacask AC noise.\n"
    )
    sys.stdout.flush()

    # --- matches ---
    matches = {}
    for band, f0, q in (("vhf", 146e6, 35.0), ("uhf", 435e6, 40.0)):
        matches[(band, f0)] = B.match_two_section(f0, q, 1.0)

    # --- LNA NF / Av ---
    print("## LNA NF / Av tt/27 [SCH]\n")
    print("| Band | f | Id | Av | NF_lna |")
    print("|---|---:|---:|---:|---:|")
    chain = {}
    for band, f0 in (("vhf", 146e6), ("uhf", 435e6)):
        m = matches[(band, f0)]
        B.run_vacask(f"p34_chn_{band}", B.deck_lna_s11(band, m, "mos_tt", 27, [f0]))
        idm = abs(B.rval(B.raw("op1"), "vdd:flow(br)")) * 1e3
        on = float(np.real(np.asarray(B.raw("n1")["onoise"]).ravel()[0]))
        gp = float(np.real(np.asarray(B.raw("n1")["gain"]).ravel()[0]))
        nf = B.nf_from_noise(on, gp, T0)
        av = B.db20(B.cval(B.raw("ac1"), "rf_out", 0))
        print(f"| {band} | {f0/1e6:.0f} | {idm:.3f} | {av:.2f} | {nf:.2f} |")
        chain[band] = dict(id=idm, av=av, nf=nf)
        sys.stdout.flush()
    print()

    # --- TIA noise ---
    print("## TIA noise @ 0.5 MHz, PGA 0 dB [SCH]\n")
    try:
        tn = tia_noise(5e5)
        print(f"|Zt| core = {tn['zt']:.1f} Ω ({db20(tn['zt']):.1f} dBΩ)")
        print(f"onoise = {tn['onoise']:.3e} V²/Hz")
        print(f"inoise ≈ {tn['inoise']*1e12:.2f} pA/√Hz")
        print(f"i_Rf(2k) thermal = {tn['i_rf']*1e12:.2f} pA/√Hz")
        print(f"TIA spot NF vs Rf ≈ {tn['nf_tia_db']:.2f} dB")
        nf_rest = friis_nf_rest(tn["nf_tia_db"])
        print(
            f"\nNF_rest (mixer HAND {NF_MIX_HAND_DB:.0f} dB + TIA spot NF, "
            f"Gc=−7 dB HAND) ≈ {nf_rest:.2f} dB "
            f"(was 8.0 dB flat HAND). "
            f"Passive AAF 200k R noise excluded here (sizing follow-up).\n"
        )
    except Exception as e:
        tn = None
        nf_rest = 8.0
        print(f"TIA noise FAIL: {e}\nFalling back NF_rest=8.0 dB [HAND].\n")
    sys.stdout.flush()

    # --- Friis ---
    print("## Friis chip NF tt/27 [SCH+HAND]\n")
    print("| Band | NF_lna | Av | NF_rest | chipNF | vs prior |")
    print("|---|---:|---:|---:|---:|---:|")
    prior = {"vhf": 1.77, "uhf": 3.21}
    chip = {}
    for band in ("vhf", "uhf"):
        c = chain[band]
        cnf = chip_nf(c["nf"], c["av"], nf_rest)
        chip[band] = cnf
        print(
            f"| {band} | {c['nf']:.2f} | {c['av']:.2f} | {nf_rest:.2f} | "
            f"{cnf:.2f} | {prior[band]:.2f} |"
        )
    nf_ok = all(chip[b] <= 4.0 for b in chip)
    print(
        f"\nChip NF ≤ 4 dB: {'PASS' if nf_ok else 'MISS'} "
        f"(VHF {chip.get('vhf', float('nan')):.2f} / "
        f"UHF {chip.get('uhf', float('nan')):.2f}).\n"
    )
    sys.stdout.flush()

    # --- IIP3 ---
    print("## IIP3 LNA into 50 Ω [SCH]\n")
    print("| Band | Pin | IIP3 |")
    print("|---|---:|---:|")
    iip3_ok = True
    iip3_vals = {}
    for band, f0 in (("vhf", 146e6), ("uhf", 435e6)):
        m = B.match_two_section(f0, 35.0 if band == "vhf" else 40.0, 1.0)
        f1, f2 = f0, f0 + 1e6
        amp = 0.0316
        text = (
            T.hdr("mos_tt")
            + f"""
load "inductor.osdi"
model inductor inductor
include "{INC_LNA}"
"""
            + B.bias_lna(B.VDD, 0.95, 0, 0)
            + f"""
vin1 (n_a 0) vsource type="sine" sinedc=0 ampl={amp} freq={f1:.6e}
vin2 (n_src n_a) vsource type="sine" sinedc=0 ampl={amp} freq={f2:.6e}
rser (n_src n_m0) resistor r={B.RS}
l1 (n_m0 n_m1a) inductor l={m['L1']}
r1 (n_m1a n_m1) resistor r={B.rg_of(m['L1'], m['Q'], f0):.6g}
c1 (n_m1 0) capacitor c={m['C1']}
l2 (n_m1 n_m2a) inductor l={m['L2']}
r2 (n_m2a rf_in) resistor r={B.rg_of(m['L2'], m['Q'], f0):.6g}
c2 (rf_in 0) capacitor c={m['C2']}
xlna (rf_in rf_out vr_ana2 iref vcas g0 g1) rx_lna
rmix (rf_out ifx) resistor r=50
rtia (ifx 0) resistor r=2k
control
  abort always
  options temp=27 reltol=1e-3 rawfile="binary" strictsave=1
  save v(rf_out)
  analysis tr1 tran stop=20e-6 step={1.0/(f2*16)}
endc
"""
        )
        try:
            B.run_vacask(f"p34_iip3_{band}", text)
            tr = B.raw("tr1")
            t = np.real(np.asarray(tr["time"]).ravel())
            v = np.real(np.asarray(tr["rf_out"]).ravel())
            mm = t >= t[-1] - 8e-6
            tt, vv = t[mm], v[mm]
            dt = float(np.median(np.diff(tt)))
            n = 1 << int(math.floor(math.log2(len(tt))))
            tu = np.linspace(tt[0], tt[0] + (n - 1) * dt, n)
            vu = np.interp(tu, tt, vv)
            spec = np.fft.rfft(vu * np.hanning(n))
            fr = np.fft.rfftfreq(n, dt)

            def pk(f):
                i = int(np.argmin(np.abs(fr - f)))
                return float(np.max(np.abs(spec[max(0, i - 3) : i + 4])))

            a1 = 0.5 * (pk(f1) + pk(f2))
            a3 = pk(2 * f1 - f2)
            pav = 10 * math.log10(max(amp ** 2 / (8 * B.RS), 1e-30) / 1e-3)
            iip3 = (
                pav + 0.5 * (20 * math.log10(a1 / a3))
                if a1 > 0 and a3 > 0
                else None
            )
            if iip3 is None or iip3 < IIP3_LIM:
                iip3_ok = False
            iip3_vals[band] = iip3
            print(f"| {band} | {pav:.1f} | {iip3:.1f} |")
        except Exception as e:
            iip3_ok = False
            print(f"| {band} | FAIL | {e} |")
        sys.stdout.flush()
    print(f"\nIIP3 ≥ {IIP3_LIM:.0f} dBm: {'PASS' if iip3_ok else 'MISS'}\n")

    print("## Gate [SCH]\n")
    print("| Check | Target | Result |")
    print("|---|---|---|")
    # Also show prior NF_rest=8 baseline for comparison
    prior_c = {
        b: chip_nf(chain[b]["nf"], chain[b]["av"], 8.0) for b in chain
    }
    print(
        f"| Chip NF VHF/UHF | ≤ 4 dB | "
        f"{chip.get('vhf', float('nan')):.2f} / "
        f"{chip.get('uhf', float('nan')):.2f} → "
        f"{'PASS' if nf_ok else 'MISS'} |"
    )
    print(
        f"| Chip NF @ NF_rest=8 | (prior) | "
        f"{prior_c.get('vhf', float('nan')):.2f} / "
        f"{prior_c.get('uhf', float('nan')):.2f} |"
    )
    print(
        f"| IIP3 | ≥ {IIP3_LIM:.0f} dBm | "
        f"VHF {iip3_vals.get('vhf', float('nan')):.1f} / "
        f"UHF {iip3_vals.get('uhf', float('nan')):.1f} → "
        f"{'PASS' if iip3_ok else 'MISS'} |"
    )
    print(
        f"| NF_rest | updated | {nf_rest:.2f} dB "
        f"(was 8.0 HAND) |"
    )
    if tn:
        print(
            f"| TIA inoise | — | {tn['inoise']*1e12:.1f} pA/√Hz "
            f"@ 0.5 MHz |"
        )
    print()
    return 0 if (nf_ok and iip3_ok) else 2


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)
    raise SystemExit(main())
