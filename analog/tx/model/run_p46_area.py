#!/usr/bin/env python3
"""P4.6 one-chip area, recovery plan, and 2.8 mm floorplan tally [HAND from GDS].

Run from the repo root:
  python3 -u analog/tx/model/run_p46_area.py
"""
from __future__ import annotations

import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "summary_p46_area.txt")

# Current laid boxes [GDS]. RX boxes remeasured from the restored GDS.
PHASE2 = {
    "vco_top": (627.18, 735.46, 0.461266),
    "lo_uhf_top": (343.06, 975.48, 0.334654),
    "lo_vhf_top": (1492.70, 767.14, 1.145110),
    "vr_lo": (598.92, 296.88, 0.177807),
    "pll_analog_top": (983.61, 539.10, 0.530264),
    "pll_dig_slow": (253.78, 272.50, 0.069152),
    "pll_mmd23": (294.51, 62.21, 0.018321),
    "pll_bandcal_rip": (914.31, 123.67, 0.113073),
}
RX = {
    "rx_lna": (1220.04, 583.43, 0.711810),
    "rx_mixer_vhf": (493.98, 292.51, 0.144494),
    "rx_mixer_uhf": (415.60, 251.00, 0.104316),
    "rx_tia_aaf_iq": (510.86, 1356.83, 0.693150),
    "rx_ctsd": (636.30, 525.75, 0.334532),
}
OTHER = 1.02000
TX_UHF = 0.7272
VHF_MOD = 0.144494
ROUTE = 0.15
LIM_28 = 7.84
FLOOR_28 = 7.448
DIE_UM = 2800.0

# P3.11 / P3.10 realistic minima that keep the current leaves [HAND from GDS].
LO_VHF_REAL = 1.0867
TIA_REAL = 0.6362
LNA_REAL = 0.6325
# Leaf-extent pull for the mixers, from P3.10 [HAND from GDS].
MIX_VHF_EXT = 0.1335
MIX_UHF_EXT = 0.0961
# P3.13 boxes. Not counted: phase MC failed and CTSD SNDR fell.
LO_VHF_P313 = 0.97734
CTSD_P313 = 0.304605


def say(lines, text=""):
    print(text, flush=True)
    lines.append(text)


def phase2_sum():
    return (
        PHASE2["vco_top"][2]
        + PHASE2["lo_uhf_top"][2]
        + PHASE2["lo_vhf_top"][2]
        + PHASE2["vr_lo"][2]
        + PHASE2["pll_analog_top"][2]
        + PHASE2["pll_dig_slow"][2]
        + 2.0 * PHASE2["pll_mmd23"][2]
        + PHASE2["pll_bandcal_rip"][2]
    )


def rx_sum():
    return (
        RX["rx_lna"][2]
        + RX["rx_mixer_vhf"][2]
        + RX["rx_mixer_uhf"][2]
        + RX["rx_tia_aaf_iq"][2]
        + 2.0 * RX["rx_ctsd"][2]
    )


def die_of(blocks):
    return blocks * (1.0 + ROUTE)


def margin(die, limit):
    return 100.0 * (limit - die) / limit


def overlap(a, b):
    ax0, ay0, ax1, ay1 = a
    bx0, by0, bx1, by1 = b
    return ax0 < bx1 and bx0 < ax1 and ay0 < by1 and by0 < ay1


