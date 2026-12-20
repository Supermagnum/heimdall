#!/usr/bin/env python3
"""P3.9h LNA schematic: load saturation, corners, IIP3.

Run inside the container from analog/rx/sch:
  python3 -u run_p39h_lna_sch.py
"""
from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import run_p31d_lna as L

OUT = os.path.join(HERE, "out", "summary_p39h_lna_sch.txt")
VCAS = 1.00


def say(s: str = "") -> None:
    print(s, flush=True)
    with open(OUT, "a") as fh:
        fh.write(s + "\n")


def op_save(deck: str) -> str:
    old = "save v(vr_ana2) v(iref) v(vcas) v(rf_out) i(vdd)"
    new = (
        "save i(vdd)\n"
        '  save p("xlna:ms:nsg13_lv_nmos", ids) '
        'p("xlna:ms:nsg13_lv_nmos", vds) '
        'p("xlna:ms:nsg13_lv_nmos", vdss)\n'
        '  save p("xlna:mc:nsg13_lv_nmos", vds) '
        'p("xlna:mc:nsg13_lv_nmos", vdss)\n'
        '  save p("xlna:mload:nsg13_lv_pmos", vds) '
        'p("xlna:mload:nsg13_lv_pmos", vdss) '
        'p("xlna:mload:nsg13_lv_pmos", ids)\n'
        '  save p("xlna:mrep:nsg13_lv_pmos", ids)'
    )
    if old not in deck:
        raise RuntimeError("op save line missing")
    return deck.replace(old, new)


def search(band: str, grid: list) -> tuple:
    best = None
    n = 0
    for l1, c1, l2, c2 in grid:
        L.MATCH[band] = {
            "L1": l1, "C1": c1, "L2": l2, "C2": c2,
            "Q": L.LG_PARTS[band]["Q"],
        }
        m = L.band_metrics(band, 1.20, VCAS, "mos_tt", 27)
        n += 1
        sc = L.score_fb(m["s11_worst"], m["nf_worst"], m["av_ctr"])
        if best is None or sc > best[0]:
            best = (sc, l1, c1, l2, c2, m)
        if n % 50 == 0:
            print(f"{band} search {n}", flush=True)
    say(f"{band} tried {n}")
    return best


