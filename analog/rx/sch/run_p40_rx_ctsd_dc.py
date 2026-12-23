#!/usr/bin/env python3
"""P4.0 - DC drop at rx_ctsd device sources on the P3.12b PEX netlist [PEX-RC].

Operating point: tt/27, VDD 1.20, inputs at 0.6 V, DAC refs at the P3.12b
levels. Clock held at 0 and at 1.20 V. A supply source is a MOS source
terminal whose node is resistor-connected to the vdd pin or to the vss
pin. Other source nodes within 20 mV of a rail are reported beside that
set. Drop is the pin voltage minus the source voltage on vdd, and the
source voltage minus the pin voltage on vss.

Run inside the container from analog/rx/sch:
  python3 -u run_p40_rx_ctsd_dc.py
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
import run_p39d_ctsd_pex as P  # noqa: E402

INC = os.path.join(HERE, "netlists", "rx_ctsd_pex_p312b.inc")
OUT = os.path.join(HERE, "out", "summary_p40_rx_ctsd_dc.txt")
VDD = 1.20


def say(s: str = "") -> None:
    print(s, flush=True)
    with open(OUT, "a") as fh:
        fh.write(s + "\n")


def parse():
    parent = {}

    def find(n):
        parent.setdefault(n, n)
        while parent[n] != n:
            parent[n] = parent[parent[n]]
            n = parent[n]
        return n

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra

    sources = []
    n_mos = 0
    for raw in open(INC):
        line = raw.strip()
        if line.startswith("r") and " resistor " in line:
            m = re.match(r"r\S+ \((\S+) (\S+)\)", line)
            if m:
                union(m.group(1), m.group(2))
            continue
        if not line.startswith("x") or "sg13_lv_" not in line:
            continue
        m = re.match(
            r"(x\S+) \((\S+) (\S+) (\S+) (\S+)\) (sg13_lv_[np]mos)", line)
        if not m:
            continue
        n_mos += 1
        sources.append((m.group(1), m.group(6), m.group(4)))
        find(m.group(4))
    find("vdd")
    find("0")
    vdd_root = find("vdd")
    vss_root = find("0")
    on_vdd = []
    on_vss = []
    other = []
    for inst, model, src in sources:
        root = find(src)
        if root == vdd_root and root != vss_root:
            on_vdd.append((inst, model, src))
        elif root == vss_root and root != vdd_root:
            on_vss.append((inst, model, src))
        else:
            other.append((inst, model, src))
    return n_mos, on_vdd, on_vss, other


def deck(vclk: float) -> str:
    vrp = 0.6 + G.VREF_HALF
    vrn = 0.6 - G.VREF_HALF
    head = P.header().replace(P.INC, INC)
    return (
        head
        + f"vsup (vdd 0) vsource dc={VDD}\n"
        + "vinp (ainp 0) vsource dc=0.6\n"
        + "vinn (ainn 0) vsource dc=0.6\n"
        + f"vrefp (vrefp 0) vsource dc={vrp}\n"
        + f"vrefn (vrefn 0) vsource dc={vrn}\n"
        + f"vclk (clk 0) vsource dc={vclk}\n"
        + "xadc (ainp ainn bit bitb clk vrefp vrefn vdd 0 tap_p) rx_ctsd_pex\n"
        + f"""
control
  abort always
  options temp=27 reltol=1e-3 rawfile="binary" strictsave=1
  save all
  analysis op1 op
