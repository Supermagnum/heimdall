#!/usr/bin/env python3
"""P4.2 Part B - TX FIR DAC and filter schematic simulation [SCH].

Run inside hpretl/iic-osic-tools:2026.10 from analog/tx/sch:
  python3 -u run_p42_sch.py
"""
from __future__ import annotations

import math
import os
import re
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "model"))
import run_p41_fir_dac as p41

OUT = os.path.join(HERE, "out", "summary_p42_sch.txt")
WORK = os.path.join(HERE, "out", "p42_sch")
MODELS = "/foss/pdks/ihp-sg13g2/libs.tech/ngspice/models"
STDCELL = "/foss/pdks/ihp-sg13g2/libs.ref/sg13g2_stdcell/spice/sg13g2_stdcell.spice"
NET = os.path.join(HERE, "simulations", "tx_fir_dac.spice")
PDK_COMMIT = "/foss/pdks/ihp-sg13g2/COMMIT"

I_UNIT_32 = 0.396e-3 / 256.0
I_UNIT_36 = 0.396e-3 / 324.0
PATH_GAIN = 0.1257 / 0.28
THERMAL_GATE = 3.66
CORNERS = (
    ("tt", "mos_tt", "res_typ", "cap_typ", 1.20, 27),
    ("tt", "mos_tt", "res_typ", "cap_typ", 1.20, -40),
    ("tt", "mos_tt", "res_typ", "cap_typ", 1.20, 85),
    ("ss", "mos_ss", "res_wcs", "cap_wcs", 1.08, 27),
    ("ss", "mos_ss", "res_wcs", "cap_wcs", 1.08, -40),
    ("ss", "mos_ss", "res_wcs", "cap_wcs", 1.08, 85),
    ("ff", "mos_ff", "res_bcs", "cap_bcs", 1.32, 27),
    ("ff", "mos_ff", "res_bcs", "cap_bcs", 1.32, -40),
    ("ff", "mos_ff", "res_bcs", "cap_bcs", 1.32, 85),
)


def say(lines, text=""):
    print(text, flush=True)
    lines.append(text)


def spice_netlist():
    os.makedirs(WORK, exist_ok=True)
    src = open(NET).read().splitlines()
    out = []
    for line in src:
        if line.startswith("**."):
            out.append(line[2:])
        elif line.startswith("**"):
            out.append("*" + line[2:])
        else:
            out.append(line)
    path = os.path.join(WORK, "tx_fir_dac.spi")
    open(path, "w").write("\n".join(out) + "\n")
    return path


def ngspice(deck):
    proc = subprocess.run(
        ["ngspice", "-b", deck],
        cwd=WORK,
        capture_output=True,
        text=True,
    )
    text = (proc.stdout or "") + "\n" + (proc.stderr or "")
    if proc.returncode != 0 or "Error" in text and "Simulation executed" not in text:
        raise RuntimeError(text[-2500:])
    return text


def header(mos, res, cap, temp):
    return """* p42
.lib {models}/cornerMOSlv.lib {mos}
.lib {models}/cornerRES.lib {res}
.lib {models}/cornerCAP.lib {cap}
.temp {temp}
.include {net}
""".format(models=MODELS, mos=mos, res=res, cap=cap, temp=temp, net=spice_netlist())


def parse_print(text, name):
    match = re.search(r"^%s\s*=\s*([-+0-9.eE]+)" % re.escape(name), text, re.M)
    if not match:
        raise RuntimeError("missing %s\n%s" % (name, text[-1500:]))
    return float(match.group(1))


def filter_deck(mos, res, cap, vdd, temp, tag):
    path = os.path.join(WORK, "filt_%s.sp" % tag)
    body = header(mos, res, cap, temp) + """
vdd vdd 0 {vdd}
xfi out_i vdd 0 tx_fir_filt
iin 0 out_i dc 0 ac 1
.control
set noaskquit
ac dec 40 1k 10meg
let mag = abs(v(out_i))
wrdata filt_{tag}.txt frequency mag
noise v(out_i) iin dec 20 1k 10meg
setplot noise1
wrdata noise_{tag}.txt frequency onoise_spectrum
.endc
.end
""".format(vdd=vdd, tag=tag)
    open(path, "w").write(body)
    return path