def main() -> int:
    open(OUT, "w").write("")
    say("# P3.9h LNA PMOS load schematic")
    say("")
    say("Input and cascode 150u/30, load 1100u/110, replica 112u/11, "
        "stack 14.5u/2, L load 0.5u, vcas 1.00 [SCH].")
    say("Id column is supply current i(vdd), including the replica.")
    say("Headroom gate is Vds >= vdss + 0.1 V on input, cascode and load.")
    say("Chip NF uses NF_REST 8 dB [HAND].")
    say("")
    say("## Headroom")
    say("")
    say("| Corner | Idsup | Idms | Vds ms | vdss ms | margin | "
        "Vds mc | vdss mc | margin | Vds load | vdss load | margin |")
    say("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    head_ok = True
    id_ok = True
    for tag, mos, vdd, temp in L.CORNERS:
        L.run_vacask(f"p39h_op_{tag}_{temp}", op_save(L.deck_op(vdd, VCAS, mos, temp)))
        op = L.raw("op1")

        def g(key: str) -> float:
            return abs(L.rval(op, key))

        idsup = abs(L.rval(op, "vdd:flow(br)")) * 1e3
        idms = g("xlna:ms:nsg13_lv_nmos.ids") * 1e3
        vms = g("xlna:ms:nsg13_lv_nmos.vds")
        vdss = g("xlna:ms:nsg13_lv_nmos.vdss")
        vmc = g("xlna:mc:nsg13_lv_nmos.vds")
        vdsc = g("xlna:mc:nsg13_lv_nmos.vdss")
        vl = g("xlna:mload:nsg13_lv_pmos.vds")
        vdl = g("xlna:mload:nsg13_lv_pmos.vdss")
        ms = vms - vdss - 0.10
        mc = vmc - vdsc - 0.10
        ml = vl - vdl - 0.10
        if min(ms, mc, ml) < 0.0:
            head_ok = False
        if idsup > 4.5:
            id_ok = False
        say(
            f"| {tag}/{temp} | {idsup:.3f} | {idms:.3f} | {vms:.3f} | {vdss:.3f} | "
            f"{ms:.3f} | {vmc:.3f} | {vdsc:.3f} | {mc:.3f} | "
            f"{vl:.3f} | {vdl:.3f} | {ml:.3f} |"
        )
    say("")
    say(f"Headroom gate: {'PASS' if head_ok else 'FAIL'}. "
        f"Supply current gate 4.5 mA: {'PASS' if id_ok else 'FAIL'}.")

    vhf_grid = [
        (l1, c1, l2, c2)
        for l1 in (47e-9, 56e-9, 68e-9, 82e-9, 100e-9)
        for c1 in (4.7e-12, 6.8e-12, 8.2e-12, 10e-12, 12e-12)
        for l2 in (180e-9, 220e-9, 270e-9, 330e-9, 390e-9)
        for c2 in (0.0, 0.5e-12, 1.0e-12)
    ]
    uhf_grid = [
        (l1, c1, l2, c2)
        for l1 in (8.2e-9, 10e-9, 12e-9, 15e-9, 18e-9)
        for c1 in (0.5e-12, 1.0e-12, 1.5e-12, 2.2e-12)
        for l2 in (15e-9, 18e-9, 22e-9, 27e-9, 33e-9)
        for c2 in (0.0, 0.5e-12, 1.0e-12)
    ]
    say("")
    say("## Match search tt/27")
    bv = search("vhf", vhf_grid)
    bu = search("uhf", uhf_grid)
    L.MATCH["vhf"] = {
        "L1": bv[1], "C1": bv[2], "L2": bv[3], "C2": bv[4], "Q": 35.0,
    }
    L.MATCH["uhf"] = {
        "L1": bu[1], "C1": bu[2], "L2": bu[3], "C2": bu[4], "Q": 40.0,
    }
    for band, best in (("vhf", bv), ("uhf", bu)):
        m = best[5]
        say(
            f"{band} L1={best[1]*1e9:.1f}n C1={best[2]*1e12:.2f}p "
            f"L2={best[3]*1e9:.1f}n C2={best[4]*1e12:.2f}p "
            f"worstS11={m['s11_worst']:.2f} worstNF={m['nf_worst']:.2f} "
            f"Av={m['av_ctr']:.2f}"
        )

    say("")
    say("## Windows")
    say("")
    say("| Corner | Band | Idsup mA | Av ctr dB | worst S11 dB | worst NF dB | chip NF dB |")
    say("|---|---|---:|---:|---:|---:|---:|")
    for tag, mos, vdd, temp in L.CORNERS:
        for band in ("vhf", "uhf"):
            m = L.band_metrics(band, vdd, VCAS, mos, temp)
            chip = L.chip_nf(m["nf_worst"], m["av_ctr"])
            say(
                f"| {tag}/{temp} | {band} | {m['id']:.3f} | {m['av_ctr']:.2f} | "
                f"{m['s11_worst']:.2f} | {m['nf_worst']:.2f} | {chip:.2f} |"
            )

    say("")
    say("## IIP3 amp 0.01 V")
    say("")
    say("| Corner | VHF IIP3 dBm | UHF IIP3 dBm |")
    say("|---|---:|---:|")
    for tag, mos, vdd, temp in L.CORNERS:
        vals = []
        for band, df in (("vhf", 1.0e6), ("uhf", 2.0e6)):
            f0 = L.BANDS[band]["f0"]
            L.run_vacask(
                f"p39h_iip3_{band}_{tag}_{temp}",
                L.deck_iip3_tran(band, vdd, VCAS, mos, temp, f0, f0 + df, 0.01),
            )
            vals.append(L.iip3_from_tran(f0, f0 + df, 0.01))

        def fmt(v):
            return "FAIL" if v is None else f"{v:.2f}"

        say(f"| {tag}/{temp} | {fmt(vals[0])} | {fmt(vals[1])} |")
    say("DONE")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
