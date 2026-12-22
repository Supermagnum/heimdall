# RX fit-to-box floorplan

P3.9k. Fixed rectangles. A block is generated inside its rectangle. The rectangle is not grown. A miss is reported for an owner decision.

Coordinates are RX-local micrometres. The VHF mixer sits on the `lo_vhf_top` west face (D28). The recorded `lo_vhf_top` placement is origin (1568.410, 1571.120), rotation 180, bbox (848.68, 1366.19)–(2341.38, 2133.33) [GDS, P2.7.6c]. The west face is x = 848.68 um on that chip floorplan.

| Block | Rectangle um | Area mm2 | Place |
|---|---|---:|---|
| rx_lna | 1000 x 300 | 0.300 | RF input side of the RX |
| rx_mixer_vhf | 300 x 250 | 0.075 | West of the `lo_vhf_top` west face, LO pins facing east |
| rx_mixer_uhf | 300 x 250 | 0.075 | Beside the UHF divider, south of the VHF mixer |
| rx_tia_aaf_iq | 500 x 540 | 0.270 | East of the mixers. I and Q share the rectangle |
| rx_ctsd I | 500 x 300 | 0.150 | East of the TIA I output |
| rx_ctsd Q | 500 x 300 | 0.150 | East of the TIA Q output |
| RX | | 1.020 | Sum of the six rectangles. Inter-block routing is outside this sum |

Supply and ground use the TopMetal1 / TopMetal2 grid and are strapped into every leaf. Signal tracks use M4 / M5 over the cell. M4 over a MIM plate is allowed only where the plate row already keeps that rule. Neighbouring leaves share rings. Small leaves are merged where the parent placer can do that without a new short.

The package limit used for the die re-total is 7.84 mm2, about a 2.8 mm die [HAND]. The earlier 6.76 mm2 tally is the 2.6 mm case.

## P3.10 area plan

Report only. No layout was changed. The boxes below are the P3.9k GDS [GDS]. Detail: `analog/rx/layout/p38/out/summary_p310_area.txt` and `summary_p310_area_detail.txt`.

Each square micrometre of the top box is assigned once, in this order: inductor, MIM, MOS active, resistor, ring / tap, TopMetal supply, M1-M5 routing, empty. MOS active is the drawn Activ, so it understates the MOS device footprint. The drawn union is the better content measure.

| Block | bbox mm2 | inductor | MIM | MOS | resistor | ring/tap | supply | routing | empty |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| rx_lna | 0.7118 | 0.0223 | 0.0755 | 0.0128 | 0.0013 | 0.0173 | 0.0371 | 0.0371 | 0.5084 |
| rx_mixer_vhf | 0.1445 | 0.0000 | 0.0107 | 0.0097 | 0.0059 | 0.0000 | 0.0003 | 0.0092 | 0.1087 |
| rx_mixer_uhf | 0.1043 | 0.0000 | 0.0160 | 0.0059 | 0.0000 | 0.0000 | 0.0001 | 0.0033 | 0.0789 |
| rx_tia_aaf_iq | 0.6932 | 0.0000 | 0.1117 | 0.0228 | 0.0120 | 0.0001 | 0.0504 | 0.0851 | 0.4111 |
| rx_ctsd | 0.3783 | 0.0000 | 0.0583 | 0.0128 | 0.0096 | 0.0000 | 0.0278 | 0.0558 | 0.2141 |

| Block | drawn union mm2 | empty vs drawn | leaf extent mm2 |
|---|---:|---:|---:|
| rx_lna | 0.1713 | 0.5405 | 0.6099 |
| rx_mixer_vhf | 0.0305 | 0.1140 | 0.1335 |
| rx_mixer_uhf | 0.0254 | 0.0789 | 0.0961 |
| rx_tia_aaf_iq | 0.2766 | 0.4165 | 0.5864 |
| rx_ctsd | 0.1594 | 0.2190 | 0.2841 |

The LNA core device extent is 0.4629 mm2. The attenuator leaf is 0.0667 mm2. The LNA inductor instance is 0.0223 mm2. The LNA core MIM-like instance boxes sum to 0.0923 mm2. The servo resistor instances sum to 0.0010 mm2 [GDS].

### Realistic minimum

The realistic minimum keeps the current leaves. It pulls each parent ring to the leaf extent plus the measured ring inset, routes the supply on TopMetal over the cell, and does not redraw a leaf. It is a hand pack from the GDS, not a new layout [HAND from GDS].

| Block | Current mm2 | Realistic min mm2 | What the pack assumes |
|---|---:|---:|---|
| rx_lna | 0.7118 | 0.6325 | Width stays 1220.04 um. The top Metal4 escape moves from y 577.03 to a 6 um margin above the leaf top, height 518.43 um |
| rx_mixer_vhf | 0.1445 | 0.1445 | Height is set by the leaf top. Right-edge M2-M5 stay |
| rx_mixer_uhf | 0.1043 | 0.1043 | Width is set by the leaf edges |
| rx_tia_aaf_iq | 0.6932 | 0.6362 | Ring inset 14.05 um on each side of the leaf extent. One leaf per row stays, because the side-by-side pack shorted vdd to vss |
| rx_ctsd | 0.3783 | 0.3151 | Same 14.05 um ring inset. Top Metal2 pins move with the ring |

