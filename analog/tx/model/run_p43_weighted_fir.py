#!/usr/bin/env python3
"""P4.3 Part B - weighted FIR DAC model [MODEL/SCH].

Integer tap weights for 32 MHz and 36 MHz, cell mismatch Monte Carlo,
and the tap-delay spread measured on the P4.2 schematic.

Run inside hpretl/iic-osic-tools:2026.10 from the repo root:
  python3 -u analog/tx/model/run_p43_weighted_fir.py
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import run_p41_fir_dac as p41
import run_p42_fir_mismatch as p42

OUT = os.path.join(HERE, "out", "summary_p43_model.txt")
PDK_COMMIT = "/foss/pdks/ihp-sg13g2/COMMIT"

I_FS = 0.396e-3
FC_HZ = 1.0e6
GATE_DBM = -147.0
LO_DBC = -143.7
THERMAL_DBC = -157.70
DROOP_GATE = -0.20
N_LONG = 1 << 18
N_MC = 100
N_MC_SKEW = 40
CELL_UM2 = 136.0
RATIO_LAID = 4.93
CAP_MM2 = 0.66
FILT_LAID = 0.1496
ANALOG_LAID = 0.1793

# Remez low-pass, integer peak 256, stopband from 1.9 MHz at 32 MHz
# and from 1.7 MHz at 36 MHz. Signed sums set the unit current.
W32 = np.array(
    [-1, -1, -2, -3, -4, -5, -7, -7, -8, -8, -7, -5, -2, 4, 10, 19, 30, 43,
     58, 75, 94, 113, 134, 154, 175, 194, 211, 227, 239, 248, 254, 256, 254,
     248, 239, 227, 211, 194, 175, 154, 134, 113, 94, 75, 58, 43, 30, 19, 10,
     4, -2, -5, -7, -8, -8, -7, -7, -5, -4, -3, -2, -1, -1],
    dtype=np.int64,
)
W36 = np.array(
    [-3, -2, -3, -3, -4, -5, -5, -5, -5, -4, -3, 0, 3, 7, 13, 19, 28, 37,
     48, 60, 74, 88, 104, 120, 136, 153, 169, 185, 200, 214, 226, 236, 245,
     251, 255, 256, 255, 251, 245, 236, 226, 214, 200, 185, 169, 153, 136,
     120, 104, 88, 74, 60, 48, 37, 28, 19, 13, 7, 3, 0, -3, -4, -5, -5, -5,
     -5, -4, -3, -3, -2, -3],
    dtype=np.int64,
)
# Measured 8 um / 8 um cell sigma at the unit current of each bank [SCH].
SIGMA = {32e6: 0.014467050579381864, 36e6: 0.014738335190129443}
VG = {32e6: 0.12066116333007812, 36e6: 0.11285324096679689}

# Drawn switch-gate delay after the clka rise, tap 0 to tap 30, tt / 27 C [SCH].
DELAY_PS = np.array(
    [347.4, 381.9, 429.5, 464.5, 499.7, 534.8, 597.6, 633.3, 669.2, 704.9,
     740.8, 777.1, 870.4, 906.4, 942.9, 980.0, 943.9, 907.0, 870.8, 778.1,
     742.3, 706.3, 670.5, 634.7, 599.1, 536.2, 500.6, 465.4, 430.2, 381.9,
     337.5],
    dtype=np.float64,
)


def say(lines, text=""):
    print(text, flush=True)
    lines.append(text)


def dbc_safe(f, p, f_off):
    bin_hz = float(f[1] - f[0])
    car = p41.band_power(f, p, p41.F_TONE, max(200.0, 2.0 * bin_hz))
    dens = p41.density_at(f, p, p41.F_TONE + f_off)
    return 10.0 * math.log10(dens / car)


def dbm_from_dbc(dbc):
    return p41.P_OUT_DBM + dbc


def offsets_of(bits, fs, weights):
    ww = np.asarray(weights, dtype=np.float64)
    h = ww / np.sum(ww)
    droop = p41.droop_db(h, fs, 100e3, 1, FC_HZ)
    y = p41.apply_chain(bits, fs, h, 1, FC_HZ)
    f, p = p41.psd_density(y, fs)
    rows = [dbc_safe(f, p, off * 1e6) for off in range(2, 11)]
    return droop, rows


def mismatch(weights, sigma, rng):
    drawn = np.empty(len(weights), dtype=np.float64)
    for i, weight in enumerate(weights):
        if weight == 0:
            drawn[i] = 0.0
            continue
        err = rng.normal(0.0, sigma / math.sqrt(abs(float(weight))))
        drawn[i] = float(weight) * (1.0 + err)
    return drawn


def map_delay(n):
    x = np.linspace(0.0, 1.0, len(DELAY_PS))
    xi = np.linspace(0.0, 1.0, n)
    return np.interp(xi, x, DELAY_PS) * 1e-12


def skewed_rows(bits, fs, weights, delays, osamp=128):
    weights = np.asarray(weights, dtype=np.float64)
    delays = np.asarray(delays, dtype=np.float64)
    n = len(bits)
    nt = len(weights)
    held = np.repeat(bits, osamp)
    extra = int(math.ceil(max(float(np.max(delays)), 0.0) * fs * osamp)) + 4
    y = np.zeros((n + nt + 4) * osamp + extra, dtype=np.float64)
    scale = fs * osamp
    for k, (wt, dly) in enumerate(zip(weights, delays)):
        shift = int(round(max(float(dly), 0.0) * scale))
        start = k * osamp + shift
        y[start:start + len(held)] += wt * held
    y = y[(nt + 2) * osamp:(nt + 2) * osamp + n * osamp]
    y = y / np.sum(weights)
    fs_os = fs * osamp
    spec = np.fft.rfft(y)
    freq = np.fft.rfftfreq(len(y), 1.0 / fs_os)
    spec *= p41.butter(freq, 1, FC_HZ)
    yf = np.fft.irfft(spec, n=len(y))
    ys = yf[osamp // 2::osamp][:n]
    ys = ys - np.mean(ys)
    f, p = p41.psd_density(ys, fs)
    return [dbc_safe(f, p, off * 1e6) for off in range(2, 11)]


def percentile(vals, pct):
    return float(np.percentile(np.asarray(vals, dtype=np.float64), pct))


def main():
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    lines = []
    commit = open(PDK_COMMIT).read().strip()
    say(lines, "# P4.3 weighted FIR model")
    say(lines, "")
    say(lines, "PDK %s. Integer weighted low-pass on the 1-bit stream [MODEL]." % commit)
    say(lines, "Cell W/L 8 um / 8 um. Mismatch sigma is the mos_tt_mismatch result at the bank unit current, 400 runs, tt, 27 C [SCH].")
    say(lines, "Analog filter stays first order, 1.0 MHz. Droop gate -0.20 dB at 100 kHz.")
    say(lines, "Absolute gate %.1f dBm/Hz at the pin, every offset from 2 MHz to 10 MHz." % GATE_DBM)
    say(lines, "Pin thermal %.2f dBc/Hz is the P4.2 schematic 2 MHz value [SCH]. LO %.1f dBc/Hz is recorded at 2 MHz and is applied at every offset as the recorded LO value [MODEL]."
        % (THERMAL_DBC, LO_DBC))
    say(lines, "dBm/Hz = -5 + dBc/Hz at TX_ATT 0.")
    say(lines, "")

    say(lines, "## Tap sets")
    say(lines, "")
    say(lines, "| Clock MHz | Taps | Peak | Signed sum | Abs cells | Unit nA | Sigma Id % | vg V |")
    say(lines, "|---:|---:|---:|---:|---:|---:|---:|---:|")
    banks = ((32e6, W32), (36e6, W36))
    for fs, weights in banks:
        signed = int(np.sum(weights))
        cells = int(np.sum(np.abs(weights)))
        say(lines, "| %.0f | %d | %d | %d | %d | %.2f | %.3f | %.3f |"
            % (fs / 1e6, len(weights), int(np.max(np.abs(weights))), signed, cells,
               1e9 * I_FS / signed, 100.0 * SIGMA[fs], VG[fs]))
    say(lines, "")
    say(lines, "32 MHz weights: " + ", ".join(str(int(v)) for v in W32))
    say(lines, "36 MHz weights: " + ", ".join(str(int(v)) for v in W36))
    say(lines, "")

    bits = {}
    ideal = {}
    say(lines, "## Ideal chain, long record")
    say(lines, "")
    say(lines, "Record %d bits. Droop is FIR, zero-order hold and the 1.0 MHz filter at 100 kHz relative to 5 kHz." % N_LONG)
    say(lines, "")
    say(lines, "| Clock MHz | Droop dB | Worst dBc/Hz | Worst offset MHz | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |")
    say(lines, "|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for fs, weights in banks:
        bits[fs] = p41.sdm_bits(fs, N_LONG, p41.AMP, p41.F_TONE)
        droop, rows = offsets_of(bits[fs], fs, weights)
        ideal[fs] = rows
        worst = max(rows)
        off = 2 + int(np.argmax(rows))
        say(lines, "| %.0f | %.3f | %.2f | %d | %s |"
            % (fs / 1e6, droop, worst, off, " | ".join("%.2f" % v for v in rows)))

    rng = np.random.default_rng(43)
    say(lines, "")
    say(lines, "## Mismatch Monte Carlo")
    say(lines, "")
    say(lines, "Runs %d. Each tap error falls as 1/sqrt(abs(weight)). The 99 percent column is the worse offset of each run, then the 99th percentile." % N_MC)
    say(lines, "")
    say(lines, "| Clock MHz | Ideal worst dBc/Hz | MC 99% dBc/Hz | MC max dBc/Hz | Total 99% dBm/Hz | Margin to -147 dB |")
    say(lines, "|---:|---:|---:|---:|---:|---:|")
    mc_p99 = {}
    for fs, weights in banks:
        store = []
        for _ in range(N_MC):
            drawn = mismatch(weights, SIGMA[fs], rng)
            _, rows = offsets_of(bits[fs], fs, drawn)
            store.append(max(rows))
        p99 = percentile(store, 99)
        mc_p99[fs] = p99
        total = p41.power_sum_db(p99, THERMAL_DBC, LO_DBC)
        total_dbm = dbm_from_dbc(total)
        say(lines, "| %.0f | %.2f | %.2f | %.2f | %.2f | %.2f |"
            % (fs / 1e6, max(ideal[fs]), p99, max(store), total_dbm, GATE_DBM - total_dbm))

    say(lines, "")
    say(lines, "## Tap timing skew")
    say(lines, "")
    say(lines, "Drawn boxcar switch-gate delay after the clka rise, tt / 27 C [SCH]. Spread %.1f ps."
        % (float(np.max(DELAY_PS) - np.min(DELAY_PS))))
    say(lines, "Delays ps: " + ", ".join("%.1f" % v for v in DELAY_PS))
    say(lines, "The weighted-FIR check maps that delay shape onto the longer tap list. Oversample 128.")
    say(lines, "")
    say(lines, "| Case | Clock MHz | Record | 2 MHz dBc/Hz | Worst 2-10 dBc/Hz |")
    say(lines, "|---|---:|---:|---:|---:|")
    wbox = p42.int_weights((16, 16)).astype(np.float64)
    for nbits in (4096, 1 << 16):
        bits_s = p41.sdm_bits(32e6, nbits, p41.AMP, p41.F_TONE)
        ideal_rows = skewed_rows(bits_s, 32e6, wbox, np.zeros(len(wbox)))
        skew_rows = skewed_rows(bits_s, 32e6, wbox, DELAY_PS * 1e-12)
        say(lines, "| boxcar ideal timing | 32 | %d | %.2f | %.2f |"
            % (nbits, ideal_rows[0], max(ideal_rows)))
        say(lines, "| boxcar measured skew | 32 | %d | %.2f | %.2f |"
            % (nbits, skew_rows[0], max(skew_rows)))
    skew_totals = {}
    for fs, weights in banks:
        bits_s = p41.sdm_bits(fs, 1 << 16, p41.AMP, p41.F_TONE)
        ideal_rows = skewed_rows(bits_s, fs, weights.astype(np.float64), np.zeros(len(weights)))
        skew_rows = skewed_rows(bits_s, fs, weights.astype(np.float64), map_delay(len(weights)))
        say(lines, "| weighted ideal timing | %.0f | %d | %.2f | %.2f |"
            % (fs / 1e6, 1 << 16, ideal_rows[0], max(ideal_rows)))
        say(lines, "| weighted mapped skew | %.0f | %d | %.2f | %.2f |"
            % (fs / 1e6, 1 << 16, skew_rows[0], max(skew_rows)))
        skew_totals[fs] = dbm_from_dbc(p41.power_sum_db(max(skew_rows), THERMAL_DBC, LO_DBC))
    say(lines, "")
    for fs in (32e6, 36e6):
        say(lines, "Mapped-skew total at the worst offset, %.0f MHz: %.2f dBm/Hz."
            % (fs / 1e6, skew_totals[fs]))

    rng_s = np.random.default_rng(43)
    say(lines, "")
    say(lines, "## Mismatch and mapped skew")
    say(lines, "")
    say(lines, "Runs %d. Record 65536 bits. Each run applies cell mismatch and the mapped switch-delay spread. The 99 percent column is the worse offset of each run, then the 99th percentile."
        % N_MC_SKEW)
    say(lines, "")
    say(lines, "| Clock MHz | MC 50% dBc/Hz | MC 99% dBc/Hz | MC max dBc/Hz | Total 99% dBm/Hz | Margin to -147 dB |")
    say(lines, "|---:|---:|---:|---:|---:|---:|")
    for fs, weights in banks:
        bits_s = p41.sdm_bits(fs, 1 << 16, p41.AMP, p41.F_TONE)
        delays = map_delay(len(weights))
        store = []
        for _ in range(N_MC_SKEW):
            drawn = mismatch(weights, SIGMA[fs], rng_s)
            store.append(max(skewed_rows(bits_s, fs, drawn, delays)))
        p99 = percentile(store, 99)
        total_dbm = dbm_from_dbc(p41.power_sum_db(p99, THERMAL_DBC, LO_DBC))
        say(lines, "| %.0f | %.2f | %.2f | %.2f | %.2f | %.2f |"
            % (fs / 1e6, percentile(store, 50), p99, max(store), total_dbm, GATE_DBM - total_dbm))

    units = 2.0 * (int(np.sum(np.abs(W32))) + int(np.sum(np.abs(W36))))
    drawn = units * CELL_UM2 / 1e6
    laid = drawn * RATIO_LAID
    tx = laid + FILT_LAID + ANALOG_LAID
    say(lines, "")
    say(lines, "## Area and current")
    say(lines, "")
    say(lines, "Drawn cell 136.00 um2 from the P4.2 hand tally: source and cascode 8 um x 8 um, two switches 8 um x 0.5 um [HAND].")
    say(lines, "Both banks, I and Q. Laid ratio 4.93 is the P4.1 FIR ratio [HAND from GDS]. Filter laid 0.1496 mm2 and modulator, driver and gain 0.1793 mm2 stay the P4.1 allowances.")
    say(lines, "")
    say(lines, "| Item | Value | Tag |")
    say(lines, "|---|---:|---|")
    say(lines, "| Weight units, I+Q, both banks | %.0f | HAND |" % units)
    say(lines, "| Drawn MOS mm2 | %.4f | HAND |" % drawn)
    say(lines, "| Laid FIR mm2 at 4.93 | %.4f | HAND |" % laid)
    say(lines, "| TX sum mm2 | %.4f | HAND |" % tx)
    say(lines, "| TX cap mm2 | %.2f | HAND |" % CAP_MM2)
    say(lines, "| Full-scale current per channel mA | %.3f | HAND |" % (I_FS * 1e3))
    say(lines, "")
    if tx > CAP_MM2:
        say(lines, "The laid TX sum misses the 0.66 mm2 cap. The drawn FIR MOS alone is %.4f mm2." % drawn)
    else:
        say(lines, "The laid TX sum meets the 0.66 mm2 cap.")
    say(lines, "The 1.0 MHz pole is kept. A lower pole was not required for the ideal residual, and it does not reduce the cell count enough to meet the cap.")

    open(OUT, "w").write("\n".join(lines) + "\n")
    print("Wrote", OUT, flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