endc
"""
    )


def voltage(tr, node: str) -> float:
    if node == "0":
        return 0.0
    names = [str(k) for k in (getattr(tr, "names", []) or [])]
    for cand in (node, "xadc:" + node):
        if cand in names:
            return float(np.real(np.asarray(tr[cand])).ravel()[0])
    raise KeyError("%s not in the operating-point raw" % node)


def stats(vals):
    arr = np.asarray(vals, dtype=float)
    return float(arr.min()), float(arr.max()), float(arr.mean())


def run_one(vclk, on_vdd, on_vss, other):
    name = "p40_ctsd_dc_clk%d" % int(round(vclk * 10))
    say("vacask %s clk=%.2f" % (name, vclk))
    B.run_vacask(name, deck(vclk))
    tr = B.raw("op1")
    vpin = voltage(tr, "vdd")
    vssp = 0.0
    names = [str(k) for k in tr.names]
    id_key = "vsup:flow(br)" if "vsup:flow(br)" in names else "i(vsup)"
    id_ma = abs(float(np.real(np.asarray(tr[id_key])).ravel()[0])) * 1e3
    rows_vdd = []
    rows_vss = []
    near_vdd = []
    near_vss = []
    internal = []
    for inst, model, src in on_vdd:
        vs = voltage(tr, src)
        rows_vdd.append((1000.0 * (vpin - vs), vs, inst, model, src))
    for inst, model, src in on_vss:
        vs = voltage(tr, src)
        rows_vss.append((1000.0 * (vs - vssp), vs, inst, model, src))
    for inst, model, src in other:
        vs = voltage(tr, src)
        drop_vdd = 1000.0 * (vpin - vs)
        drop_vss = 1000.0 * (vs - vssp)
        if drop_vdd <= 20.0:
            near_vdd.append((drop_vdd, vs, inst, model, src))
        elif drop_vss <= 20.0:
            near_vss.append((drop_vss, vs, inst, model, src))
        else:
            internal.append((vs, inst, model, src))
    return vpin, vssp, id_ma, rows_vdd, rows_vss, near_vdd, near_vss, internal


def report(tag, rows, pin_v):
    drops = [r[0] for r in rows]
    volts = [r[1] for r in rows]
    dmin, dmax, dmean = stats(drops)
    vmin, vmax, vmean = stats(volts)
    worst = max(rows, key=lambda r: r[0])
    say("| %s | %d | %.4f | %.4f | %.4f | %.2f | %.2f | %.2f | %s %s |"
        % (tag, len(rows), vmin, vmax, vmean, dmin, dmax, dmean,
           worst[2], worst[4]))
    return worst


def main() -> int:
    open(OUT, "w").write(
        "# P4.0 rx_ctsd PEX DC source drop\n\n"
        "PDK a49358cc; container hpretl/iic-osic-tools:2026.10.\n"
        "Netlist analog/rx/sch/netlists/rx_ctsd_pex_p312b.inc, from the "
        "P3.12b flat RC extract. tt/27. VDD 1.20. Inputs 0.6 V. "
        "vrefp and vrefn at the P3.12b DAC levels.\n"
        "A source is counted when its node is resistor-connected to the "
        "vdd pin or to the vss pin. Internal stack sources are not supply "
        "sources.\n\n"
    )
    n_mos, on_vdd, on_vss, other = parse()
    say("MOS %d. Supply sources: vdd %d, vss %d. Other sources %d."
        % (n_mos, len(on_vdd), len(on_vss), len(other)))
    worst_all = None
    for vclk in (0.0, 1.20):
        (vpin, vssp, id_ma, rows_vdd, rows_vss,
         near_vdd, near_vss, internal) = run_one(
            vclk, on_vdd, on_vss, other)
        say("")
        say("clk %.2f V. Pin vdd %.4f V, pin vss %.4f V. Id %.3f mA [PEX-RC]."
            % (vclk, vpin, vssp, id_ma))
        say("| Case | Sources | V min | V max | V mean | Drop min mV | "
            "Drop max mV | Drop mean mV | Worst |")
        say("|---|---:|---:|---:|---:|---:|---:|---:|---|")
        groups = (
            ("vdd pin component clk %.2f" % vclk, rows_vdd, "vdd"),
            ("vss pin component clk %.2f" % vclk, rows_vss, "vss"),
        )
        if near_vdd:
            groups += (("other source within 20 mV of vdd clk %.2f" % vclk,
                        near_vdd, "vdd"),)
        if near_vss:
            groups += (("other source within 20 mV of vss clk %.2f" % vclk,
                        near_vss, "vss"),)
        for tag, rows, rail in groups:
            w = report(tag, rows, vpin if rail == "vdd" else vssp)
            item = (w[0], rail, vclk, w[2], w[3], w[4], w[1])
            if worst_all is None or item[0] > worst_all[0]:
                worst_all = item
        if internal:
            volts = [r[0] for r in internal]
            vmin, vmax, vmean = stats(volts)
            say("Other sources more than 20 mV from both rails: %d. "
                "V min %.4f, max %.4f, mean %.4f. These are not supply "
                "sources." % (len(internal), vmin, vmax, vmean))
        else:
            say("Other sources more than 20 mV from both rails: 0.")
    say("")
    say("Worst drop %.2f mV on %s at clk %.2f, device %s %s, node %s, "
        "source %.4f V [PEX-RC]."
        % (worst_all[0], worst_all[1], worst_all[2], worst_all[3],
           worst_all[4], worst_all[5], worst_all[6]))
    if worst_all[0] <= 20.0:
        say("Worst drop is within 20 mV. The supply item can close on this "
            "DC check.")
    else:
        say("Worst drop is above 20 mV. The supply item stays open.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
