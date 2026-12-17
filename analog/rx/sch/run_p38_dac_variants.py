#!/usr/bin/env python3
"""P3.8 — DAC switch variants vs short SNDR (ideal cmp, N=32768).

Original (P3.5–P3.7g): mbn2/mbp2 share bit/bitb with mbn/mbp → on bit=1
both refs fight; on bit=0 all four off (DAC open). That is the loop fault.

Variants:
  bug     — original gates
  fix     — complementary gates (bit=0 drives opposite refs)
  fix_inv — fix with vrefp/vrefn swapped (sign flip)
  two     — only mbn+mbp (bit=1 drive only; no bit=0 path)

Run: python3 -u run_p38_dac_variants.py
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np

import build_ctsd as BLD
import run_p32c_hr3 as B
import run_p37g_ctsd_hr3 as G

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_SUM = os.path.join(HERE, "out", "summary_p38_dac_variants.txt")
N = 8192  # nfft=16384 → bin≈2.2 kHz, k_bw≈6 (usable for 20 dB-class)
VDIFF = 0.40


def append(s: str) -> None:
    print(s, flush=True)
    with open(OUT_SUM, "a") as f:
        f.write(s + "\n")


def build_ideal() -> None:
    os.environ["CTSD_CINT"] = "14.4676e-12"
    os.environ["CTSD_CMP"] = "ideal"
    os.environ["CTSD_FS"] = "36e6"
    os.environ["CTSD_NG_TAIL"] = "8"
    os.environ["CTSD_NG_IN"] = "16"
    os.environ["CTSD_NG_LOAD"] = "4"
    os.environ["CTSD_RBIAS"] = "8k"
    os.environ["CTSD_WIN"] = "60u"
    BLD.build()


DAC = {
    "bug": (
        "  mbn (tap_p bit vrefn vss) sg13_lv_nmos w=12u l=0.13u ng=4\n"
        "  mbp (tap_n bitb vrefp vdd) sg13_lv_pmos w=12u l=0.13u ng=4\n"
        "  mbn2 (tap_n bit vrefn vss) sg13_lv_nmos w=12u l=0.13u ng=4\n"
        "  mbp2 (tap_p bitb vrefp vdd) sg13_lv_pmos w=12u l=0.13u ng=4\n"
    ),
    "fix": (
        "  mbn (tap_p bit vrefn vss) sg13_lv_nmos w=12u l=0.13u ng=4\n"
        "  mbp (tap_n bitb vrefp vdd) sg13_lv_pmos w=12u l=0.13u ng=4\n"
        "  mbn2 (tap_n bitb vrefn vss) sg13_lv_nmos w=12u l=0.13u ng=4\n"
        "  mbp2 (tap_p bit vrefp vdd) sg13_lv_pmos w=12u l=0.13u ng=4\n"
    ),
    # Inverted feedback: bit=1 drives positive refs (NMOS→vrefn on tap_n, PMOS→vrefp on tap_p)
    "fix_inv": (
        "  mbn (tap_n bit vrefn vss) sg13_lv_nmos w=12u l=0.13u ng=4\n"
        "  mbp (tap_p bitb vrefp vdd) sg13_lv_pmos w=12u l=0.13u ng=4\n"
        "  mbn2 (tap_p bitb vrefn vss) sg13_lv_nmos w=12u l=0.13u ng=4\n"
        "  mbp2 (tap_n bit vrefp vdd) sg13_lv_pmos w=12u l=0.13u ng=4\n"
    ),
    "two": (
        "  mbn (tap_p bit vrefn vss) sg13_lv_nmos w=12u l=0.13u ng=4\n"
        "  mbp (tap_n bitb vrefp vdd) sg13_lv_pmos w=12u l=0.13u ng=4\n"
    ),
}


def patch_dac(kind: str) -> None:
    path = os.path.join(HERE, "netlists", "rx_ctsd.inc")
    txt = open(path).read()
    # Replace from first mbn through srz block start
    import re
    pat = re.compile(
        r"  mbn \(tap_p bit.*?\n(?:  mbp.*?\n)?(?:  mbn2.*?\n)?(?:  mbp2.*?\n)?",
        re.S,
    )
    if not pat.search(txt):
        raise RuntimeError("DAC block not found")
    txt = pat.sub(DAC[kind], txt, count=1)
    open(path, "w").write(txt)


def run_one(kind: str) -> dict:
    build_ideal()
    patch_dac(kind)
    tper = 1.0 / G.FS
    f_tone = G.inband_tone_hz(N)
    text = G._ctsd_deck(
        "mos_tt", 27.0, 1.2, ampl_se=0.5 * VDIFF, f_tone=f_tone,
        n_cycles=N, noise=True,
    )
    B.run_vacask(f"p38_dac_{kind}", text)
    tr = B.raw("tr1")
    ys = G._sample_bits(tr, N, tper, 1.2)
    m = G._band_sndr(ys, f_tone)
    tog = int(np.sum(np.abs(np.diff(ys)) > 0.5))
    return dict(
        kind=kind,
        sndr_db=m["sndr_db"],
        duty=m["duty"],
        toggles=tog,
        nfft=m["nfft"],
        k_bw=m["k_bw"],
        f_tone=f_tone,
        bin_hz=m["bin_hz"],
        tag="SCH",
    )


def main() -> int:
    open(OUT_SUM, "w").write("")
    append("# P3.8 DAC switch variants [SCH]\n")
    append(f"N={N}, Vdiff={VDIFF} V, CTSD_CMP=ideal, tt/27.\n")
    append(
        "| Variant | SNDR dB | duty | toggles | nfft | k_bw | f_tone | Tag |\n"
        "|---|---:|---:|---:|---:|---:|---:|---|"
    )
    best = None
    for kind in ("bug", "fix", "fix_inv", "two"):
        append(f"  running {kind}…")
        try:
            r = run_one(kind)
        except Exception as e:
            append(f"| {kind} | FAIL | — | — | — | — | — | {e} |")
            continue
        append(
            f"| {kind} | {r['sndr_db']:.1f} | {r['duty']:.3f} | {r['toggles']} | "
            f"{r['nfft']} | {r['k_bw']} | {r['f_tone']:.0f} | SCH |"
        )
        if best is None or (
            r["toggles"] >= 8
            and r["sndr_db"] > best.get("sndr_db", float("-inf"))
        ):
            best = r
    append(f"\nBest usable: {best}\n")
    if best and best["kind"] != "bug":
        # write winning DAC into build_ctsd.py is already 'fix'; if fix_inv wins, patch
        append(f"Selected variant for build_ctsd: {best['kind']}\n")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)
    raise SystemExit(main())
