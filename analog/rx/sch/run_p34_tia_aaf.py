#!/usr/bin/env python3
"""P3.4 — switched-Rf TIA + AAF: gain steps, AA, Id corners [SCH].

Run inside hpretl/iic-osic-tools:2026.10 from analog/rx/sch:
  python3 -u build_tia_aaf.py && python3 -u run_p34_tia_aaf.py \\
    | tee out/summary_p34_tia_aaf.txt
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np

import run_p32c_hr3 as B
import run_p33_tia as T

HERE = os.path.dirname(os.path.abspath(__file__))
INC = os.path.join(HERE, "netlists", "rx_tia_aaf.inc")
VDD = 1.2
ID_LIM = 3.0
CORNERS = [
    ("tt", "mos_tt", 1.20, 27),
    ("tt", "mos_tt", 1.20, -40),
    ("tt", "mos_tt", 1.20, 85),
    ("ss", "mos_ss", 1.08, 27),
    ("ss", "mos_ss", 1.08, -40),
    ("ss", "mos_ss", 1.08, 85),
    ("ff", "mos_ff", 1.32, 27),
    ("ff", "mos_ff", 1.32, -40),
    ("ff", "mos_ff", 1.32, 85),
]
# (gain0, gain1) codes: 00=0 dB, 01=−6, 10=−12, 11=−24
PGA = {0: (0.0, 0.0), 6: (1.2, 0.0), 12: (0.0, 1.2), 24: (1.2, 1.2)}
PGA_TARGET = {0: 0.0, 6: -6.0, 12: -12.0, 24: -24.0}


def hdr(mos: str = "mos_tt") -> str:
    return T.hdr(mos) + f'include "{INC}"\n'


def inst(g0: float = 0.0, g1: float = 0.0) -> str:
    # Ports/nets are gain0/gain1 (avoid g0/g1 collisions in vacask).
    return (
        f"vg0 (gain0 0) vsource dc={g0}\n"
        f"vg1 (gain1 0) vsource dc={g1}\n"
        "xt (inp inn outp outn vdd 0 gain0 gain1) rx_tia_aaf\n"
    )


def op_current(mos: str, vdd: float, temp: float, g0: float = 0.0, g1: float = 0.0) -> dict:
    # Resistive CM bias (not hard voltage) — inverter TIA self-biases mid-rail.
    text = (
        hdr(mos)
        + f"vdd (vdd 0) vsource dc={vdd}\n"
        + "vcm (vcm 0) vsource dc=0.6\n"
        + "rcmp (vcm inp) resistor r=50k\n"
        + "rcmn (vcm inn) resistor r=50k\n"
        + inst(g0, g1)
        + f"""
control
  abort always
  options temp={temp} reltol=1e-3 rawfile="binary" strictsave=1
  save i(vdd) v(outp) v(outn)
  analysis op1 op
endc
"""
    )
    B.run_vacask("tia_op", text)
    raw = B.raw("op1")
    id_mA = float("nan")
    try:
        id_mA = abs(float(np.real(np.asarray(raw["vdd:flow(br)"]).ravel()[0]))) * 1e3
    except Exception:
        pass
    try:
        cm = 0.5 * (
            float(np.real(np.asarray(raw["outp"]).ravel()[0]))
            + float(np.real(np.asarray(raw["outn"]).ravel()[0]))
        )
    except Exception:
        cm = float("nan")
    latch = "ok"
    if math.isfinite(cm) and (cm < 0.25 or cm > vdd - 0.25):
        latch = "CM_rail"
    return dict(id_mA=id_mA, cm=cm, latch=latch)


def zt_gain(f_list: list[float], g0: float = 0.0, g1: float = 0.0) -> dict[float, complex]:
    """Transimpedance Av = Vdiff / Iin (1 µA mag into VG)."""
    text = (
        hdr()
        + f"vdd (vdd 0) vsource dc={VDD}\n"
        + "vcm (vcm 0) vsource dc=0.6\n"
        + "iin (vcm inp) isource dc=0 mag=1u\n"
        + "iinb (inn vcm) isource dc=0 mag=1u\n"
        + inst(g0, g1)
        + f"""
control
  abort always
  options temp=27 reltol=1e-3 rawfile="binary" strictsave=1
  save v(outp) v(outn)
  analysis ac1 ac values=[{", ".join(f"{f:.6e}" for f in f_list)}]
