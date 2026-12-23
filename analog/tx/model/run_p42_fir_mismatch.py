#!/usr/bin/env python3
"""P4.2 Part A - FIR current-cell mismatch Monte Carlo [SCH/MODEL].

Unit-cell current mismatch comes from ngspice with the PDK
mos_tt_mismatch section. The FIR Monte Carlo applies that sigma to the
P4.1 clock-specific moving-average chain.

Run inside hpretl/iic-osic-tools:2026.10 from the repo root:
  python3 -u analog/tx/model/run_p42_fir_mismatch.py
"""
from __future__ import annotations

import math
import os
import re
import subprocess

import numpy as np

import run_p41_fir_dac as p41

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "summary_p42_mismatch.txt")
WORK = os.path.join(HERE, "out", "p42_mm")
MODELS = "/foss/pdks/ihp-sg13g2/libs.tech/ngspice/models"
PDK_COMMIT = "/foss/pdks/ihp-sg13g2/COMMIT"

# DAC full-scale peak sets the -6 dBFS tone peak at half of full scale.
# P4.1 tone peak is 0.198 mA into 2000 ohm, so DAC full scale is 0.396 mA.
I_FS = 0.396e-3
N_CELL_MC = 400
N_FIR_MC = 200
GATE_DBM = -147.0
LO_DBC = -143.7
THERMAL_DBC = -150.73
SIZES = (
    (0.5e-6, 1.0e-6),
    (1.0e-6, 2.0e-6),
    (2.0e-6, 2.0e-6),
    (4.0e-6, 2.0e-6),
    (4.0e-6, 4.0e-6),
    (6.0e-6, 6.0e-6),
    (8.0e-6, 8.0e-6),
    (10.0e-6, 10.0e-6),
)
CLOCKS = (
    (32e6, (16, 16)),
    (36e6, (18, 18)),
)


def say(lines, text=""):
    print(text, flush=True)
    lines.append(text)


def ngspice(deck_path):
    proc = subprocess.run(
        ["ngspice", "-b", deck_path],
        cwd=os.path.dirname(deck_path),
        capture_output=True,
        text=True,
    )
    text = (proc.stdout or "") + "\n" + (proc.stderr or "")
    if proc.returncode != 0:
        raise RuntimeError("ngspice failed on %s\n%s" % (deck_path, text[-2000:]))
    return text


def parse_named(text, name):
    vals = []
    pat = re.compile(r"^%s\s*=\s*([-+0-9.eE]+)" % re.escape(name), re.M)
    for match in pat.finditer(text):
        vals.append(float(match.group(1)))
    return vals


def cell_deck(path, w, l, vg, mm_ok, runs, i_target):
    body = """* P4.2 current-cell mismatch
.lib {models}/cornerMOSlv.lib mos_tt_mismatch
.temp 27
vg vg 0 {vg}
vc vc 0 0.90
vd1 vd1 0 1.00
vd2 vd2 0 1.00
xm1 n1 vg 0 0 sg13_lv_nmos w={w} l={l} ng=1 m=1 mm_ok={mm}
xmc1 vd1 vc n1 0 sg13_lv_nmos w={w} l={l} ng=1 m=1 mm_ok={mm}
xm2 n2 vg 0 0 sg13_lv_nmos w={w} l={l} ng=1 m=1 mm_ok={mm}
xmc2 vd2 vc n2 0 sg13_lv_nmos w={w} l={l} ng=1 m=1 mm_ok={mm}
.control
set noaskquit
let run = 0
dowhile run < {runs}
  reset
  op
  print i(vd1) i(vd2)
  let run = run + 1
end
.endc
.end
""".format(
        models=MODELS, vg=vg, w=w, l=l, mm=mm_ok, runs=runs
    )
    open(path, "w").write(body)
    return i_target


def measure_nominal(w, l, i_target):
    os.makedirs(WORK, exist_ok=True)
    path = os.path.join(WORK, "nom.sp")
    lo, hi = 0.05, 0.90
    best = None
    for _ in range(14):
        mid = 0.5 * (lo + hi)
        cell_deck(path, w, l, mid, 0, 1, i_target)
        text = ngspice(path)
        ids = parse_named(text, "i(vd1)")
        if not ids:
            raise RuntimeError("nominal current missing\n" + text[-1500:])
        current = abs(ids[-1])
        best = (mid, current)
        if current > i_target:
            hi = mid
        else:
            lo = mid
    return best


