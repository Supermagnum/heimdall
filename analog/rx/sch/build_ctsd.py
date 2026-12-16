#!/usr/bin/env python3
"""P3.5 — CT 1-bit Σ-Δ leaf (CIFB-3, RZ DAC, fs=f_ref).

Coefficient map from summary_p34_ctsd_arch.txt [MODEL]:
  a1=0.04, a2=0.15, a3=0.4 → CT: 1/(Ri Ci) = ai·fs
  Default fs=36 MHz, Ci=2 pF → R1=1/(a1 fs C)= 1/(0.04·36e6·2e-12)=347.2 kΩ
  R2=92.6 kΩ, R3=34.7 kΩ. DAC Rf = R1 (CIFB a1 path).

OTA: FD cascode, sized for GBW ≫ fs (target ≥ 200 MHz) and Id I+Q ≤ 4 mA.
Comparator: continuous regenerative latch (clk for RZ DAC); RZ returns to mid half-period.

Run: python3 -u build_ctsd.py
"""
from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from xsch_lib import Sch, write_sym  # noqa: E402

FS = float(os.environ.get("CTSD_FS", "36e6"))
CINT = float(os.environ.get("CTSD_CINT", "2e-12"))
A1, A2, A3 = 0.04, 0.15, 0.4


def _r_of(a: float) -> str:
    r = 1.0 / (a * FS * CINT)
    if r >= 1e3:
        return f"{r/1e3:.4g}k"
    return f"{r:.4g}"


R1 = _r_of(A1)
R2 = _r_of(A2)
R3 = _r_of(A3)
RDAC = R1  # CIFB input DAC weight ≈ a1
CINT_S = f"{CINT*1e12:.4g}p"

L_OTA = "1.0u"
W_TAIL = "20u"
NG_TAIL = 2
W_IN = "40u"
NG_IN = 4
W_LOAD = "40u"
NG_LOAD = 4
W_CM = "8u"


