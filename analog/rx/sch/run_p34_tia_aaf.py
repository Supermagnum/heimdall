#!/usr/bin/env python3
"""P3.4 — TIA/AAF AC, noise, AA, PGA, corners, current [SCH].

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
ID_LIM = 3.0  # mA I+Q
CORNERS = [
    ("tt", "mos_tt", 1.20, 27),
    ("tt", "mos_tt", 1.20, -40),
    ("tt", "mos_tt", 1.20, 85),
    ("ss", "mos_ss", 1.08, 27),
    ("ss", "mos_ss", 1.08, 85),
    ("ff", "mos_ff", 1.32, 27),
    ("ff", "mos_ff", 1.32, 85),
]
PGA = {0: (0.0, 0.0), 6: (1.2, 0.0), 12: (0.0, 1.2), 24: (1.2, 1.2)}


def hdr(mos: str = "mos_tt") -> str:
    return T.hdr(mos) + f'include "{INC}"\n'


def inst(g0: float = 0.0, g1: float = 0.0) -> str:
    return (
        f"g0 (g0 0) vsource dc={g0}\n"
        f"g1 (g1 0) vsource dc={g1}\n"
        "xt (inp inn outp outn vdd 0 g0 g1) rx_tia_aaf\n"
    )


def op_current(mos: str, vdd: float, temp: float) -> dict:
    text = (
        hdr(mos)
        + f"vdd (vdd 0) vsource dc={vdd}\n"
        + "vinp (inp 0) vsource dc=0.6\n"
        + "vinn (inn 0) vsource dc=0.6\n"
        + inst()
        + f"""
control
  abort always
  options temp={temp} reltol=1e-3 rawfile="binary" strictsave=1
  save i(vdd) v(outp) v(outn) v(inp)
  analysis op1 op
endc
"""
    )
    B.run_vacask("tia_op", text)
    raw = B.raw("op1")
    id_mA = float("nan")
    for k in ("vdd:flow(br)", "i(vdd)"):
        try:
            id_mA = abs(float(np.real(np.asarray(raw[k]).ravel()[0]))) * 1e3
            break
        except Exception:
            continue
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


def ac_gain(f_list: list[float], g0: float = 0.0, g1: float = 0.0) -> dict[float, complex]:
    text = (
        hdr()
        + f"vdd (vdd 0) vsource dc={VDD}\n"
        + "vin (inp 0) vsource dc=0.6 mag=0.5\n"
        + "vinn (inn 0) vsource dc=0.6 mag=-0.5\n"
        + inst(g0, g1)
        + f"""
control
  abort always
  options temp=27 reltol=1e-3 rawfile="binary" strictsave=1
  save v(outp) v(outn) v(inp) v(inn)
  analysis ac1 ac values=[{", ".join(f"{f:.6e}" for f in f_list)}]
endc
"""
    )
    B.run_vacask("tia_ac", text)
    raw = B.raw("ac1")
    out: dict[float, complex] = {}
    vp = np.asarray(raw["outp"]).ravel()
    vn = np.asarray(raw["outn"]).ravel()
    ip = np.asarray(raw["inp"]).ravel()
    inn = np.asarray(raw["inn"]).ravel()
    for i, f in enumerate(f_list):
        vd = complex(vp[i]) - complex(vn[i])
        vi = complex(ip[i]) - complex(inn[i])
        out[f] = vd / vi if abs(vi) > 1e-30 else complex(0)
    return out


def noise_nf(f: float = 2e6) -> float:
    """Output noise / (4kTR_s * |Av|^2) style NF referred to 50 Ω [SCH HAND]."""
    # Use onoise at out differential approx via outp
    text = (
        hdr()
        + f"vdd (vdd 0) vsource dc={VDD}\n"
        + "vin (inp 0) vsource dc=0.6 mag=1\n"
        + "vinn (inn 0) vsource dc=0.6\n"
        + "rser (inp rf_dummy) resistor r=50\n"  # unused; port is inp
        + inst()
        + f"""
control
  abort always
  options temp=27 reltol=1e-3 rawfile="binary" strictsave=1
  save v(outp) v(outn)
  analysis ac1 ac values=[{f:.6e}]
  analysis n1 noise in="vin" out=["outp"] values=[{f:.6e}]
endc
"""
    )
    try:
        B.run_vacask("tia_n", text)
        raw = B.raw("n1")
        # Vacask noise key varies; try common
        for k in raw.names if hasattr(raw, "names") else []:
            pass
        onoise = None
        for key in ("onoise_spectrum", "outp", "onoise"):
            try:
                onoise = float(abs(complex(np.asarray(raw[key]).ravel()[0])))
                break
            except Exception:
                continue
        if onoise is None:
            return float("nan")
        g = ac_gain([f])[f]
        av2 = abs(g) ** 2
        k = 1.380649e-23
        t = 300.0
        n_src = 4.0 * k * t * 50.0 * av2
        return 10.0 * math.log10(onoise / max(n_src, 1e-30))
    except Exception as e:
        print(f"  noise fail: {e}", flush=True)
        return float("nan")


def stb_gm() -> dict:
    """Loop-ish stability proxy: open Rf phase margin via unity-gain probe [SCH]."""
    # Closed-loop AC peaking / step as proxy
    text = (
        hdr()
        + f"vdd (vdd 0) vsource dc={VDD}\n"
        + "vinp (inp 0) vsource dc=0.6\n"
        + "vinn (inn 0) vsource dc=0.6\n"
        + inst()
        + f"""
