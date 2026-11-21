#!/usr/bin/env python3
"""Re-run LO buffer swing at B2=4 with PEX wiring C on ckp/ckn [SCH×PEX-RC].

Layout lo_buffer reports ~16.1 fF/side [PEX-RC]. Original sizing used 0 fF
and got 0.516 V/side @ 4.20 GHz ss V_min. Re-check ≥ 0.50 V/side with load.
"""
from __future__ import annotations

import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import circuit as C  # noqa: E402
import run_equiv as E  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
V_MIN = 1.181
TARGET_SW = 0.50
F = 4.20e9
C_PEX_FF = 16.1  # max(ckp,ckn) wiring C [PEX-RC]


def buf_sw(d):
    n0 = int(0.7 * len(np.real(d["time"])))
    ckp = np.real(d["ckp"])[n0:]
    ckn = np.real(d["ckn"])[n0:]
    return float(0.25 * ((ckp.max() - ckp.min()) + (ckn.max() - ckn.min())))


def inject_ck_caps(path: str, c_f: float) -> None:
    txt = open(path).read()
    if "cckp_pex" in txt:
        return
    # vacask: insert before bare `control` block; use f-suffix like other caps
    c_ff = c_f * 1e15
    inj = (f"cckp_pex (ckp 0) capacitor c={c_ff:.3f}f\n"
           f"cckn_pex (ckn 0) capacitor c={c_ff:.3f}f\n")
    low = txt.lower()
    i = low.find("\ncontrol\n")
    if i < 0:
        i = low.find("\ncontrol ")
    if i < 0:
        raise RuntimeError(f"no control block in {path}")
    open(path, "w").write(txt[:i + 1] + inj + txt[i + 1:])


def main():
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(E.OUT, exist_ok=True)
    C.apply_knobs(i_latch=0.75e-3, swing=0.5, b2=4.0, vhf_tailless=True)
    E.CORNERS["ss"] = ("ss", "mos_ss", V_MIN, 125)
    tag = "_bs_pex16"
    path, names, ideal, ndiv, duty, v = E.build(
        "vhf", F, E.CORNERS["ss"], tag=tag)
    inject_ck_caps(path, C_PEX_FF * 1e-15)
    d = E.run(path)
    r = E.analyse(d, names, ideal, ndiv, duty, v, F)
    sw = buf_sw(d)
    ok_sw = sw >= TARGET_SW - 1e-3
    gate = "PASS" if (r["ok"] and ok_sw) else "FAIL"
    lines = [
        "# P2.7.4b — buffer swing with PEX C on ckp/ckn [SCH×PEX-RC]\n",
        f"VDD={V_MIN} V ss/125 °C; F={F/1e9:.2f} GHz; B2=4 µm; "
        f"C_ck={C_PEX_FF:.1f} fF/side [PEX-RC].\n",
        f"Target ≥ {TARGET_SW:.2f} V/side.\n\n",
        f"| quantity | value | tag |\n|---|---:|---|\n",
        f"| divide OK | {r['ok']} | [SCH] |\n",
        f"| max\\|φ\\| | {r['max_phase_err']:.3f} ° | [SCH] |\n",
        f"| buf V/side | **{sw:.3f}** | [SCH] |\n",
        f"| prior (0 fF) | 0.516 V/side | [SCH] |\n",
        f"| gate ≥0.50 | **{gate}** | [SCH×PEX-RC] |\n",
    ]
    path_out = os.path.join(OUT, "summary_buffer_swing_pex_c.txt")
    open(path_out, "w").write("".join(lines))
    print("".join(lines), flush=True)
    print("WROTE", path_out, flush=True)
    return 0 if gate == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