def place():
    """Hand placement of the current boxes on a 2800 um die [HAND from GDS].

    South edge: RF_IN / RF_OP. lo_vhf_top, lo_uhf_top and rx_tia_aaf_iq
    are rotated so the current boxes fit. The D28 mixer abutment is not
    met in this pack.
    """
    tx = TX_UHF + VHF_MOD
    tx_w = DIE_UM - 1220.04 - 20.0
    tx_h = tx * 1e6 / tx_w
    lv_w, lv_h = 767.14, 1492.70
    lv_x = DIE_UM - lv_w
    boxes = {
        "rx_lna": (0.0, 0.0, 1220.04, 583.43),
        "tx": (DIE_UM - tx_w, 0.0, DIE_UM, tx_h),
        "lo_vhf_top": (lv_x, 600.0, DIE_UM, 600.0 + lv_h),
        "rx_mixer_vhf": (0.0, 600.0, 493.98, 892.51),
        "rx_mixer_uhf": (0.0, 910.0, 415.60, 1161.00),
        "rx_tia_aaf_iq": (510.0, 600.0, 510.0 + 1356.83, 600.0 + 510.86),
        "rx_ctsd_i": (510.0, 1130.0, 510.0 + 636.30, 1130.0 + 525.75),
        "rx_ctsd_q": (1160.0, 1130.0, 1160.0 + 636.30, 1130.0 + 525.75),
        "lo_uhf_top": (0.0, 1180.0, 343.06, 1180.0 + 975.48),
        "vr_lo": (360.0, 1680.0, 360.0 + 598.92, 1680.0 + 296.88),
        "vco_top": (360.0, 1990.0, 360.0 + 627.18, 1990.0 + 735.46),
        "pll_analog_top": (1000.0, 1680.0, 1000.0 + 983.61, 1680.0 + 539.10),
        "pll_dig_slow": (1000.0, 2240.0, 1000.0 + 253.78, 2240.0 + 272.50),
        "pll_mmd23_a": (1270.0, 2240.0, 1270.0 + 294.51, 2240.0 + 62.21),
        "pll_mmd23_b": (1270.0, 2310.0, 1270.0 + 294.51, 2310.0 + 62.21),
        "pll_bandcal_rip": (1000.0, 2530.0, 1000.0 + 914.31, 2530.0 + 123.67),
    }
    rot = {
        "lo_vhf_top": 90,
        "lo_uhf_top": 0,
        "rx_tia_aaf_iq": 90,
    }
    return boxes, tx, tx_w, tx_h, rot


