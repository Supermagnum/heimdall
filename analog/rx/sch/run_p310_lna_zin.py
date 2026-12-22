#!/usr/bin/env python3
"""P3.10 — LNA input impedance at nine corners, no board match [PEX-RC].

Run inside the container from analog/rx/sch:
  python3 -u run_p310_lna_zin.py
"""
from __future__ import annotations

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import run_p31d_lna as L  # noqa: E402
import run_p38l_lna_pex as P  # noqa: E402
import run_p39k_lna_pex as K  # noqa: E402

OUT = os.path.join(HERE, "out", "summary_p310_lna_zin.txt")
JSON = os.path.join(HERE, "out", "p310_lna_zin.json")


def say(s: str = "") -> None:
    print(s, flush=True)
    with open(OUT, "a") as fh:
        fh.write(s + "\n")


def main() -> int:
    open(OUT, "w").write(
        "# P3.10 LNA input impedance\n\n"
        "No board match. vcas 1.00 V. Current rx_lna extract.\n\n"
    )
    if not os.path.isfile(P.PEX):
        say(f"missing PEX {P.PEX}")
        return 1
    P.convert(P.PEX)
    freqs = list(L.BANDS["vhf"]["edges"]) + list(L.BANDS["uhf"]["edges"])
    zin = {}
    say("| Corner | VDD | T | f MHz | Re Zin | Im Zin |")
    say("|---|---:|---:|---:|---:|---:|")
    packed = {}
    for cname, mos, vdd, temp in L.CORNERS:
        # Distinct analysis tag from the P3.9k run.
        key = f"{cname}_{temp}"
        try:
            row = measure(mos, vdd, float(temp), freqs)
        except Exception as exc:
            say(f"| {cname} | {vdd} | {temp} | FAIL | — | — |")
            say(f"  {exc}")
            return 1
        zin[key] = row
        packed[key] = {str(f): [row[f].real, row[f].imag] for f in freqs}
        for f in freqs:
            z = row[f]
            say(
                f"| {cname} | {vdd:.2f} | {temp} | {f/1e6:.1f} | "
                f"{z.real:.2f} | {z.imag:.2f} |"
            )
    open(JSON, "w").write(json.dumps(packed))
    say(f"wrote {JSON}")
    return 0


def measure(mos: str, vdd: float, temp: float, freqs: list[float]) -> dict:
    tag = f"p310_zin_{mos}_{temp}"
    L.run_vacask(tag, K.deck_zin(vdd, mos, temp, freqs))
    raw = L.raw("ac1")
    import numpy as np
    fac = np.real(np.asarray(raw["frequency"]).ravel())
    zin = {}
    for f in freqs:
        i = int(np.argmin(np.abs(fac - f)))
        vin = complex(np.asarray(raw["rf_in"]).ravel()[i])
        vsrc = complex(np.asarray(raw["n_src"]).ravel()[i])
        iin = (vsrc - vin) / 50.0
        zin[f] = vin / iin
    return zin


if __name__ == "__main__":
    raise SystemExit(main())
