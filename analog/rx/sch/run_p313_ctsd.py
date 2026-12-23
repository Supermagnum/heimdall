#!/usr/bin/env python3
"""P3.13 — post-layout delay and 200 kHz SNDR of the rearranged rx_ctsd [PEX-RC].

KLayout flatten of the P3.13 parent, then Magic RC, minres 50.
The extract keeps vdd. The DAC tap is tap_p. N=8192, tt/27, VDD 1.20.
Reference is the P3.12b post-layout result, 71.7 dB, clock-to-tap 0.562 ns,
current 1.556 mA.

Run inside the container from analog/rx/sch:
  python3 -u run_p313_ctsd.py
"""
from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import run_p312_ctsd as P312  # noqa: E402

P312.PEX = os.path.abspath(os.path.join(
    HERE, "..", "layout", "p38", "out", "pex_p313", "rx_ctsd_flat_rc",
    "rx_ctsd.pex.spice"))
P312.INC = os.path.join(HERE, "netlists", "rx_ctsd_pex_p313.inc")
P312.OUT = os.path.join(HERE, "out", "summary_p313_ctsd.txt")


def main() -> int:
    open(P312.OUT, "w").write(
        "# P3.13 CT Sigma-Delta post-layout delay and SNDR\n\n"
        "k_eld 0. R_ELD removed. N=8192. tt/27. VDD 1.20. Vdiff 0.40 V. "
        "Band 200 kHz.\n"
        "Extract: KLayout flatten, then Magic RC, minres 50. "
        "Tap node tap_p.\n\n"
    )
    if not os.path.isfile(P312.PEX):
        P312.say(f"missing {P312.PEX}")
        return 1
    # convert() reads the rebound PEX / INC.
    P312.convert()
    text = open(P312.INC).read()
    open(P312.INC, "w").write(
        text.replace("[P3.12b rebuilt]", "[P3.13 parent]", 1))
    f_tone = P312.R.inband_tone(P312.N)
    P312.say(f"tone {f_tone:.1f} Hz")
    P312.say("")
    P312.say("| Src | clk to bit ns | clk to tap ns | Tag |")
    P312.say("|---|---:|---:|---|")
    try:
        d = P312.measure_delay(f_tone)
    except Exception as exc:
        P312.say("| PEX-RC | FAIL | FAIL | PEX-RC |")
        P312.say(f"  {exc}")
        return 1
    P312.say(
        f"| PEX-RC tt/27 | {d['bit_ns']:.3f} | {d['tap_ns']:.3f} | PEX-RC |"
    )
    P312.say(
        f"  toggling edges {d['tap_v0']:.0f}, "
        f"shortest clk-to-tap {d['tap_v1']:.3f} ns"
    )
    P312.say("")
    P312.say("| Src | SNDR dB | duty | toggles | Id mA | nfft | k_bw | Tag |")
    P312.say("|---|---:|---:|---:|---:|---:|---:|---|")
    row = P312.run_sndr(f_tone)
    P312.say(
        f"| PEX-RC tt/27 | {row['sndr']:.1f} | {row['duty']:.3f} | "
        f"{row['tog']} | {row['id_ma']:.3f} | {row['nfft']} | "
        f"{row['k_bw']} | PEX-RC |"
    )
    P312.say("")
    P312.say(
        "P3.12b reference post-layout SNDR 71.7 dB, clock-to-tap 0.562 ns, "
        "current 1.556 mA [PEX-RC]."
    )
    P312.say(
        f"This extract minus the P3.12b SNDR "
        f"{row['sndr'] - 71.7:.1f} dB [PEX-RC]."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
