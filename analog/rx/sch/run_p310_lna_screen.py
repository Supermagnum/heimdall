#!/usr/bin/env python3
"""P3.10 — VHF S11 and gain screen of board-match candidates [PEX-RC].

Full-RC AC at tt/27 is about one second per match, so the screen uses
the committed extract. The screen does not replace IIP3. Worst S11 is
the worst of the nine corners from the P3.10 Zin [HAND from PEX-RC].
Gain is the tt/27 centre Av on the full RC extract [PEX-RC].

Run inside the container from analog/rx/sch:
  python3 -u run_p310_lna_screen.py
"""
from __future__ import annotations

import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import run_p31d_lna as L  # noqa: E402
import run_p38l_lna_pex as P  # noqa: E402
import run_p39d_lna_pex as M  # noqa: E402

OUT = os.path.join(HERE, "out", "summary_p310_lna_screen.txt")
ZIN = os.path.join(HERE, "out", "p310_lna_zin.json")

# Grid covers the P3.9k set plus C2 to 1.0 pF, which detunes S11 and
# can raise IIP3. Values are nH / pF.
MATCHES = [
    (l1, c1, l2, c2)
    for l1 in (47.0, 56.0, 68.0, 75.0, 82.0)
    for c1 in (10.0, 12.0, 15.0)
    for l2 in (270.0, 330.0, 360.0)
    for c2 in (0.0, 0.1, 0.3, 0.5, 0.7)
]


def say(s: str = "") -> None:
    print(s, flush=True)
    with open(OUT, "a") as fh:
        fh.write(s + "\n")


def load_zin() -> dict:
    packed = json.load(open(ZIN))
    zin = {}
    for key, row in packed.items():
        zin[key] = {float(f): complex(re, im) for f, (re, im) in row.items()}
    return zin


def worst_s11(zin: dict, l1, c1, l2, c2) -> float:
    worst = -1e9
    q = 35.0
    for row in zin.values():
        for f in L.BANDS["vhf"]["edges"]:
            worst = max(
                worst,
                M.matched_s11(
                    row[f], f, l1 * 1e-9, c1 * 1e-12, l2 * 1e-9, c2 * 1e-12, q
                ),
            )
    return worst


def set_match(l1, c1, l2, c2) -> None:
    L.MATCH["vhf"] = {
        "L1": l1 * 1e-9,
        "C1": c1 * 1e-12,
        "L2": l2 * 1e-9,
        "C2": c2 * 1e-12,
        "Q": 35.0,
    }


def measure_tt(l1, c1, l2, c2) -> tuple[float, float, float]:
    set_match(l1, c1, l2, c2)
    freqs = list(L.BANDS["vhf"]["edges"])
    tag = (
        f"p310_scr_tt_27_{l1:.0f}_{str(c1).replace('.', 'p')}_"
        f"{l2:.0f}_{str(c2).replace('.', 'p')}"
    )
    t0 = time.time()
    deck = P.deck_rf("vhf", 1.20, 1.00, "mos_tt", 27.0, freqs)
    L.run_vacask(tag, deck)
    dt = time.time() - t0
    sp = L.raw("sp1")
    ac = L.raw("ac1")
    fac = np.real(np.asarray(sp["frequency"]).ravel())
    s11s = []
    avs = []
    for f in freqs:
        i = int(np.argmin(np.abs(fac - f)))
        s11s.append(L.db20(L.cval(sp, "s(1,1)", i)))
        avs.append(L.db20(L.cval(ac, "rf_out", i)))
    return avs[1], max(s11s), dt


def main() -> int:
    if not os.path.isfile(P.PEX):
        print("missing PEX", P.PEX)
        return 1
    if not os.path.isfile(ZIN):
        print("missing Zin", ZIN)
        return 1
    zin = load_zin()
    ranked = []
    for l1, c1, l2, c2 in MATCHES:
        ranked.append((worst_s11(zin, l1, c1, l2, c2), l1, c1, l2, c2))
    ranked.sort()
    open(OUT, "w").write(
        "# P3.10 VHF match gain screen\n\n"
        "vcas 1.00 V. Full-RC extract. Worst S11 is the nine-corner "
        "HAND value from the P3.10 Zin. Av is tt/27 centre gain on the "
        "full RC extract. AC wall time is seconds per match.\n\n"
        "| match | worst S11 dB | Av ctr dB | tt/27 S11 dB | AC s | Tag |\n"
        "|---|---:|---:|---:|---:|---|\n"
    )
    # Simulate the best 24 by worst S11, plus every match with C2 >= 0.5
    # whose worst S11 is still better than -6 dB.
    chosen = []
    seen = set()
    for row in ranked[:24]:
        chosen.append(row)
        seen.add(row[1:])
    for row in ranked:
        if row[4] >= 0.5 and row[0] <= -6.0 and row[1:] not in seen:
            chosen.append(row)
            seen.add(row[1:])
    times = []
    for worst, l1, c1, l2, c2 in chosen:
        av, s11_tt, dt = measure_tt(l1, c1, l2, c2)
        times.append(dt)
        say(
            f"| {l1:.0f}/{c1:.1f}/{l2:.0f}/{c2:.1f} | {worst:.3f} | "
            f"{av:.2f} | {s11_tt:.2f} | {dt:.2f} | PEX-RC |"
        )
    say("")
    say(
        f"AC runs {len(times)}. Median wall {sorted(times)[len(times)//2]:.2f} s. "
        f"Max wall {max(times):.2f} s."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
