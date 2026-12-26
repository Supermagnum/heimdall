#!/usr/bin/env python3
"""P4.5 boxcar model with the drawn tap switch delays [MODEL].

Reads the relative rise and fall delays written by run_p45_sch.py and
reports the 5-10 MHz long-record worst residual.

Run from the repo root:
  python3 -u analog/tx/model/run_p45_skew.py
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import run_p41_fir_dac as p41
import run_p44_boxcar as p44

OUT = os.path.join(HERE, "out", "summary_p45_model.txt")
DELAYS = os.path.join(HERE, "..", "sch", "out", "p45_sch", "delays.txt")
N_IDEAL = 1 << 17
FC_HZ = 1.0e6
ORDER = 3
P_PIN = -5.0
LO_DBM = -5.0 - 143.7
# tt / 27 C differential filter noise mapped through the 5.28 dB path [SCH/HAND].
THERM_PIN_NV = 3.53 * (0.1257 / 0.231)
GATE_DBM = -147.0


def say(lines, text=""):
    print(text, flush=True)
    lines.append(text)


def read_delays(path):
    clocks = {}
    fs = None
    for line in open(path):
        parts = line.split()
        if not parts:
            continue
        if parts[0] == "clock":
            fs = int(parts[1])
            clocks[fs] = {
                "branch_ps": float(parts[3]),
                "rise_spread_ps": float(parts[5]),
                "fall_spread_ps": float(parts[7]),
            }
        elif parts[0] == "rise_ps":
            clocks[fs]["rise"] = np.array([float(v) for v in parts[1:]]) * 1e-12
        elif parts[0] == "fall_ps":
            clocks[fs]["fall"] = np.array([float(v) for v in parts[1:]]) * 1e-12
    return clocks


def skewed_wave(bits, fs, weights, delays):
    """Delay each tap, then apply the held-bit spectrum and the analog filter."""
    weights = np.asarray(weights, dtype=np.float64)
    delays = np.asarray(delays, dtype=np.float64)
    n = len(bits)
    nfft = 1
    while nfft < n + len(weights) + 16:
        nfft *= 2
    spec = np.fft.rfft(bits, n=nfft)
    freq = np.fft.rfftfreq(nfft, 1.0 / fs)
    acc = np.zeros_like(spec)
    for k, (wt, dly) in enumerate(zip(weights, delays)):
        acc += wt * spec * np.exp(-2j * np.pi * freq * (k / fs + float(dly)))
    acc /= np.sum(weights)
    zoh = np.ones_like(freq)
    nz = freq > 0
    zoh[nz] = np.abs(np.sinc(freq[nz] / fs))
    acc *= zoh * p41.butter(freq, ORDER, FC_HZ)
    y = np.fft.irfft(acc, n=nfft)
    start = len(weights) + 8
    return y[start:start + n - start]


def band_worst(y, fs):
    f, p = p41.psd_density(y - np.mean(y), fs)
    worst = -1e9
    worst_off = 5.0
    off = 5.0
    while off <= 10.0 + 1e-9:
        val = p44.dbc_at(f, p, off * 1e6)
        if val > worst:
            worst = val
            worst_off = off
        off += 0.05
    return worst, worst_off


def pin_dbm(dbc):
    resid = P_PIN + dbc
    therm = 10.0 * math.log10((THERM_PIN_NV * 1e-9) ** 2 / 50.0 / 1e-3)
    return p41.power_sum_db(resid, therm, LO_DBM)


def main():
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    clocks = read_delays(DELAYS)
    lines = []
    say(lines, "# P4.5 boxcar model with drawn tap delays")
    say(lines, "")
    say(lines, "Relative switch delays come from the schematic clock-tree run [SCH].")
    say(lines, "The analog filter is third order at 1.0 MHz. Record %d bits [MODEL]." % N_IDEAL)
    say(lines, "Pin total uses the -5 dBm carrier, tt differential thermal noise, and the recorded LO [HAND].")
    say(lines, "")
    say(lines, "| Clock MHz | Edge | Branch ps | Spread ps | Worst dBc/Hz | Offset MHz | Pin dBm/Hz | Gate |")
    say(lines, "|---:|---|---:|---:|---:|---:|---:|---|")
    for fs_mhz in (32, 36):
        fs = fs_mhz * 1e6
        w = p44.int_weights(p44.LEN[fs]).astype(np.float64)
        bits = p41.sdm_bits(fs, N_IDEAL, p41.AMP, p41.F_TONE)
        info = clocks[fs_mhz]
        ntap = len(w)
        rise = info["rise"][:ntap]
        fall = info["fall"][:ntap]
        for name, delay, spread in (
            ("rise", rise, info["rise_spread_ps"]),
            ("fall", fall, info["fall_spread_ps"]),
        ):
            y = skewed_wave(bits, fs, w, delay - np.min(delay))
            worst, off = band_worst(y, fs)
            pin = pin_dbm(worst)
            say(lines, "| %d | %s | %.2f | %.2f | %.2f | %.2f | %.2f | %s |"
                % (fs_mhz, name, info["branch_ps"], spread, worst, off, pin,
                   "meet" if pin <= GATE_DBM else "miss"))
        y0 = p41.apply_chain(bits, fs, w / np.sum(w), ORDER, FC_HZ)
        worst, off = band_worst(y0, fs)
        pin = pin_dbm(worst)
        say(lines, "| %d | ideal | 0.00 | 0.00 | %.2f | %.2f | %.2f | %s |"
            % (fs_mhz, worst, off, pin, "meet" if pin <= GATE_DBM else "miss"))
    say(lines, "")
    say(lines, "The 2 MHz LO value is the recorded UHF LO at 2 MHz, used here from 5 MHz to 10 MHz.")
    open(OUT, "w").write("\n".join(lines) + "\n")
    print("wrote", OUT)


if __name__ == "__main__":
    main()
