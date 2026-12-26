#!/usr/bin/env python3
"""P4.5 TX schematic checks: clock-tree skew, filter corners, short transients.

Run inside hpretl/iic-osic-tools:2026.10 from analog/tx/sch:
  python3 -u run_p45_sch.py netlist
  python3 -u run_p45_sch.py skew
  python3 -u run_p45_sch.py probe
  python3 -u run_p45_sch.py noise
  python3 -u run_p45_sch.py ttone
  python3 -u run_p45_sch.py corners
  python3 -u run_p45_sch.py case tt 27 32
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

WORK = os.path.join(HERE, "out", "p45_sch")
MODELS = "/foss/pdks/ihp-sg13g2/libs.tech/ngspice/models"
NET_SRC = os.path.join(HERE, "simulations", "tx_fir_dac.spice")
PDK_COMMIT = "/foss/pdks/ihp-sg13g2/COMMIT"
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
NTAP = {32: 17, 36: 19}


def say(text=""):
    print(text, flush=True)


def spice_netlist():
    os.makedirs(WORK, exist_ok=True)
    proc = subprocess.run(
        ["xschem", "-x", "-n", "-s", "tx_fir_dac.sch"],
        cwd=HERE,
        capture_output=True,
        text=True,
    )
    if proc.returncode != 0:
        proc = subprocess.run(
            ["xschem", "-x", "-n", "-s", "-q", "tx_fir_dac.sch"],
            cwd=HERE,
            capture_output=True,
            text=True,
        )
    if not os.path.exists(NET_SRC):
        raise RuntimeError("xschem did not write %s\n%s" % (NET_SRC, proc.stderr[-1500:]))
    src = open(NET_SRC).read().splitlines()
    out = []
    for line in src:
        if line.startswith("**."):
            out.append(line[2:])
        elif line.startswith("**"):
            out.append("*" + line[2:])
        else:
            out.append(line)
    text = "\n".join(out) + "\n"
    open(NET_SRC, "w").write(text)
    path = os.path.join(WORK, "tx_fir_dac.spi")
    open(path, "w").write(text)
    nflop = text.count("sg13g2_dfrbp_1")
    say("netlist %s flops_in_file %d rc %d" % (path, nflop, proc.returncode))
    return path


def ngspice(deck):
    proc = subprocess.run(
        ["ngspice", "-b", deck],
        cwd=WORK,
        capture_output=True,
        text=True,
    )
    text = (proc.stdout or "") + "\n" + (proc.stderr or "")
    log = deck[:-3] + ".log" if deck.endswith(".sp") else deck + ".log"
    open(log, "w").write(text)
    if proc.returncode != 0:
        raise RuntimeError(text[-2500:])
    return text


def parse_print(text, name):
    match = re.search(r"^%s\s*=\s*([-+0-9.eE]+)" % re.escape(name), text, re.M)
    if not match:
        raise RuntimeError("missing %s\n%s" % (name, text[-1800:]))
    return float(match.group(1))


def read_wrdata(path):
    data = np.loadtxt(path)
    if data.ndim == 1:
        data = data.reshape(1, -1)
    return data


def header(mos, res, cap, temp, net):
    return (
        ".lib %s/cornerMOSlv.lib %s\n"
        ".lib %s/cornerRES.lib %s\n"
        ".lib %s/cornerCAP.lib %s\n"
        ".temp %s\n"
        ".include %s\n"
        % (MODELS, mos, MODELS, res, MODELS, cap, temp, net)
    )


def gate_name(k, fs_mhz):
    # Taps 17 and 18 exist only as extra cells. Their switch gate is ge.
    del fs_mhz
    if k >= 17:
        return "ge%d" % k
    return "gc%d" % k


def write_skew(net, fs_mhz):
    period = 1.0e3 / fs_mhz
    high = 0.5 * period
    # Cover the last tap rise, then a later fall of the same pulse.
    tfall = 50.0 + 8.0 * period
    tstop = tfall + NTAP[fs_mhz] * period + 40.0
    path = os.path.join(WORK, "skew_%d.sp" % fs_mhz)
    lines = [
        "* P4.5 clock-tree skew, %d MHz, tt / 27 C" % fs_mhz,
        header("mos_tt", "res_typ", "cap_typ", 27, net),
        "vdd vdd 0 1.2",
        "vss vss 0 0",
        "vref vref 0 %.3f" % VREF,
        "vref36 ref_36 0 %s" % ("1.2" if fs_mhz == 36 else "0"),
        "vrst reset_b 0 pwl(0 0 20n 0 22n 1.2)",
        "vclk clk 0 pulse(0 1.2 40n 200p 200p %.4fn %.4fn)" % (high, period),
        "vdaci dac_i 0 pwl(0 0 40n 0 40.2n 1.2 %.4fn 1.2 %.4fn 0)"
        % (tfall, tfall + 0.2),
        "vdacq dac_q 0 0",
        "xdac dac_i dac_q clk ref_36 reset_b vref vg vcas out_i out_in out_q out_qn vdd vss tx_fir_dac",
        ".control",
        "set noaskquit",
        "save v(clk) v(xdac.xchi.clk_g0) v(xdac.xchi.clk_g1) v(xdac.xchi.clk_g2) v(xdac.xchi.clk_g3)",
        "save v(xdac.xchq.clk_g0) v(xdac.xchq.clk_g3)",
    ]
    for k in range(NTAP[fs_mhz]):
        lines.append("save v(xdac.xchi.%s) v(xdac.xchi.b%d)" % (gate_name(k, fs_mhz), k))
    lines.append("tran 20p %.3fn 0 20p" % tstop)
    lines.append("meas tran tclk when v(clk)=0.6 fall=3")
    for g in range(4):
        lines.append("meas tran tg%d when v(xdac.xchi.clk_g%d)=0.6 rise=3" % (g, g))
    lines.append("meas tran tqg0 when v(xdac.xchq.clk_g0)=0.6 rise=3")
    lines.append("meas tran tqg3 when v(xdac.xchq.clk_g3)=0.6 rise=3")
    for k in range(NTAP[fs_mhz]):
        g = gate_name(k, fs_mhz)
        lines.append("meas tran tr%d when v(xdac.xchi.%s)=0.6 rise=1" % (k, g))
        lines.append("meas tran tf%d when v(xdac.xchi.%s)=0.6 fall=1" % (k, g))
        lines.append("meas tran tq%d when v(xdac.xchi.b%d)=0.6 rise=1" % (k, k))
    lines.append(".endc")
    lines.append(".end")
    open(path, "w").write("\n".join(lines) + "\n")
    return path


def run_skew(net):
    rows = []
    for fs in (32, 36):
        deck = write_skew(net, fs)
        text = ngspice(deck)
        period = 1.0 / (fs * 1e6)
        tclk = parse_print(text, "tclk")
        tg = [parse_print(text, "tg%d" % g) for g in range(4)]
        tqg0 = parse_print(text, "tqg0")
        tqg3 = parse_print(text, "tqg3")
        branch = (max(tg) - min(tg)) * 1e12
        qmatch = abs(tqg0 - tg[0]) * 1e12
        say("skew %d MHz branch %.3f ps q-i clk_g0 %.3f ps q g3-g0 %.3f ps"
            % (fs, branch, qmatch, abs(tqg3 - tqg0) * 1e12))
        rise = []
        fall = []
        for k in range(NTAP[fs]):
            tr = parse_print(text, "tr%d" % k)
            tf = parse_print(text, "tf%d" % k)
            tq = parse_print(text, "tq%d" % k)
            rise.append(tr)
            fall.append(tf)
            say("tap %d rise %.3f ns fall %.3f ns q %.3f ns"
                % (k, tr * 1e9, tf * 1e9, tq * 1e9))
        # Relative switch delay: gate rise minus the ideal k-sample spacing.
        rel_r = [(rise[k] - rise[0] - k * period) for k in range(len(rise))]
        rel_f = [(fall[k] - fall[0] - k * period) for k in range(len(fall))]
        spread_r = (max(rel_r) - min(rel_r)) * 1e12
        spread_f = (max(rel_f) - min(rel_f)) * 1e12
        say("skew %d MHz rise spread %.3f ps fall spread %.3f ps" % (fs, spread_r, spread_f))
        rows.append((fs, branch, spread_r, spread_f, rel_r, rel_f, tclk))
    out = os.path.join(WORK, "delays.txt")
    with open(out, "w") as fh:
        for fs, branch, spread_r, spread_f, rel_r, rel_f, tclk in rows:
            fh.write("clock %d branch_ps %.6f rise_spread_ps %.6f fall_spread_ps %.6f\n"
                     % (fs, branch, spread_r, spread_f))
            fh.write("rise_ps " + " ".join("%.6f" % (v * 1e12) for v in rel_r) + "\n")
            fh.write("fall_ps " + " ".join("%.6f" % (v * 1e12) for v in rel_f) + "\n")
    say("wrote " + out)
    return out


def write_probe(net):
    path = os.path.join(WORK, "time_tt.sp")
    body = """* P4.5 timing probe, full schematic, 2 us
