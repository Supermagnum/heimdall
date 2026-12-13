#!/usr/bin/env python3
"""P3.2 — generate RX mixer schematics / netlists (D25 / D28 / D29).

VHF: 8-phase harmonic-reject passive mixer.
  Weights ≈ cos(k·45°): |w|∈{1, √2/2} with signs via differential IF
  (mix_ip / mix_in). Ports if_i / if_q are positive TIA nodes; if_ib / if_qb
  are the complementary sides (diff = if_i − if_ib).

UHF: 4-phase 25 % duty passive IQ (differential I/Q).
TIA input: first model (R||C after IF coupling caps).
LO CMOS drivers sized for switch gates.

Run: python3 -u build_mixer.py
"""
from __future__ import annotations

import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from xsch_lib import Sch, write_sym  # noqa: E402

L = "0.13u"
# |cos| = 1 → W_U; |cos| = √2/2 → W_H
W_U = "20u"
NG_U = 4
W_H = "14u"   # ≈ 20 * 0.707
NG_H = 4
W_PDRV = "4u"
W_NDRV = "2u"
RTIA = "2k"
CTIA = "0.5p"
CIF = "5p"


def _vhf_vacask() -> str:
    # cos(k*45°): +1,+0.707,0,−0.707,−1,−0.707,0,+0.707
    # + → mix_ip, − → mix_in; skip zero (k=2,6).
    lines = [
        "// rx_mixer_vhf P3.2 — 8-phase HR passive [D29]",
        "subckt rx_mixer_vhf (rf if_i if_ib if_q if_qb vdd vss lo0 lo1 lo2 lo3 lo4 lo5 lo6 lo7)",
    ]
    # Non-inverting buffer (inv → inv) so loc follows lo.
    for i in range(8):
        lines.append(
            f"  d1{i}p (mid{i} lo{i} vdd vdd) sg13_lv_pmos w={W_PDRV} l={L} ng=1"
        )
        lines.append(
            f"  d1{i}n (mid{i} lo{i} vss vss) sg13_lv_nmos w={W_NDRV} l={L} ng=1"
        )
        lines.append(
            f"  d2{i}p (loc{i} mid{i} vdd vdd) sg13_lv_pmos w={W_PDRV} l={L} ng=2"
        )
        lines.append(
            f"  d2{i}n (loc{i} mid{i} vss vss) sg13_lv_nmos w={W_NDRV} l={L} ng=2"
        )
    # Dedicated switches per path (no shared RF devices between I and Q).
    # I: cos(k·45°) — + → mix_ip, − → mix_in; skip k=2,6 (weight 0).
    # Q: sin(k·45°) — + → mix_qp, − → mix_qn; skip k=0,4.
    lines += [
        f"  iu0 (rf loc0 mix_ip vss) sg13_lv_nmos w={W_U} l={L} ng={NG_U}",
        f"  ih1 (rf loc1 mix_ip vss) sg13_lv_nmos w={W_H} l={L} ng={NG_H}",
        f"  ih7 (rf loc7 mix_ip vss) sg13_lv_nmos w={W_H} l={L} ng={NG_H}",
        f"  iu4 (rf loc4 mix_in vss) sg13_lv_nmos w={W_U} l={L} ng={NG_U}",
        f"  ih3 (rf loc3 mix_in vss) sg13_lv_nmos w={W_H} l={L} ng={NG_H}",
        f"  ih5 (rf loc5 mix_in vss) sg13_lv_nmos w={W_H} l={L} ng={NG_H}",
        f"  qu2 (rf loc2 mix_qp vss) sg13_lv_nmos w={W_U} l={L} ng={NG_U}",
        f"  qh1 (rf loc1 mix_qp vss) sg13_lv_nmos w={W_H} l={L} ng={NG_H}",
        f"  qh3 (rf loc3 mix_qp vss) sg13_lv_nmos w={W_H} l={L} ng={NG_H}",
        f"  qu6 (rf loc6 mix_qn vss) sg13_lv_nmos w={W_U} l={L} ng={NG_U}",
        f"  qh5 (rf loc5 mix_qn vss) sg13_lv_nmos w={W_H} l={L} ng={NG_H}",
        f"  qh7 (rf loc7 mix_qn vss) sg13_lv_nmos w={W_H} l={L} ng={NG_H}",
        # Baseband hold caps on mix nodes (passive mixer).
        f"  cbb_ip (mix_ip vss) capacitor c=2p",
        f"  cbb_in (mix_in vss) capacitor c=2p",
        f"  cbb_qp (mix_qp vss) capacitor c=2p",
        f"  cbb_qn (mix_qn vss) capacitor c=2p",
        f"  cif_ip (mix_ip if_i) capacitor c={CIF}",
        f"  cif_in (mix_in if_ib) capacitor c={CIF}",
        f"  cif_qp (mix_qp if_q) capacitor c={CIF}",
        f"  cif_qn (mix_qn if_qb) capacitor c={CIF}",
        f"  rtia_i (if_i vss) resistor r={RTIA}",
        f"  rtia_ib (if_ib vss) resistor r={RTIA}",
        f"  rtia_q (if_q vss) resistor r={RTIA}",
        f"  rtia_qb (if_qb vss) resistor r={RTIA}",
        f"  ctia_i (if_i vss) capacitor c={CTIA}",
        f"  ctia_ib (if_ib vss) capacitor c={CTIA}",
        f"  ctia_q (if_q vss) capacitor c={CTIA}",
        f"  ctia_qb (if_qb vss) capacitor c={CTIA}",
        "ends",
    ]
    return "\n".join(lines) + "\n"


