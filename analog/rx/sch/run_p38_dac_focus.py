#!/usr/bin/env python3
"""P3.8 — focused DAC bug vs fix at N=32768 (ideal + dff)."""
from __future__ import annotations

import os
import sys

import numpy as np

import build_ctsd as BLD
import run_p32c_hr3 as B
import run_p37g_ctsd_hr3 as G
import run_p38_dac_variants as V

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_SUM = os.path.join(HERE, "out", "summary_p38_dac_focus.txt")
N = 32768
VDIFF = 0.40


def append(s: str) -> None:
    print(s, flush=True)
    with open(OUT_SUM, "a") as f:
        f.write(s + "\n")


def setup(cmp_mode: str) -> None:
    os.environ["CTSD_CINT"] = "14.4676e-12"
    os.environ["CTSD_CMP"] = cmp_mode
    os.environ["CTSD_FS"] = "36e6"
    os.environ["CTSD_NG_TAIL"] = "8"
    os.environ["CTSD_NG_IN"] = "16"
    os.environ["CTSD_NG_LOAD"] = "4"
    os.environ["CTSD_RBIAS"] = "8k"
    os.environ["CTSD_WIN"] = "60u"
    BLD.build()
    if cmp_mode == "dff":
        try:
            import run_p37c_cmp_tia as C

            C.build_cmp_and_ctsd()
        except Exception as e:
            append(f"dff build warn: {e}")


def run_cfg(kind: str, cmp_mode: str, vdiff: float = VDIFF) -> dict:
    setup(cmp_mode)
    V.patch_dac(kind)
    tper = 1.0 / G.FS
    ft = G.inband_tone_hz(N)
    text = G._ctsd_deck(
        "mos_tt", 27.0, 1.2, ampl_se=0.5 * vdiff, f_tone=ft,
        n_cycles=N, noise=True,
    )
    tag = f"p38_f_{cmp_mode}_{kind}_{int(vdiff*100)}"
    B.run_vacask(tag, text)
    tr = B.raw("tr1")
    ys = G._sample_bits(tr, N, tper, 1.2)
    m = G._band_sndr(ys, ft)
    tog = int(np.sum(np.abs(np.diff(ys)) > 0.5))
    return dict(
        kind=kind,
        cmp=cmp_mode,
        sndr_db=m["sndr_db"],
        duty=m["duty"],
        toggles=tog,
        k_bw=m["k_bw"],
        nfft=m["nfft"],
        f_tone=ft,
        vdiff=vdiff,
        dr_est=m["sndr_db"] + 20.0 * np.log10(G.VFS / max(vdiff, 1e-12)),
        tag="SCH",
    )


def main() -> int:
    open(OUT_SUM, "w").write("")
    append("# P3.8 DAC focus N=32768 [SCH]\n")
    append("| cfg | SNDR | DR_est | duty | tog | k_bw | f | Tag |")
    append("|---|---:|---:|---:|---:|---:|---:|---|")

    rows = []
    for kind in ("bug", "fix"):
        append(f"  running ideal+{kind}…")
        r = run_cfg(kind, "ideal")
        rows.append(r)
        append(
            f"| ideal+{kind} | {r['sndr_db']:.1f} | {r['dr_est']:.1f} | "
            f"{r['duty']:.3f} | {r['toggles']} | {r['k_bw']} | "
            f"{r['f_tone']:.0f} | SCH |"
        )

    append("  running dff+fix…")
    r = run_cfg("fix", "dff")
    rows.append(r)
    append(
        f"| dff+fix | {r['sndr_db']:.1f} | {r['dr_est']:.1f} | "
        f"{r['duty']:.3f} | {r['toggles']} | {r['k_bw']} | "
        f"{r['f_tone']:.0f} | SCH |"
    )

    # Small-tone DR with ideal+fix
    append("\n## Small-tone DR_est ideal+fix [SCH]")
    append("  running small-tone…")
    r = run_cfg("fix", "ideal", vdiff=0.1 * G.VFS)
    append(
        f"Vdiff={r['vdiff']:.3f} SNDR={r['sndr_db']:.1f} "
        f"DR_est={r['dr_est']:.1f} duty={r['duty']:.3f} "
        f"k_bw={r['k_bw']} toggles={r['toggles']} [SCH]"
    )

    # Persist winning DAC into build_ctsd (already 'fix' gates)
    setup("dff")  # production cmp
    V.patch_dac("fix")
    append("\nNetlist left as CTSD_CMP=dff + DAC fix gates [SCH].")
    append("DONE")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)
    raise SystemExit(main())