def read_wrdata(path):
    data = np.loadtxt(path)
    if data.ndim == 1:
        data = data.reshape(1, -1)
    # wrdata writes scale then value, and for complex AC a real/imag pair.
    freq = data[:, 0]
    # wrdata repeats the scale. The last column is the plotted value.
    val = data[:, -1]
    return freq, val


def interp(freq, val, f0):
    return float(np.interp(f0, freq, val))


def pwl(bits, fs, vdd, path, delay):
    # Hold each bit for one clock. Start after the reset release.
    lines = []
    t = delay
    prev = 0.0
    lines.append("0 %.4f" % prev)
    for bit in bits:
        level = vdd if bit > 0 else 0.0
        lines.append("%.12e %.4f" % (t, prev))
        lines.append("%.12e %.4f" % (t + 200e-12, level))
        prev = level
        t += 1.0 / fs
    lines.append("%.12e %.4f" % (t, prev))
    open(path, "w").write("\n".join(lines) + "\n")
    return t


def tran_deck(fs, ref36, vdd, iunit, bits, tag, vg, vcas):
    period = 1.0 / fs
    n = len(bits)
    tstop = 80e-9 + (n + 4) * period
    pwl_path = os.path.join(WORK, "bits_%s.txt" % tag)
    pwl_text = pwl(bits, fs, vdd, pwl_path, 60e-9)
    pwl_inline = " ".join(open(pwl_path).read().split())
    path = os.path.join(WORK, "tran_%s.sp" % tag)
    body = header("mos_tt", "res_typ", "cap_typ", 27) + """
vdd vdd 0 {vdd}
vss vss 0 0
vg vg 0 {vg}
vcas vcas 0 {vcas}
vref36 ref_36 0 {refv}
vrstb reset_b 0 pwl(0 0 20n 0 21n {vdd})
vclk clk 0 pulse(0 {vdd} 40n 200p 200p {thigh} {period})
vdaci dac_i 0 pwl({pwl})
xchi dac_i clk ref_36 reset_b vg vcas out_i vdd vdd 0 tx_fir_ch
xfi out_i vdd 0 tx_fir_filt
.control
set noaskquit
tran 0.2n {tstop} 0 0.2n
wrdata tran_{tag}.txt time v(out_i) i(vdd)
.endc
.end
""".format(
        vdd=vdd,
        vg=vg,
        vcas=vcas,
        refv=(vdd if ref36 else 0.0),
        thigh=0.5 * period - 200e-12,
        period=period,
        pwl=pwl_inline,
        tstop=tstop,
        tag=tag,
    )
    open(path, "w").write(body)
    return path, tstop


def spectrum_from_tran(path, fs, t_start):
    data = np.loadtxt(path)
    t = data[:, 0]
    # wrdata repeats the scale. v(out_i) is the fourth column.
    v = data[:, 3]
    # Resample at the clock, mid-interval after the retimer delay.
    n = int((t[-1] - t_start) * fs) - 2
    ts = t_start + (np.arange(n) + 0.5) / fs
    ys = np.interp(ts, t, v)
    ys = ys - np.mean(ys)
    f, p = p41.psd_density(ys, fs)
    return f, p, ys


