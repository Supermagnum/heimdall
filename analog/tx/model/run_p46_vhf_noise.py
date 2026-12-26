#!/usr/bin/env python3
"""P4.6 VHF TX far-out noise of the current FIR and third-order filter [MODEL].

The VHF duplex offset is not set. This run reports the reconstruction
residual at 0.6, 1, 2 and 5 MHz. No VHF gate is applied.

The drawn tap-delay file from P4.5 is not in the tree. The record uses
ideal tap timing. P4.5 found that the drawn delays did not change the
5-10 MHz worst residual at the reported precision [MODEL].

Run from the repo root:
  python3 -u analog/tx/model/run_p46_vhf_noise.py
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

OUT = os.path.join(HERE, "out", "summary_p46_vhf_noise.txt")
N_IDEAL = 1 << 17
FC_HZ = 1.0e6
ORDER = 3
OFFSETS_MHZ = (0.6, 1.0, 2.0, 5.0)
P_PIN = -5.0
# tt / 27 C differential filter noise mapped through the P4.4 path [SCH/HAND].
THERM_PIN_NV = 3.53 * (0.1257 / 0.231)


def say(lines, text=""):
    print(text, flush=True)
    lines.append(text)


def dbc_at(f, p, f_off):
    return p44.dbc_at(f, p, f_off)


def therm_dbm():
    return 10.0 * math.log10((THERM_PIN_NV * 1e-9) ** 2 / 50.0 / 1e-3)


def pin_from_resid(dbc):
    resid = P_PIN + dbc
    return p41.power_sum_db(resid, therm_dbm())


def main():
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    lines = []
    say(lines, "# P4.6 VHF TX reconstruction noise")
    say(lines, "")
    say(lines, "Current chain: boxcar 5+13 at 32 MHz and 6+14 at 36 MHz,")
    say(lines, "third-order analog filter at 1.0 MHz. Record %d bits, tone 5 kHz," % N_IDEAL)
    say(lines, "ideal tap timing [MODEL]. No VHF gate is set.")
    say(lines, "Pin residual uses the -5 dBm carrier. The thermal column is the")
    say(lines, "tt / 27 C filter noise mapped through the P4.4 path, without LO")
    say(lines, "phase noise [HAND from SCH]. VHF LO phase noise at these offsets")
    say(lines, "is not added.")
    say(lines, "")
    say(lines, "| Clock MHz | Offset MHz | Residual dBc/Hz | Pin residual dBm/Hz | Pin with thermal dBm/Hz |")
    say(lines, "|---:|---:|---:|---:|---:|")
    worst = {}
    for fs_mhz in (32, 36):
        fs = fs_mhz * 1e6
        weights = p44.int_weights(p44.LEN[fs]).astype(np.float64)
        bits = p41.sdm_bits(fs, N_IDEAL, p41.AMP, p41.F_TONE)
        y = p41.apply_chain(bits, fs, weights / np.sum(weights), ORDER, FC_HZ)
        f, p = p41.psd_density(y - np.mean(y), fs)
        worst[fs_mhz] = (-1e9, 0.0)
        for off in OFFSETS_MHZ:
            dbc = dbc_at(f, p, off * 1e6)
            pin = P_PIN + dbc
            both = pin_from_resid(dbc)
            say(lines, "| %d | %.1f | %.2f | %.2f | %.2f |"
                % (fs_mhz, off, dbc, pin, both))
            if dbc > worst[fs_mhz][0]:
                worst[fs_mhz] = (dbc, off)
    say(lines, "")
    for fs_mhz in (32, 36):
        dbc, off = worst[fs_mhz]
        say(lines, "Worst of the four offsets at %d MHz: %.2f dBc/Hz at %.1f MHz [MODEL]."
            % (fs_mhz, dbc, off))
    say(lines, "")
    say(lines, "Filter magnitude alone, order 3, 1.0 MHz [MODEL]:")
    for off in OFFSETS_MHZ:
        mag = float(p41.butter(np.array([off * 1e6]), ORDER, FC_HZ)[0])
        say(lines, "- %.1f MHz: %.2f dB" % (off, 20.0 * math.log10(mag)))
    open(OUT, "w").write("\n".join(lines) + "\n")
    print("wrote", OUT)


if __name__ == "__main__":
    main()
