#!/usr/bin/env python3
"""P3.8n — Post-layout TIA / AAF gain, noise, stability and current [PEX-RC].

One channel rx_tia_aaf. I and Q are the same layout. PGA00.
Corners: tt/27 VDD 1.20 and ss/85 VDD 1.08.
Schematic numbers from the same decks on rx_tia_aaf.inc [SCH].
"""
from __future__ import annotations

import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import run_p32c_hr3 as B  # noqa: E402
import run_p37f_tia_ctsd as F  # noqa: E402

PEX = os.path.abspath(os.path.join(
    HERE, "..", "layout", "p38", "out", "pex_rx_tia_aaf",
    "rx_tia_aaf.pex.spice"))
INC = os.path.join(HERE, "netlists", "rx_tia_aaf_pex.inc")
OUT = os.path.join(HERE, "out", "summary_p38n_tia_pex.txt")

CORNERS = [
    ("tt", "mos_tt", 1.20, 27.0),
    ("ss", "mos_ss", 1.08, 85.0),
]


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


def convert() -> None:
    body = []
    n_mos = n_r = n_c = n_dev = n_neg = 0
    for raw in open(PEX):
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
            # Magic writes a few negative coupling caps. Vacask rejects c<=0.
            if parts[3].startswith("-") or parts[3] in ("0", "0.0"):
                n_neg = n_neg + 1
                continue
            body.append(
                f"c{sanitize(parts[0])} ({a} {b}) capacitor c={parts[3]}")
            n_c += 1
            continue
        if line[0] not in "Xx":
            continue
        parts = line.split()
        model = ""
        for tok in parts[1:]:
            if tok in ("sg13_lv_nmos", "sg13_lv_pmos", "rhigh", "rppd",
                       "cap_rfcmim"):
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
        elif model in ("rhigh", "rppd"):
            a, b, bn = sanitize(parts[1]), sanitize(parts[2]), sanitize(parts[3])
            wm = re.search(r"\bw=([0-9.]+u)", line)
            lm = re.search(r"\bl=([0-9.]+u)", line)
            body.append(
                f"x{sanitize(parts[0])} ({a} {b} {bn}) {model} "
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
    inc = (
        "// rx_tia_aaf PEX-RC [P3.8n]\n"
        "subckt rx_tia_aaf_pex (inp inn outp outn vdd vss gain0 gain1)\n"
        + "\n".join("  " + ln for ln in body)
        + "\nends\n"
    )
    os.makedirs(os.path.dirname(INC), exist_ok=True)
    open(INC, "w").write(inc)
    print(
        f"converted mos={n_mos} R={n_r} C={n_c} pdk={n_dev} "
        f"bleeds={len(bleeds)} dropped_nonpos_c={n_neg}",
        flush=True,
    )


def header(mos: str, pex: bool) -> str:
    inc = INC if pex else F.INC_TIA if hasattr(F, "INC_TIA") else os.path.join(
        HERE, "netlists", "rx_tia_aaf.inc")
    cell_note = "pex" if pex else "sch"
    return f"""parameters title="P3.8n tia {cell_note}"
include "sg13g2_vacask_common.lib"
include "cornerMOSlv.lib" section={mos}
include "cornerCAP.lib" section=cap_typ
include "cornerRES.lib" section=res_typ
load "resistor.osdi"
load "capacitor.osdi"
model resistor resistor
model capacitor capacitor
model vsource vsource
model isource isource
ground 0
include "{inc}"
"""


def bias(vdd: float) -> str:
    return (
        f"vsup (vdd 0) vsource dc={vdd}\n"
        "vcm (vcm 0) vsource dc=0.44\n"
        "vg0 (gain0 0) vsource dc=0\n"
        "vg1 (gain1 0) vsource dc=0\n"
        "rcmp (vcm inp) resistor r=50k\n"
        "rcmn (vcm inn) resistor r=50k\n"
    )


def inst(pex: bool) -> str:
    cell = "rx_tia_aaf_pex" if pex else "rx_tia_aaf"
    return f"xt (inp inn outp outn vdd 0 gain0 gain1) {cell}\n"


def meas_id(mos, temp, vdd, pex) -> float:
    text = (
        header(mos, pex) + bias(vdd) + inst(pex)
        + f"""
control
  abort always
  options temp={temp} reltol=1e-3 rawfile="binary" strictsave=1
  save i(vsup)
  analysis op1 op
endc
"""
    )
    B.run_vacask(f"p38n_id_{'pex' if pex else 'sch'}_{mos}_{int(temp)}", text)
    return abs(float(np.mean(np.real(np.asarray(
        B.raw("op1")["vsup:flow(br)"]).ravel())))) * 1e3


def meas_ac(mos, temp, vdd, pex) -> dict:
    text = (
        header(mos, pex) + bias(vdd)
        + "iin (vcm inp) isource dc=0 mag=1u\n"
        + "iinb (inn vcm) isource dc=0 mag=1u\n"
        + inst(pex)
        + f"""
control
  abort always
  options temp={temp} reltol=1e-3 rawfile="binary" strictsave=1
  save v(outp) v(outn)
  analysis ac1 ac values=[1e4, 1e5, 1.5e6, 2e6]
  analysis n1 noise in="iin" out=["outp", "outn"] values=[1e5]
endc
"""
    )
    B.run_vacask(f"p38n_ac_{'pex' if pex else 'sch'}_{mos}_{int(temp)}", text)
    ac = B.raw("ac1")
    vp = np.asarray(ac["outp"])
    vn = np.asarray(ac["outn"])
    zt = np.abs(vp - vn) / 2e-6
    n1 = B.raw("n1")
    on = float(np.real(np.asarray(n1["onoise"]).ravel()[0]))
    return dict(zt=zt, onoise=on)


def meas_step(mos, temp, vdd, pex) -> dict:
    text = (
        header(mos, pex) + bias(vdd)
        + 'iin (vcm inp) isource type="pulse" val0=0 val1=5u '
        "delay=500n rise=50n fall=50n width=2u period=5u\n"
        + 'iinb (inn vcm) isource type="pulse" val0=0 val1=5u '
        "delay=500n rise=50n fall=50n width=2u period=5u\n"
        + inst(pex)
        + f"""
control
  abort always
  options temp={temp} reltol=1e-3 rawfile="binary" strictsave=1
  save v(outp) v(outn)
  analysis st1 tran stop=4u step=200p maxstep=500p
endc
"""
    )
    B.run_vacask(f"p38n_st_{'pex' if pex else 'sch'}_{mos}_{int(temp)}", text)
    tr = B.raw("st1")
    t = np.real(np.asarray(tr["time"]).ravel())
    vd = np.real(np.asarray(tr["outp"]).ravel()) - np.real(
        np.asarray(tr["outn"]).ravel())
    n = min(len(t), len(vd))
    t, vd = t[:n], vd[:n]
    msk = (t > 2.0e-6) & (t < 2.4e-6)
    final = float(np.mean(vd[msk])) if np.any(msk) else float("nan")
    peak = float(np.max(np.abs(vd[t > 500e-9]))) if np.any(t > 500e-9) else 0.0
    os_pct = 100.0 * max(0.0, peak - abs(final)) / max(abs(final), 1e-3)
    return dict(overshoot_pct=os_pct, final_v=final, peak_v=peak)


def main() -> int:
    if os.path.isfile(OUT):
        os.remove(OUT)
    say("# P3.8n post-layout TIA / AAF")
    say("")
    say("One channel rx_tia_aaf. I and Q use the same cells.")
    say("PGA00. Input CM 0.44 V. Zt is differential |vout|/|iin|.")
    say("Noise is vacask onoise at 100 kHz with iin as the input source.")
    say("Stability is the 5 uA step overshoot from the P3.7f deck.")
    say("")
    convert()
    say("| Src | Corner | Id mA | Zt 10k | Zt 100k | Zt 1.5M | Zt 2M | onoise | OS % |")
    say("|---|---|---:|---:|---:|---:|---:|---:|---:|")
    ok = True
    for tag, mos, vdd, temp in CORNERS:
        for pex in (False, True):
            src = "PEX-RC" if pex else "SCH"
            try:
                id_ma = meas_id(mos, temp, vdd, pex)
                ac = meas_ac(mos, temp, vdd, pex)
                st = meas_step(mos, temp, vdd, pex)
                zt = ac["zt"]
                say(
                    f"| {src} | {tag}/{int(temp)} | {id_ma:.3f} | "
                    f"{zt[0]:.1f} | {zt[1]:.1f} | {zt[2]:.1f} | {zt[3]:.1f} | "
                    f"{ac['onoise']:.3e} | {st['overshoot_pct']:.2f} |"
                )
            except Exception as exc:
                say(f"| {src} | {tag}/{int(temp)} | FAIL | {exc} |")
                print(exc, flush=True)
                ok = False
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
