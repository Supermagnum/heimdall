#!/usr/bin/env python3
"""P3.4 — CT 1-bit Σ-Δ leaf start (CIFB-3, RZ DAC, fs=f_ref).

Owner decision: 3rd-order CIFB, 1-bit, RZ feedback, fs = 32/36 MHz.
This writes the first xschem / vacask skeleton (integrators + 1-bit + RZ
DAC placeholders). Full sizing / transient DR is the next leaf step.

Run: python3 -u build_ctsd.py
"""
from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from xsch_lib import Sch, write_sym  # noqa: E402

L = "0.13u"
L_OTA = "2.0u"
# First-cut integrator OTA (shared with AAF scale); Cint set for a·fs map later
W_TAIL = "10u"
NG_TAIL = 1
W_IN = "40u"
NG_IN = 4
W_LOAD = "40u"
NG_LOAD = 2
W_CM = "4u"
CINT = "2p"
# Feedback DAC resistors (NRZ placeholder; RZ switch added in sim decks)
RDAC = "10k"


def _ota() -> str:
    return "\n".join([
        "// rx_ctsd_ota — FD cascode for CT integrator",
        "subckt rx_ctsd_ota (inp inn outp outn vdd vss)",
        "  rcmh (vdd vcm) resistor r=20k",
        "  rcml (vcm vss) resistor r=20k",
        "  mref (nbias nbias vss vss) sg13_lv_nmos w=4u l=1.0u ng=1",
        "  rbias (vdd nbias) resistor r=30k",
        f"  mtail (tail nbias vss vss) sg13_lv_nmos w={W_TAIL} l={L_OTA} ng={NG_TAIL}",
        f"  minp (xip inp tail vss) sg13_lv_nmos w={W_IN} l={L_OTA} ng={NG_IN}",
        f"  minn (xin inn tail vss) sg13_lv_nmos w={W_IN} l={L_OTA} ng={NG_IN}",
        "  rnd1 (vdd vncas) resistor r=12k",
        "  mnd1 (n1 n1 vss vss) sg13_lv_nmos w=4u l=1.0u ng=1",
        "  mnd2 (vncas vncas n1 vss) sg13_lv_nmos w=4u l=1.0u ng=1",
        f"  mcn_p (outp vncas xip vss) sg13_lv_nmos w={W_IN} l={L_OTA} ng={NG_IN}",
        f"  mcn_n (outn vncas xin vss) sg13_lv_nmos w={W_IN} l={L_OTA} ng={NG_IN}",
        f"  mlp (outp vcmfb vdd vdd) sg13_lv_pmos w={W_LOAD} l={L_OTA} ng={NG_LOAD}",
        f"  mln (outn vcmfb vdd vdd) sg13_lv_pmos w={W_LOAD} l={L_OTA} ng={NG_LOAD}",
        "  rcm1 (outp vsense) resistor r=200k",
        "  rcm2 (outn vsense) resistor r=200k",
        f"  mct (ctail nbias vss vss) sg13_lv_nmos w={W_CM} l={L_OTA} ng=1",
        f"  mep (nplus vsense ctail vss) sg13_lv_nmos w={W_CM} l={L_OTA} ng=1",
        f"  men (nminus vcm ctail vss) sg13_lv_nmos w={W_CM} l={L_OTA} ng=1",
        f"  mpd (nplus nplus vdd vdd) sg13_lv_pmos w={W_CM} l={L_OTA} ng=1",
        f"  mpm (nminus nplus vdd vdd) sg13_lv_pmos w={W_CM} l={L_OTA} ng=1",
        "  rcmfb (nminus vcmfb) resistor r=1k",
        "  ccmfb (vcmfb vss) capacitor c=0.5p",
        "ends",
        "",
    ]) + "\n"


def _leaf() -> str:
    """CIFB-3 skeleton: 3 integrators, summer into quantizer port, DAC Rfbs."""
    return "\n".join([
        "// rx_ctsd_iq — one channel CT Σ-Δ CIFB-3 (leaf start)",
        "// Ports: ainp/ainn analog in; clk / clkb for RZ; bit / bitb 1-bit out;",
        "// vrefp/vrefn DAC refs. Quantizer = clocked comparator (placeholder).",
        "subckt rx_ctsd (ainp ainn bit bitb clk clkb vrefp vrefn vdd vss)",
        "  x1 (ainp ainn x1p x1n vdd vss) rx_ctsd_ota",
        f"  c1p (x1p ainn) capacitor c={CINT}",
        f"  c1n (x1n ainp) capacitor c={CINT}",
        "  x2 (x1p x1n x2p x2n vdd vss) rx_ctsd_ota",
        f"  c2p (x2p x1n) capacitor c={CINT}",
        f"  c2n (x2n x1p) capacitor c={CINT}",
        "  x3 (x2p x2n x3p x3n vdd vss) rx_ctsd_ota",
        f"  c3p (x3p x2n) capacitor c={CINT}",
        f"  c3n (x3n x2p) capacitor c={CINT}",
        # 1-bit quantizer placeholder: hard limiter via cross-coupled latch + clk
        "  mqp (bit clk x3p vss) sg13_lv_nmos w=4u l=0.13u ng=1",
        "  mqn (bitb clk x3n vss) sg13_lv_nmos w=4u l=0.13u ng=1",
        "  mqp2 (bit bitb vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1",
        "  mqn2 (bitb bit vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1",
        "  mqpn (bit bitb vss vss) sg13_lv_nmos w=2u l=0.13u ng=1",
        "  mqnn (bitb bit vss vss) sg13_lv_nmos w=2u l=0.13u ng=1",
        # RZ DAC: clkb gates return-to-CM; NRZ R from bit to int1 input (CIFB a1)
        f"  rdac_p (vrefp mid_dp) resistor r={RDAC}",
        f"  rdac_n (vrefn mid_dn) resistor r={RDAC}",
        "  srz_p (mid_dp clkb ainp vss) sg13_lv_nmos w=8u l=0.13u ng=2",
        "  srz_n (mid_dn clkb ainn vss) sg13_lv_nmos w=8u l=0.13u ng=2",
        "  sbit_p (mid_dp bit ainp vss) sg13_lv_nmos w=8u l=0.13u ng=2",
        "  sbit_n (mid_dn bitb ainn vss) sg13_lv_nmos w=8u l=0.13u ng=2",
        "ends",
        "",
    ]) + "\n"


def build() -> None:
    nl = os.path.join(HERE, "netlists", "rx_ctsd.inc")
    open(nl, "w").write(_ota() + _leaf())
    print(f"wrote {nl}")

    path = os.path.join(HERE, "rx_ctsd.sch")
    s = Sch("rx_ctsd", path)
    s.title("rx_ctsd_P34_CIFB3_RZ_leaf")
    ports = [
        "ainp", "ainn", "bit", "bitb", "clk", "clkb",
        "vrefp", "vrefn", "vdd", "vss",
    ]
    for p in ports:
        s.iopin(p, side="left" if p.startswith("a") or p in ("vdd", "vss", "clk", "clkb") else "right")
    s.capa("c1p", "x1p", "ainn", CINT)
    s.nmos("mtail", "tail", "nbias", "vss", "vss", W_TAIL, L_OTA, NG_TAIL)
    s.write()
    write_sym(os.path.join(HERE, "rx_ctsd.sym"), "rx_ctsd", ports)
    print(f"wrote {path}")
    print("CTSD leaf start: CIFB-3 + RZ DAC skeleton (sizing TBD)")


if __name__ == "__main__":
    build()
