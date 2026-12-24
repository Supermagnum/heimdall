#!/usr/bin/env python3
"""P4.3 TX weighted FIR DAC schematic check [SCH].

Rebuilds the xschem netlist, runs the filter corners and the DC span
corners, and writes analog/tx/sch/out/summary_p43_sch.txt from those runs
and from the stored 4096-bit spectra when those waveform files are present.

Run inside hpretl/iic-osic-tools:2026.10 from analog/tx/sch:
  python3 -u run_p43_sch.py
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
import run_p43_weighted_fir as p43

OUT = os.path.join(HERE, "out", "summary_p43_sch_rerun.txt")
WORK = os.path.join(HERE, "out", "p43_sch")
MODELS = "/foss/pdks/ihp-sg13g2/libs.tech/ngspice/models"
NET = os.path.join(HERE, "simulations", "tx_fir_dac.spice")
PDK_COMMIT = "/foss/pdks/ihp-sg13g2/COMMIT"
PATH_GAIN = 0.1257 / 0.28
THERMAL_GATE = 3.66
VREF = 0.786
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
    subprocess.run(["xschem", "-x", "-n", "tx_fir_dac.sch"], cwd=HERE, check=True)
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
    if proc.returncode != 0:
        raise RuntimeError(text[-2500:])
    return text


def parse_print(text, name):
    match = re.search(r"^%s\s*=\s*([-+0-9.eE]+)" % re.escape(name), text, re.M)
    if not match:
        raise RuntimeError("missing %s\n%s" % (name, text[-1500:]))
    return float(match.group(1))


def read_wrdata(path):
    data = np.loadtxt(path)
    if data.ndim == 1:
        data = data.reshape(1, -1)
    return data[:, 0], data[:, -1]


def interp(freq, val, f0):
    return float(np.interp(f0, freq, val))


def filter_corner(net, mos, res, cap, vdd, temp, tag):
    path = os.path.join(WORK, "filt_%s.sp" % tag)
    body = """* p43 filter