control
  abort always
  options temp=27 reltol=1e-3 rawfile="binary" strictsave=1
  save v(outp) v(outn)
  analysis tr1 tran stop=2u step=1n
endc
"""
    )
    # step on inp
    text = text.replace(
        "vinp (inp 0) vsource dc=0.6",
        'vinp (inp 0) vsource type="pulse" val0=0.6 val1=0.65 delay=0.2u rise=1n fall=1n width=1u period=2u',
    )
    try:
        B.run_vacask("tia_stb", text)
        tr = B.raw("tr1")
        t = np.real(np.asarray(tr["time"]).ravel())
        v = np.real(np.asarray(tr["outp"]).ravel()) - np.real(np.asarray(tr["outn"]).ravel())
        m = t > 0.25e-6
        vv = v[m]
        pk = float(np.max(vv) - np.min(vv))
        return dict(swing=pk, ok=pk < 1.5)
    except Exception as e:
        return dict(swing=float("nan"), ok=False, err=str(e)[:80])


def main() -> int:
    if not os.path.isfile(INC):
        import subprocess
        subprocess.check_call([sys.executable, "build_tia_aaf.py"], cwd=HERE)

    print("# P3.4 TIA / PGA / AAF3 [SCH]\n")
    print(
        "Topology: FD cascode VG TIA (Rf=2k) + divider PGA + "
        "3× real-pole OTA-RC AAF (fc≈0.8 MHz/pole). AA split from CT Σ-Δ study.\n"
    )
    sys.stdout.flush()

    # OP / current corners (one path; ×2 for IQ)
    print("## OP / current (one BB path) [SCH]\n")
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

    # AC / AA
    freqs = [1e5, 5e5, 1.5e6, 2e6, 8e6, 9e6, 32e6, 36e6]
    print("## Closed-loop AC (PGA 0 dB) [SCH]\n")
    print("| f | |Av| dB |")
    print("|---:|---:|")
    g = ac_gain(freqs)
    av0 = abs(g[2e6])
    for f in freqs:
        print(f"| {f/1e6:.2f} MHz | {20*math.log10(max(abs(g[f]), 1e-30)):.1f} |")
    # AA relative to in-band (500 kHz) — 2 MHz is already in transition
    href = abs(g[5e5])
    aa8 = 20 * math.log10(max(href / max(abs(g[8e6]), 1e-30), 1e-30))
    aa32 = 20 * math.log10(max(href / max(abs(g[32e6]), 1e-30), 1e-30))
    print(
        f"\nAA vs 0.5 MHz: @8 MHz {aa8:.1f} dB (need ≥25 AAF share); "
        f"@32 MHz {aa32:.1f} dB (need ≥45) → "
        f"{'PASS' if aa8 >= 25 and aa32 >= 45 else 'MISS'} [SCH]\n"
    )
    sys.stdout.flush()

    # PGA steps
    print("## PGA steps @ 2 MHz [SCH]\n")
    print("| code dB | |Av| dB | Δ vs 0 |")
    print("|---:|---:|---:|")
    g0 = abs(ac_gain([2e6], *PGA[0])[2e6])
    print(f"| 0 | {20*math.log10(max(g0,1e-30)):.1f} | 0.0 |")
    for code in (6, 12, 24):
        gg = abs(ac_gain([2e6], *PGA[code])[2e6])
        d = 20 * math.log10(max(gg, 1e-30)) - 20 * math.log10(max(g0, 1e-30))
        print(f"| {code} | {20*math.log10(max(gg,1e-30)):.1f} | {d:.1f} |")
        sys.stdout.flush()

    print("\n## Stability pulse (diff out swing) [SCH]\n")
    st = stb_gm()
    print(f"| swing | {st.get('swing', float('nan')):.3f} V | ok={st.get('ok')} |")

    print("\n## Noise NF proxy @ 2 MHz [SCH]\n")
    nf = noise_nf(2e6)
    print(f"| NF proxy | {nf:.1f} dB |")

    print(
        "\n## Budget vs chain [HAND+SCH]\n"
        "| Item | Target | Result |\n"
        "|---|---|---|\n"
        f"| TIA+AAF Id I+Q | ≤ {ID_LIM} mA | "
        f"{max(ok_id) if ok_id else float('nan'):.2f} |\n"
        f"| AAF @ 8 MHz | ≥ 25 dB | {aa8:.1f} |\n"
        f"| AAF @ 32 MHz | ≥ 45 dB | {aa32:.1f} |\n"
        "| PGA span | ≥ 24 dB | codes 0/6/12/24 |\n"
        "| CM / latch | usable @ 1.2 V | see OP table |\n"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