def _ota() -> str:
    return "\n".join([
        "// rx_ctsd_ota — FD cascode integrator amp (P3.5)",
        "subckt rx_ctsd_ota (inp inn outp outn vdd vss)",
        "  rcmh (vdd vcm) resistor r=20k",
        "  rcml (vcm vss) resistor r=20k",
        "  mref (nbias nbias vss vss) sg13_lv_nmos w=4u l=1.0u ng=1",
        "  rbias (vdd nbias) resistor r=20k",
        f"  mtail (tail nbias vss vss) sg13_lv_nmos w={W_TAIL} l={L_OTA} ng={NG_TAIL}",
        f"  minp (xip inp tail vss) sg13_lv_nmos w={W_IN} l={L_OTA} ng={NG_IN}",
        f"  minn (xin inn tail vss) sg13_lv_nmos w={W_IN} l={L_OTA} ng={NG_IN}",
        "  rnd1 (vdd vncas) resistor r=10k",
        "  mnd1 (n1 n1 vss vss) sg13_lv_nmos w=4u l=1.0u ng=1",
        "  mnd2 (vncas vncas n1 vss) sg13_lv_nmos w=4u l=1.0u ng=1",
        f"  mcn_p (outp vncas xip vss) sg13_lv_nmos w={W_IN} l={L_OTA} ng={NG_IN}",
        f"  mcn_n (outn vncas xin vss) sg13_lv_nmos w={W_IN} l={L_OTA} ng={NG_IN}",
        f"  mlp (outp vcmfb vdd vdd) sg13_lv_pmos w={W_LOAD} l={L_OTA} ng={NG_LOAD}",
        f"  mln (outn vcmfb vdd vdd) sg13_lv_pmos w={W_LOAD} l={L_OTA} ng={NG_LOAD}",
        "  rcm1 (outp vsense) resistor r=100k",
        "  rcm2 (outn vsense) resistor r=100k",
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
    """CIFB-3: Rin → INT1 → R2 → INT2 → R3 → INT3 → comparator; RZ DAC to INT1."""
    return "\n".join([
        "// rx_ctsd — one channel CT Σ-Δ CIFB-3 + RZ DAC (P3.5 sized)",
        f"// fs={FS:.3e} Ci={CINT_S} R1/R2/R3={R1}/{R2}/{R3} Rdac={RDAC}",
        "subckt rx_ctsd (ainp ainn bit bitb clk clkb vrefp vrefn vdd vss)",
        f"  rin_p (ainp n1p) resistor r={R1}",
        f"  rin_n (ainn n1n) resistor r={R1}",
        "  x1 (n1p n1n x1p x1n vdd vss) rx_ctsd_ota",
        f"  c1p (x1p n1n) capacitor c={CINT_S}",
        f"  c1n (x1n n1p) capacitor c={CINT_S}",
        f"  r2p (x1p n2p) resistor r={R2}",
        f"  r2n (x1n n2n) resistor r={R2}",
        "  x2 (n2p n2n x2p x2n vdd vss) rx_ctsd_ota",
        f"  c2p (x2p n2n) capacitor c={CINT_S}",
        f"  c2n (x2n n2p) capacitor c={CINT_S}",
        f"  r3p (x2p n3p) resistor r={R3}",
        f"  r3n (x2n n3n) resistor r={R3}",
        "  x3 (n3p n3n x3p x3n vdd vss) rx_ctsd_ota",
        f"  c3p (x3p n3n) capacitor c={CINT_S}",
        f"  c3n (x3n n3p) capacitor c={CINT_S}",
        # Soft comparator: resistively loaded diff pair + CMOS inverters
        "  mctail (ctail nbias_c vss vss) sg13_lv_nmos w=8u l=0.13u ng=2",
        "  mcref (nbias_c nbias_c vss vss) sg13_lv_nmos w=4u l=1.0u ng=1",
        "  rcbias (vdd nbias_c) resistor r=30k",
        "  mcinp (cp x3p ctail vss) sg13_lv_nmos w=8u l=0.13u ng=2",
        "  mcinn (cn x3n ctail vss) sg13_lv_nmos w=8u l=0.13u ng=2",
        "  rclp (cp vdd) resistor r=10k",
        "  rcln (cn vdd) resistor r=10k",
        "  inv1p (midb cp vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1",
        "  inv1n (midb cp vss vss) sg13_lv_nmos w=2u l=0.13u ng=1",
        "  inv2p (bit midb vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1",
        "  inv2n (bit midb vss vss) sg13_lv_nmos w=2u l=0.13u ng=1",
        "  inv3p (bitb bit vdd vdd) sg13_lv_pmos w=4u l=0.13u ng=1",
        "  inv3n (bitb bit vss vss) sg13_lv_nmos w=2u l=0.13u ng=1",
        # RZ DAC: Rdac from steered tap; clkb returns summing nodes to mid
        f"  rdac_p (tap_p n1p) resistor r={RDAC}",
        f"  rdac_n (tap_n n1n) resistor r={RDAC}",
        "  rmid_p (vrefp vmid) resistor r=10k",
        "  rmid_n (vrefn vmid) resistor r=10k",
        "  mbp (tap_p bitb vrefp vdd) sg13_lv_pmos w=12u l=0.13u ng=4",
        "  mbn (tap_n bit vrefn vss) sg13_lv_nmos w=12u l=0.13u ng=4",
        "  mbp2 (tap_n bitb vrefp vdd) sg13_lv_pmos w=12u l=0.13u ng=4",
        "  mbn2 (tap_p bit vrefn vss) sg13_lv_nmos w=12u l=0.13u ng=4",
        "  srz_p (n1p clkb vmid vss) sg13_lv_nmos w=12u l=0.13u ng=4",
        "  srz_n (n1n clkb vmid vss) sg13_lv_nmos w=12u l=0.13u ng=4",
        "ends",
        "",
    ]) + "\n"


def build() -> None:
    nl = os.path.join(HERE, "netlists", "rx_ctsd.inc")
    open(nl, "w").write(_ota() + _leaf())
    print(f"wrote {nl}")
    print(f"  map: fs={FS/1e6:.0f} MHz Ci={CINT_S} R1={R1} R2={R2} R3={R3}")

    path = os.path.join(HERE, "rx_ctsd.sch")
    s = Sch("rx_ctsd", path)
    s.title(f"rx_ctsd_P35_CIFB3_RZ_fs{FS/1e6:.0f}M")
    ports = [
        "ainp", "ainn", "bit", "bitb", "clk", "clkb",
        "vrefp", "vrefn", "vdd", "vss",
    ]
    for p in ports:
        s.iopin(
            p,
            side="left"
            if p.startswith("a") or p in ("vdd", "vss", "clk", "clkb")
            else "right",
        )
    s.res("rin_p", "ainp", "n1p", R1)
    s.capa("c1p", "x1p", "n1n", CINT_S)
    s.nmos("mtail", "tail", "nbias", "vss", "vss", W_TAIL, L_OTA, NG_TAIL)
    s.write()
    write_sym(os.path.join(HERE, "rx_ctsd.sym"), "rx_ctsd", ports)
    print(f"wrote {path}")


if __name__ == "__main__":
    build()