endc
"""
    )
    B.run_vacask("tia_ac", text)
    raw = B.raw("ac1")
    vp = np.asarray(raw["outp"]).ravel()
    vn = np.asarray(raw["outn"]).ravel()
    i_mag = 1e-6  # each side; diff current effective 2e-6 into diff mode
    out: dict[float, complex] = {}
    for i, f in enumerate(f_list):
        vd = complex(vp[i]) - complex(vn[i])
        out[f] = vd / (2.0 * i_mag)
    return out


def main() -> int:
    if not os.path.isfile(INC):
        import subprocess
        subprocess.check_call([sys.executable, "build_tia_aaf.py"], cwd=HERE)

    print("# P3.4 TIA switched-Rf/Cf + AAF3 [SCH]\n")
    print(
        "PGA: inverter TIA, Rf/Cf banks 2k/0.25p, 1k/0.5p, 650/0.769p, "
        "300/1.667p (gain1:gain0 = 00/01/10/11 → 0/−6/−12/−24 dB, "
        "finite-gain calibrated). Divider removed.\n"
    )
    sys.stdout.flush()

    print("## OP / current (one BB path, PGA 0 dB) [SCH]\n")
    print("| Corner | T | VDD | Id mA | CM | latch | Id_IQ est |")
    print("|---|---:|---:|---:|---:|---|---:|")
    ids = []
    for cname, msec, vdd, temp in CORNERS:
        r = op_current(msec, vdd, temp)
        iq = 2.0 * r["id_mA"] if math.isfinite(r["id_mA"]) else float("nan")
        ids.append(iq)
        print(
            f"| {cname} | {temp} | {vdd:.2f} | {r['id_mA']:.3f} | "
            f"{r['cm']:.3f} | {r['latch']} | {iq:.3f} |"
        )
        sys.stdout.flush()
    ok_id = [x for x in ids if math.isfinite(x)]
    print(
        f"\nMax Id I+Q est {max(ok_id):.3f} mA vs ≤ {ID_LIM} → "
        f"{'PASS' if ok_id and max(ok_id) <= ID_LIM else 'MISS'}\n"
    )

    freqs = [1e5, 5e5, 1.5e6, 2e6, 8e6, 9e6, 32e6, 36e6]
    print("## Closed-loop Zt (PGA 0 dB) [SCH]\n")
    print("| f | |Zt| dBΩ |")
    print("|---:|---:|")
    g = zt_gain(freqs)
    for f in freqs:
        print(f"| {f/1e6:.2f} MHz | {20*math.log10(max(abs(g[f]), 1e-30)):.1f} |")
    href = abs(g[5e5])
    aa8 = 20 * math.log10(max(href / max(abs(g[8e6]), 1e-30), 1e-30))
    aa32 = 20 * math.log10(max(href / max(abs(g[32e6]), 1e-30), 1e-30))
    print(
        f"\nAA vs 0.5 MHz: @8 MHz {aa8:.1f} dB (need ≥25); "
        f"@32 MHz {aa32:.1f} dB (need ≥45) → "
        f"{'PASS' if aa8 >= 25 and aa32 >= 45 else 'MISS'} [SCH]\n"
    )
    sys.stdout.flush()

    print("## PGA steps @ 0.5 MHz (Zt) [SCH]\n")
    print("| code dB | |Zt| dBΩ | Δ vs 0 | target | |err| |")
    print("|---:|---:|---:|---:|---:|")
    z0 = abs(zt_gain([5e5], *PGA[0])[5e5])
    pga_ok = True
    for code in (0, 6, 12, 24):
        zz = abs(zt_gain([5e5], *PGA[code])[5e5])
        d = 20 * math.log10(max(zz, 1e-30)) - 20 * math.log10(max(z0, 1e-30))
        tgt = PGA_TARGET[code]
        err = abs(d - tgt)
        if code and err > 1.5:
            pga_ok = False
        print(
            f"| {code} | {20*math.log10(max(zz,1e-30)):.1f} | {d:.1f} | "
            f"{tgt:.0f} | {err:.1f} |"
        )
        sys.stdout.flush()
    print(f"\nPGA ±1.5 dB: {'PASS' if pga_ok else 'MISS'}\n")

    # Id at all PGA codes (tt/27)
    print("## Id vs PGA code (tt/27, one path ×2) [SCH]\n")
    print("| code | Id_IQ mA |")
    print("|---:|---:|")
    for code in (0, 6, 12, 24):
        g0, g1 = PGA[code]
        r = op_current("mos_tt", 1.20, 27, g0, g1)
        print(f"| {code} | {2*r['id_mA']:.3f} |")
        sys.stdout.flush()

    print(
        "\n## Budget [SCH]\n"
        "| Item | Target | Result |\n"
        "|---|---|---|\n"
        f"| TIA+AAF Id I+Q | ≤ {ID_LIM} mA | "
        f"{max(ok_id) if ok_id else float('nan'):.2f} |\n"
        f"| AAF @ 8 MHz | ≥ 25 dB | {aa8:.1f} |\n"
        f"| AAF @ 32 MHz | ≥ 45 dB | {aa32:.1f} |\n"
        f"| PGA steps | 0/−6/−12/−24 ±1.5 | "
        f"{'PASS' if pga_ok else 'MISS'} |\n"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