def main():
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    lines = []
    p2 = phase2_sum()
    rx = rx_sum()
    tx_uhf = TX_UHF
    tx_dual = TX_UHF + VHF_MOD
    blocks_uhf_tx = p2 + rx + OTHER + tx_uhf
    blocks_dual = p2 + rx + OTHER + tx_dual
    die_uhf = die_of(blocks_uhf_tx)
    die_dual = die_of(blocks_dual)
    need_15 = blocks_dual - FLOOR_28 / (1.0 + ROUTE)

    say(lines, "# P4.6 one dual-band chip area and recovery plan")
    say(lines, "")
    say(lines, "PDK boxes are the restored GDS. The first die rows use 15 percent")
    say(lines, "routing of the block sum [HAND from GDS].")
    say(lines, "Limit 7.84 mm2 at 2.8 mm. The 5 percent floor needs the die at or")
    say(lines, "below 7.448 mm2 [HAND].")
    say(lines, "")
    say(lines, "| Group | mm2 | Tag |")
    say(lines, "|---|---:|---|")
    say(lines, "| Phase 2, both LO tops | %.4f | GDS |" % p2)
    say(lines, "| RX, both mixers, two rx_ctsd | %.4f | GDS |" % rx)
    say(lines, "| Other, pads and regulators | %.4f | HAND / SCH |" % OTHER)
    say(lines, "| TX, UHF path only | %.4f | HAND |" % tx_uhf)
    say(lines, "| VHF TX modulator, rx_mixer_vhf box | %.4f | HAND from GDS |" % VHF_MOD)
    say(lines, "| TX, both bands | %.4f | HAND from GDS |" % tx_dual)
    say(lines, "| Block sum, UHF TX path | %.4f | HAND from GDS |" % blocks_uhf_tx)
    say(lines, "| Block sum, both TX bands | %.4f | HAND from GDS |" % blocks_dual)
    say(lines, "")
    say(lines, "| Case | Die mm2 | Margin 2.8 mm | 5 percent floor |")
    say(lines, "|---|---:|---:|---|")
    say(lines, "| UHF TX path, 15 percent routing | %.4f | %.2f %% | %s |"
        % (die_uhf, margin(die_uhf, LIM_28), "meet" if die_uhf <= FLOOR_28 else "miss"))
    say(lines, "| Both TX bands, 15 percent routing | %.4f | %.2f %% | %s |"
        % (die_dual, margin(die_dual, LIM_28), "meet" if die_dual <= FLOOR_28 else "miss"))
    say(lines, "")
    say(lines, "Block-area save needed for the 5 percent floor, both TX bands,")
    say(lines, "15 percent routing: %.4f mm2 [HAND]." % need_15)
    say(lines, "")

    save_lo = PHASE2["lo_vhf_top"][2] - LO_VHF_REAL
    save_tia = RX["rx_tia_aaf_iq"][2] - TIA_REAL
    save_lna = RX["rx_lna"][2] - LNA_REAL
    save_mix = (RX["rx_mixer_vhf"][2] - MIX_VHF_EXT) + (RX["rx_mixer_uhf"][2] - MIX_UHF_EXT)
    save_ctsd = 0.0
    counted = save_lo + save_tia + save_lna + save_mix + save_ctsd
    stretch_lo = PHASE2["lo_vhf_top"][2] - LO_VHF_P313
    stretch_ctsd = 2.0 * (RX["rx_ctsd"][2] - CTSD_P313)

    say(lines, "## Area recovery")
    say(lines, "")
    say(lines, "Counted saves keep the signed phase match or the P3.12b SNDR.")
    say(lines, "Stretch saves are the P3.13 boxes and are not counted.")
    say(lines, "")
    say(lines, "| Item | Now mm2 | Plan mm2 | Counted save mm2 | Risk |")
    say(lines, "|---|---:|---:|---:|---|")
    say(lines, "| lo_vhf_top re-place, equal phase loads | %.4f | %.4f | %.4f | Phase C must stay at the signed 67.29-67.89 fF. P3.13 saved %.4f and failed MC at 1.296 deg |"
        % (PHASE2["lo_vhf_top"][2], LO_VHF_REAL, save_lo, stretch_lo))
    say(lines, "| rx_tia_aaf_iq parent | %.4f | %.4f | %.4f | Side-by-side pack shorted vdd to vss in P3.10. I and Q match |"
        % (RX["rx_tia_aaf_iq"][2], TIA_REAL, save_tia))
    say(lines, "| LNA join | %.4f | %.4f | %.4f | NF and S11. The P3.8n join at 0.3464 mm2 missed those gates |"
        % (RX["rx_lna"][2], LNA_REAL, save_lna))
    say(lines, "| rx_ctsd, keep SNDR 71.7 dB | %.4f | %.4f | %.4f | P3.13 reached %.4f and SNDR fell to 65.9 dB. Stretch save %.4f is not counted |"
        % (2.0 * RX["rx_ctsd"][2], 2.0 * RX["rx_ctsd"][2], save_ctsd, CTSD_P313, stretch_ctsd))
    say(lines, "| Mixers, leaf-extent pull | %.4f | %.4f | %.4f | Capacitor pack and LO pin face. P3.10 realistic min kept the current boxes |"
        % (RX["rx_mixer_vhf"][2] + RX["rx_mixer_uhf"][2], MIX_VHF_EXT + MIX_UHF_EXT, save_mix))
    say(lines, "| Counted block save | | | %.4f | |" % counted)
    say(lines, "")
    say(lines, "Counted save %.4f mm2 against the %.4f mm2 needed at 15 percent routing [HAND from GDS]."
        % (counted, need_15))
    say(lines, "Shortfall %.4f mm2 if routing stays 15 percent [HAND]." % (need_15 - counted))
    say(lines, "")

    boxes, tx, tx_w, tx_h, rot = place()
    names = list(boxes)
    hits = []
    for i, na in enumerate(names):
        for nb in names[i + 1:]:
            if overlap(boxes[na], boxes[nb]):
                hits.append("%s/%s" % (na, nb))
    xs0 = min(b[0] for b in boxes.values())
    ys0 = min(b[1] for b in boxes.values())
    xs1 = max(b[2] for b in boxes.values())
    ys1 = max(b[3] for b in boxes.values())
    placed = (xs1 - xs0) * (ys1 - ys0) / 1e6
    block_placed = 0.0
    outside = []
    for name, (x0, y0, x1, y1) in boxes.items():
        block_placed += (x1 - x0) * (y1 - y0) / 1e6
        if x0 < 0.0 or y0 < 0.0 or x1 > DIE_UM or y1 > DIE_UM:
            outside.append(name)
    fits = (not hits) and (not outside) and xs1 <= DIE_UM and ys1 <= DIE_UM
    free = LIM_28 - block_placed - OTHER
    # Leftover inside the 2.8 mm outline after the drawn boxes and the
    # other allowance. This is available area, not a routed-metal measure.
    leftover = free
    route_floor = leftover - (LIM_28 - FLOOR_28)

    say(lines, "## Floorplan placement")
    say(lines, "")
    say(lines, "Hand placement of the current boxes on 2800 x 2800 um [HAND from GDS].")
    say(lines, "TX rectangle %.1f x %.1f um holds the dual-band TX estimate %.4f mm2."
        % (tx_w, tx_h, tx))
    say(lines, "lo_vhf_top is rotated 90 degrees. rx_tia_aaf_iq is rotated 90 degrees.")
    say(lines, "The 1.020 mm2 other-block allowance is not given its own rectangle.")
    say(lines, "synth_top as placed in P2.7.8c has bbox y to 2930.15 um [GDS],")
    say(lines, "which does not fit a 2800 um die. This placement is a new pack.")
    say(lines, "rx_mixer_vhf does not abut the lo_vhf_top face in this pack (D28).")
    say(lines, "")
    say(lines, "| Block | x0 | y0 | x1 | y1 | Rot |")
    say(lines, "|---|---:|---:|---:|---:|---:|")
    for name, (x0, y0, x1, y1) in boxes.items():
        say(lines, "| %s | %.2f | %.2f | %.2f | %.2f | %d |"
            % (name, x0, y0, x1, y1, rot.get(name, 0)))
    say(lines, "")
    say(lines, "Placed bbox %.2f x %.2f um, %.4f mm2. Drawn block rectangles %.4f mm2."
        % (xs1 - xs0, ys1 - ys0, placed, block_placed))
    say(lines, "Overlaps: %s." % (", ".join(hits) if hits else "none"))
    say(lines, "Fits 2800 um: %s." % ("yes" if fits else "no"))
    say(lines, "Die 7.84 mm2 minus drawn rectangles minus the other allowance leaves")
    say(lines, "%.4f mm2 [HAND from GDS]. That leftover is available area."
        % leftover)
    say(lines, "It is not a routed-metal measurement.")
    say(lines, "")

    blocks_rec = blocks_dual - counted
    die_rec_15 = die_of(blocks_rec)
    spare_now = leftover
    spare_rec = leftover + counted
    # 5 percent floor spare is 7.84 - 7.448 = 0.392 mm2.
    need_spare = LIM_28 - FLOOR_28

    say(lines, "## Die after the counted recovery")
    say(lines, "")
    say(lines, "The 15 percent rows stay the historical tally. The placement rows")
    say(lines, "use the 2.8 mm outline. Spare is the leftover after blocks.")
    say(lines, "The 5 percent floor needs spare at or above %.4f mm2 [HAND]."
        % need_spare)
    say(lines, "A routed-metal total was not measured. If top-level routing uses")
    say(lines, "more than leftover minus %.4f mm2, the floor misses."
        % need_spare)
    say(lines, "")
    say(lines, "| Case | Block mm2 | Spare mm2 | Spare of 7.84 | 5 percent floor |")
    say(lines, "|---|---:|---:|---:|---|")
    say(lines, "| Current placement, other allowance reserved | %.4f | %.4f | %.2f %% | %s |"
        % (blocks_dual, spare_now, 100.0 * spare_now / LIM_28,
           "meet" if spare_now >= need_spare else "miss"))
    say(lines, "| Recovery placement, same leftover | %.4f | %.4f | %.2f %% | %s |"
        % (blocks_rec, spare_rec, 100.0 * spare_rec / LIM_28,
           "meet" if spare_rec >= need_spare else "miss"))
    say(lines, "| Current, 15 percent tally | %.4f | %.4f | %.2f %% | %s |"
        % (blocks_dual, LIM_28 - die_dual, margin(die_dual, LIM_28),
           "meet" if die_dual <= FLOOR_28 else "miss"))
    say(lines, "| Recovery, 15 percent tally | %.4f | %.4f | %.2f %% | %s |"
        % (blocks_rec, LIM_28 - die_rec_15, margin(die_rec_15, LIM_28),
           "meet" if die_rec_15 <= FLOOR_28 else "miss"))
    say(lines, "")
    say(lines, "Routing that still meets the floor on the current placement is at")
    say(lines, "most %.4f mm2, %.2f percent of the block sum [HAND]."
        % (route_floor, 100.0 * route_floor / blocks_dual))
    say(lines, "The other-block allowance is assumed to fit in the placement gap.")
    say(lines, "D28 abutment is not met. TX has no layout.")
    open(OUT, "w").write("\n".join(lines) + "\n")
    print("wrote", OUT)
    print("fits", fits, "overlaps", hits, "outside", outside)


if __name__ == "__main__":
    main()
