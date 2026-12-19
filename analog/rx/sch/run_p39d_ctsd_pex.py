#!/usr/bin/env python3
"""P3.9d — post-layout CT Sigma-Delta SNDR and current [PEX-RC].

One channel rx_ctsd. N=32768, tt/27, VDD 1.20.
The schematic body does not use clkb. The extract keeps the pin.

Run inside the container from analog/rx/sch:
  python3 -u run_p39d_ctsd_pex.py
"""
from __future__ import annotations

import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import run_p32c_hr3 as B  # noqa: E402
import run_p37g_ctsd_hr3 as G  # noqa: E402
import run_p38b_ctsd_remap as R  # noqa: E402
import run_p38n_tia_pex as TP  # noqa: E402

PEX = os.path.abspath(os.path.join(
    HERE, "..", "layout", "p38", "out", "pex_rx_ctsd", "rx_ctsd.pex.spice"))
INC = os.path.join(HERE, "netlists", "rx_ctsd_pex.inc")
OUT = os.path.join(HERE, "out", "summary_p39d_ctsd_pex.txt")
N = 32768
VDIFF = 0.40
VDD = 1.20
PORTS = ["ainp", "ainn", "bit", "bitb", "clk", "clkb",
         "vrefp", "vrefn", "vdd", "vss"]


def say(s: str = "") -> None:
    print(s, flush=True)
    with open(OUT, "a") as fh:
        fh.write(s + "\n")


def convert() -> None:
    body = []
    n_mos = n_r = n_c = n_dev = n_neg = 0
    for raw in open(PEX):
        line = raw.strip()
        if not line or line.startswith("*") or line.startswith("."):
            continue
        if line[0] in "Rr":
            parts = line.split()
            if len(parts) < 4:
                continue
            a, b = TP.sanitize(parts[1]), TP.sanitize(parts[2])
            body.append(f"r{TP.sanitize(parts[0])} ({a} {b}) resistor r={parts[3]}")
            n_r += 1
            continue
        if line[0] in "Cc":
            parts = line.split()
            if len(parts) < 4:
                continue
            a, b = TP.sanitize(parts[1]), TP.sanitize(parts[2])
            if parts[3].startswith("-") or parts[3] in ("0", "0.0"):
                n_neg += 1
                continue
            body.append(
                f"c{TP.sanitize(parts[0])} ({a} {b}) capacitor c={parts[3]}")
            n_c += 1
            continue
        if line[0] not in "Xx":
            continue
        parts = line.split()
        model = ""
        for tok in parts[1:]:
            if tok in ("sg13_lv_nmos", "sg13_lv_pmos", "rhigh", "rppd",
                       "cap_rfcmim"):
                model = tok
                break
        if model in ("sg13_lv_nmos", "sg13_lv_pmos"):
            d, g, s, b = (TP.sanitize(parts[i]) for i in range(1, 5))
            wm = re.search(r"\bw=([0-9.]+u)", line)
            lm = re.search(r"\bl=([0-9.]+u)", line)
            body.append(
                f"x{TP.sanitize(parts[0])} ({d} {g} {s} {b}) {model} "
                f"w={wm.group(1)} l={lm.group(1)}")
            n_mos += 1
        elif model in ("rhigh", "rppd"):
            a, b, bn = (TP.sanitize(parts[i]) for i in range(1, 4))
            wm = re.search(r"\bw=([0-9.]+u)", line)
            lm = re.search(r"\bl=([0-9.]+u)", line)
            body.append(
                f"x{TP.sanitize(parts[0])} ({a} {b} {bn}) {model} "
                f"w={wm.group(1)} l={lm.group(1)}")
            n_dev += 1
        elif model == "cap_rfcmim":
            plus, minus, bn = (TP.sanitize(parts[i]) for i in range(1, 4))
            lm = re.search(r"\bl=([0-9.]+[a-zA-Z]*)", line)
            wm = re.search(r"\bw=([0-9.]+[a-zA-Z]*)", line)
            body.append(
                f"x{TP.sanitize(parts[0])} ({plus} {minus} {bn}) cap_rfcmim "
                f"w={TP.spice_len_to_u(wm.group(1))} "
                f"l={TP.spice_len_to_u(lm.group(1))}")
            n_dev += 1
    cap_nodes, dc_nodes = set(), set()
    for ln in body:
        m = re.match(r"[rcx]\S* \(([^)]+)\)", ln)
        if not m:
            continue
        nodes = m.group(1).split()
        if ln.startswith("c"):
            cap_nodes.update(nodes)
        else:
            dc_nodes.update(nodes)
    bleeds = sorted(n for n in cap_nodes - dc_nodes if n != "0")
    for i, n in enumerate(bleeds):
        body.append(f"rflood{i} ({n} 0) resistor r=1e12")
    port_s = " ".join("0" if p == "vss" else p for p in PORTS)
    inc = (
        "// rx_ctsd PEX-RC [P3.9d]\n"
        f"subckt rx_ctsd_pex ({port_s})\n"
        + "\n".join("  " + ln for ln in body)
        + "\nends\n"
    )
    open(INC, "w").write(inc)
    print(
        f"converted mos={n_mos} R={n_r} C={n_c} pdk={n_dev} "
        f"bleeds={len(bleeds)} dropped_nonpos_c={n_neg}",
        flush=True,
    )


