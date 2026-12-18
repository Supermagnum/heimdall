#!/usr/bin/env python3
"""P3.8m — Post-layout VHF mixer HR3/HR5 and conversion gain [PEX-RC].

TIA layout is the next run. The extracted mixer drives a VCVS TIA
(A0=500), the same load as the P3.4 correlation decks. LO is the
Johnson-sized CMOS driver plus lo_vhf_top phase R/C. Switch gate C is
already in the mixer extract, so the schematic C_SW adder is omitted.

Run inside the container from analog/rx/sch:
  python3 -u run_p38m_mixer_pex.py
"""
from __future__ import annotations

import math
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import run_p32c_hr3 as B  # noqa: E402
import run_p33_tia as T  # noqa: E402
import run_p33c_lo_tia as C  # noqa: E402
import run_p33e_hr3_method as E  # noqa: E402
import run_p34_mixer_mc as M  # noqa: E402

PEX = os.path.abspath(os.path.join(
    HERE, "..", "layout", "p38", "out", "pex_rx_mixer_vhf",
    "rx_mixer_vhf.pex.spice"))
INC = os.path.join(HERE, "netlists", "rx_mixer_vhf_pex.inc")
OUT = os.path.join(HERE, "out", "summary_p38m_mixer_pex.txt")

F_LO = C.F_LO
F_IF = C.F_IF
AMP = 0.05
HR3_LIM = 40.0


def say(s: str = "") -> None:
    print(s, flush=True)
    with open(OUT, "a") as fh:
        fh.write(s + "\n")


def sanitize(n: str) -> str:
    n = n.strip()
    if n in ("vss", "gnd", "0", "GND"):
        return "0"
    return re.sub(r"[^A-Za-z0-9_]", "_", n)


def spice_len_to_u(tok: str) -> str:
    m = re.fullmatch(r"([0-9.]+)([a-zA-Z]*)", tok)
    if not m:
        return tok
    val, suf = float(m.group(1)), m.group(2).lower()
    if suf == "m":
        return f"{val * 1000.0:.6g}u"
    if suf == "u":
        return f"{val:.6g}u"
    return tok


def convert(spice_path: str) -> str:
    body = []
    n_mos = n_r = n_c = n_dev = 0
    for raw in open(spice_path):
        line = raw.strip()
        if not line or line.startswith("*") or line.startswith("."):
            continue
        if line[0] in "Rr":
            parts = line.split()
            if len(parts) < 4:
                continue
            a, b = sanitize(parts[1]), sanitize(parts[2])
            body.append(f"r{sanitize(parts[0])} ({a} {b}) resistor r={parts[3]}")
            n_r += 1
            continue
        if line[0] in "Cc":
            parts = line.split()
            if len(parts) < 4:
                continue
            a, b = sanitize(parts[1]), sanitize(parts[2])
            body.append(
                f"c{sanitize(parts[0])} ({a} {b}) capacitor c={parts[3]}")
            n_c += 1
            continue
        if line[0] not in "Xx":
            continue
        parts = line.split()
        model = ""
        for tok in parts[1:]:
            if tok in ("sg13_lv_nmos", "sg13_lv_pmos", "rppd", "cap_rfcmim"):
                model = tok
                break
        if model in ("sg13_lv_nmos", "sg13_lv_pmos"):
            d, g, s, b = (sanitize(parts[i]) for i in range(1, 5))
            wm = re.search(r"\bw=([0-9.]+u)", line)
            lm = re.search(r"\bl=([0-9.]+u)", line)
            body.append(
                f"x{sanitize(parts[0])} ({d} {g} {s} {b}) {model} "
                f"w={wm.group(1)} l={lm.group(1)}")
            n_mos += 1
        elif model == "rppd":
            a, b, bn = sanitize(parts[1]), sanitize(parts[2]), sanitize(parts[3])
            wm = re.search(r"\bw=([0-9.]+u)", line)
            lm = re.search(r"\bl=([0-9.]+u)", line)
            body.append(
                f"x{sanitize(parts[0])} ({a} {b} {bn}) rppd "
                f"w={wm.group(1)} l={lm.group(1)}")
            n_dev += 1
        elif model == "cap_rfcmim":
            plus, minus, bn = (sanitize(parts[i]) for i in range(1, 4))
            lm = re.search(r"\bl=([0-9.]+[a-zA-Z]*)", line)
            wm = re.search(r"\bw=([0-9.]+[a-zA-Z]*)", line)
            body.append(
                f"x{sanitize(parts[0])} ({plus} {minus} {bn}) cap_rfcmim "
                f"w={spice_len_to_u(wm.group(1))} "
                f"l={spice_len_to_u(lm.group(1))}")
            n_dev += 1
    cap_nodes, dc_nodes = set(), set()
    for ln in body:
        m = re.match(r"[rcx]\S* \(([^)]+)\)", ln)
        if not m:
            continue
        nodes = m.group(1).split()
        if ln.startswith("c"):
            cap_nodes.update(nodes)
        else:
            dc_nodes.update(nodes)
    bleeds = sorted(n for n in cap_nodes - dc_nodes if n != "0")
    for i, n in enumerate(bleeds):
        body.append(f"rflood{i} ({n} 0) resistor r=1e12")
    ports = "rf vg_i vg_ib vg_q vg_qb vss lo0 lo1 lo2 lo3 lo4 lo5 lo6 lo7"
    inc = (
        "// rx_mixer_vhf PEX-RC, TIA omitted [P3.8m]\n"
        f"subckt rx_mixer_vhf ({ports})\n"
        + "\n".join("  " + ln for ln in body)
        + "\nends\n"
    )
    os.makedirs(os.path.dirname(INC), exist_ok=True)
    open(INC, "w").write(inc)
    print(
        f"converted mos={n_mos} R={n_r} C={n_c} pdk={n_dev} bleeds={len(bleeds)}",
        flush=True,
    )
    return INC