RX at this minimum is 0.6325 + 0.1445 + 0.1043 + 0.6362 + 2 x 0.3151 = 2.1477 mm2 [HAND]. The leaf-extent sum, which ignores rings, is 1.9941 mm2 and is a lower bound, not a pack. The drawn-union sum, with two CTSD channels, is 0.8226 mm2 and is a content floor, not a pack.

A VHF mixer 8-column capacitor row is 8 x 53.68 um plus gaps and does not fit a 300 um rectangle. A 4 x 4 capacitor pack was not built. The UHF mixer width 415.60 um exceeds 300 um. A 2 x 2 capacitor pack was not built. The TIA leaf-box sum is already above the 0.270 mm2 rectangle. One CTSD leaf-box sum is already above 0.150 mm2.

### Area cuts

| Element | Area now | Cut | Performance cost |
|---|---:|---|---|
| LNA attenuator | leaf 0.0667 mm2, parent save 0.1131 mm2 on the realistic height | Remove the on-chip 0 / -6 / -12 / -24 dB steps. Remaining right edge is the ptap at 986.96 um. Width 1001.81 um, area 0.5194 mm2 | The board already has PE4312 attenuators. The on-chip 0 dB path already adds metal loss, 53.78 ohm with the switches shorted [PEX-RC, P3.9e] |
| LNA Cout | plate inside the core | Moving Cout off chip does not shrink the parent unless the core is redrawn | Output node capacitance rises on the board path |
| LNA servo RC | resistor box 0.0010 mm2 | Removing it saves no useful area | The drain DC hold is lost. Post-layout tt/27 drain is 0.831 V with the servo [PEX-RC, P3.9j] |

RX with the attenuator cut, on the realistic pack, is 2.0346 mm2 [HAND].

### Supply grid

The P3.9k pin-to-source resistance is LNA 27-79 ohm and TIA 69-117 ohm [PEX-RC]. Magic extract sheet resistance is TopMetal1 18 mohm/sq and TopMetal2 11 mohm/sq typical, 21 and 15 mohm/sq at the high corner [DS].

The grid that reaches a few ohm is TopMetal2 straps 20 um wide on a 100 um pitch, with TopMetal1 drops into each leaf. A 20 um TopMetal2 strap over the TIA height 1356.83 um is 0.75 ohm typical and 1.02 ohm at the high sheet corner. Three such straps in parallel are under 0.4 ohm before the via and Metal1 drop [HAND from DS]. Over-the-cell TopMetal adds no bounding-box area if the strap may cross the cell. A strap that must sit in a channel costs its width times the block length. This grid was not built. The present straps are not yet a few ohms.

### TX estimate

The die tally still carries TX as 0.65 mm2 [HAND]. TX has no layout and no block split in the repo. RX hand areas are LNA 0.15, mixer 0.18, TIA/AAF 0.15, ADC IQ 0.30, RX total about 0.83, D27 0.90 [HAND]. Layout over hand is LNA 4.75, mixers 1.38, TIA 4.62, ADC IQ 2.52, RX/0.90 2.68, RX/0.83 2.90 [HAND from GDS].

TX scaled by those ratios is 0.90 to 3.08 mm2. The RX-total ratios give 1.74 mm2 from D27 and 1.89 mm2 from the 0.83 mm2 chain estimate [HAND].

### Die totals

Other blocks excluding RX and TX stay 3.87317 mm2. Routing is 15 percent of the block sum. Margin is (limit - die) / limit. The 5 percent floor needs RX at or below 1.061 mm2 at 2.6 mm, and at or below 1.953 mm2 at 2.8 mm, with TX held at 0.65 mm2 [HAND].

| Case | RX mm2 | TX mm2 | Die mm2 | Margin 6.76 | Margin 7.84 |
|---|---:|---:|---:|---:|---:|
| Current GDS | 2.4104 | 0.65 | 7.97361 | -17.95% | -1.70% |
| (a) realistic min, 2.6 mm | 2.1477 | 0.65 | 7.6716 | -13.49% | |
| (b) realistic min, 2.8 mm | 2.1477 | 0.65 | 7.6716 | | 2.15% |
| (c) realistic min and attenuator cut | 2.0346 | 0.65 | 7.5415 | -11.56% | 3.81% |
| (a) with TX at the D27 ratio | 2.1477 | 1.74 | 8.9263 | -32.05% | |
| (b) with TX at the D27 ratio | 2.1477 | 1.74 | 8.9263 | | -13.86% |
| (c) with TX at the D27 ratio | 2.0346 | 1.74 | 8.7962 | -30.12% | -12.20% |
| Leaf-extent bound, TX 0.65 | 1.9941 | 0.65 | 7.4949 | -10.87% | 4.40% |

No case meets the 5 percent floor. The leaf-extent bound already exceeds the 1.953 mm2 RX budget at 2.8 mm. If TX scales with the RX experience, the 2.8 mm budget for RX falls to 0.862 mm2, which is at the drawn-content floor.
