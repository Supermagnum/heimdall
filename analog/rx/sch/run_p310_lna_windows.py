#!/usr/bin/env python3
"""P3.10 — post-layout LNA windows [PEX-RC].

No VHF match is chosen. The IIP3 gate stayed open. Do not run this
script until a VHF match passes IIP3 >= -20 dBm at all nine corners.
UHF match 12 nH / 4.70 pF / 39 nH / 0 remains the P3.9k S11 match.
vcas 1.00 V. Chip NF uses NF_rest 8 dB [HAND]. IIP3 is run separately.

Run inside the container from analog/rx/sch:
  python3 -u run_p310_lna_windows.py
"""
from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

OUT = os.path.join(HERE, "out", "summary_p310_lna_windows.txt")


def main() -> int:
    text = (
        "# P3.10 post-layout LNA windows\n\n"
        "vcas 1.00 V. No VHF match is chosen. "
        "UHF match 12 nH / 4.70 pF / 39 nH / 0 remains the P3.9k S11 match. "
        "Chip NF uses NF_rest 8 dB [HAND].\n\n"
        "No VHF match passed IIP3 >= -20 dBm at all nine corners. "
        "Windows were not run.\n"
    )
    open(OUT, "w").write(text)
    print(text, end="", flush=True)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