%s
vdd vdd 0 1.2
vss vss 0 0
vref vref 0 %.3f
vref36 ref_36 0 0
vrst reset_b 0 pwl(0 0 20n 0 22n 1.2)
vclk clk 0 pulse(0 1.2 40n 200p 200p 15.625n 31.25n)
vdaci dac_i 0 pulse(0 1.2 80n 200p 200p 200n 400n)
vdacq dac_q 0 0
xdac dac_i dac_q clk ref_36 reset_b vref vg vcas out_i out_in out_q out_qn vdd vss tx_fir_dac
.control
set noaskquit
save v(out_i) v(out_in) i(vdd)
tran 0.5n 2u 0 0.5n
meas tran outp avg v(out_i) from=1.5u to=2u
meas tran ivdd avg i(vdd) from=1.5u to=2u
.endc
.end
""" % (header("mos_tt", "res_typ", "cap_typ", 27, net), VREF)
    open(path, "w").write(body)
    return path


def run_probe(net):
    text = ngspice(write_probe(net))
    say("probe outp %.4f ivdd %.6e" % (parse_print(text, "outp"), parse_print(text, "ivdd")))


def write_noise(net, tag, mos, res, cap, vdd, temp):
    path = os.path.join(WORK, "noise_%s.sp" % tag)
    body = """* P4.5 filter noise %s
