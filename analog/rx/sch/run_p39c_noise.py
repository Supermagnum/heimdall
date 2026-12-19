#!/usr/bin/env python3
"""P3.9c — TIA noise shares after the passive RC and the low-gm load [SCH].

TIA contributors are VACASK n(instance) at 100 kHz, PGA00.
The LNA schematic is unchanged, so its P3.9b shares are not remeasured.

Run inside hpretl/iic-osic-tools:2026.10 from analog/rx/sch:
  python3 -u run_p39c_noise.py
"""
from __future__ import annotations

import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import run_p39b_noise as N  # noqa: E402

OUT = os.path.join(HERE, "out", "summary_p39c_noise.txt")


def group_of(inst: str) -> str:
    parts = inst.replace(":", ".").split(".")
    leaf = parts[-2] if len(parts) >= 2 and parts[-1].startswith("nsg13") else parts[-1]
    if leaf in ("mp_p", "mp_n"):
        return "TIA input pair"
    if leaf in ("mn_l1", "mn_l2"):
        return "TIA NMOS load"
    if leaf in ("r0p", "r0n"):
        return "Rf"
    if leaf in ("rs1p", "rs1n"):
        return "passive RC R"
    return "other"


def main() -> int:
    if os.path.isfile(OUT):
        os.remove(OUT)
    N.OUT = OUT
    N.LINES.clear()
    N.group_of = group_of
    N.say("# P3.9c TIA noise breakdown")
    N.say("")
    N.say("Netlist rx_tia_aaf.inc, PGA00. Frequency 100 kHz.")
    N.say("Load L 2.0 um, ng 16. Passive RC 24 kOhm, 16 pF differential.")
    N.say("")
    ok = True
    for cname, mos, vdd, temp in (
        ("tt/27", "mos_tt", 1.20, 27.0),
        ("ss/85", "mos_ss", 1.08, 85.0),
    ):
        try:
            N.B.run_vacask(f"p39c_tia_{mos}_{int(temp)}", N.tia_deck(mos, temp, vdd))
            raw = N.B.raw("n1")
            on = float(np.real(np.asarray(raw["onoise"]).ravel()[0]))
            rows = N.contribs(raw)
            if not rows:
                raise RuntimeError("no n(instance) vectors")
            N.report(f"TIA {cname} at 100 kHz", rows, on)
        except Exception as exc:
            ok = False
            N.say(f"TIA {cname} FAIL: {exc}")
            N.say("")
    open(OUT, "w").write("\n".join(N.LINES) + "\n")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
