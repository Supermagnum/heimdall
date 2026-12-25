#!/usr/bin/env python3
"""P4.4 boxcar FIR model for the 5-10 MHz gate [MODEL].

Two cascaded moving averages, shared tap bank, third-order 1.0 MHz
analog filter, and cell-mismatch Monte Carlo.

Run from the repo root:
  python3 -u analog/tx/model/run_p44_boxcar.py
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import run_p41_fir_dac as p41

OUT = os.path.join(HERE, "out", "summary_p44_model.txt")
FC_HZ = 1.0e6
ORDER = 3
N_IDEAL = 1 << 17
N_MC = 40
N_MC_BITS = 1 << 16
# 8 um / 8 um cell sigma, mos_tt_mismatch, 400 runs, tt, 27 C [SCH].
SIGMA = {32e6: 0.004819, 36e6: 0.005148}
LEN = {32e6: (5, 13), 36e6: (6, 14)}
OFFSETS = (5, 6, 7, 8, 9, 10)
DROOP_GATE = -0.20


def say(lines, text=""):
    print(text, flush=True)
    lines.append(text)


def int_weights(lengths):
    h = np.array([1], dtype=np.int64)
    for length in lengths:
        h = np.convolve(h, np.ones(length, dtype=np.int64))
    return h


def weights(lengths):
    h = int_weights(lengths).astype(np.float64)
    return h / np.sum(h)


def dbc_at(f, p, f_off):
    bin_hz = float(f[1] - f[0])
    car = p41.band_power(f, p, p41.F_TONE, max(200.0, 2.0 * bin_hz))
    dens = p41.density_at(f, p, p41.F_TONE + f_off)
    return 10.0 * math.log10(dens / car)


def chain_rows(bits, fs, h):
    y = p41.apply_chain(bits, fs, h, ORDER, FC_HZ)
    f, p = p41.psd_density(y, fs)
    return [dbc_at(f, p, off * 1e6) for off in OFFSETS]


def mismatch(w, sigma, rng):
    drawn = np.empty(len(w), dtype=np.float64)
    for i, weight in enumerate(w):
        err = rng.normal(0.0, sigma / math.sqrt(max(float(weight), 1.0)))
        drawn[i] = float(weight) * (1.0 + err)
    drawn = np.maximum(drawn, 0.0)
    return drawn / np.sum(drawn)


def main():
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    lines = []
    say(lines, "# P4.4 boxcar FIR model")
    say(lines, "")
    say(lines, "Two cascaded moving averages. Analog filter order 3, corner 1.0 MHz [MODEL].")
    say(lines, "Mismatch sigma is 0.482 percent at 32 MHz and 0.515 percent at 36 MHz [SCH].")
    say(lines, "Droop gate -0.20 dB at 100 kHz. Offsets are 5 MHz to 10 MHz.")
    say(lines, "")
    say(lines, "| Clock MHz | Lengths | Taps | Cells | Droop dB | Worst dBc/Hz | Offset MHz | MC99 worst dBc/Hz |")
    say(lines, "|---:|---|---:|---:|---:|---:|---:|---:|")
    rng = np.random.default_rng(44)
    for fs in (32e6, 36e6):
        w = int_weights(LEN[fs])
        h = w.astype(np.float64) / np.sum(w)
        droop = p41.droop_db(h, fs, 100e3, ORDER, FC_HZ)
        bits = p41.sdm_bits(fs, N_IDEAL, p41.AMP, p41.F_TONE)
        rows = chain_rows(bits, fs, h)
        worst = max(rows)
        off = OFFSETS[int(np.argmax(rows))]
        mc_bits = p41.sdm_bits(fs, N_MC_BITS, p41.AMP, p41.F_TONE)
        mc_worst = []
        for _ in range(N_MC):
            hm = mismatch(w, SIGMA[fs], rng)
            mc_worst.append(max(chain_rows(mc_bits, fs, hm)))
        mc99 = float(np.percentile(mc_worst, 99))
        say(
            lines,
            "| %.0f | %d+%d | %d | %d | %.3f | %.2f | %d | %.2f |"
            % (fs / 1e6, LEN[fs][0], LEN[fs][1], len(h), int(np.sum(w)),
               droop, worst, off, mc99),
        )
        say(lines, "ideal rows " + " ".join("%.2f" % v for v in rows))
        f, p = p41.psd_density(p41.apply_chain(bits, fs, h, ORDER, FC_HZ), fs)
        band = []
        off = 5.0
        while off <= 10.0 + 1e-9:
            band.append((dbc_at(f, p, off * 1e6), off))
            off += 0.05
        band_worst, band_off = max(band)
        say(lines, "band worst %.2f dBc/Hz at %.2f MHz" % (band_worst, band_off))
    say(lines, "")
    say(lines, "Integer rows are the 5 MHz to 10 MHz offsets. The band scan steps 50 kHz.")
    say(lines, "Clock-tree skew of the per-tap retiming flops is not in this model.")
    open(OUT, "w").write("\n".join(lines) + "\n")
    print("wrote", OUT)


if __name__ == "__main__":
    main()