%s
vdd vdd 0 %.2f
vss vss 0 0
vin inn 0 0.79 ac 1
xf inn out vdd vss tx_fir_filt
.control
set noaskquit
op
print v(out) i(vdd)
ac dec 20 1k 20meg
let gdb = db(v(out))
meas ac g5k find gdb at=5k
meas ac g100k find gdb at=100k
meas ac g5m find gdb at=5meg
noise v(out) vin dec 4 5meg 10meg
setplot noise1
wrdata noise_%s.txt frequency onoise_spectrum
.endc
.end
""" % (tag, header(mos, res, cap, temp, net), vdd, tag)
    open(path, "w").write(body)
    return path


def run_noise(net):
    for proc, mos, res, cap, vdd, temp in CORNERS:
        tag = "%s%d" % (proc, temp if temp >= 0 else 1000 - temp)
        # tag like tt27, ttm40, tt85
        tag = "%s_%s" % (proc, "m40" if temp < 0 else str(temp))
        text = ngspice(write_noise(net, tag, mos, res, cap, vdd, temp))
        g5 = parse_print(text, "g5k")
        g100 = parse_print(text, "g100k")
        data = read_wrdata(os.path.join(WORK, "noise_%s.txt" % tag))
        # onoise at 5 MHz
        freq = data[:, 0]
        ono = data[:, -1]
        n5 = float(np.interp(5e6, freq, ono))
        say("noise %s droop %.3f dB gain5k %.3f dB n5 %.3f nV diff %.3f nV"
            % (tag, g100 - g5, g5, n5 * 1e9, n5 * math.sqrt(2.0) * 1e9))


def pwl_bits(bits, vdd, t0, period):
    # Times must strictly increase. The first sample is applied at t0.
    parts = ["0 0"]
    level = 0.0
    t = t0
    for bit in bits:
        nxt = vdd if bit > 0 else 0.0
        if nxt != level:
            parts.append("%.12e %.4f" % (t, level))
            parts.append("%.12e %.4f" % (t + 1e-9, nxt))
            level = nxt
        elif t == t0:
            parts.append("%.12e %.4f" % (t, level))
        t += period
    parts.append("%.12e %.4f" % (t, level))
    # Keep each deck line short. A single long PWL line is not reliable.
    lines = ["pwl(" + " ".join(parts[:8])]
    for i in range(8, len(parts), 8):
        lines.append("+ " + " ".join(parts[i:i + 8]))
    lines[-1] = lines[-1] + ")"
    return "\n".join(lines)


def write_tran(net, tag, kind, fs_mhz, mos, res, cap, vdd, temp, bits, tstop):
    period = 1.0 / (fs_mhz * 1e6)
    path = os.path.join(WORK, "%s_%s_%d.sp" % (kind, tag, fs_mhz))
    high = 0.5 * period
    # 200 ps clock edges abort the 36 MHz full-schematic transient.
    edge = 500e-12 if fs_mhz == 36 else 200e-12
    body = """* P4.5 %s %s %d MHz