def _uhf_vacask() -> str:
    lines = [
        "// rx_mixer_uhf P3.2 — 4-phase 25% passive IQ differential",
        "subckt rx_mixer_uhf (rf if_i if_ib if_q if_qb vdd vss lo0 lo1 lo2 lo3)",
    ]
    for i in range(4):
        lines.append(
            f"  d1{i}p (mid{i} lo{i} vdd vdd) sg13_lv_pmos w={W_PDRV} l={L} ng=1"
        )
        lines.append(
            f"  d1{i}n (mid{i} lo{i} vss vss) sg13_lv_nmos w={W_NDRV} l={L} ng=1"
        )
        lines.append(
            f"  d2{i}p (loc{i} mid{i} vdd vdd) sg13_lv_pmos w={W_PDRV} l={L} ng=2"
        )
        lines.append(
            f"  d2{i}n (loc{i} mid{i} vss vss) sg13_lv_nmos w={W_NDRV} l={L} ng=2"
        )
    lines += [
        f"  s0 (rf loc0 mix_ip vss) sg13_lv_nmos w={W_U} l={L} ng={NG_U}",
        f"  s2 (rf loc2 mix_in vss) sg13_lv_nmos w={W_U} l={L} ng={NG_U}",
        f"  s1 (rf loc1 mix_qp vss) sg13_lv_nmos w={W_U} l={L} ng={NG_U}",
        f"  s3 (rf loc3 mix_qn vss) sg13_lv_nmos w={W_U} l={L} ng={NG_U}",
        f"  cif_ip (mix_ip if_i) capacitor c={CIF}",
        f"  cif_in (mix_in if_ib) capacitor c={CIF}",
        f"  cif_qp (mix_qp if_q) capacitor c={CIF}",
        f"  cif_qn (mix_qn if_qb) capacitor c={CIF}",
        f"  rtia_i (if_i vss) resistor r={RTIA}",
        f"  rtia_ib (if_ib vss) resistor r={RTIA}",
        f"  rtia_q (if_q vss) resistor r={RTIA}",
        f"  rtia_qb (if_qb vss) resistor r={RTIA}",
        f"  ctia_i (if_i vss) capacitor c={CTIA}",
        f"  ctia_ib (if_ib vss) capacitor c={CTIA}",
        f"  ctia_q (if_q vss) capacitor c={CTIA}",
        f"  ctia_qb (if_qb vss) capacitor c={CTIA}",
        "ends",
    ]
    return "\n".join(lines) + "\n"


