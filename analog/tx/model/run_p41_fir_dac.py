#!/usr/bin/env python3
"""P4.1 - TX FIR-DAC architecture study [MODEL].

Back-end style 2nd-order 1-bit sigma-delta, clock-specific semi-digital
FIR-DAC, first-order analog filter, gain steps, and the recorded UHF LO
phase noise. No transistor schematic.

Run from the repo root:
  python3 -u analog/tx/model/run_p41_fir_dac.py
"""
from __future__ import annotations

import math
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "summary_p41.txt")

F_TONE = 5e3
AMP = 0.5
N = 1 << 18
OFFSET = 2.0e6
LO_DBC = -143.7
BB_TARGET = -150.0
TOTAL_TARGET = -142.0
P_OUT_DBM = -5.0
R_LOAD = 50.0
K_B = 1.380649e-23
TEMP = 300.0
MIM_F_PER_UM2 = 1.5e-15
RATIO_TIA = 5.12
RATIO_MIM = 1.41
RATIO_CTSD = 4.93
CAP_MM2 = 0.66
R_FILT = 2000.0
FC_HZ = 1.0e6
ORDER = 1
V_FILT_RMS = 0.28
CELL_UM2 = 8.0
FLOP_UM2 = 20.0


def say(lines, text=""):
    print(text, flush=True)
    lines.append(text)


def sdm_bits(fs, n, amp, f_tone):
    """Integer 2nd-order modulator matching the tx_chain feedback of +/-32767."""
    t = np.arange(n)
    x = np.rint(amp * 32767.0 * np.cos(2.0 * np.pi * f_tone * t / fs)).astype(np.int32)
    bits = np.empty(n, dtype=np.float64)
    s1 = 0
    s2 = 0
    bit = 0
    for i in range(n):
        fb = 32767 if bit else -32767
        s1 = s1 + int(x[i]) - fb
        s2 = s2 + s1 - fb
        bit = 1 if s2 >= 0 else 0
        bits[i] = 1.0 if bit else -1.0
    return bits


def psd_density(y, fs):
    n = len(y)
    w = np.blackman(n)
    spec = np.fft.rfft(y * w)
    p = (np.abs(spec) ** 2) / (fs * np.sum(w ** 2))
    p[1:-1] *= 2.0
    f = np.fft.rfftfreq(n, 1.0 / fs)
    return f, p


def band_power(f, p, f0, half):
    m = np.abs(f - f0) <= half
    df = f[1] - f[0]
    return float(np.sum(p[m]) * df)


def density_at(f, p, f0, half=40e3):
    m = np.abs(f - f0) <= half
    return float(np.median(p[m]))


def dbc_hz(f, p, f_tone, f_off):
    car = band_power(f, p, f_tone, 200.0)
    dens = density_at(f, p, f_tone + f_off)
    return 10.0 * math.log10(dens / car)


def butter(f, order, fc):
    return 1.0 / np.sqrt(1.0 + (np.asarray(f) / fc) ** (2 * order))


def ma_weights(lengths):
    h = np.array([1.0])
    for length in lengths:
        h = np.convolve(h, np.ones(length))
    return h / np.sum(h)


def apply_chain(bits, fs, h, order, fc):
    y = np.convolve(bits, h, mode="full")[: len(bits)]
    y = y[len(h) + 8 :]
    n = len(y)
    spec = np.fft.rfft(y)
    f = np.fft.rfftfreq(n, 1.0 / fs)
    zoh = np.ones_like(f)
    nz = f > 0
    zoh[nz] = np.abs(np.sinc(f[nz] / fs))
    spec = spec * zoh * butter(f, order, fc)
    return np.fft.irfft(spec, n=n)


def droop_db(h, fs, f_hz, order, fc):
    k = np.arange(len(h))

    def mag(freq):
        fir = abs(np.exp(-2j * np.pi * freq * k / fs) @ h)
        zoh = 1.0 if freq == 0 else abs(np.sinc(freq / fs))
        return fir * zoh * float(butter(freq, order, fc))

    return 20.0 * math.log10(mag(f_hz) / mag(F_TONE))


def power_sum_db(*vals):
    acc = 0.0
    for v in vals:
        acc += 10.0 ** (v / 10.0)
    return 10.0 * math.log10(acc)


def irr_db(phase_deg, gain_db=0.0):
    a = 10.0 ** (gain_db / 20.0)
    phi = math.radians(phase_deg)
    num = 1.0 + 2.0 * a * math.cos(phi) + a * a
    den = 1.0 - 2.0 * a * math.cos(phi) + a * a
    return 10.0 * math.log10(num / den)


