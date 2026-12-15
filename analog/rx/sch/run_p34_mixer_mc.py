#!/usr/bin/env python3
"""P3.4 — Accepted VHF Weldon HR3/HR5 MC (200) + corners [SCH correlation].

Shared-RF Weldon, no LO driver, CMOS+PEX LO, VCVS A0=500.
Run inside hpretl/iic-osic-tools:2026.10 from analog/rx/sch:
  python3 -u run_p34_mixer_mc.py | tee out/summary_p34_mixer_mc.txt

Resumable: writes out/p34_mixer_mc_samples.jsonl after each sample.
"""
from __future__ import annotations

import json
import math
import os
import sys

import numpy as np

import run_p32c_hr3 as B
import run_p33_tia as T
import run_p33c_lo_tia as C
import run_p33f_hr_struct as F

F_LO = C.F_LO
F_IF = C.F_IF
N_MC = 200
PHI_SIGMA = B.PHI_SIGMA_DEG
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
SAMPLES = os.path.join(OUT, "p34_mixer_mc_samples.jsonl")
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


def body() -> str:
    return F.body_weld_shared("lo")


def lo_cmos_pex(dphi: list[float] | None = None) -> tuple[str, str]:
    """CMOS drive with optional phase error on the ideal pre-pulses."""
    Tlo = 1.0 / F_LO
    if dphi is None:
        dphi = [0.0] * 8
    out = []
    for i in range(8):
        td = ((i * 45.0 + dphi[i]) / 360.0) * Tlo
        if td < 0:
            td += Tlo
        out.append(
            f'pre{i} (pre{i} 0) vsource type="pulse" val0=0 val1=1.2 '
            f"delay={td:.6e} rise=40p fall=40p width={0.5 * Tlo:.6e} period={Tlo:.6e}"
        )
        out.append(
            f"dp{i} (lo_drv{i} pre{i} vdd vdd) sg13_lv_pmos w=3u l=0.13u ng=1"
        )
        out.append(
            f"dn{i} (lo_drv{i} pre{i} 0 0) sg13_lv_nmos w=1.5u l=0.13u ng=1"
        )
    lo = "\n".join(out) + "\n"
    loads = C.pex_gate_path(C.pex(), "lo_drv")
    return lo, loads


def hr(harm: int, dphi: list[float] | None = None, **kw) -> float:
    """Correlation HR; slightly coarser step for MC wall-clock (still SCH)."""
    lo, loads = lo_cmos_pex(dphi)
    # T_LO/12 ≈ 570 ps — between P3.3e adaptive×16 and fine T_LO/2000
    h, _ = F.hr_corr(
        lo, body(), loads, harm=harm, step=(1.0 / F_LO) / 12.0, **kw
    )
    return float(h) if h is not None and math.isfinite(h) else float("nan")


def load_done() -> dict[int, dict]:
    done: dict[int, dict] = {}
    if not os.path.isfile(SAMPLES):
        return done
    with open(SAMPLES) as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            row = json.loads(line)
            done[int(row["sample"])] = row
    return done


def append_sample(row: dict) -> None:
    os.makedirs(OUT, exist_ok=True)
    with open(SAMPLES, "a") as fh:
        fh.write(json.dumps(row) + "\n")


def main() -> int:
    print("# P3.4 VHF Weldon HR3/HR5 MC + corners [SCH correlation]\n")
    print(
        f"N_MC={N_MC}  φ_σ={PHI_SIGMA:.4f}°  F_LO={F_LO/1e6:.3f} MHz  "
        f"body=shared-RF Weldon no LOdrv + VCVS A0=500\n"
    )
    sys.stdout.flush()

    # Nominal
    print("## Nominal CMOS+PEX [SCH]\n")
    h3n = hr(3)
    h5n = hr(5)
    print(f"| HR3 | HR5 |\n|---:|---:|\n| {h3n:.1f} | {h5n:.1f} |\n")
    sys.stdout.flush()

    # Corners (zero φ error)
    print("## Corners (CMOS+PEX, φ=0) [SCH]\n")
    print("| Corner | T | VDD | HR3 | HR5 |")
    print("|---|---:|---:|---:|---:|")
    corner_rows = []
    for cname, msec, vdd, temp in CORNERS:
        lo, loads = lo_cmos_pex()
        # scale pulse amplitude with VDD
        lo = lo.replace("val1=1.2", f"val1={vdd}")
        h3, _ = F.hr_corr(lo, body(), loads, harm=3, mos=msec, vdd=vdd, temp=temp)
        h5, _ = F.hr_corr(lo, body(), loads, harm=5, mos=msec, vdd=vdd, temp=temp)
        corner_rows.append((cname, temp, vdd, h3, h5))
        print(f"| {cname} | {temp} | {vdd:.2f} | {h3:.1f} | {h5:.1f} |")
        sys.stdout.flush()

    # MC
    print(f"\n## Monte Carlo N={N_MC} (φ ~ N(0,σ), CMOS+PEX) [SCH]\n")
    print("| Sample | φ_rms ° | HR3 | HR5 |")
    print("|---:|---:|---:|---:|")
    done = load_done()
    rng = np.random.default_rng(20261215)
    # pre-draw all dphi for reproducibility even with resume
    all_dphi = [list(rng.normal(0.0, PHI_SIGMA, size=8)) for _ in range(N_MC)]
    hr3s: list[float] = []
    hr5s: list[float] = []
    for s in range(N_MC):
        if s in done and math.isfinite(done[s].get("hr3", float("nan"))):
            row = done[s]
            hr3s.append(float(row["hr3"]))
            hr5s.append(float(row.get("hr5", float("nan"))))
            print(
                f"| {s} | {row.get('phi_rms', float('nan')):.3f} | "
                f"{row['hr3']:.1f} | {row.get('hr5', float('nan')):.1f} | (resume)"
            )
            sys.stdout.flush()
            continue
        dphi = all_dphi[s]
        phi_rms = float(np.std(dphi))
        h3 = hr(3, dphi)
        h5 = hr(5, dphi)
        row = dict(sample=s, phi_rms=phi_rms, hr3=h3, hr5=h5, dphi=dphi)
        append_sample(row)
        hr3s.append(h3)
        hr5s.append(h5)
        print(f"| {s} | {phi_rms:.3f} | {h3:.1f} | {h5:.1f} |")
        sys.stdout.flush()

    ok3 = [x for x in hr3s if math.isfinite(x)]
    ok5 = [x for x in hr5s if math.isfinite(x)]
    print("\n## MC summary [SCH]\n")
    if ok3:
        print(
            f"| HR3 | N={len(ok3)} | min={min(ok3):.1f} | "
            f"p5={float(np.percentile(ok3, 5)):.1f} | "
            f"med={float(np.median(ok3)):.1f} | "
            f"max={max(ok3):.1f} |"
        )
    if ok5:
        print(
            f"| HR5 | N={len(ok5)} | min={min(ok5):.1f} | "
            f"p5={float(np.percentile(ok5, 5)):.1f} | "
            f"med={float(np.median(ok5)):.1f} | "
            f"max={max(ok5):.1f} |"
        )
    if corner_rows:
        c3 = [r[3] for r in corner_rows if math.isfinite(r[3])]
        c5 = [r[4] for r in corner_rows if math.isfinite(r[4])]
        print(
            f"\nCorner HR3 min {min(c3):.1f} / HR5 min {min(c5):.1f} [SCH]\n"
            if c3 and c5 else ""
        )
    print(
        "On-chip HR3 is a budget number (D29 amended); "
        "board carries ≥60 dB total with VHF elliptic filter.\n"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
