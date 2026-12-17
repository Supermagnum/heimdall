#!/usr/bin/env python3
"""P3.8 — DAC topology bisect: NRZ / RZ / clk-gated RZ at N=16384 [SCH].

P3.5b step (b) used NRZ + complementary gates and toggled. RZ mid-return
while DAC switches stay on may fight Rdac (loop fault class). Compare:

  nrz       — complementary gates, no srz
  rz_fix    — complementary + srz mid return (build_ctsd)
  rz_gated  — complementary + series clk/clkb enable + srz

Run: python3 -u run_p38_dac_rz_nrz.py
"""
from __future__ import annotations

import os
import re
import sys

import numpy as np

import build_ctsd as BLD
import run_p32c_hr3 as B
import run_p37g_ctsd_hr3 as G

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_SUM = os.path.join(HERE, "out", "summary_p38_dac_rz_nrz.txt")
N = 32768  # nfft≥16384 → k_bw≥6 (N=16k saturates FFT at ~340 dB)
VDIFF = 0.40

SW_FIX = (
    "  mbn (tap_p bit vrefn vss) sg13_lv_nmos w=12u l=0.13u ng=4\n"
    "  mbp (tap_n bitb vrefp vdd) sg13_lv_pmos w=12u l=0.13u ng=4\n"
    "  mbn2 (tap_n bitb vrefn vss) sg13_lv_nmos w=12u l=0.13u ng=4\n"
    "  mbp2 (tap_p bit vrefp vdd) sg13_lv_pmos w=12u l=0.13u ng=4\n"
)
SW_GATED = (
    "  mbn (tap_p bit mid_n vss) sg13_lv_nmos w=12u l=0.13u ng=4\n"
    "  mckn (mid_n clk vrefn vss) sg13_lv_nmos w=12u l=0.13u ng=4\n"
    "  mbp (tap_n bitb mid_p vdd) sg13_lv_pmos w=12u l=0.13u ng=4\n"
    "  mckp (mid_p clkb vrefp vdd) sg13_lv_pmos w=12u l=0.13u ng=4\n"
    "  mbn2 (tap_n bitb mid_n2 vss) sg13_lv_nmos w=12u l=0.13u ng=4\n"
    "  mckn2 (mid_n2 clk vrefn vss) sg13_lv_nmos w=12u l=0.13u ng=4\n"
    "  mbp2 (tap_p bit mid_p2 vdd) sg13_lv_pmos w=12u l=0.13u ng=4\n"
    "  mckp2 (mid_p2 clkb vrefp vdd) sg13_lv_pmos w=12u l=0.13u ng=4\n"
)
SRZ = (
    "  srz_p (n1p clkb vmid vss) sg13_lv_nmos w=12u l=0.13u ng=4\n"
    "  srz_n (n1n clkb vmid vss) sg13_lv_nmos w=12u l=0.13u ng=4\n"
)


def append(s: str) -> None:
    print(s, flush=True)
    with open(OUT_SUM, "a") as f:
        f.write(s + "\n")


def setup() -> None:
    os.environ["CTSD_CINT"] = "14.4676e-12"
    os.environ["CTSD_CMP"] = "ideal"
    os.environ["CTSD_FS"] = "36e6"
    os.environ["CTSD_NG_TAIL"] = "8"
    os.environ["CTSD_NG_IN"] = "16"
    os.environ["CTSD_NG_LOAD"] = "4"
    os.environ["CTSD_RBIAS"] = "8k"
    os.environ["CTSD_WIN"] = "60u"
    BLD.build()


def patch(kind: str) -> None:
    path = os.path.join(HERE, "netlists", "rx_ctsd.inc")
    txt = open(path).read()
    # Replace from first mbn through srz_n (inclusive of optional gated lines)
    pat = re.compile(
        r"  mbn \(tap_p bit.*?\n(?:  mck.*?\n|  mbp.*?\n|  mbn2.*?\n|"
        r"  mbp2.*?\n|  srz_.*?\n)*",
        re.S,
    )
    if not pat.search(txt):
        raise RuntimeError("DAC switch block not found")
    if kind == "nrz":
        repl = SW_FIX
    elif kind == "rz_fix":
        repl = SW_FIX + SRZ
    elif kind == "rz_gated":
        repl = SW_GATED + SRZ
    else:
        raise ValueError(kind)
    open(path, "w").write(pat.sub(repl, txt, count=1))


def run_one(kind: str) -> dict:
    setup()
    patch(kind)
    tper = 1.0 / G.FS
    ft = G.inband_tone_hz(N)
    text = G._ctsd_deck(
        "mos_tt", 27.0, 1.2, ampl_se=0.5 * VDIFF, f_tone=ft,
        n_cycles=N, noise=True,
    )
    B.run_vacask(f"p38_rz_{kind}", text)
    tr = B.raw("tr1")
    ys = G._sample_bits(tr, N, tper, 1.2)
    m = G._band_sndr(ys, ft)
    tog = int(np.sum(np.abs(np.diff(ys)) > 0.5))
    valid = tog >= 8 and 0.2 <= m["duty"] <= 0.8
    return dict(
        kind=kind,
        sndr_db=m["sndr_db"],
        duty=m["duty"],
        toggles=tog,
        k_bw=m["k_bw"],
        nfft=m["nfft"],
        f_tone=ft,
        valid=valid,
        dr_est=m["sndr_db"] + 20.0 * np.log10(G.VFS / max(VDIFF, 1e-12)),
        tag="SCH",
    )


def main() -> int:
    open(OUT_SUM, "w").write("")
    append("# P3.8 DAC NRZ vs RZ vs clk-gated [SCH]\n")
    append(f"N={N}, Vdiff={VDIFF} V, CTSD_CMP=ideal, tt/27.\n")
    append(
        "| Variant | SNDR | DR_est | duty | tog | k_bw | valid | Tag |\n"
        "|---|---:|---:|---:|---:|---:|---|---|"
    )
    best = None
    for kind in ("nrz", "rz_fix", "rz_gated"):
        append(f"  running {kind}…")
        try:
            r = run_one(kind)
        except Exception as e:
            append(f"| {kind} | FAIL | — | — | — | — | no | {e} |")
            continue
        append(
            f"| {kind} | {r['sndr_db']:.1f} | {r['dr_est']:.1f} | "
            f"{r['duty']:.3f} | {r['toggles']} | {r['k_bw']} | "
            f"{'yes' if r['valid'] else 'no'} | SCH |"
        )
        if r["valid"] and (
            best is None or r["sndr_db"] > best["sndr_db"]
        ):
            best = r
    if best:
        append(f"\nBest valid: {best['kind']} SNDR={best['sndr_db']:.1f} [SCH]")
        # Leave netlist as best topology for subsequent long record
        setup()
        patch(best["kind"])
        append(f"Netlist left as {best['kind']}.")
        if best["kind"] != "rz_fix":
            append(
                "NOTE: build_ctsd.py still emits rz_fix; promote winner "
                "into build_ctsd if accepted."
            )
    else:
        append("\nNo valid bitstream among variants.")
        setup()
        patch("rz_fix")
    append("DONE")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