def main():
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    lines = []
    say(lines, "# P4.1 TX FIR-DAC architecture study")
    say(lines, "")
    say(lines, "Behavioral model. No transistor schematic. PDK a49358cc.")
    say(lines, "Sigma-delta is the tx_chain integer loop, feedback +/-32767, tone -6 dBFS.")
    say(lines, "LO phase noise -143.7 dBc/Hz at 2 MHz, 480 MHz [MODEL from spec/pll-topology.md].")
    say(lines, "Baseband target -150 dBc/Hz. Total target -142 dBc/Hz.")
    say(lines, "FIR null is placed at 2 MHz: lengths 16+16 at 32 MHz, 18+18 at 36 MHz.")
    say(lines, "")

    clocks = (
        (32e6, (16, 16)),
        (36e6, (18, 18)),
    )
    results = {}
    say(lines, "| fs MHz | FIR | Taps | Unit cells / ch | Raw 2 MHz dBc/Hz | Chain 2 MHz dBc/Hz | Chain 600 kHz dBc/Hz | Droop 100 kHz dB | Droop 250 kHz dB |")
    say(lines, "|---:|---|---:|---:|---:|---:|---:|---:|---:|")
    for fs, lengths in clocks:
        bits = sdm_bits(fs, N, AMP, F_TONE)
        f, p = psd_density(bits, fs)
        raw = dbc_hz(f, p, F_TONE, OFFSET)
        h = ma_weights(lengths)
        y = apply_chain(bits, fs, h, ORDER, FC_HZ)
        f2, p2 = psd_density(y, fs)
        n2 = dbc_hz(f2, p2, F_TONE, OFFSET)
        n6 = dbc_hz(f2, p2, F_TONE, 0.6e6)
        d100 = droop_db(h, fs, 100e3, ORDER, FC_HZ)
        d250 = droop_db(h, fs, 250e3, ORDER, FC_HZ)
        units = int(round(1.0 / np.min(h)))
        results[fs] = dict(h=h, raw=raw, n2=n2, n6=n6, units=units, taps=len(h))
        say(lines, "| %.0f | %d+%d | %d | %d | %.2f | %.2f | %.2f | %.3f | %.3f |"
            % (fs / 1e6, lengths[0], lengths[1], len(h), units, raw, n2, n6, d100, d250))

    # A 32 MHz tap set used at 36 MHz misses the null. Record that check.
    bits36 = sdm_bits(36e6, N, AMP, F_TONE)
    y_wrong = apply_chain(bits36, 36e6, ma_weights((16, 16)), ORDER, FC_HZ)
    f_w, p_w = psd_density(y_wrong, 36e6)
    wrong = dbc_hz(f_w, p_w, F_TONE, OFFSET)
    say(lines, "")
    say(lines, "The 32 MHz tap set 16+16 at 36 MHz leaves %.2f dBc/Hz at 2 MHz [MODEL]. The tap set follows the reference clock."
        % wrong)

    v_pin = math.sqrt((10 ** (P_OUT_DBM / 10.0)) * 1e-3 * R_LOAD)
    vn_filt = math.sqrt(2.0 * 4.0 * K_B * TEMP * R_FILT)
    gain = v_pin / V_FILT_RMS
    vn_pin = vn_filt * gain
    thermal_dbc = 20.0 * math.log10(vn_pin / v_pin)
    say(lines, "")
    say(lines, "Pin level at -5 dBm is %.4f V rms [HAND]." % v_pin)
    say(lines, "Filter tone level is %.2f V rms at -6 dBFS [HAND]. Path gain from that tone to the pin is %.2f dB at TX_ATT 0."
        % (V_FILT_RMS, 20.0 * math.log10(gain)))
    say(lines, "Two %.0f ohm resistors give %.2f nV/rtHz at the filter and %.2f nV/rtHz at the pin, %.2f dBc/Hz [HAND]."
        % (R_FILT, vn_filt * 1e9, vn_pin * 1e9, thermal_dbc))

    # Worst clock for the SDM residual.
    sdm = max(results[32e6]["n2"], results[36e6]["n2"])
    say(lines, "SDM residual used in the gain table is the worse clock, %.2f dBc/Hz [MODEL]." % sdm)
    say(lines, "")
    say(lines, "| TX_ATT dB | Signal dBm | SDM dBc/Hz | Thermal dBc/Hz | Baseband dBc/Hz | LO dBc/Hz | Total dBc/Hz | Baseband vs -150 | Total vs -142 |")
    say(lines, "|---:|---:|---:|---:|---:|---:|---:|---|---|")
    bb = power_sum_db(sdm, thermal_dbc)
    total = power_sum_db(bb, LO_DBC)
    for step in range(16):
        att = 2.0 * step
        say(lines, "| %.0f | %.1f | %.2f | %.2f | %.2f | %.2f | %.2f | %s | %s |"
            % (att, P_OUT_DBM - att, sdm, thermal_dbc, bb, LO_DBC, total,
               "meet" if bb <= BB_TARGET else "miss",
               "meet" if total <= TOTAL_TARGET else "miss"))
    say(lines, "")
    say(lines, "In that table the attenuator follows the filter, so SDM noise and filter thermal noise fall with the signal. The dBc values do not change with TX_ATT [MODEL/HAND].")

    say(lines, "")
    say(lines, "Fixed driver floor. Noise figure 10 dB, floor -164 dBm/Hz [HAND]. The floor does not fall with TX_ATT.")
    say(lines, "")
    say(lines, "| TX_ATT dB | Signal dBm | Driver dBc/Hz | Baseband with driver dBc/Hz | Total dBc/Hz | Total vs -142 |")
    say(lines, "|---:|---:|---:|---:|---:|---|")
    floor = -164.0
    for step in range(16):
        att = 2.0 * step
        sig = P_OUT_DBM - att
        drv = floor - sig
        bb_d = power_sum_db(sdm, thermal_dbc, drv)
        tot_d = power_sum_db(bb_d, LO_DBC)
        say(lines, "| %.0f | %.1f | %.2f | %.2f | %.2f | %s |"
            % (att, sig, drv, bb_d, tot_d, "meet" if tot_d <= TOTAL_TARGET else "miss"))

    # Area. Use the 36 MHz cell count, both channels.
    units = results[36e6]["units"]
    taps = results[36e6]["taps"]
    fir_content = (2.0 * units * CELL_UM2 + 2.0 * taps * FLOP_UM2) / 1e6
    fir_laid = fir_content * RATIO_CTSD
    c_ch = 1.0 / (2.0 * math.pi * FC_HZ * R_FILT)
    c_iq = 2.0 * c_ch
    plate = c_iq / MIM_F_PER_UM2 / 1e6
    filt_mim = plate * RATIO_MIM
    filt_tia = plate * RATIO_TIA
    other = 0.104316 + 0.050 + 0.025
    say(lines, "")
    say(lines, "## Area, current, leakage, image")
    say(lines, "")
    say(lines, "First-order filter, R %.0f ohm, fc %.0f kHz, C %.1f pF per channel, %.1f pF I+Q [HAND from DS]."
        % (R_FILT, FC_HZ / 1e3, c_ch * 1e12, c_iq * 1e12))
    say(lines, "MIM plate %.4f mm2. Laid at MIM-leaf ratio 1.41: %.4f mm2. Laid at TIA ratio 5.12: %.4f mm2 [HAND from GDS]."
        % (plate, filt_mim, filt_tia))
    say(lines, "FIR unit cell content uses %.0f um2 per cell and %.0f um2 per delay flop [HAND]. 36 MHz cells I+Q and flops: content %.4f mm2, laid at rx_ctsd ratio 4.93: %.4f mm2."
        % (CELL_UM2, FLOP_UM2, fir_content, fir_laid))
    say(lines, "Other allowance, modulator reference box + driver + gain: %.4f mm2 [HAND from GDS]." % other)
    say(lines, "TX sum with filter at 1.41: %.4f mm2. TX sum with filter at 5.12: %.4f mm2. Cap %.2f mm2."
        % (fir_laid + filt_mim + other, fir_laid + filt_tia + other, CAP_MM2))

    i_fs = V_FILT_RMS * math.sqrt(2.0) / R_FILT
    say(lines, "FIR full-scale current %.3f mA per channel if the %.0f ohm load sets the %.2f V rms tone at -6 dBFS [HAND]."
        % (i_fs * 1e3, R_FILT, V_FILT_RMS))
    say(lines, "I and Q FIR current %.3f mA [HAND]. Filter, modulator and driver current are not simulated."
        % (2.0 * i_fs * 1e3))
    say(lines, "Recorded UHF LO current 10.41 mA typical [SCH]. Whole-chip TX limit 60 mA.")

    say(lines, "")
    say(lines, "| Case | Phase deg | Gain dB | Image rejection dB | Tag |")
    say(lines, "|---|---:|---:|---:|---|")
    say(lines, "| Recorded divider, uncalibrated | 1.215 | 0 | %.1f | MODEL, matches spec/rf-frontend.md 39.5 dB |"
        % irr_db(1.215))
    say(lines, "| Raw MC limit | 1.5 | 0 | %.1f | HAND from the 1.5 degree limit |" % irr_db(1.5))
    say(lines, "| After host calibration, residual assumption | 0.2 | 0.05 | %.1f | HAND |"
        % irr_db(0.2, 0.05))
    say(lines, "")
    say(lines, "LO leakage -30 dBc is a DC offset of 3.16 percent of full scale [HAND].")
    say(lines, "No transistor LO-leakage simulation was run. Host DC calibration removes the static offset. The residual is a later schematic check.")

    open(OUT, "w").write("\n".join(lines) + "\n")
    print("Wrote", OUT, flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
