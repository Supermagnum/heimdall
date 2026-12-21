#!/usr/bin/env python3
"""P3.9k — schematic CT Sigma-Delta SNDR with k_eld 0.14 [SCH].

N=8192, tt/27, VDD 1.20, Vdiff 0.40 V, band 200 kHz. The post-layout
SNDR on the k_eld 0.0 extract stays the P3.9j result and is not rerun.

Run inside the container from analog/rx/sch:
  python3 -u run_p39k_ctsd_sndr.py
"""
from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import run_p38b_ctsd_remap as R  # noqa: E402
import run_p39f_ctsd_sndr as S  # noqa: E402

OUT = os.path.join(HERE, "out", "summary_p39k_ctsd_sndr.txt")


def say(s: str = "") -> None:
    print(s, flush=True)
    with open(OUT, "a") as fh:
        fh.write(s + "\n")


def main() -> int:
    open(OUT, "w").write(
        "# P3.9k schematic CT Sigma-Delta SNDR with delay compensation\n\n"
        "k_eld 0.14. R_ELD 13.71 kohm. N=8192. tt/27. VDD 1.20. "
        "Vdiff 0.40 V. Band 200 kHz.\n\n"
    )
    S.OUT = OUT
    f_tone = R.inband_tone(S.N)
    say(f"tone {f_tone:.1f} Hz, band {S.BW:.0f} Hz, N={S.N}")
    say("")
    say("| Src | SNDR dB | duty | toggles | Id mA | nfft | k_bw | Tag |")
    say("|---|---:|---:|---:|---:|---:|---:|---|")
    row = S.run_one("sch", f_tone)
    say(
        f"| SCH tt/27 | {row['sndr']:.1f} | {row['duty']:.3f} | "
        f"{row['tog']} | {row['id_ma']:.3f} | {row['nfft']} | "
        f"{row['k_bw']} | SCH |"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