def measure_sigma(w, l, vg, i_target):
    path = os.path.join(WORK, "mc.sp")
    cell_deck(path, w, l, vg, 1, N_CELL_MC, i_target)
    text = ngspice(path)
    i1 = np.abs(np.array(parse_named(text, "i(vd1)")))
    i2 = np.abs(np.array(parse_named(text, "i(vd2)")))
    if len(i1) < N_CELL_MC or len(i2) < N_CELL_MC:
        raise RuntimeError("mismatch samples missing: %d %d" % (len(i1), len(i2)))
    samples = np.concatenate((i1[:N_CELL_MC], i2[:N_CELL_MC]))
    mean = float(np.mean(samples))
    sigma = float(np.std(samples, ddof=1) / mean)
    pair = (i1[:N_CELL_MC] - i2[:N_CELL_MC]) / (0.5 * (i1[:N_CELL_MC] + i2[:N_CELL_MC]))
    sigma_pair = float(np.std(pair, ddof=1) / math.sqrt(2.0))
    return mean, sigma, sigma_pair, samples


def int_weights(lengths):
    h = np.array([1], dtype=np.int64)
    for length in lengths:
        h = np.convolve(h, np.ones(length, dtype=np.int64))
    return h


def mismatch_weights(weights, sigma, rng):
    drawn = np.empty(len(weights), dtype=np.float64)
    for i, weight in enumerate(weights):
        # Independent unit cells. Tap error falls as 1/sqrt(weight).
        err = rng.normal(0.0, sigma / math.sqrt(float(weight)), size=1)[0]
        drawn[i] = float(weight) * (1.0 + err)
    return drawn


def null_depth_db(weights, fs, f_null):
    k = np.arange(len(weights))
    dc = abs(np.sum(weights))
    tone = abs(np.exp(-2j * np.pi * f_null * k / fs) @ weights)
    return 20.0 * math.log10(max(tone, 1e-30) / dc)


def chain_density(bits, fs, weights):
    h = weights / np.sum(weights)
    y = p41.apply_chain(bits, fs, h, p41.ORDER, p41.FC_HZ)
    f, p = p41.psd_density(y, fs)
    return f, p


def dbm_from_dbc(dbc, att_db=0.0):
    return p41.P_OUT_DBM - att_db + dbc


def percentile(vals, pct):
    return float(np.percentile(np.asarray(vals, dtype=np.float64), pct))


