#!/usr/bin/env python3
"""P3.9b — mixer-switch pnoise at 100 kHz IF [SCH].

Driven PSS of the schematic mixer. LO is ideal 50 % pulses. Output is
the I-path IF pair. Switch contribution is the sum of n(instance) on the
mixer switch FETs.

Run inside the container from analog/rx/sch:
  python3 -u run_p39b_mix_noise.py
"""
from __future__ import annotations

import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import run_p32c_hr3 as B  # noqa: E402
import run_p33_tia as T  # noqa: E402

OUT = os.path.join(HERE, "out", "summary_p39b_mix_noise.txt")


def deck(band: str, mos: str, temp: float, vdd: float) -> str:
    if band == "vhf":
        inc = B.INC_VHF
        cell = "rx_mixer_vhf"
        f_lo = 152.5e6
        n_lo = 8
        ports = "rf if_i if_ib if_q if_qb vdd 0 " + " ".join(f"lo{k}" for k in range(8))
    else:
        inc = B.INC_UHF
        cell = "rx_mixer_uhf"
        f_lo = 440.0e6
        n_lo = 4
        ports = "rf if_i if_ib if_q if_qb vdd 0 " + " ".join(f"lo{k}" for k in range(4))
    tper = 1.0 / f_lo
    # UHF LO is 25 % (P3.2 lo_uhf). 50 % pulses overlap after the cell inverters.
    duty = 0.5 if band == "vhf" else 0.25
    lo = B.lo_pulses(f_lo, duty, n=n_lo, rise="20p")
    return (
        T.hdr(mos)
        + f'include "{inc}"\n'
        + f"vdd (vdd 0) vsource dc={vdd}\n"
        + "vin (rf 0) vsource dc=0 mag=1\n"
        + lo
        + f"xm ({ports}) {cell}\n"
        + f"""
control
  abort always
  options temp={temp} reltol=1e-3 rawfile="binary" strictsave=1
  save default
  analysis pn1 pnoise tper={tper:.6e} tstab={8*tper:.6e} maxharm=16 truncharm=8 in="vin" inharm=1 out=["if_i", "if_ib"] outharm=0 values=[1.0e5]
endc
"""
    )


def main() -> int:
    lines = ["# P3.9b mixer pnoise", ""]
    ok = True
    for band in ("vhf", "uhf"):
        name = f"p39b_mix_{band}"
        try:
            B.run_vacask(name, deck(band, "mos_tt", 27.0, 1.20))
            raw = B.raw("pn1")
            on = float(np.real(np.asarray(raw["onoise"]).ravel()[0]))
            gain = float(np.real(np.asarray(raw["gain"]).ravel()[0]))
            rows = []
            for key in list(raw.names):
                s = str(key)
                if s.startswith("n(") and s.endswith(")") and "," not in s:
                    rows.append((s[2:-1], float(np.real(np.asarray(raw[s]).ravel()[0]))))
            rows.sort(key=lambda r: -r[1])
            sw = 0.0
            for inst, val in rows:
                parts = inst.replace(":", ".").split(".")
                leaf = parts[-2] if len(parts) >= 2 and parts[-1].startswith("nsg13") else parts[-1]
                if leaf.startswith("sw") or (
                    band == "uhf" and leaf[:1] == "s" and leaf[1:2].isdigit()
                ):
                    sw += val
            msg = (
                f"{band} tt/27 onoise {on:.4e} gain {gain:.4e} "
                f"switch PSD {sw:.4e} share {100*sw/max(on,1e-40):.1f} %"
            )
            print(msg, flush=True)
            lines.append(msg)
            lines.append("")
            lines.append("| Instance | PSD | share |")
            lines.append("|---|---:|---:|")
            for inst, val in rows[:15]:
                lines.append(f"| {inst} | {val:.4e} | {100*val/max(on,1e-40):.1f} % |")
            lines.append("")
        except Exception as exc:
            ok = False
            print(f"{band} FAIL {exc}", flush=True)
            lines.append(f"{band} FAIL {exc}")
    open(OUT, "w").write("\n".join(lines) + "\n")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
