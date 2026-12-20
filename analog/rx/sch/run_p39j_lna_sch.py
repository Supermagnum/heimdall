#!/usr/bin/env python3
"""P3.9j LNA schematic with the drain DC servo.

Run inside the container from analog/rx/sch:
  python3 -u run_p39j_lna_sch.py
"""
from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import run_p31d_lna as L

OUT = os.path.join(HERE, "out", "summary_p39j_lna_sch.txt")
VCAS = 1.00


def say(s: str = "") -> None:
    print(s, flush=True)
    with open(OUT, "a") as fh:
        fh.write(s + "\n")


def op_deck(vdd, mos, temp) -> str:
    deck = L.deck_op(vdd, VCAS, mos, temp)
    old = "save v(vr_ana2) v(iref) v(vcas) v(rf_out) i(vdd)"
    new = (
        "save i(vdd)\n"
        '  save v("xlna:drain") v("xlna:vgld") v("xlna:vrep") v("xlna:cas")\n'
        '  save p("xlna:ms:nsg13_lv_nmos", vds) p("xlna:ms:nsg13_lv_nmos", vdss)\n'
        '  save p("xlna:mc:nsg13_lv_nmos", vds) p("xlna:mc:nsg13_lv_nmos", vdss)\n'
        '  save p("xlna:mload:nsg13_lv_pmos", vds) p("xlna:mload:nsg13_lv_pmos", vdss)\n'
        '  save p("xlna:mt_srv:nsg13_lv_nmos", ids)'
    )
    if old not in deck:
        raise RuntimeError("op save line missing")
    return deck.replace(old, new)


def main() -> int:
    open(OUT, "w").write("")
    L.MATCH["vhf"] = {"L1": 75e-9, "C1": 12e-12, "L2": 360e-9, "C2": 0.0, "Q": 35.0}
    L.MATCH["uhf"] = {"L1": 12e-9, "C1": 3.3e-12, "L2": 33e-9, "C2": 0.30e-12, "Q": 40.0}
    say("# P3.9j LNA drain DC servo schematic")
    say("")
    say("Load 1100u/110, replica 112u/11, vcas 1.00 V. Servo senses the drain")
    say("through 2 Meg and 10 pF and trims the load gate. The reference is")
    say("0.85 V at 1.20 V and tracks the supply. A fixed 0.85 V reference")
    say("leaves the ss/85 load margin under 0.1 V [SCH].")
    say("Board match is the PEX match. Schematic S11 is not a gate.")
    say("Headroom gate is Vds >= vdss + 0.1 V on input, cascode and load.")
    say("Chip NF uses NF_REST 8 dB [HAND].")
    say("")
    say("## DC and headroom")
    say("")
    say("| Corner | Id mA | drain V | vgld V | Vds in | margin | Vds cas | margin | Vds load | margin |")
    say("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    head_ok = True
    id_ok = True
    for cname, mos, vdd, temp in L.CORNERS:
        L.run_vacask(f"p39j_op_{cname}_{temp}", op_deck(vdd, mos, temp))
        d = L.raw("op1")
        idm = abs(L.rval(d, "vdd:flow(br)")) * 1e3
        drain = L.rval(d, "xlna:drain")
        vgld = L.rval(d, "xlna:vgld")
        rows = []
        for dev in ("ms", "mc", "mload"):
            kind = "nsg13_lv_pmos" if dev == "mload" else "nsg13_lv_nmos"
            vds = abs(L.rval(d, f"xlna:{dev}:{kind}.vds"))
            vdss = abs(L.rval(d, f"xlna:{dev}:{kind}.vdss"))
            margin = vds - vdss
            rows.extend((vds, margin))
            if margin < 0.1:
                head_ok = False
        if idm > L.ID_MAX_MA:
            id_ok = False
        say(
            f"| {cname}/{temp} | {idm:.3f} | {drain:.3f} | {vgld:.3f} | "
            f"{rows[0]:.3f} | {rows[1]:.3f} | {rows[2]:.3f} | {rows[3]:.3f} | "
            f"{rows[4]:.3f} | {rows[5]:.3f} |"
        )
    say("")
    say(f"Headroom {'PASS' if head_ok else 'MISS'}. Supply {'PASS' if id_ok else 'MISS'}.")
    say("")
    say("## Windows")
    say("")
    say("| Corner | Band | Id mA | Av ctr dB | worst S11 dB | worst NF dB | chip NF dB |")
    say("|---|---|---:|---:|---:|---:|---:|")
    for cname, mos, vdd, temp in L.CORNERS:
        for band in ("vhf", "uhf"):
            freqs = list(L.BANDS[band]["edges"])
            L.run_vacask(
                f"p39j_rf_{band}_{cname}_{temp}",
                L.deck_rf(band, vdd, VCAS, mos, temp, freqs),
            )
            sp, n1, ac, op = L.raw("sp1"), L.raw("n1"), L.raw("ac1"), L.raw("op1")
            import numpy as np
            fac = np.real(np.asarray(sp["frequency"]).ravel())
            idm = abs(L.rval(op, "vdd:flow(br)")) * 1e3
            s11s, avs, nfs = [], [], []
            for f in freqs:
                i = int(np.argmin(np.abs(fac - f)))
                s11s.append(L.db20(L.cval(sp, "s(1,1)", i)))
                avs.append(L.db20(L.cval(ac, "rf_out", i)))
                onoise = float(np.real(np.asarray(n1["onoise"]).ravel()[i]))
                gp = float(np.real(np.asarray(n1["gain"]).ravel()[i]))
                nfs.append(L.nf_from_noise(onoise, gp, temp + 273.15))
            av = avs[1]
            nf = max(nfs)
            say(
                f"| {cname}/{temp} | {band} | {idm:.3f} | {av:.2f} | "
                f"{max(s11s):.2f} | {nf:.2f} | {L.chip_nf(nf, av):.2f} |"
            )
    say("")
    say("## IIP3")
    say("")
    say("amp 0.02, tones f0 +/- 0.5 MHz [SCH].")
    say("")
    say("| Corner | Band | IIP3 dBm |")
    say("|---|---|---:|")
    for cname, mos, vdd, temp in (("tt", "mos_tt", 1.20, 27), ("ss", "mos_ss", 1.08, 85)):
        for band in ("vhf", "uhf"):
            f0 = L.BANDS[band]["f0"]
            f1, f2 = f0 - 0.5e6, f0 + 0.5e6
            L.run_vacask(
                f"p39j_iip3_{band}_{cname}_{temp}",
                L.deck_iip3_tran(band, vdd, VCAS, mos, temp, f1, f2, 0.02),
            )
            val = L.iip3_from_tran(f1, f2, 0.02)
            say(f"| {cname}/{temp} | {band} | {val:.2f} |")
    say("")
    say("DONE")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