def lo_real() -> str:
    """CMOS driver plus LO-top phase R/C. No extra switch C."""
    lo, _ = M.lo_cmos_pex()
    p = C.pex()
    rmap = p.get("r_series_ohm") or {}
    cmap = p.get("phase_c_ff") or {}
    loads = []
    for i, n in enumerate(C.NAMES):
        r = float(rmap.get(n) or 100.0)
        c = float(cmap.get(n) or 67.0) * 1e-15
        loads.append(f"rpex{i} (lo_drv{i} lo{i}) resistor r={r:.4g}")
        loads.append(f"cpex{i} (lo{i} 0) capacitor c={c:.6e}")
    return lo + "\n".join(loads) + "\n"


def deck(f_rf: float) -> str:
    tstep = (1.0 / F_LO) / 12.0
    return (
        T.hdr("mos_tt", extra_models=(
            'include "cornerRES.lib" section=res_typ\n'
        ))
        + f'include "{INC}"\n'
        + "vdd (vdd 0) vsource dc=1.2\n"
        + f'vin (n_src 0) vsource type="sine" sinedc=0.6 ampl={AMP} '
        + f"freq={f_rf:.6e}\n"
        + f"rser (n_src rf) resistor r={B.RS}\n"
        + lo_real()
        + "xmix (rf vg_i vg_ib vg_q vg_qb 0 lo0 lo1 lo2 lo3 lo4 lo5 lo6 lo7) "
        + "rx_mixer_vhf\n"
        + C.tia_vcvs_a(500.0)
        + f"""
control
  abort always
  options temp=27 reltol=1e-3 rawfile="binary" strictsave=1
  save v(if_i) v(if_ib)
  analysis tr1 tran stop={8.0 / F_IF} step={tstep:.6e}
endc
"""
    )


def tran_amp(f_rf: float, tag: str) -> float:
    B.run_vacask(tag, deck(f_rf))
    amp = E.if_tone_amp_int(F_IF)
    if amp is None:
        raise RuntimeError(f"{tag}: IF correlation failed")
    return float(amp)


def main() -> int:
    open(OUT, "w").write(
        "# P3.8m post-layout VHF mixer HR and conversion [PEX-RC]\n\n"
        "TIA omitted from the layout. Load is VCVS A0=500 with 2 kohm, "
        "as in the P3.4 correlation decks.\n"
        "LO: CMOS 3u/1.5u plus lo_vhf_top phase R and C [PEX-RC]. "
        "Switch gate C is in the mixer extract.\n"
        f"f_LO={F_LO/1e6:.1f} MHz, f_IF={F_IF/1e6:.1f} MHz, "
        f"source ampl={AMP} V, step=T_LO/12. "
        "IF amplitude by native-grid correlation.\n\n"
    )
    if not os.path.isfile(PEX):
        say(f"missing PEX {PEX}")
        return 1
    convert(PEX)
    aw = tran_amp(F_LO + F_IF, "p38m_mix_want")
    a3 = tran_amp(3.0 * F_LO + F_IF, "p38m_mix_hr3")
    a5 = tran_amp(5.0 * F_LO + F_IF, "p38m_mix_hr5")
    hr3 = 20.0 * math.log10(aw / a3) if a3 > 1e-30 else float("nan")
    hr5 = 20.0 * math.log10(aw / a5) if a5 > 1e-30 else float("nan")
    # Source sees 50 ohm into the mixer RF pin. Report IF/source.
    cg = 20.0 * math.log10(aw / AMP) if aw > 1e-30 else float("nan")
    say("| Item | Value | Tag |")
    say("|---|---:|---|")
    say(f"| Wanted IF diff amp | {aw:.4e} V | PEX-RC |")
    say(f"| HR3 IF diff amp | {a3:.4e} V | PEX-RC |")
    say(f"| HR5 IF diff amp | {a5:.4e} V | PEX-RC |")
    say(f"| HR3 | {hr3:.1f} dB | PEX-RC |")
    say(f"| HR5 | {hr5:.1f} dB | PEX-RC |")
    say(f"| Conversion gain IF/source | {cg:.1f} dB | PEX-RC |")
    say("")
    say(
        f"Schematic CMOS+PEX reference [SCH]: HR3 31.7 dB, HR5 24.6 dB "
        f"(summary_p34_mixer_mc.txt). HR3 limit {HR3_LIM:.0f} dB is the "
        "mixer-plus-board split; the on-chip number is reported as measured."
    )
    ok = math.isfinite(hr3) and math.isfinite(hr5) and math.isfinite(cg)
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