def main():
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    os.makedirs(WORK, exist_ok=True)
    lines = []
    commit = open(PDK_COMMIT).read().strip()
    say(lines, "# P4.2 Part A FIR current-cell mismatch")
    say(lines, "")
    say(lines, "PDK %s. ngspice mos_tt_mismatch, tt, 27 C, cell pair, mm_ok=1 [SCH]." % commit)
    say(lines, "PDK NMOS: delvto 0.0039/sqrt(m*l*w*1e12) V, factuo 0.005/sqrt(area), dw 4 nm, dl 2 nm [DS].")
    say(lines, "Area in that formula is in um^2. One-sigma values.")
    say(lines, "DAC full-scale peak %.3f mA per channel. Unit current is full scale divided by the tap sum [HAND from P4.1 level plan]."
        % (I_FS * 1e3))
    say(lines, "Cell Monte Carlo runs %d. FIR Monte Carlo runs %d." % (N_CELL_MC, N_FIR_MC))
    say(lines, "Absolute gate %.1f dBm/Hz at 2 MHz at the pin. TX_ATT 0 signal -5 dBm." % GATE_DBM)
    say(lines, "Thermal -150.73 dBc/Hz is the P4.1 hand budget until the schematic noise run [HAND].")
    say(lines, "LO -143.7 dBc/Hz is recorded only at 2 MHz [MODEL]. Other offsets report baseband only.")
    say(lines, "")

    # Bias and mismatch at the smaller unit current, 36 MHz.
    i_unit = I_FS / 324.0
    say(lines, "Unit current used for the cell Monte Carlo is the 36 MHz value, %.3f uA [HAND]."
        % (i_unit * 1e6))
    say(lines, "")
    say(lines, "| W um | L um | area um2 | vg V | Id uA | sigma Id % | pair sigma % | PDK Vth sigma mV |")
    say(lines, "|---:|---:|---:|---:|---:|---:|---:|---:|")
    cell_rows = []
    for w, l in SIZES:
        vg, id_nom = measure_nominal(w, l, i_unit)
        mean, sigma, sigma_pair, _ = measure_sigma(w, l, vg, i_unit)
        area = w * l * 1e12
        vth = 0.0039 / math.sqrt(area) * 1e3
        cell_rows.append(dict(w=w, l=l, area=area, vg=vg, mean=mean, sigma=sigma,
                              sigma_pair=sigma_pair, vth=vth, id_nom=id_nom))
        say(lines, "| %.2f | %.2f | %.2f | %.3f | %.3f | %.3f | %.3f | %.2f |"
            % (w * 1e6, l * 1e6, area, vg, mean * 1e6, 100.0 * sigma,
               100.0 * sigma_pair, vth))

    bits = {}
    ideal = {}
    say(lines, "")
    say(lines, "Ideal chain, no mismatch [MODEL].")
    say(lines, "")
    say(lines, "| fs MHz | Null depth dB | Chain 2 MHz dBc/Hz |")
    say(lines, "|---:|---:|---:|")
    for fs, lengths in CLOCKS:
        bits[fs] = p41.sdm_bits(fs, p41.N, p41.AMP, p41.F_TONE)
        weights = int_weights(lengths).astype(np.float64)
        ideal[fs] = weights
        f, p = chain_density(bits[fs], fs, weights)
        n2 = p41.dbc_hz(f, p, p41.F_TONE, p41.OFFSET)
        say(lines, "| %.0f | %.2f | %.2f |" % (fs / 1e6, null_depth_db(weights, fs, 2e6), n2))

    rng = np.random.default_rng(42)
    say(lines, "")
    say(lines, "FIR mismatch uses the measured cell sigma. Each tap is independent unit cells [MODEL].")
    say(lines, "Null depth is the FIR transfer at 2 MHz relative to DC. Chain noise includes ZOH and the 1.0 MHz filter.")
    say(lines, "")
    say(lines, "| W/L um | fs MHz | Null worst dB | Null 99% dB | 2 MHz worst dBc/Hz | 2 MHz 99% dBc/Hz | 2 MHz 99% dBm/Hz |")
    say(lines, "|---|---:|---:|---:|---:|---:|---:|")
    fir_rows = []
    for cell in cell_rows:
        for fs, lengths in CLOCKS:
            weights0 = ideal[fs]
            nulls = []
            noises = []
            for _ in range(N_FIR_MC):
                drawn = mismatch_weights(weights0, cell["sigma"], rng)
                nulls.append(null_depth_db(drawn, fs, 2e6))
                f, p = chain_density(bits[fs], fs, drawn)
                noises.append(p41.dbc_hz(f, p, p41.F_TONE, p41.OFFSET))
            # Null depth is negative. The worst fill is the largest (least negative) value.
            # The 99 percent fill is the 99th percentile of the null-depth values.
            row = dict(
                cell=cell,
                fs=fs,
                null_worst=max(nulls),
                null_p99=percentile(nulls, 99),
                noise_worst=max(noises),
                noise_p99=percentile(noises, 99),
            )
            fir_rows.append(row)
            say(lines, "| %.1f/%.1f | %.0f | %.2f | %.2f | %.2f | %.2f | %.2f |"
                % (cell["w"] * 1e6, cell["l"] * 1e6, fs / 1e6,
                   row["null_worst"], row["null_p99"],
                   row["noise_worst"], row["noise_p99"],
                   dbm_from_dbc(row["noise_p99"])))

    # Choose the smallest cell whose worse-clock 99 percent chain noise,
    # combined with thermal and LO, stays at least 0.4 dB under the gate.
    chosen = None
    say(lines, "")
    say(lines, "| W/L um | Worse 2 MHz 99% dBc/Hz | Total with thermal and LO dBm/Hz | Margin to -147 dB |")
    say(lines, "|---|---:|---:|---:|")
    for cell in cell_rows:
        rows = [r for r in fir_rows if r["cell"] is cell]
        worse = max(r["noise_p99"] for r in rows)
        total_dbc = p41.power_sum_db(worse, THERMAL_DBC, LO_DBC)
        total_dbm = dbm_from_dbc(total_dbc)
        margin = GATE_DBM - total_dbm
        say(lines, "| %.1f/%.1f | %.2f | %.2f | %.2f |"
            % (cell["w"] * 1e6, cell["l"] * 1e6, worse, total_dbm, margin))
        if chosen is None and margin >= 0.4:
            chosen = cell
            chosen_worse = worse
            chosen_total_dbm = total_dbm
            chosen_margin = margin

    if chosen is None:
        chosen = cell_rows[-1]
        rows = [r for r in fir_rows if r["cell"] is chosen]
        chosen_worse = max(r["noise_p99"] for r in rows)
        chosen_total_dbm = dbm_from_dbc(p41.power_sum_db(chosen_worse, THERMAL_DBC, LO_DBC))
        chosen_margin = GATE_DBM - chosen_total_dbm
        say(lines, "No cell met the -147 dBm/Hz gate with 0.4 dB margin. The largest cell is carried forward and the miss is reported.")
    else:
        say(lines, "")
        say(lines, "Chosen cell W/L %.1f/%.1f um, unit MOS area %.2f um2. Margin %.2f dB [SCH/MODEL]."
            % (chosen["w"] * 1e6, chosen["l"] * 1e6, chosen["area"], chosen_margin))
        say(lines, "The selection uses a 0.4 dB margin under the -147 dBm/Hz gate.")

    # Offset scan on the chosen cell, worse of the two clocks at each offset,
    # using 99 percent mismatch noise. LO is added only at 2 MHz.
    say(lines, "")
    say(lines, "Offset scan for the chosen cell. Noise is the 99 percent FIR mismatch result.")
    say(lines, "Thermal is held at the P4.1 pin budget. Offsets other than 2 MHz have no recorded LO value.")
    say(lines, "")
    say(lines, "| Offset MHz | fs MHz | SDM 99% dBc/Hz | Baseband dBm/Hz | Total dBm/Hz | vs -147 |")
    say(lines, "|---:|---:|---:|---:|---:|---|")
    flags = []
    offset_store = {}
    for fs, lengths in CLOCKS:
        offset_store[fs] = {}
        weights0 = ideal[fs]
        draws = [mismatch_weights(weights0, chosen["sigma"], rng) for _ in range(N_FIR_MC)]
        spectra = []
        for drawn in draws:
            spectra.append(chain_density(bits[fs], fs, drawn))
        for off_mhz in range(1, 11):
            noises = []
            for f, p in spectra:
                noises.append(p41.dbc_hz(f, p, p41.F_TONE, off_mhz * 1e6))
            p99 = percentile(noises, 99)
            offset_store[fs][off_mhz] = p99
            bb = p41.power_sum_db(p99, THERMAL_DBC)
            if off_mhz == 2:
                total = p41.power_sum_db(bb, LO_DBC)
                total_dbm = dbm_from_dbc(total)
            else:
                total_dbm = dbm_from_dbc(bb)
            flag = "above" if total_dbm > GATE_DBM else "meet"
            if flag == "above":
                flags.append((fs, off_mhz, total_dbm))
            say(lines, "| %d | %.0f | %.2f | %.2f | %.2f | %s |"
                % (off_mhz, fs / 1e6, p99, dbm_from_dbc(bb), total_dbm, flag))

    say(lines, "")
    say(lines, "TX_ATT scan at 2 MHz. SDM, filter thermal and LO are taken to fall with the attenuation [HAND].")
    say(lines, "")
    say(lines, "| TX_ATT dB | Signal dBm | Total dBm/Hz | vs -147 |")
    say(lines, "|---:|---:|---:|---|")
    for step in range(16):
        att = 2.0 * step
        total_dbm = chosen_total_dbm - att
        say(lines, "| %.0f | %.1f | %.2f | %s |"
            % (att, -5.0 - att, total_dbm, "meet" if total_dbm <= GATE_DBM else "above"))

    # Area and current. One source and one cascode at the cell W/L, two switches
    # at W and 0.5 um. Both clocks keep separate weight banks. Drawn MOS area only.
    src_area = chosen["area"]
    sw_area = (chosen["w"] * 1e6) * 0.5
    unit_draw = 2.0 * src_area + 2.0 * sw_area
    units_iq = 2.0 * (256 + 324)
    content_mm2 = units_iq * unit_draw / 1e6
    say(lines, "")
    say(lines, "FIR area uses both tap banks, I and Q. Source and cascode use the cell W/L. Each switch is W by 0.5 um [HAND].")
    say(lines, "Unit source %.2f um2. Unit cell drawn %.2f um2. Weight-units I+Q both banks %.0f. Drawn content %.4f mm2."
        % (src_area, unit_draw, units_iq, content_mm2))
    say(lines, "FIR full-scale current %.3f mA per channel, %.3f mA I+Q [HAND]. Bias mirrors are extra and are counted in the schematic run."
        % (I_FS * 1e3, 2.0 * I_FS * 1e3))
    say(lines, "P4.1 quoted 0.198 mA per channel. That figure is the -6 dBFS tone peak, half of the DAC full-scale peak.")
    if flags:
        say(lines, "Offsets above -147 dBm/Hz: " + ", ".join(
            "%.0f MHz at %d MHz (%.2f)" % (fs / 1e6, off, val) for fs, off, val in flags))
    else:
        say(lines, "No scanned offset is above -147 dBm/Hz for the chosen cell.")

    meta = os.path.join(WORK, "chosen.txt")
    open(meta, "w").write("%.6e %.6e %.6e %.6e\n" % (
        chosen["w"], chosen["l"], chosen["sigma"], i_unit))
    open(OUT, "w").write("\n".join(lines) + "\n")
    print("Wrote", OUT, flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