def main():
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    os.makedirs(WORK, exist_ok=True)
    subprocess.run(["xschem", "-x", "-n", "tx_fir_dac.sch"], cwd=HERE, check=True)
    lines = []
    commit = open(PDK_COMMIT).read().strip()
    say(lines, "# P4.2 Part B TX FIR DAC and filter schematic")
    say(lines, "")
    say(lines, "PDK %s. ngspice schematic netlist from xschem [SCH]." % commit)
    say(lines, "Cell W/L 8 um / 8 um. Filter rhigh and MIM. Both tap banks, selected by ref_36.")
    say(lines, "Pin thermal is the I and Q filter noise, path gain 0.449, added in power [HAND from SCH].")
    say(lines, "The gate is 3.66 nV/rtHz.")
    say(lines, "")

    say(lines, "| Corner | Temp C | VDD V | R ohm | fc MHz | Droop 100 kHz dB | Filter nV/rtHz at 2 MHz | Pin nV/rtHz | vs 3.66 |")
    say(lines, "|---|---:|---:|---:|---:|---:|---:|---:|---|")
    thermal_fail = []
    for cname, mos, res, cap, vdd, temp in CORNERS:
        tag = "%s_%d" % (cname, temp)
        ngspice(filter_deck(mos, res, cap, vdd, temp, tag))
        freq, mag = read_wrdata(os.path.join(WORK, "filt_%s.txt" % tag))
        rdc = interp(freq, mag, freq[0])
        # Corner frequency where magnitude falls to 1/sqrt(2) of the low-frequency value.
        target = rdc / math.sqrt(2.0)
        idx = int(np.argmin(np.abs(mag - target)))
        fc = float(freq[idx])
        g5 = interp(freq, mag, 5e3)
        g100 = interp(freq, mag, 100e3)
        droop = 20.0 * math.log10(g100 / g5)
        nf, nv = read_wrdata(os.path.join(WORK, "noise_%s.txt" % tag))
        n2 = interp(nf, nv, 2e6)
        pin = n2 * PATH_GAIN * math.sqrt(2.0)
        ok = pin * 1e9 <= THERMAL_GATE
        if not ok:
            thermal_fail.append(tag)
        say(lines, "| %s | %d | %.2f | %.1f | %.3f | %.3f | %.2f | %.2f | %s |"
            % (cname, temp, vdd, rdc, fc / 1e6, droop, n2 * 1e9, pin * 1e9,
               "meet" if ok else "miss"))

    say(lines, "")
    say(lines, "Transient, tt, 27 C, -6 dBFS tone, 5 kHz. One record per clock.")
    # 2048 clocks give a 15.6 kHz bin at 32 MHz. The 2 MHz density uses a 40 kHz window.
    n_bits = 512
    for fs, ref36, iunit, tag, vg, vcas in (
        (32e6, False, I_UNIT_32, "32", 0.2557, 0.5412),
        (36e6, True, I_UNIT_36, "36", 0.2420, 0.5124),
    ):
        bits = p41.sdm_bits(fs, n_bits, p41.AMP, p41.F_TONE)
        deck, tstop = tran_deck(fs, ref36, 1.20, iunit, bits, tag, vg, vcas)
        say(lines, "Running transient %s MHz, tstop %.3e s." % (tag, tstop))
        ngspice(deck)
        f, p, ys = spectrum_from_tran(os.path.join(WORK, "tran_%s.txt" % tag), fs, 2e-6)
        vrms = float(np.sqrt(np.mean(ys ** 2)))
        n2 = p41.dbc_hz(f, p, p41.F_TONE, 2e6)
        say(lines, "fs %s MHz swing %.3f V rms, 2 MHz %.2f dBc/Hz [SCH]." % (tag, vrms, n2))
        for off in range(1, 11):
            dbc = p41.dbc_hz(f, p, p41.F_TONE, off * 1e6)
            say(lines, "  offset %d MHz %.2f dBc/Hz %.2f dBm/Hz" % (off, dbc, -5.0 + dbc))

    data = np.loadtxt(os.path.join(WORK, "tran_32.txt"))
    # Current column depends on wrdata layout. Report the last supply sample if present.
    say(lines, "Transient files written under analog/tx/sch/out/p42_sch.")
    if thermal_fail:
        say(lines, "Pin thermal misses: " + ", ".join(thermal_fail))
    else:
        say(lines, "Pin thermal meets 3.66 nV/rtHz at the simulated corners.")
    open(OUT, "w").write("\n".join(lines) + "\n")
    print("Wrote", OUT, flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
