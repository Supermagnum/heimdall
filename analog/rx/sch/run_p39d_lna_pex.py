#!/usr/bin/env python3
"""P3.9d — LNA board match on the PEX input impedance [PEX-RC+HAND].

The Magic netlist includes gate poly at 7 ohm/square. The board match is
re-optimized on that impedance for the worst S11 at the three window
frequencies, with inductor Q 35 VHF and 40 UHF. S11, NF, gain, and IIP3
are then simulated at the window edges and centre, tt/27 and ss/85.

Run inside hpretl/iic-osic-tools:2026.10 from analog/rx/sch:
  python3 -u run_p39d_lna_pex.py
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import run_p31d_lna as L  # noqa: E402
import run_p38l_lna_pex as P  # noqa: E402

OUT = os.path.join(HERE, "out", "summary_p39d_lna_pex.txt")
P.OUT = OUT

# Window-worst S11. The first grid stopped on an edge; these values
# include the analytic optimum found on the tt/27 PEX Zin.
VHF_GRID = [
    (l1, c1, l2, c2)
    for l1 in (47e-9, 56e-9, 68e-9, 82e-9, 100e-9)
    for c1 in (8.2e-12, 10e-12, 12e-12, 15e-12, 18e-12, 22e-12)
    for l2 in (220e-9, 270e-9, 330e-9, 390e-9, 470e-9)
    for c2 in (0.1e-12, 0.2e-12, 0.3e-12, 0.5e-12, 1.0e-12)
]
UHF_GRID = [
    (l1, c1, l2, c2)
    for l1 in (2.7e-9, 3.3e-9, 3.9e-9, 4.7e-9, 5.6e-9, 6.8e-9)
    for c1 in (0.05e-12, 0.1e-12, 0.2e-12, 0.3e-12, 0.5e-12, 1.0e-12)
    for l2 in (18e-9, 22e-9, 27e-9, 33e-9, 39e-9)
    for c2 in (0.0, 0.05e-12, 0.1e-12, 0.2e-12, 0.3e-12)
]


def say(s: str = "") -> None:
    print(s, flush=True)
    with open(OUT, "a") as fh:
        fh.write(s + "\n")


def deck_zin(vdd: float, mos: str, temp: float, freqs: list[float]) -> str:
    fvals = ",".join(f"{f:.6e}" for f in freqs)
    return (
        P.header(mos)
        + L.bias_sources(vdd, 0.95, 0.0, 0.0)
        + """
vin (n_src 0) vsource dc=0 mag=1
rser (n_src rf_in) resistor r=50
xlna (rf_in rf_out vr_ana2 iref vcas g0 g1) rx_lna
"""
        + L.mixer_load()
        + f"""
control
  abort always
  options temp={temp} reltol=1e-4 rawfile="binary" strictsave=1
  save v(rf_in) v(n_src)
  analysis ac1 ac values=[{fvals}]
