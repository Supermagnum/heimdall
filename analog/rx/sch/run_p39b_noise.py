#!/usr/bin/env python3
"""P3.9b — per-device noise at max gain [SCH].

TIA/AAF contributors are VACASK n(instance) at 100 kHz, PGA00.
LNA contributors are n(instance) at the window centre, with the P3.1d
schematic match used by the P3.9 chip-NF deck. LNA and mixer do not
operate at 100 kHz; the band split is the RF centre.

Run inside hpretl/iic-osic-tools:2026.10 from analog/rx/sch:
  python3 -u run_p39b_noise.py
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import run_p31d_lna as L  # noqa: E402
import run_p32c_hr3 as B  # noqa: E402
import run_p33_tia as T  # noqa: E402
import run_p34_noise_iip3 as N  # noqa: E402

INC = os.path.join(HERE, "netlists", "rx_tia_aaf.inc")
OUT = os.path.join(HERE, "out", "summary_p39b_noise.txt")
VIN_CM = 0.44
# Same schematic match as run_p39_bb chip NF.
L.MATCH["vhf"] = {"L1": 47e-9, "C1": 3.3e-12, "L2": 220e-9, "C2": 1.0e-12, "Q": 35.0}
L.MATCH["uhf"] = {"L1": 15e-9, "C1": 1.5e-12, "L2": 22e-9, "C2": 0.5e-12, "Q": 40.0}

LINES: list[str] = []


def say(msg: str = "") -> None:
    print(msg, flush=True)
    LINES.append(msg)


def contribs(raw) -> list[tuple[str, float]]:
    rows = []
    names = list(getattr(raw, "names", []) or [])
    if not names and hasattr(raw, "keys"):
        names = list(raw.keys())
    data = raw
    for name in names:
        s = str(name)
        if not (s.startswith("n(") and s.endswith(")") and "," not in s):
            continue
        val = float(np.real(np.asarray(data[s]).ravel()[0]))
        rows.append((s[2:-1], val))
    rows.sort(key=lambda r: -r[1])
    return rows


def group_of(inst: str) -> str:
    parts = inst.replace(":", ".").split(".")
    leaf = parts[-2] if len(parts) >= 2 and parts[-1].startswith("nsg13") else parts[-1]
    if leaf in ("mp_p", "mp_n"):
        return "TIA input pair"
    if leaf in ("mn_l1", "mn_l2"):
        return "TIA NMOS load"
    if leaf in ("r0p", "r0n"):
        return "Rf"
    if leaf in ("rs1p", "rs1n", "rs2p", "rs2n"):
        return "AAF R"
    if leaf in ("ms", "mc"):
        return "LNA core FET"
    if leaf == "rload":
        return "LNA Rload"
    if leaf in ("rser", "r1", "r2"):
        return "match R"
    return "other"


def tia_deck(mos: str, temp: float, vdd: float) -> str:
    return (
        T.hdr(mos)
        + f'include "{INC}"\n'
        + f"vdd (vdd 0) vsource dc={vdd}\n"
        + f"vcm (vcm 0) vsource dc={VIN_CM}\n"
        + "iin (vcm inp) isource dc=0 mag=1u\n"
        + "iinb (inn vcm) isource dc=0 mag=1u\n"
        + "vg0 (gain0 0) vsource dc=0\n"
        + "vg1 (gain1 0) vsource dc=0\n"
        + "xt (inp inn outp outn vdd 0 gain0 gain1) rx_tia_aaf\n"
        + f"""
control
  abort always
  options temp={temp} reltol=1e-3 rawfile="binary" strictsave=1
  save default
  analysis n1 noise in="iin" out=["outp", "outn"] values=[1.000000e5]
endc
"""
    )


def lna_deck(band: str, mos: str, temp: float, vdd: float, f_hz: float) -> str:
    return (
        L.header(mos)
        + L.bias_sources(vdd, 0.95, 0.0, 0.0)
        + L.match_block(band)
        + """
xlna (rf_in rf_out vr_ana2 iref vcas g0 g1) rx_lna
"""
        + L.mixer_load()
        + f"""
control
  abort always
  options temp={temp} reltol=1e-6 rawfile="binary" strictsave=1
  save default
  analysis n1 noise in="vin" out=["rf_out"] values=[{f_hz:.6e}]
endc
"""
    )


def report(title: str, rows: list[tuple[str, float]], onoise: float) -> dict[str, float]:
    say(f"## {title}")
    say("")
    say(f"onoise {onoise:.6e} [SCH]")
    say("")
    say("| Instance | PSD | share | group |")
    say("|---|---:|---:|---|")
    groups: dict[str, float] = {}
    for inst, val in rows[:12]:
        share = 100.0 * val / max(onoise, 1e-40)
        say(f"| {inst} | {val:.4e} | {share:.1f} % | {group_of(inst)} |")
    for inst, val in rows:
        groups[group_of(inst)] = groups.get(group_of(inst), 0.0) + val
    say("")
    say("| Group | PSD | share |")
    say("|---|---:|---:|")
    for name, val in sorted(groups.items(), key=lambda kv: -kv[1]):
        say(f"| {name} | {val:.4e} | {100.0 * val / max(onoise, 1e-40):.1f} % |")
    say("")
    return groups


def main() -> int:
    if os.path.isfile(OUT):
        os.remove(OUT)
    say("# P3.9b noise breakdown")
    say("")
    say("Netlist rx_tia_aaf.inc, PGA00. TIA frequency 100 kHz.")
    say("LNA frequency is the window centre. Match is the P3.9 schematic match.")
    say("")
    ok = True
    for cname, mos, vdd, temp in (
        ("tt/27", "mos_tt", 1.20, 27.0),
        ("ss/85", "mos_ss", 1.08, 85.0),
    ):
        try:
            B.run_vacask(f"p39b_tia_{mos}_{int(temp)}", tia_deck(mos, temp, vdd))
            raw = B.raw("n1")
            on = float(np.real(np.asarray(raw["onoise"]).ravel()[0]))
            rows = contribs(raw)
            if not rows:
                raise RuntimeError("no n(instance) vectors; keys " + ",".join(
                    str(k) for k in list(raw.keys())[:20]
                ))
            report(f"TIA/AAF {cname} at 100 kHz", rows, on)
        except Exception as exc:
            ok = False
            say(f"TIA/AAF {cname} FAIL: {exc}")
            say("")
        for band, f0 in (("vhf", 152.5e6), ("uhf", 440.0e6)):
            try:
                B.run_vacask(
                    f"p39b_lna_{band}_{mos}_{int(temp)}",
                    lna_deck(band, mos, temp, vdd, f0),
                )
                raw = B.raw("n1")
                on = float(np.real(np.asarray(raw["onoise"]).ravel()[0]))
                rows = contribs(raw)
                if not rows:
                    raise RuntimeError("no n(instance) vectors")
                report(f"LNA {cname} {band} at {f0/1e6:.1f} MHz", rows, on)
            except Exception as exc:
                ok = False
                say(f"LNA {cname} {band} FAIL: {exc}")
                say("")
    open(OUT, "w").write("\n".join(LINES) + "\n")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
