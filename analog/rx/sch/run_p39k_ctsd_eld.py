#!/usr/bin/env python3
"""P3.9k — CT Sigma-Delta SNDR versus excess loop delay [MODEL].

NRZ CIFB-3 model. Delay is a fraction of the 27.778 ns clock. The sweep
covers 0.9 to 1.5 ns and picks one k_eld whose worst SNDR over that range
is the highest. Band is 200 kHz, N=8192, same as the schematic SNDR deck.

Run inside the container from analog/rx/sch:
  python3 -u run_p39k_ctsd_eld.py
"""
from __future__ import annotations

import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import run_p37g_ctsd_hr3 as G  # noqa: E402
import run_p38b_ctsd_remap as R  # noqa: E402

OUT = os.path.join(HERE, "out", "summary_p39k_ctsd_eld.txt")
N = 8192
BW = 200e3
FS = 36e6
TS = 1.0 / FS
STEPS = 288
A = (0.04, 0.15, 0.4)
C = (0.15, 0.4)
DELAYS_NS = (0.9, 1.0, 1.151, 1.2, 1.3, 1.5)
KELDS = tuple(round(0.02 * i, 2) for i in range(0, 16))


def say(s: str = "") -> None:
    print(s, flush=True)
    with open(OUT, "a") as fh:
        fh.write(s + "\n")


def simulate(delay_ns: float, k_eld: float) -> dict:
    R.BW = BW
    G.BW = BW
    f_tone = R.inband_tone(N)
    delay_sub = int(round(delay_ns * 1e-9 / TS * STEPS))
    x = np.zeros(3)
    hist = []
    bits = []
    dt = 1.0 / STEPS
    amp = 0.5
    for k in range(N):
        u = amp * np.sin(2.0 * np.pi * f_tone * k / FS)
        y = 1.0 if x[2] >= 0.0 else -1.0
        bits.append(y)
        for _s in range(STEPS):
            hist.append(y)
            dac = hist[-1 - delay_sub] if len(hist) > delay_sub else 0.0
            x = R.ct_step(x, u, dac, A, C, k_eld, dt)
            x = np.clip(x, -5.0, 5.0)
    ys = np.asarray(bits[N // 4 :], dtype=float)
    m = R.band_sndr_bits(ys, f_tone)
    tog = int(np.sum(np.abs(np.diff(ys)) > 0.5))
    return dict(sndr=m["sndr_db"], duty=m["duty"], tog=tog, f_tone=f_tone)


def main() -> int:
    open(OUT, "w").write(
        "# P3.9k CT Sigma-Delta delay compensation [MODEL]\n\n"
        "NRZ CIFB-3. fs 36 MHz. Band 200 kHz. N=8192. "
        f"Substeps {STEPS}, so one substep is {TS / STEPS * 1e9:.4f} ns.\n"
        "SNDR is the model figure, not the schematic transistor SNDR.\n\n"
    )
    say("| delay ns | k_eld | SNDR dB | duty | toggles |")
    say("|---:|---:|---:|---:|---:|")
    table = {}
    for delay_ns in DELAYS_NS:
        for k_eld in KELDS:
            row = simulate(delay_ns, k_eld)
            table[(delay_ns, k_eld)] = row
            say(
                f"| {delay_ns:.3f} | {k_eld:.2f} | {row['sndr']:.1f} | "
                f"{row['duty']:.3f} | {row['tog']} |"
            )
    best_k = None
    best_worst = -1e9
    say("")
    say("| k_eld | worst SNDR dB | best SNDR dB |")
    say("|---:|---:|---:|")
    for k_eld in KELDS:
        vals = [table[(d, k_eld)]["sndr"] for d in DELAYS_NS]
        worst = min(vals)
        say(f"| {k_eld:.2f} | {worst:.1f} | {max(vals):.1f} |")
        if worst > best_worst:
            best_worst = worst
            best_k = k_eld
    say("")
    say(
        f"Chosen k_eld {best_k:.2f}. Worst model SNDR over 0.9-1.5 ns "
        f"is {best_worst:.1f} dB [MODEL]."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
