#!/usr/bin/env python3
"""P3.9 — baseband schematic re-plan measurements [SCH+HAND+MODEL].

Measures the netlist currently in netlists/rx_tia_aaf.inc. Does not rebuild.
AA uses |Zt| at 50 kHz as the in-band reference. STF is the P3.4 CIFB-3
model, 12.0 dB at 8/9 MHz and 47.9 dB at 32/36 MHz [MODEL].
Chip NF uses the P3.1d schematic LNA at the window centre and the TIA
spot NF at 100 kHz, below the AAF slope [SCH+HAND].
Schematic LNA uses the P3.1d selected match, Q 35 / 40.

Run inside hpretl/iic-osic-tools:2026.10 from analog/rx/sch:
  python3 -u run_p39_bb.py
"""
from __future__ import annotations

import math
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import run_p31d_lna as L  # noqa: E402
import run_p32c_hr3 as B  # noqa: E402
import run_p33_tia as T  # noqa: E402
import run_p34_noise_iip3 as N  # noqa: E402
import run_p34d_nf_aa as D  # noqa: E402

INC = os.path.join(HERE, "netlists", "rx_tia_aaf.inc")
OUT = os.path.join(HERE, "out", os.environ.get("P39_OUT", "summary_p39_bb.txt"))
# P3.1d selected two-section match, Q 35 / 40.
L.MATCH["vhf"] = {"L1": 47e-9, "C1": 3.3e-12, "L2": 220e-9, "C2": 1.0e-12, "Q": 35.0}
L.MATCH["uhf"] = {"L1": 15e-9, "C1": 1.5e-12, "L2": 22e-9, "C2": 0.5e-12, "Q": 40.0}
VIN_CM = 0.44
MIM_FF = 1.5
AREA_CAP_MM2 = 0.15
STF = {8e6: 12.0, 9e6: 12.0, 32e6: 47.9, 36e6: 47.9}
AA_NEED = {8e6: 40.0, 9e6: 40.0, 32e6: 70.0, 36e6: 70.0}
# gain0, gain1, name, Rf target step
PGA = (
    (0.0, 0.0, "00", 0.0),
    (1.0, 0.0, "10", -6.0),
    (0.0, 1.0, "01", -12.0),
    (1.0, 1.0, "11", -24.0),
)
F_AA = [5e4, 5e5, 8e6, 9e6, 32e6, 36e6]


def say(s: str = "") -> None:
    print(s, flush=True)
    with open(OUT, "a") as fh:
        fh.write(s + "\n")


def cap_pf(text: str) -> float:
    vals = []
    for m in re.finditer(r"capacitor c=([0-9.]+)([pPnNuUfF]?)", text):
        v = float(m.group(1))
        u = m.group(2).lower()
        scale = {"": 1e12, "f": 1e-3, "p": 1.0, "n": 1e3, "u": 1e6}[u]
        vals.append(v * scale)
    return sum(vals)


def mim_mm2(c_pf: float) -> float:
    # 1.5 fF/um^2 [HAND], same constant as P3.4d.
    return c_pf * 1e-12 / (MIM_FF * 1e-15) / 1e6


def zt_ac(g0: float, g1: float, mos: str, temp: float, vdd: float) -> dict:
    fvals = ", ".join(f"{f:.6e}" for f in F_AA)
    text = (
        T.hdr(mos)
        + f'include "{INC}"\n'
        + f"vdd (vdd 0) vsource dc={vdd}\n"
        + f"vcm (vcm 0) vsource dc={VIN_CM}\n"
        + "iin (vcm inp) isource dc=0 mag=1u\n"
        + "iinb (inn vcm) isource dc=0 mag=1u\n"
        + f"vg0 (gain0 0) vsource dc={g0 * vdd}\n"
        + f"vg1 (gain1 0) vsource dc={g1 * vdd}\n"
        + "xt (inp inn outp outn vdd 0 gain0 gain1) rx_tia_aaf\n"
        + f"""
control
  abort always
  options temp={temp} reltol=1e-3 rawfile="binary" strictsave=1
  save v(outp) v(outn)
  analysis ac1 ac values=[{fvals}]
endc
"""
    )
    B.run_vacask(f"p39_zt_{g0:.0f}{g1:.0f}_{mos}_{int(temp)}", text)
    raw = B.raw("ac1")
    vp = np.asarray(raw["outp"]).ravel()
    vn = np.asarray(raw["outn"]).ravel()
    z = {}
    for i, f in enumerate(F_AA):
        z[f] = abs(complex(vp[i]) - complex(vn[i])) / 2e-6
    return z