def header() -> str:
    return f"""parameters title="P3.9d ctsd pex"
include "sg13g2_vacask_common.lib"
include "cornerMOSlv.lib" section=mos_tt
include "cornerCAP.lib" section=cap_typ
include "cornerRES.lib" section=res_typ
load "resistor.osdi"
load "capacitor.osdi"
model resistor resistor
model capacitor capacitor
model vsource vsource
model isource isource
ground 0
include "{INC}"
"""


def main() -> int:
    open(OUT, "w").write(
        "# P3.9d post-layout CT Sigma-Delta\n\n"
        "PDK a49358cc; container hpretl/iic-osic-tools:2026.10.\n"
        "One channel. N=32768. tt/27. VDD 1.20.\n"
        "Tone is the P3.8b in-band tone. Vdiff 0.40 V.\n\n"
    )
    convert()
    f_tone = R.inband_tone(N)
    tper = 1.0 / G.FS
    ampl_se = 0.5 * VDIFF
    vrp = 0.6 + G.VREF_HALF
    vrn = 0.6 - G.VREF_HALF
    tstop = N * tper
    tstep = tper / 8.0
    aname = "p39d_ctsd_pex"
    text = (
        header()
        + f"vsup (vdd 0) vsource dc={VDD}\n"
        + "vcm (vcm 0) vsource dc=0.6\n"
        + f"vrefp (vrefp 0) vsource dc={vrp}\n"
        + f"vrefn (vrefn 0) vsource dc={vrn}\n"
        + f'vinp (ainp vcm) vsource type="sine" sinedc=0 ampl={ampl_se} '
        f"freq={f_tone:.6e}\n"
        + f'vinn (ainn vcm) vsource type="sine" sinedc=0 ampl={ampl_se} '
        f"freq={f_tone:.6e} delay={0.5 / max(f_tone, 1):.6e}\n"
        + f'clk (clk 0) vsource type="pulse" val0=0 val1={VDD} '
        f"period={tper:.6e} width={0.5 * tper:.6e} rise=50p fall=50p\n"
        + "clkb_inv_p (clkb clk vdd vdd) sg13_lv_pmos w=2u l=0.13u ng=1\n"
        + "clkb_inv_n (clkb clk 0 0) sg13_lv_nmos w=1u l=0.13u ng=1\n"
        + "xadc (ainp ainn bit bitb clk clkb vrefp vrefn vdd 0) rx_ctsd_pex\n"
        + f"""
control
  abort always
  options temp=27 reltol=1e-3 rawfile="binary" strictsave=1
  save v(bit) i(vsup)
  analysis {aname}_tr tran stop={tstop:.6e} step={tstep:.6e} maxstep={tstep:.6e} icmode="uic"
endc
"""
    )
    say(f"vacask {aname} f={f_tone:.1f} Hz")
    B.run_vacask(aname, text)
    tr = B.raw(f"{aname}_tr")
    ys = G._sample_bits(tr, N, tper, VDD)
    m = G._band_sndr(ys, f_tone)
    tog = int(np.sum(np.abs(np.diff(ys)) > 0.5))
    id_ma = float("nan")
    try:
        key = "vsup:flow(br)"
        names = list(getattr(tr, "names", []) or [])
        if key not in names:
            for k in names:
                if "vsup" in str(k).lower() and "flow" in str(k).lower():
                    key = k
                    break
        iv = np.asarray(tr[key], dtype=float).ravel()
        n0 = len(iv) // 4
        id_ma = abs(float(np.mean(np.real(iv[n0:])))) * 1e3
    except Exception as e:
        say(f"current probe warn: {e}")
    say("")
    say("| Src | SNDR dB | duty | toggles | Id mA | I+Q mA | Tag |")
    say("|---|---:|---:|---:|---:|---:|---|")
    say(
        f"| PEX-RC tt/27 | {m['sndr_db']:.1f} | {m['duty']:.3f} | {tog} | "
        f"{id_ma:.3f} | {2.0 * id_ma:.3f} | PEX-RC |"
    )
    say("")
    say("I+Q is 2 times the one-channel supply current [HAND].")
    say(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