.lib {models}/cornerMOSlv.lib {mos}
.lib {models}/cornerRES.lib {res}
.lib {models}/cornerCAP.lib {cap}
.temp {temp}
.include {net}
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
""".format(models=MODELS, mos=mos, res=res, cap=cap, temp=temp, net=net, vdd=vdd, tag=tag)
    open(path, "w").write(body)
    ngspice(path)
    freq, mag = read_wrdata(os.path.join(WORK, "filt_%s.txt" % tag))
    rdc = interp(freq, mag, freq[0])
    target = rdc / math.sqrt(2.0)
    idx = int(np.argmin(np.abs(mag - target)))
    fc = float(freq[idx])
    droop = 20.0 * math.log10(interp(freq, mag, 100e3) / interp(freq, mag, 5e3))
    nf, nv = read_wrdata(os.path.join(WORK, "noise_%s.txt" % tag))
    n2 = interp(nf, nv, 2e6)
    pin = n2 * PATH_GAIN * math.sqrt(2.0)
    return rdc, fc, droop, n2, pin


def tap_lines(weights, prefix, vdd, high):
    lines = []
    for k, wt in enumerate(weights):
        if wt == 0:
            continue
        mag = abs(int(wt))
        # high code: positive tap steers to out, negative tap steers to dump.
        out_on = high if wt > 0 else (not high)
        gout = vdd if out_on else 0.0
        gdump = 0.0 if out_on else vdd
        lines.append("Xms%s_%d n%s_%d vg vss vss sg13_lv_nmos w=8u l=8u ng=1 m=%d mm_ok=0" % (prefix, k, prefix, k, mag))
        lines.append("Xmc%s_%d w%s_%d vcas n%s_%d vss sg13_lv_nmos w=8u l=8u ng=1 m=%d mm_ok=0" % (prefix, k, prefix, k, prefix, k, mag))
        lines.append("Xmo%s_%d out g%s_%d w%s_%d vss sg13_lv_nmos w=8u l=0.5u ng=1 m=%d mm_ok=0" % (prefix, k, prefix, k, prefix, k, mag))
        lines.append("Xmd%s_%d vdd g%s_%dn w%s_%d vss sg13_lv_nmos w=8u l=0.5u ng=1 m=%d mm_ok=0" % (prefix, k, prefix, k, prefix, k, mag))
        lines.append("vg%s_%d g%s_%d 0 %.2f" % (prefix, k, prefix, k, gout))
        lines.append("vg%s_%dn g%s_%dn 0 %.2f" % (prefix, k, prefix, k, gdump))
    return lines


def span_corner(net, mos, res, cap, vdd, temp, fs, high):
    tag = "%d_%s_%d_%s" % (fs, mos[-2:], temp, "hi" if high else "lo")
    weights = p43.W32 if fs == 32 else p43.W36
    prefix = "32" if fs == 32 else "36"
    ref36 = 0.0 if fs == 32 else vdd
    path = os.path.join(WORK, "dc_%s.sp" % tag)
    body = [
        "* p43 dc",
        ".lib %s/cornerMOSlv.lib %s" % (MODELS, mos),
        ".lib %s/cornerRES.lib %s" % (MODELS, res),
        ".lib %s/cornerCAP.lib %s" % (MODELS, cap),
        ".temp %d" % temp,
        ".include %s" % net,
        "vdd vdd 0 %.2f" % vdd,
        "vss vss 0 0",
        "vref vref 0 %.4f" % VREF,
        "vref36 ref_36 0 %.2f" % ref36,
        "xbias vref ref_36 vg vcas vdd vss tx_fir_bias",
        "xfi out vdd vss tx_fir_filt",
    ]
    body.extend(tap_lines(weights, prefix, vdd, high))
    body.extend([
        ".control",
        "set noaskquit",
        "op",
        "print v(out) v(vg) v(vcas) v(xbias.vsense) i(vdd)",
        ".endc",
        ".end",
    ])
    open(path, "w").write("\n".join(body) + "\n")
    text = ngspice(path)
    return {
        "out": parse_print(text, "v(out)"),
        "vg": parse_print(text, "v(vg)"),
        "vcas": parse_print(text, "v(vcas)"),
        "vsense": parse_print(text, "v(xbias.vsense)"),
        "ivdd": abs(parse_print(text, "i(vdd)")),
    }


def spectrum_rows(path, fs, ncol):
    data = np.loadtxt(path)
    t = data[:, 0]
    v = data[:, ncol]
    t_start = 3e-6
    n = int((t[-1] - t_start) * fs) - 2
    ts = t_start + (np.arange(n) + 0.5) / fs
    ys = np.interp(ts, t, v)
    x = np.arange(n)
    yd = ys - np.polyval(np.polyfit(x, ys, 1), x)
    f, p = p41.psd_density(yd, fs)
    rows = []
    for off in range(1, 11):
        dens = math.sqrt(p41.density_at(f, p, 5e3 + off * 1e6))
        dbc = 10.0 * math.log10((dens * dens) / (0.28 * 0.28))
        rows.append((dens, dbc))
    return rows


def total_dbm(dbc):
    lin = 10 ** (dbc / 10.0) + 10 ** (-157.70 / 10.0) + 10 ** (-143.7 / 10.0)
    return -5.0 + 10.0 * math.log10(lin)


def main():
    os.makedirs(WORK, exist_ok=True)
    lines = []
    commit = open(PDK_COMMIT).read().strip()
    net = spice_netlist()
    say(lines, "# P4.3 TX weighted FIR DAC schematic rerun")
    say(lines, "")
    say(lines, "PDK %s. Filter corners and DC span corners [SCH]." % commit)
    say(lines, "")
    say(lines, "| Corner | Temp C | R ohm | fc MHz | Droop dB | Pin nV/rtHz | vs 3.66 |")
    say(lines, "|---|---:|---:|---:|---:|---:|---|")
    for cname, mos, res, cap, vdd, temp in CORNERS:
        tag = "%s_%d" % (cname, temp)
        rdc, fc, droop, n2, pin = filter_corner(net, mos, res, cap, vdd, temp, tag)
        say(lines, "| %s | %d | %.1f | %.3f | %.3f | %.2f | %s |"
            % (cname, temp, rdc, fc / 1e6, droop, pin * 1e9,
               "meet" if pin * 1e9 <= THERMAL_GATE else "miss"))
    say(lines, "")
    say(lines, "| Clock MHz | Corner | Temp C | Span V | Level dB | Supply mA |")
    say(lines, "|---:|---|---:|---:|---:|---:|")
    for fs in (32, 36):
        ref = None
        stored = []
        for cname, mos, res, cap, vdd, temp in CORNERS:
            hi = span_corner(net, mos, res, cap, vdd, temp, fs, True)
            lo = span_corner(net, mos, res, cap, vdd, temp, fs, False)
            span = lo["out"] - hi["out"]
            stored.append((cname, temp, span, hi["ivdd"]))
            if cname == "tt" and temp == 27:
                ref = span
        for cname, temp, span, ivdd in stored:
            level = 20.0 * math.log10(span / ref)
            say(lines, "| %d | %s | %d | %.4f | %+.2f | %.3f |"
                % (fs, cname, temp, span, level, ivdd * 1e3))
    spectra = (
        ("ideal", os.path.join(HERE, "out", "spectrum32_ideal_4096b.txt"), 32e6, 3),
        ("drawn", os.path.join(HERE, "out", "spectrum32_4096.txt"), 32e6, 3),
        ("weighted32", os.path.join(WORK, "spectrum32_w4096.txt"), 32e6, 3),
        ("weighted36", os.path.join(WORK, "spectrum36_w4096.txt"), 36e6, 3),
    )
    say(lines, "")
    for name, path, fs, ncol in spectra:
        if not os.path.exists(path):
            say(lines, "Spectrum %s is not present. The 4096-bit transient was not rerun." % name)
            continue
        rows = spectrum_rows(path, fs, ncol)
        say(lines, "Spectrum %s, 2 MHz %.2f dBc/Hz, total %.2f dBm/Hz [SCH]."
            % (name, rows[1][1], total_dbm(rows[1][1])))
    open(OUT, "w").write("\n".join(lines) + "\n")
    print("Wrote", OUT, flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