def build_vhf() -> None:
    path = os.path.join(HERE, "rx_mixer_vhf.sch")
    s = Sch("rx_mixer_vhf", path)
    s.title("rx_mixer_vhf_P32_HR8")
    ports = [
        "rf", "if_i", "if_ib", "if_q", "if_qb", "vdd", "vss",
    ] + [f"lo{i}" for i in range(8)]
    for p in ports:
        s.iopin(p, side="left" if not p.startswith("if") else "right")
    s.nmos("su0", "rf", "loc0", "mix_ip", "vss", W_U, L, NG_U)
    s.nmos("sh1", "rf", "loc1", "mix_ip", "vss", W_H, L, NG_H)
    s.nmos("su4", "rf", "loc4", "mix_in", "vss", W_U, L, NG_U)
    s.nmos("su2", "rf", "loc2", "mix_qp", "vss", W_U, L, NG_U)
    s.pmos("d10p", "mid0", "lo0", "vdd", "vdd", W_PDRV, L, 1)
    s.nmos("d10n", "mid0", "lo0", "vss", "vss", W_NDRV, L, 1)
    s.pmos("d20p", "loc0", "mid0", "vdd", "vdd", W_PDRV, L, 2)
    s.nmos("d20n", "loc0", "mid0", "vss", "vss", W_NDRV, L, 2)
    s.capa("cif_ip", "mix_ip", "if_i", CIF)
    s.res("rtia_i", "if_i", "vss", RTIA)
    s.capa("ctia_i", "if_i", "vss", CTIA)
    s.write()
    write_sym(os.path.join(HERE, "rx_mixer_vhf.sym"), "rx_mixer_vhf", ports)
    nl = os.path.join(HERE, "netlists", "rx_mixer_vhf.inc")
    os.makedirs(os.path.dirname(nl), exist_ok=True)
    open(nl, "w").write(_vhf_vacask())
    print(f"wrote {path}")
    print(f"wrote {nl}")


def build_uhf() -> None:
    path = os.path.join(HERE, "rx_mixer_uhf.sch")
    s = Sch("rx_mixer_uhf", path)
    s.title("rx_mixer_uhf_P32_IQ4")
    ports = [
        "rf", "if_i", "if_ib", "if_q", "if_qb", "vdd", "vss",
        "lo0", "lo1", "lo2", "lo3",
    ]
    for p in ports:
        s.iopin(p, side="left" if not p.startswith("if") else "right")
    s.nmos("s0", "rf", "loc0", "mix_ip", "vss", W_U, L, NG_U)
    s.nmos("s2", "rf", "loc2", "mix_in", "vss", W_U, L, NG_U)
    s.nmos("s1", "rf", "loc1", "mix_qp", "vss", W_U, L, NG_U)
    s.nmos("s3", "rf", "loc3", "mix_qn", "vss", W_U, L, NG_U)
    s.pmos("d10p", "mid0", "lo0", "vdd", "vdd", W_PDRV, L, 1)
    s.nmos("d10n", "mid0", "lo0", "vss", "vss", W_NDRV, L, 1)
    s.pmos("d20p", "loc0", "mid0", "vdd", "vdd", W_PDRV, L, 2)
    s.nmos("d20n", "loc0", "mid0", "vss", "vss", W_NDRV, L, 2)
    s.capa("cif_ip", "mix_ip", "if_i", CIF)
    s.res("rtia_i", "if_i", "vss", RTIA)
    s.capa("ctia_i", "if_i", "vss", CTIA)
    s.write()
    write_sym(os.path.join(HERE, "rx_mixer_uhf.sym"), "rx_mixer_uhf", ports)
    nl = os.path.join(HERE, "netlists", "rx_mixer_uhf.inc")
    open(nl, "w").write(_uhf_vacask())
    print(f"wrote {path}")
    print(f"wrote {nl}")


def main() -> None:
    build_vhf()
    build_uhf()
    print(
        f"half-weight W ratio = {float(W_H[:-1])/float(W_U[:-1]):.3f} "
        f"(target {math.sqrt(2)/2:.3f})"
    )


if __name__ == "__main__":
    main()