%s
vdd vdd 0 %.2f
vss vss 0 0
vref vref 0 %.3f
vref36 ref_36 0 %s
vrst reset_b 0 pwl(0 0 20n 0 22n %.2f)
vclk clk 0 pulse(0 %.2f 40n %.3e %.3e %.6e %.6e)
vdaci dac_i 0 %s
vdacq dac_q 0 0
xdac dac_i dac_q clk ref_36 reset_b vref vg vcas out_i out_in out_q out_qn vdd vss tx_fir_dac
%s.control
set noaskquit
save v(out_i) v(out_in) i(vdd)
tran 0.5n %.6e 0 0.5n
wrdata %s_%s_%d.txt time v(out_i) v(out_in) i(vdd)
meas tran ivdd avg i(vdd) from=%.6e to=%.6e
.endc
.end
""" % (
        kind, tag, fs_mhz,
        header(mos, res, cap, temp, net),
        vdd, VREF,
        ("%.2f" % vdd) if fs_mhz == 36 else "0",
        vdd,
        vdd, edge, edge, high, period,
        # 36 MHz aborts if the first data edge is at 40 ns. Start bits at 200 ns.
        pwl_bits(bits, vdd, 200e-9, period),
        # Default transient aborts at 36 MHz on the root clock buffer. Gear completes the record.
        ".options method=gear maxord=2\n" if fs_mhz == 36 else "",
        tstop,
        kind, tag, fs_mhz,
        max(tstop - 8e-6, 0.55 * tstop), tstop,
    )
    open(path, "w").write(body)
    return path


def fit_rms(t, y, f0):
    t = np.asarray(t)
    y = np.asarray(y) - np.mean(y)
    s = np.sin(2.0 * np.pi * f0 * t)
    c = np.cos(2.0 * np.pi * f0 * t)
    a = np.column_stack((s, c))
    coef, _, _, _ = np.linalg.lstsq(a, y, rcond=None)
    amp = math.hypot(float(coef[0]), float(coef[1]))
    return amp / math.sqrt(2.0)


def run_one_tran(net, kind, fs, corner, f_tone, nbits, tstop):
    proc, mos, res, cap, vdd, temp = corner
    tag = "%s_%s" % (proc, "m40" if temp < 0 else str(temp))
    bits01 = (p41.sdm_bits(fs * 1e6, nbits, p41.AMP, f_tone) > 0).astype(np.float64)
    deck = write_tran(net, tag, kind, fs, mos, res, cap, vdd, temp, bits01, tstop)
    text = ngspice(deck)
    data = read_wrdata(os.path.join(WORK, "%s_%s_%d.txt" % (kind, tag, fs)))
    # wrdata writes a leading time column, then time and value for each vector.
    t = data[:, 0]
    values = data[:, 3::2]
    diff = values[:, 0] - values[:, 1]
    if kind == "droop":
        # 100 kHz needs two cycles in the fit window.
        mask = t >= (float(t[-1]) - 20e-6)
    else:
        mask = t >= (0.55 * float(t[-1]))
    rms = fit_rms(t[mask], diff[mask], f_tone)
    ivdd = -parse_print(text, "ivdd")
    return rms, ivdd


def run_corners(net, only_tt=False):
    # Short records: 5 kHz tone and 100 kHz droop, both clocks.
    # The 2 us probe took about 80 s per microsecond, so the windows stay short
    # and the tone uses a sine fit at the known frequency.
    corners = CORNERS[:1] if only_tt else CORNERS
    for corner in corners:
        for fs in (32, 36):
            # 5 kHz needs a long window. An 18 us sine fit reports about 0.10 V
            # rms on a 0.24 V rms tone.
            t5 = 48e-6
            t100 = 32e-6
            n5 = int(round(t5 * fs * 1e6)) + 8
            n100 = int(round(t100 * fs * 1e6)) + 8
            rms5, i5 = run_one_tran(net, "tone", fs, corner, 5e3, n5, t5)
            rms100, i100 = run_one_tran(net, "droop", fs, corner, 100e3, n100, t100)
            droop = 20.0 * math.log10(rms100 / rms5)
            tag = "%s_%s" % (corner[0], "m40" if corner[5] < 0 else str(corner[5]))
            say("corner %s %d MHz tone %.4f Vrms droop %.3f dB i %.3f mA"
                % (tag, fs, rms5, droop, i5 * 1e3))
            del i100


def main():
    os.makedirs(WORK, exist_ok=True)
    commit = open(PDK_COMMIT).read().strip()
    say("PDK " + commit)
    cmd = sys.argv[1] if len(sys.argv) > 1 else "netlist"
    net = os.path.join(WORK, "tx_fir_dac.spi")
    if cmd == "netlist" or not os.path.exists(net):
        net = spice_netlist()
    if cmd == "netlist":
        return
    if cmd == "skew":
        run_skew(net)
    elif cmd == "probe":
        run_probe(net)
    elif cmd == "noise":
        run_noise(net)
    elif cmd == "corners":
        run_corners(net, only_tt=False)
    elif cmd == "ttone":
        run_corners(net, only_tt=True)
    elif cmd == "case":
        proc = sys.argv[2]
        temp = int(sys.argv[3])
        fs = int(sys.argv[4])
        corner = None
        for item in CORNERS:
            if item[0] == proc and item[5] == temp:
                corner = item
        if corner is None:
            raise SystemExit("unknown corner")
        t5 = 48e-6
        t100 = 32e-6
        n5 = int(round(t5 * fs * 1e6)) + 8
        n100 = int(round(t100 * fs * 1e6)) + 8
        rms5, i5 = run_one_tran(net, "tone", fs, corner, 5e3, n5, t5)
        rms100, i100 = run_one_tran(net, "droop", fs, corner, 100e3, n100, t100)
        droop = 20.0 * math.log10(rms100 / rms5)
        tag = "%s_%s" % (proc, "m40" if temp < 0 else str(temp))
        say("corner %s %d MHz tone %.4f Vrms droop %.3f dB i %.3f mA"
            % (tag, fs, rms5, droop, i5 * 1e3))
        del i100
    else:
        raise SystemExit("unknown command " + cmd)


if __name__ == "__main__":
    main()
