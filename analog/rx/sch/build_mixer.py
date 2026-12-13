#!/usr/bin/env python3
"""P3.2b — RX mixer schematics / netlists (D25 / D28 / D29).

VHF: three-path Weldon HR for as-built **50 %** lo_vhf_top LO.
  Paths 0° / 45° / 90° with BB resistors 1 : √2 : 1 into the TIA nodes
  (impedance-dominant weighting). Equal switch W. Non-inv LO buffers.

  [SCH] HR3 improves vs P3.2 switch-W (~17 dB) to ~27–30 dB but stays
  below 40 dB: passive sampling + 50 % overlap / finite-Z combining floor.
  AND-derived 12.5 % enables and true virtual-ground TIA left as next step.

UHF: 4-phase 25 % duty passive IQ.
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
W_SW = "20u"
NG_SW = 4
W_PDRV = "4u"
W_NDRV = "2u"
R0 = "500"
R45 = "354"
R90 = "500"
RTIA = "2k"
CTIA = "1p"
CBB = "5p"


def _drivers(n: int) -> list[str]:
    lines = []
    for i in range(n):
        lines += [
            f"  d1{i}p (mid{i} lo{i} vdd vdd) sg13_lv_pmos w={W_PDRV} l={L} ng=1",
            f"  d1{i}n (mid{i} lo{i} vss vss) sg13_lv_nmos w={W_NDRV} l={L} ng=1",
            f"  d2{i}p (loc{i} mid{i} vdd vdd) sg13_lv_pmos w={W_PDRV} l={L} ng=2",
            f"  d2{i}n (loc{i} mid{i} vss vss) sg13_lv_nmos w={W_NDRV} l={L} ng=2",
        ]
    return lines


def _vhf_vacask() -> str:
    lines = [
        "// rx_mixer_vhf P3.2b — 50% LO three-path BB R 1:sqrt2:1 [D29]",
        "subckt rx_mixer_vhf (rf if_i if_ib if_q if_qb vdd vss lo0 lo1 lo2 lo3 lo4 lo5 lo6 lo7)",
    ]
    lines += _drivers(8)
    lines += [
        f"  i0p (rf loc0 bb_i0p vss) sg13_lv_nmos w={W_SW} l={L} ng={NG_SW}",
        f"  i0n (rf loc4 bb_i0n vss) sg13_lv_nmos w={W_SW} l={L} ng={NG_SW}",
        f"  i45p (rf loc1 bb_i45p vss) sg13_lv_nmos w={W_SW} l={L} ng={NG_SW}",
        f"  i45n (rf loc5 bb_i45n vss) sg13_lv_nmos w={W_SW} l={L} ng={NG_SW}",
        f"  i90p (rf loc2 bb_i90p vss) sg13_lv_nmos w={W_SW} l={L} ng={NG_SW}",
        f"  i90n (rf loc6 bb_i90n vss) sg13_lv_nmos w={W_SW} l={L} ng={NG_SW}",
        f"  q0p (rf loc2 bb_q0p vss) sg13_lv_nmos w={W_SW} l={L} ng={NG_SW}",
        f"  q0n (rf loc6 bb_q0n vss) sg13_lv_nmos w={W_SW} l={L} ng={NG_SW}",
        f"  q45p (rf loc3 bb_q45p vss) sg13_lv_nmos w={W_SW} l={L} ng={NG_SW}",
        f"  q45n (rf loc7 bb_q45n vss) sg13_lv_nmos w={W_SW} l={L} ng={NG_SW}",
        f"  q90p (rf loc4 bb_q90p vss) sg13_lv_nmos w={W_SW} l={L} ng={NG_SW}",
        f"  q90n (rf loc0 bb_q90n vss) sg13_lv_nmos w={W_SW} l={L} ng={NG_SW}",
    ]
    for tag in (
        "i0p", "i0n", "i45p", "i45n", "i90p", "i90n",
        "q0p", "q0n", "q45p", "q45n", "q90p", "q90n",
    ):
        lines.append(f"  c_{tag} (bb_{tag} vss) capacitor c={CBB}")
    lines += [
        f"  r_i0p (bb_i0p if_i) resistor r={R0}",
        f"  r_i0n (bb_i0n if_ib) resistor r={R0}",
        f"  r_i45p (bb_i45p if_i) resistor r={R45}",
        f"  r_i45n (bb_i45n if_ib) resistor r={R45}",
        f"  r_i90p (bb_i90p if_i) resistor r={R90}",
        f"  r_i90n (bb_i90n if_ib) resistor r={R90}",
        f"  r_q0p (bb_q0p if_q) resistor r={R0}",
        f"  r_q0n (bb_q0n if_qb) resistor r={R0}",
        f"  r_q45p (bb_q45p if_q) resistor r={R45}",
        f"  r_q45n (bb_q45n if_qb) resistor r={R45}",
        f"  r_q90p (bb_q90p if_q) resistor r={R90}",
        f"  r_q90n (bb_q90n if_qb) resistor r={R90}",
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
    lines += _drivers(4)
    lines += [
        f"  s0 (rf loc0 mix_ip vss) sg13_lv_nmos w={W_SW} l={L} ng={NG_SW}",
        f"  s2 (rf loc2 mix_in vss) sg13_lv_nmos w={W_SW} l={L} ng={NG_SW}",
        f"  s1 (rf loc1 mix_qp vss) sg13_lv_nmos w={W_SW} l={L} ng={NG_SW}",
        f"  s3 (rf loc3 mix_qn vss) sg13_lv_nmos w={W_SW} l={L} ng={NG_SW}",
        f"  cbb_ip (mix_ip vss) capacitor c={CBB}",
        f"  cbb_in (mix_in vss) capacitor c={CBB}",
        f"  cbb_qp (mix_qp vss) capacitor c={CBB}",
        f"  cbb_qn (mix_qn vss) capacitor c={CBB}",
        f"  cif_ip (mix_ip if_i) capacitor c=5p",
        f"  cif_in (mix_in if_ib) capacitor c=5p",
        f"  cif_qp (mix_qp if_q) capacitor c=5p",
        f"  cif_qn (mix_qn if_qb) capacitor c=5p",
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
    s.title("rx_mixer_vhf_P32b_BBR50")
    ports = [
        "rf", "if_i", "if_ib", "if_q", "if_qb", "vdd", "vss",
    ] + [f"lo{i}" for i in range(8)]
    for p in ports:
        s.iopin(p, side="left" if not p.startswith("if") else "right")
    s.nmos("i0p", "rf", "loc0", "bb_i0p", "vss", W_SW, L, NG_SW)
    s.nmos("i45p", "rf", "loc1", "bb_i45p", "vss", W_SW, L, NG_SW)
    s.nmos("i90p", "rf", "loc2", "bb_i90p", "vss", W_SW, L, NG_SW)
    s.res("r_i0p", "bb_i0p", "if_i", R0)
    s.res("r_i45p", "bb_i45p", "if_i", R45)
    s.res("r_i90p", "bb_i90p", "if_i", R90)
    s.pmos("d10p", "mid0", "lo0", "vdd", "vdd", W_PDRV, L, 1)
    s.nmos("d10n", "mid0", "lo0", "vss", "vss", W_NDRV, L, 1)
    s.pmos("d20p", "loc0", "mid0", "vdd", "vdd", W_PDRV, L, 2)
    s.nmos("d20n", "loc0", "mid0", "vss", "vss", W_NDRV, L, 2)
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
    s.nmos("s0", "rf", "loc0", "mix_ip", "vss", W_SW, L, NG_SW)
    s.nmos("s2", "rf", "loc2", "mix_in", "vss", W_SW, L, NG_SW)
    s.nmos("s1", "rf", "loc1", "mix_qp", "vss", W_SW, L, NG_SW)
    s.nmos("s3", "rf", "loc3", "mix_qn", "vss", W_SW, L, NG_SW)
    s.pmos("d10p", "mid0", "lo0", "vdd", "vdd", W_PDRV, L, 1)
    s.nmos("d10n", "mid0", "lo0", "vss", "vss", W_NDRV, L, 1)
    s.capa("cif_ip", "mix_ip", "if_i", "5p")
    s.res("rtia_i", "if_i", "vss", RTIA)
    s.write()
    write_sym(os.path.join(HERE, "rx_mixer_uhf.sym"), "rx_mixer_uhf", ports)
    open(os.path.join(HERE, "netlists", "rx_mixer_uhf.inc"), "w").write(_uhf_vacask())
    print(f"wrote {path}")


def main() -> None:
    build_vhf()
    build_uhf()
    print(f"BB R0/R45 = {float(R0)/float(R45):.3f} (target {math.sqrt(2):.3f})")
    print("Options [HAND]:")
    print("  A BB R 1:sqrt2:1 (built) — ~0.3 mA drivers; ~0.04 mm2; HR3~30 dB floor")
    print("  B AND 12.5% + VG TIA — next; expected >=40 dB [HAND]")
    print("  C LNA gm slices — +1.5-2 mA; ~0.06 mm2; not built")


if __name__ == "__main__":
    main()
