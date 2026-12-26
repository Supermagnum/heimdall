#!/usr/bin/env python3
"""P4.5 TX area, UHF die margin, and TX-mode current proposal [HAND].

Run from the repo root:
  python3 -u analog/tx/model/run_p45_area.py
"""
from __future__ import annotations

import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "summary_p45_area.txt")

MIM_F_PER_UM2 = 1.5e-15
RATIO_MIM = 1.41
RATIO_CTSD = 4.93
CAP_MM2 = 0.66
CELL_UM2 = 136.0
FLOP_UM2 = 20.0
N_CELL = 168
N_FLOP = 38
FILT_UM = 148.8
N_FILT = 12
BUF_W = 20.0
BUF_L = 67.0
N_BUF = 8
# P4.1 other-block terms. Modulator uses the laid rx_mixer_uhf box.
MOD_MM2 = 0.104316
DRV_MM2 = 0.050
# RX LNA attenuator leaf, used as the TX_ATT size reference.
ATT_MM2 = 0.0667
PHASE2 = 1.722858
RX = 2.178340
OTHER = 1.02000
ROUTE = 1.15
LIM_26 = 6.76
LIM_28 = 7.84


def say(lines, text=""):
    print(text, flush=True)
    lines.append(text)


def die_of(tx):
    block = PHASE2 + RX + OTHER + tx
    return block * ROUTE


def margin(die, limit):
    return 100.0 * (limit - die) / limit


def main():
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    lines = []
    filt_plate = N_FILT * FILT_UM * FILT_UM / 1e6
    buf_plate = N_BUF * BUF_W * BUF_L / 1e6
    fir_content = (N_CELL * CELL_UM2 + N_FLOP * FLOP_UM2) / 1e6
    filt_laid = filt_plate * RATIO_MIM
    buf_laid = buf_plate * RATIO_MIM
    fir_laid = fir_content * RATIO_CTSD
    dac_filt = fir_laid + filt_laid + buf_laid
    whole = dac_filt + MOD_MM2 + ATT_MM2 + DRV_MM2
    p44 = (N_CELL * CELL_UM2 / 1e6) * RATIO_CTSD + filt_laid + 0.1793

    say(lines, "# P4.5 TX area, die margin, and current proposal")
    say(lines, "")
    say(lines, "The P4.4 0.667 mm2 sum is DAC MOS laid at 4.93, filter MIM laid at 1.41,")
    say(lines, "and the P4.1 allowance 0.1793 mm2 for modulator, driver and gain [HAND].")
    say(lines, "That sum is %.4f mm2. It does not include buffer compensation capacitors" % p44)
    say(lines, "or the flop content.")
    say(lines, "")
    say(lines, "| Block | Content or plate mm2 | Laid mm2 | Tag |")
    say(lines, "|---|---:|---:|---|")
    say(lines, "| FIR cells and flops, I+Q | %.4f | %.4f | HAND |" % (fir_content, fir_laid))
    say(lines, "| Filter MIM, 12 x 148.8 um | %.4f | %.4f | HAND from DS |" % (filt_plate, filt_laid))
    say(lines, "| Buffer compensation MIM, 8 x 20 x 67 um | %.4f | %.4f | HAND from DS |" % (buf_plate, buf_laid))
    say(lines, "| DAC and filter | | %.4f | HAND |" % dac_filt)
    say(lines, "| UHF modulator, rx_mixer_uhf box | | %.4f | HAND from GDS |" % MOD_MM2)
    say(lines, "| TX_ATT, RX LNA attenuator leaf | | %.4f | HAND from GDS |" % ATT_MM2)
    say(lines, "| PA driver, P4.1 allowance | | %.4f | HAND |" % DRV_MM2)
    say(lines, "| Whole TX | | %.4f | HAND |" % whole)
    say(lines, "")
    say(lines, "TX cap 0.66 mm2. Whole TX %s the cap by %.4f mm2 [HAND]."
        % ("meets" if whole <= CAP_MM2 else "misses", abs(whole - CAP_MM2)))
    say(lines, "")
    say(lines, "UHF die uses the P3.14 boxes, routing 15 percent [HAND from GDS].")
    say(lines, "Limits 6.76 mm2 at 2.6 mm and 7.84 mm2 at 2.8 mm. The 5 percent floor")
    say(lines, "needs the die at or below 6.422 mm2 and 7.448 mm2.")
    say(lines, "")
    say(lines, "| TX mm2 | Die mm2 | Margin 2.6 mm | Floor 2.6 | Margin 2.8 mm | Floor 2.8 |")
    say(lines, "|---:|---:|---:|---|---:|---|")
    for tx, name in ((0.65, "P3.14 hand"), (whole, "P4.5 whole TX"), (CAP_MM2, "cap")):
        die = die_of(tx)
        m26 = margin(die, LIM_26)
        m28 = margin(die, LIM_28)
        say(lines, "| %.4f | %.4f | %.2f %% | %s | %.2f %% | %s |"
            % (tx, die, m26, "meet" if m26 >= 5.0 else "miss",
               m28, "meet" if m28 >= 5.0 else "miss"))
        del name
    say(lines, "")
    say(lines, "## TX-mode current proposal")
    say(lines, "")
    say(lines, "Whole-chip TX limit 60 mA typ. Measured and recorded shares:")
    say(lines, "")
    say(lines, "| Share | mA | Tag |")
    say(lines, "|---|---:|---|")
    say(lines, "| UHF LO, VCO and PLL analogue | 10.41 | SCH |")
    say(lines, "| TX baseband, 32 MHz, tt / 27 C | 6.507 | SCH |")
    say(lines, "| phase1l RX VCD, TX chain gated in that VCD | 6.196 | TOOL |")
    say(lines, "| tx_chain leaf when active | 1.016 | TOOL |")
    say(lines, "| pll_dig_slow | 1.564 | TOOL |")
    say(lines, "| LDO quiescent sum | 0.23 | SCH/HAND |")
    say(lines, "| Bandgap, refs, POR | 0.15 | HAND |")
    say(lines, "| I/O | 0.30 | HAND |")
    say(lines, "")
    # Class-A hand estimate. Pin is -5 dBm, 0.1257 V rms, 50 ohm.
    vpk = 0.1257 * math.sqrt(2.0)
    ipk = vpk / 50.0
    say(lines, "PA driver is not simulated. A class-A estimate at 0.1257 V rms into 50 ohm")
    say(lines, "needs at least %.2f mA peak. Bias at twice that peak is %.2f mA [HAND]."
        % (ipk * 1e3, 2.0 * ipk * 1e3))
    say(lines, "The UHF modulator core current is not simulated. Its LO buffers are inside the LO share.")
    known = 10.41 + 6.507 + 6.196 + 1.564 + 0.23 + 0.15 + 0.30
    say(lines, "Known TX-mode sum, using the RX phase1l VCD and adding the active tx_chain leaf,")
    say(lines, "is %.2f mA before the driver and the modulator [SCH/TOOL/HAND]." % (known + 1.016))
    say(lines, "Proposed TX-mode budget: 40 mA typical, inside the 60 mA limit, with 8 mA")
    say(lines, "held for the PA driver and the modulator until those blocks are simulated [HAND].")
    open(OUT, "w").write("\n".join(lines) + "\n")
    print("wrote", OUT)


if __name__ == "__main__":
    main()