def tia_id(mos: str, temp: float, vdd: float) -> float:
    text = (
        T.hdr(mos)
        + f'include "{INC}"\n'
        + f"vsup (vdd 0) vsource dc={vdd}\n"
        + f"vcm (vcm 0) vsource dc={VIN_CM}\n"
        + "vg0 (gain0 0) vsource dc=0\n"
        + "vg1 (gain1 0) vsource dc=0\n"
        + "rcmp (vcm inp) resistor r=50k\n"
        + "rcmn (vcm inn) resistor r=50k\n"
        + "xt (inp inn outp outn vdd 0 gain0 gain1) rx_tia_aaf\n"
        + f"""
control
  abort always
  options temp={temp} reltol=1e-3 rawfile="binary" strictsave=1
  save i(vsup)
  analysis op1 op
endc
"""
    )
    B.run_vacask(f"p39_id_{mos}_{int(temp)}", text)
    op = B.raw("op1")
    names = list(getattr(op, "names", []) or [])
    data = getattr(op, "data", None)
    if data is None:
        raise RuntimeError("OP raw has no data")
    pick = None
    for i, name in enumerate(names):
        nl = str(name).lower()
        if "vsup" in nl or nl.startswith("i("):
            pick = i
            break
    if pick is None:
        # One saved branch: the last vector is the supply current.
        pick = len(data) - 1
    return abs(float(np.real(np.asarray(data[pick]).ravel()[0]))) * 1e3