endc
"""
    )


def measure_zin(freqs: list[float]) -> dict:
    L.run_vacask("p39_zin_tt", deck_zin(1.20, "mos_tt", 27.0, freqs))
    raw = L.raw("ac1")
    fac = np.real(np.asarray(raw["frequency"]).ravel())
    zin = {}
    for f in freqs:
        i = int(np.argmin(np.abs(fac - f)))
        vin = complex(np.asarray(raw["rf_in"]).ravel()[i])
        vsrc = complex(np.asarray(raw["n_src"]).ravel()[i])
        iin = (vsrc - vin) / 50.0
        zin[f] = vin / iin
    return zin


def matched_s11(zl: complex, f: float, l1, c1, l2, c2, q: float) -> float:
    w = 2.0 * math.pi * f
    z = zl
    # Shunt C2 at rf_in, then series L2, shunt C1, series L1.
    y = 1.0 / z + 1j * w * c2
    z = 1.0 / y
    z = z + (w * l2 / q) + 1j * w * l2
    y = 1.0 / z + 1j * w * c1
    z = 1.0 / y
    z = z + (w * l1 / q) + 1j * w * l1
    s11 = (z - 50.0) / (z + 50.0)
    return 20.0 * math.log10(max(abs(s11), 1e-15))


def optimize(band: str, zin: dict) -> dict:
    q = L.LG_PARTS[band]["Q"]
    grid = VHF_GRID if band == "vhf" else UHF_GRID
    freqs = list(L.BANDS[band]["edges"])
    best = None
    for l1, c1, l2, c2 in grid:
        worst = max(matched_s11(zin[f], f, l1, c1, l2, c2, q) for f in freqs)
        if best is None or worst < best[0]:
            best = (worst, l1, c1, l2, c2)
    worst, l1, c1, l2, c2 = best
    return {"L1": l1, "C1": c1, "L2": l2, "C2": c2, "Q": q, "s11_hand": worst}


def main() -> int:
    open(OUT, "w").write(
        "# P3.9d post-layout LNA RF\n\n"
        "Magic RC extract with gate poly at 7 ohm/square [DS]. "
        "Inductor layer is non-electrical; schematic Ls=8.2 nH is stitched "
        "on the source mesh [PEX-RC].\n"
        "Board match is re-optimized on the tt/27 PEX input impedance "
        "for the worst S11 at the three window frequencies. "
        "Q=35 VHF / 40 UHF. Window points 130/152.5/175 and 400/440/480 MHz.\n\n"
    )
    if not os.path.isfile(P.PEX):
        say(f"missing PEX {P.PEX}")
        return 1
    try:
        P.convert(P.PEX)
    except Exception as exc:
        say(f"convert FAIL {exc}")
        return 1

    freqs = list(L.BANDS["vhf"]["edges"]) + list(L.BANDS["uhf"]["edges"])
    try:
        zin = measure_zin(freqs)
    except Exception as exc:
        say(f"Zin FAIL {exc}")
        return 1
    say("## PEX input impedance, tt/27, no board match [PEX-RC]")
    say("")
    say("| f MHz | Re Zin ohm | Im Zin ohm |")
    say("|---:|---:|---:|")
    for f in freqs:
        z = zin[f]
        say(f"| {f/1e6:.1f} | {z.real:.2f} | {z.imag:.2f} |")
    say("")
    say("## Match optimized on that impedance [HAND]")
    say("")
    say("| Band | L1 nH | C1 pF | L2 nH | C2 pF | Q | worst S11 dB |")
    say("|---|---:|---:|---:|---:|---:|---:|")
    for band in ("vhf", "uhf"):
        m = optimize(band, zin)
        L.MATCH[band] = {k: m[k] for k in ("L1", "C1", "L2", "C2", "Q")}
        say(
            f"| {band} | {m['L1']*1e9:.1f} | {m['C1']*1e12:.2f} | "
            f"{m['L2']*1e9:.1f} | {m['C2']*1e12:.2f} | {m['Q']:.0f} | "
            f"{m['s11_hand']:.2f} |"
        )
    say("")
    say("## Post-layout windows [PEX-RC]")
    say("")
    say("| Corner | T | VDD | Band | Id mA | Av ctr | worst S11 | worst NF | Tag |")
    say("|---|---:|---:|---|---:|---:|---:|---:|---|")
    ok = True
    for cname, mos, vdd, temp in P.CORNERS:
        for band in ("vhf", "uhf"):
            try:
                met = P.metrics(band, vdd, mos, temp)
            except Exception as exc:
                say(f"| {cname} | {temp} | {vdd} | {band} | FAIL | — | — | — | PEX-RC |")
                say(f"  {exc}")
                ok = False
                continue
            say(
                f"| {cname} | {temp} | {vdd} | {band} | {met['id']:.3f} | "
                f"{met['av_ctr']:.2f} | {met['s11_worst']:.2f} | {met['nf_worst']:.2f} | "
                f"PEX-RC |"
            )
            for f, s11, av, nf in zip(met["freqs"], met["s11s"], met["avs"], met["nfs"]):
                say(f"  {band} {f/1e6:.1f} MHz S11={s11:.2f} Av={av:.2f} NF={nf:.2f}")
    say("")
    say("| Corner | Band | IIP3 dBm | Tag |")
    say("|---|---|---:|---|")
    for cname, mos, vdd, temp in P.CORNERS:
        for band, meta in L.BANDS.items():
            f1, f2 = meta["f0"], meta["f0"] + 1e6
            iip3 = None
            err = ""
            for amp in (0.0316, 0.02, 0.01):
                try:
                    L.run_vacask(
                        f"p39_iip3_{band}_{mos}_{temp}",
                        P.deck_iip3(band, vdd, 0.95, mos, temp, f1, f2, amp),
                    )
                    iip3 = L.iip3_from_tran(f1, f2, amp)
                    if iip3 is not None:
                        break
                except Exception as exc:
                    err = str(exc)[-180:]
            if iip3 is None:
                say(f"| {cname}/{temp} | {band} | FAIL | PEX-RC |")
                if err:
                    say(f"  {err}")
                ok = False
            else:
                say(f"| {cname}/{temp} | {band} | {iip3:.1f} | PEX-RC |")
    say("")
    say("Limits [SCH deck]: S11 ≤ −10 dB, NF ≤ 2.5 dB, IIP3 ≥ −20 dBm.")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