def tia_noise(mos: str, temp: float, vdd: float, f_hz: float = 1e5) -> dict:
    text = (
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
  save all
  analysis ac1 ac values=[{f_hz:.6e}]
  analysis n1 noise in="iin" out=["outp", "outn"] values=[{f_hz:.6e}]
endc
"""
    )
    B.run_vacask(f"p39_n_{mos}_{int(temp)}", text)
    ac = B.raw("ac1")
    n1 = B.raw("n1")
    vd = complex(np.asarray(ac["outp"]).ravel()[0]) - complex(
        np.asarray(ac["outn"]).ravel()[0]
    )
    zt = abs(vd) / 2e-6
    on = float(np.real(np.asarray(n1["onoise"]).ravel()[0]))
    inoise = math.sqrt(max(on, 0.0)) / max(zt, 1e-30)
    # Differential Rf noise current, two resistors [HAND], same as P3.4d.
    rf0 = 4000.0
    m = re.search(r"r0p \(outp n0p\) resistor r=([0-9.]+)", open(INC).read())
    if m:
        rf0 = float(m.group(1))
    i_rf = math.sqrt(2.0) * math.sqrt(4.0 * 1.380649e-23 * 300.15 / rf0)
    f_tia = (inoise / max(i_rf, 1e-30)) ** 2
    return dict(zt=zt, inoise=inoise, nf_tia_db=N.db10(max(f_tia, 1e-30)), rf0=rf0)


def aa_db(z: dict, f: float) -> float:
    return 20.0 * math.log10(max(z[5e4] / max(z[f], 1e-30), 1e-30))


def main() -> int:
    if os.path.isfile(OUT):
        os.remove(OUT)
    text = open(INC).read()
    c1 = cap_pf(text)
    say("# P3.9 baseband schematic")
    say("")
    say(f"Netlist {os.path.basename(INC)}. Input CM {VIN_CM} V.")
    say("AA reference |Zt| at 50 kHz. STF from P3.4 CIFB-3 [MODEL].")
    say(
        f"One-channel capacitors {c1:.2f} pF; I+Q {2 * c1:.2f} pF; "
        f"MIM plate {mim_mm2(2 * c1):.4f} mm^2 [HAND]."
    )
    say("")
    ok = True
    say("## Id one channel, PGA00 [SCH]")
    say("")
    say("| Corner | VDD | Id mA | I+Q mA |")
    say("|---|---:|---:|---:|")
    ids = {}
    for name, mos, vdd, temp in (
        ("tt/27", "mos_tt", 1.20, 27.0),
        ("ss/85", "mos_ss", 1.08, 85.0),
        ("ff/27", "mos_ff", 1.32, 27.0),
    ):
        try:
            idm = tia_id(mos, temp, vdd)
            ids[name] = idm
            say(f"| {name} | {vdd:.2f} | {idm:.3f} | {2 * idm:.3f} |")
        except Exception as exc:
            ok = False
            say(f"| {name} | {vdd:.2f} | FAIL | {exc} |")
    say("")
    say("## Zt and AA, tt/27 [SCH+MODEL]")
    say("")
    say("| PGA | Zt 50k | dB vs 00 | AA 8 | AA 32 | tot 8 | tot 32 |")
    say("|---|---:|---:|---:|---:|---:|---:|")
    z00 = None
    aa_ok = True
    for g0, g1, name, _tgt in PGA:
        try:
            z = zt_ac(g0, g1, "mos_tt", 27.0, 1.20)
        except Exception as exc:
            ok = False
            aa_ok = False
            say(f"| {name} | FAIL | {exc} | | | | |")
            continue
        if z00 is None:
            z00 = z[5e4]
        step = 20.0 * math.log10(max(z[5e4] / max(z00, 1e-30), 1e-30))
        a8 = aa_db(z, 8e6)
        a32 = aa_db(z, 32e6)
        t8 = a8 + STF[8e6]
        t32 = a32 + STF[32e6]
        if t8 < AA_NEED[8e6] or t32 < AA_NEED[32e6]:
            aa_ok = False
        say(
            f"| {name} | {z[5e4]:.1f} | {step:.2f} | {a8:.1f} | {a32:.1f} | "
            f"{t8:.1f} | {t32:.1f} |"
        )
        for f in (9e6, 36e6):
            tot = aa_db(z, f) + STF[f]
            if tot < AA_NEED[f]:
                aa_ok = False
            say(f"  {name} {f/1e6:.0f} MHz AA {aa_db(z, f):.1f} tot {tot:.1f}")
        say(
            f"  {name} droop 0.5 MHz {aa_db(z, 5e5):.2f} dB; "
            f"Zt 8/32 {z[8e6]:.2f}/{z[32e6]:.2f}"
        )
    say("")
    say(f"AA gate at every PGA, tt/27: {'PASS' if aa_ok else 'MISS'}")
    say("")
    say("## TIA noise and schematic chip NF, PGA00 [SCH+HAND]")
    say("")
    say("| Corner | Band | Zt | NF_tia | NF_rest | Av_LNA | NF_LNA | chip NF |")
    say("|---|---|---:|---:|---:|---:|---:|---:|")
    nf_ok = True
    for cname, mos, vdd, temp in (
        ("tt/27", "mos_tt", 1.20, 27.0),
        ("ss/85", "mos_ss", 1.08, 85.0),
    ):
        try:
            tn = tia_noise(mos, temp, vdd)
            nf_rest = N.friis_nf_rest(tn["nf_tia_db"])
        except Exception as exc:
            ok = False
            nf_ok = False
            say(f"| {cname} | both | FAIL | {exc} | | | | |")
            continue
        for band in ("vhf", "uhf"):
            try:
                m = L.band_metrics(band, vdd, 0.95, mos, temp)
                # band_metrics centre index is 1 of the three window points.
                av = m["av_ctr"]
                nf_lna = m["nfs"][1]
                cnf = N.chip_nf(nf_lna, av, nf_rest)
            except Exception as exc:
                ok = False
                nf_ok = False
                say(f"| {cname} | {band} | FAIL | {exc} | | | | |")
                continue
            if cnf > 4.0:
                nf_ok = False
            say(
                f"| {cname} | {band} | {tn['zt']:.1f} | {tn['nf_tia_db']:.2f} | "
                f"{nf_rest:.2f} | {av:.2f} | {nf_lna:.2f} | {cnf:.2f} |"
            )
    say("")
    say(f"Chip NF <= 4 dB: {'PASS' if nf_ok else 'MISS'}")
    say("")
    if z00 is not None:
        say("## R1 headroom at PGA00 [HAND+SCH]")
        say("")
        say("| Band | R1 dBm | V_tia pp | headroom dB |")
        say("|---|---:|---:|---:|")
        for band in ("vhf", "uhf"):
            try:
                m = L.band_metrics(band, 1.20, 0.95, "mos_tt", 27.0)
                r = D.r1_swing(band, m["av_ctr"], z00)
                say(
                    f"| {band} | {r['r1_dbm']:.0f} | {r['v_tia_pp']*1e3:.1f} mV | "
                    f"{r['head_db']:.1f} |"
                )
                if not r["ok"]:
                    ok = False
            except Exception as exc:
                ok = False
                say(f"| {band} | FAIL | {exc} | |")
    area = mim_mm2(2 * c1)
    say("")
    say(
        f"I+Q MIM plate {area:.4f} mm^2 vs cap {AREA_CAP_MM2:.2f} mm^2: "
        f"{'PASS' if area <= AREA_CAP_MM2 else 'MISS'} [HAND]"
    )
    # A missed gate is a result. Exit 1 only when a measurement step failed.
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
