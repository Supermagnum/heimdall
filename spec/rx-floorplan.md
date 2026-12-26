# RX fit-to-box floorplan

P4.7: the one-chip placement is `spec/chip-floorplan.md`. The UHF-only floorplan in section P3.14 is superseded. This file keeps the RX rectangle and area records.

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

## P3.11 Phase 2 area audit and TX estimate

Report only. No Phase 2 layout was changed. `rx_ctsd` was rebuilt with k_eld = 0 and no R_ELD. The box stayed 554.70 x 682.04 um, 0.3783 mm2 [GDS]. DRC non-density and unique LVS passed [TOOL]. Detail: `analog/rx/layout/p38/out/summary_p311_area.txt` and `summary_drc_lvs_rx_ctsd.txt`.

The P3.10 realistic RX minimum stays 2.1477 mm2, because the CTSD box and the 14.05 um ring pack did not change [HAND from GDS].

Each square micrometre of the top box is assigned once, in the P3.10 order. MOS active understates the device footprint. The drawn union is the better content measure [GDS]. The VCO island is `analog/vco/layout/p272c/out/vco_top.gds.gz`. The older `analog/vco/layout/out/vco_top.gds.gz` is not this island.

| Block | box um | bbox | inductor | MIM | MOS | resistor | ring/tap | supply | routing | empty | drawn |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| lo_vhf_top | 1492.70 x 767.14 | 1.1451 | 0.0000 | 0.0003 | 0.0006 | 0.0004 | 0.0001 | 0.0001 | 0.0440 | 1.0995 | 0.0452 |
| lo_uhf_top | 343.06 x 975.48 | 0.3347 | 0.0000 | 0.0003 | 0.0006 | 0.0002 | 0.0001 | 0.0001 | 0.0155 | 0.3179 | 0.0166 |
| pll_analog_top | 983.61 x 539.10 | 0.5303 | 0.0000 | 0.0121 | 0.0813 | 0.0000 | 0.1816 | 0.0000 | 0.0206 | 0.2346 | 0.1331 |
| vco_top | 627.18 x 735.46 | 0.4613 | 0.0758 | 0.0333 | 0.0092 | 0.0090 | 0.0000 | 0.0107 | 0.0287 | 0.2944 | 0.1099 |
| vr_lo | 598.92 x 296.88 | 0.1778 | 0.0000 | 0.0003 | 0.0145 | 0.0004 | 0.0000 | 0.0001 | 0.0063 | 0.1561 | 0.0217 |
| pll_dig_slow | 253.78 x 272.50 | 0.0692 | 0.0000 | 0.0000 | 0.0240 | 0.0000 | 0.0000 | 0.0042 | 0.0135 | 0.0274 | 0.0451 |
| pll_mmd23 | 294.51 x 62.21 | 0.0183 | 0.0000 | 0.0000 | 0.0001 | 0.0000 | 0.0000 | 0.0000 | 0.0030 | 0.0153 | 0.0030 |
| pll_bandcal_rip | 914.31 x 123.67 | 0.1131 | 0.0000 | 0.0000 | 0.0003 | 0.0000 | 0.0001 | 0.0000 | 0.0208 | 0.0920 | 0.0211 |

`lo_vhf_top` drawn content is 3.9 percent of its box. `lo_uhf_top` drawn content is 5.0 percent of its box. The empty area is mostly inside the placed leaves and in the channels between them, not a halo outside the drawn outline. Parent M2 and M3 already reach the outline [GDS].

`pll_dig_slow` GDS is 0.0692 mm2. The die tally used the LibreLane core 0.0532 mm2 [TOOL]. The recorded DEF die outline was 0.0633 mm2. AFE digital as laid is 0.0692 + 2 x 0.0183 + 0.1131 = 0.2189 mm2 [GDS]. `tspc_dff` is 0.0040 mm2 and `tspc_dff_r` is 0.0047 mm2. Those two cells are inside `pll_mmd23` and `pll_bandcal_rip` and are not added again. `bandcal_hi` has RTL and no GDS.

### Realistic minimum

The realistic minimum keeps the current leaves. A parent box is pulled to the leaf extent plus the smallest measured leaf-to-edge gap, and not past the current parent box. A leaf cell keeps its current box. TopMetal over the cell adds no bounding-box area. Parent routes that now set the outline would have to move with the leaves. This pack was not built [HAND from GDS].

| Block | Current mm2 | Leaf extent mm2 | Inset um | Realistic min mm2 |
|---|---:|---:|---:|---:|
| lo_vhf_top | 1.1451 | 1.0531 | 7.70 | 1.0867 |
| lo_uhf_top | 0.3347 | 0.2934 | 3.20 | 0.3015 |
| pll_analog_top | 0.5303 | 0.5153 | 3.00 | 0.5228 |
| vco_top | 0.4613 | 0.4366 | 5.00 | 0.4499 |
| vr_lo | 0.1778 | 0.1628 | 7.50 | 0.1759 |
| pll_dig_slow | 0.0692 | 0.0588 | 5.47 | 0.0692 |
| pll_mmd23, each | 0.0183 | 0.0041 | 1.67 | 0.0183 |
| pll_bandcal_rip | 0.1131 | 0.0142 | 1.67 | 0.1131 |

Phase 2 as laid is 2.8680 mm2. Phase 2 at the realistic minimum is 2.7557 mm2. The save is 0.1123 mm2 [HAND from GDS]. The leaf cells keep their current boxes, because their outlines are set by pin metal, not by a parent ring.

### TX estimate

TX has no layout and no recorded block split. The hand total is 0.65 mm2 [HAND]. The split below shares that 0.65 mm2 in the same proportions as the RX hand areas of the matching block type. It is a proposed split, not a recorded number [HAND].

RX layout over hand, from the P3.9k boxes: LNA 4.745, mixers 1.382, TIA 4.621, ADC IQ 2.522 [HAND from GDS].

| TX block | Matching RX type | Hand mm2 | Ratio | Scaled mm2 |
|---|---|---:|---:|---:|
| DAC | ADC IQ | 0.2500 | 2.522 | 0.6305 |
| Reconstruction filter | TIA / AAF | 0.1250 | 4.621 | 0.5777 |
| IQ modulator | mixer | 0.1500 | 1.382 | 0.2073 |
| PA driver | LNA | 0.1250 | 4.745 | 0.5932 |
| TX | | 0.6500 | | 2.0087 |

The range is 0.65 times the lowest RX ratio, 0.898 mm2, to 0.65 times the highest RX ratio, 3.084 mm2 [HAND]. Scaling the whole 0.65 mm2 by the P3.10 RX ratios gives 1.741 mm2 from D27 and 1.888 mm2 from the 0.83 mm2 chain estimate [HAND]. The die cases below use 2.0087 mm2 as the TX estimate from this run, and also show the old 0.65 mm2 row.

### Die totals

Other blocks excluding RX, TX and the Phase 2 rows stay 1.02000 mm2. That sum is VR_ANA1, VR_ANA2, VR_DIG, VR_PA, bandgap, POR, phase1l and pads. Routing is 15 percent of the block sum. Margin is (limit - die) / limit. Limits are 6.76 mm2 at 2.6 mm and 7.84 mm2 at 2.8 mm. The 5 percent floor needs the die at or below 6.422 mm2 at 2.6 mm, and at or below 7.448 mm2 at 2.8 mm [HAND].

RX is the P3.10 realistic minimum 2.1477 mm2. UHF-only RX drops the VHF mixer and is 2.0032 mm2. VHF-only RX drops the UHF mixer and is 2.0434 mm2. UHF-only drops `lo_vhf_top`. VHF-only drops `lo_uhf_top`. Cases (c) and (d) use the Phase 2 realistic minimum. The as-laid single-band rows are listed under them.

| Case | Phase 2 mm2 | RX mm2 | TX mm2 | Die mm2 | Limit mm2 | Margin | 5 % floor |
|---|---:|---:|---:|---:|---:|---:|---|
| (a) dual-band, Phase 2 as laid | 2.8680 | 2.1477 | 2.0087 | 9.2510 | 7.84 | -18.00 % | miss |
| (b) dual-band, Phase 2 realistic | 2.7557 | 2.1477 | 2.0087 | 9.1219 | 7.84 | -16.35 % | miss |
| (c) UHF-only, Phase 2 realistic | 1.6690 | 2.0032 | 2.0087 | 7.7060 | 6.76 | -13.99 % | miss |
| (d) VHF-only, Phase 2 realistic | 2.4542 | 2.0434 | 2.0087 | 8.6552 | 6.76 | -28.04 % | miss |
| (d) VHF-only, Phase 2 realistic | 2.4542 | 2.0434 | 2.0087 | 8.6552 | 7.84 | -10.40 % | miss |

| Case, TX held at 0.65 | Phase 2 mm2 | RX mm2 | TX mm2 | Die mm2 | Limit mm2 | Margin | 5 % floor |
|---|---:|---:|---:|---:|---:|---:|---|
| (a) dual-band, Phase 2 as laid | 2.8680 | 2.1477 | 0.65 | 7.6885 | 7.84 | 1.93 % | miss |
| (b) dual-band, Phase 2 realistic | 2.7557 | 2.1477 | 0.65 | 7.5594 | 7.84 | 3.58 % | miss |
| (c) UHF-only, Phase 2 realistic | 1.6690 | 2.0032 | 0.65 | 6.1435 | 6.76 | 9.12 % | meet |
| (c) UHF-only, Phase 2 as laid | 1.7229 | 2.0032 | 0.65 | 6.2055 | 6.76 | 8.20 % | meet |
| (d) VHF-only, Phase 2 realistic | 2.4542 | 2.0434 | 0.65 | 7.0927 | 6.76 | -4.92 % | miss |
| (d) VHF-only, Phase 2 realistic | 2.4542 | 2.0434 | 0.65 | 7.0927 | 7.84 | 9.53 % | meet |
| (d) VHF-only, Phase 2 as laid | 2.5333 | 2.0434 | 0.65 | 7.1837 | 6.76 | -6.27 % | miss |
| (d) VHF-only, Phase 2 as laid | 2.5333 | 2.0434 | 0.65 | 7.1837 | 7.84 | 8.37 % | meet |

With the scaled TX estimate, no case meets the 5 percent floor. With TX held at the old 0.65 mm2 hand row, UHF-only meets the floor at 2.6 mm, and VHF-only meets the floor at 2.8 mm and misses it at 2.6 mm. Dual-band at 2.8 mm still misses the floor. The 5 percent TX budget is 0.441 mm2 for case (a), 0.553 mm2 for case (b), 0.892 mm2 for UHF-only at 2.6 mm, 0.067 mm2 for VHF-only at 2.6 mm, and 0.959 mm2 for VHF-only at 2.8 mm, with Phase 2 at the realistic minimum [HAND].

## P3.12 packing pilot

The P3.11 realistic minimum kept the existing leaves. This run rebuilt `rx_ctsd` with larger leaves. Drawn content is Activ + SalBlock + MIM. The packed box is 654.51 x 779.94 um, 0.5105 mm2. Content is 0.0744 mm2. The ratio is 6.86, against the 0.22 mm2 target [GDS]. The MIM leaf is 0.0998 mm2 at 64 percent content. The OTA, comparator and passives leaves stay under 4 percent content. DRC non-density and unique LVS pass [TOOL]. Post-layout SNDR is 64.3 dB against 65.9 dB. Clock-to-tap is 2.323 ns. Current is 0.791 mA [PEX-RC].

`lo_vhf_top` was not changed. The box is 1.14511 mm2. The five top instances cover 0.65446 mm2. `lo_johnson_vhf` is 0.54747 mm2 and its child boxes sum to 0.06283 mm2 [GDS]. Detail: `analog/rx/sch/out/summary_p312.txt`.

## P3.13 parent arrangement and lo_vhf_top re-place

`rx_ctsd` is 604.20 x 504.15 um, 0.3046 mm2. The child boxes sum to 0.1970 mm2. The small leaves stay above the MIM bank. Both the small leaves and the MIM bank have west pins, so a leaf west of the MIM would cover those pins. The three OTA leaves stay east of the MIM bank. The parent box is above the 0.22 mm2 target. DRC non-density and unique LVS pass [TOOL]. Supply source and drain resistance is 36.70 ohm on vdd and 49.18 ohm on vss [PEX-RC]. Post-layout SNDR is 65.9 dB. Clock-to-tap is 0.584 ns. Current is 1.561 mA [PEX-RC]. Detail: `analog/rx/sch/out/summary_p313.txt`.

`lo_vhf_top` is 1254.38 x 779.14 um, 0.97734 mm2. `lo_johnson_vhf` is 0.44513 mm2. The five top instances cover 0.55213 mm2. Area outside those instances is 0.42521 mm2. The eight LO pins stay on the native east face at x = 719.48 um. The chip placement still rotates that face to the west. DRC non-density and unique LVS pass [TOOL]. VHF 8-phase MC mean+3 sigma is 1.296 degree against about 1.0 degree [SCH+PEX-RC]. The recorded chip placement above still names the signed 1.14511 mm2 box. That placement was not redrawn.

Other blocks excluding RX, TX and Phase 2 stay 1.02000 mm2. Routing is 15 percent of the block sum. RX as laid uses the P3.10 LNA, mixer and TIA boxes and two of the rebuilt `rx_ctsd` boxes: 0.7118 + 0.1445 + 0.1043 + 0.6932 + 2 x 0.304605 = 2.26301 mm2. Phase 2 as laid, with the rebuilt `lo_vhf_top`, is 2.8680 - 1.14511 + 0.97734 = 2.70023 mm2. Limits are 6.76 mm2 at 2.6 mm and 7.84 mm2 at 2.8 mm. The 5 percent floor needs the die at or below 6.422 mm2 at 2.6 mm, and at or below 7.448 mm2 at 2.8 mm [HAND].

| Case | Phase 2 mm2 | RX mm2 | TX mm2 | Die mm2 | Limit mm2 | Margin | 5 % floor |
|---|---:|---:|---:|---:|---:|---:|---|
| dual-band, TX 0.65 | 2.70023 | 2.26301 | 0.65 | 7.62822 | 6.76 | -12.84 % | miss |
| dual-band, TX 0.65 | 2.70023 | 2.26301 | 0.65 | 7.62822 | 7.84 | 2.70 % | miss |
| dual-band, TX 1.00 | 2.70023 | 2.26301 | 1.00 | 8.03072 | 6.76 | -18.80 % | miss |
| dual-band, TX 1.00 | 2.70023 | 2.26301 | 1.00 | 8.03072 | 7.84 | -2.43 % | miss |

No case meets the 5 percent floor. Dual-band at 2.8 mm with TX at 0.65 mm2 stays under the 7.84 mm2 package figure and misses the 5 percent floor.

## P3.12b leaf overhead

The generator ring is 0.40 um. Pins sit 0.50 um outside the side of the ring. Shared diffusion is not drawn. The rebuilt `rx_ctsd_ota` is 183.97 x 153.94 um, 0.0283 mm2, at 23.83 times drawn content. The comparator is 34.23 times content. The passives leaf is 23.02 times content. The MIM leaf is 1.41 times content [GDS]. The parent rings touch. The box is 636.30 x 525.75 um, 0.3345 mm2, against the 0.22 mm2 target [GDS]. DRC non-density and unique LVS pass [TOOL]. Supply source and drain resistance is 36.71 ohm on vdd and 49.19 ohm on vss [PEX-RC]. Post-layout SNDR is 71.7 dB. Clock-to-tap is 0.562 ns. Current is 1.556 mA [PEX-RC]. Detail: `analog/rx/sch/out/summary_p312b.txt`.

## P4.0 supply check

The P3.12b `rx_ctsd` PEX DC operating point has a worst source drop of 11.87 mV, on vss node vss_t50 [PEX-RC]. The drop is inside 20 mV. The supply item closes on that DC check. Detail: `analog/rx/sch/out/summary_p40.txt`.

## P3.14 UHF-only floorplan

The current `rx_ctsd` is the restored P3.12b layout, 636.30 x 525.75 um, 0.334532 mm2 [GDS]. The current `lo_vhf_top` is the restored signed layout, 1492.70 x 767.14 um, 1.145110 mm2 [GDS]. The P3.13 layouts are in `archive/p313/`. The UHF-only chip does not place `lo_vhf_top` or `rx_mixer_vhf`. Detail: `spec/uhf-chip.md` and `analog/rx/sch/out/summary_p314.txt`.

This section is a placement plan. No chip GDS is streamed.

### Recorded Phase 2 origins kept

Chip micrometres from the P2.7.6c record [GDS].

| Cell | Origin | Rot | Bbox um |
|---|---|---:|---|
| vco_top | (419.280, 1115.200) | 0 | (200.00, 1100.00)–(828.68, 1835.46) |
| lo_uhf_top | (938.215, 1128.186) | 0 | (848.68, 378.71)–(1191.75, 1354.19) |
| vr_lo | (200.000, 713.100) | 0 | (199.99, 783.12)–(798.91, 1080.00) |
| pll_analog_top | (200.000, 1860.460) | 0 | north of the VCO |

The signed `lo_vhf_top` placement, origin (1568.410, 1571.120), rotation 180, bbox (848.68, 1366.19)–(2341.38, 2133.33), is not used. That east area is free for the UHF RX and the TX.

### Block placement

| Block | Place |
|---|---|
| VCO and L2n0 | North-west, with VR_ANA1 at pin 3 |
| pll_analog_top | North of the VCO. Charge pump and loop filter stay east of the tank |
| vr_lo | South of the VCO, west of `lo_uhf_top` |
| lo_uhf_top | South of the VCO. UHF LO pins face south |
| rx_lna | South, at RF_IN pin 27 |
| rx_mixer_uhf | South of the `lo_uhf_top` LO face |
| rx_tia_aaf_iq | East of the UHF mixer |
| rx_ctsd I and Q | East of the TIA outputs, in the area released by dropping `lo_vhf_top` |
| TX | South, at RF_OP pin 30 and RF_ON pin 29 |
| phase1l and VR_DIG | South-east, away from the tank and the LNA |

### LO and RF paths

VCO to LO buffer to `lo_uhf_top` stays the short south path. The four UHF phases leave the south face of `lo_uhf_top` and enter `rx_mixer_uhf`. RF_IN enters `rx_lna`, then the UHF mixer, then the TIA, then the two `rx_ctsd` channels. TX leaves by RF_OP and RF_ON. The VHF 8-phase path and the D28 west-face mixer abutment are absent.

### Supply domains

| Domain | Loads | Return |
|---|---|---|
| VR_ANA1, pin 3 | VCO, LO buffer, charge pump | Own return, star at the pad side |
| VR_LO | Divider domains of `lo_uhf_top` | Own return |
| VR_ANA2, pin 25 | RX and TX / DAC | Own return, separate from VR_ANA1 |
| VR_DIG, pin 5 | phase1l and AFE digital | Own return |
| VR_PA, pin 1 | PA driver | Own return |
| Exposed pad | RF ground | Substrate and RF return |

`band_sel` stays on the digital map and is held at the UHF setting. The VHF divider, the 8-phase LO and the harmonic-reject mixer have no load on this chip.

### Die tally

Same method as `spec/uhf-chip.md`. RX as laid is 2.178340 mm2. Phase 2 without `lo_vhf_top` is 1.722858 mm2. Other blocks stay 1.02000 mm2. Routing is 15 percent [HAND from GDS].

| Case | Die mm2 | Limit mm2 | Margin | 5 % floor |
|---|---:|---:|---:|---|
| TX 0.65, 2.6 mm | 6.406878 | 6.76 | 5.22 % | meet |
| TX 0.65, 2.8 mm | 6.406878 | 7.84 | 18.28 % | meet |
| TX 1.00, 2.6 mm | 6.809378 | 6.76 | -0.73 % | miss |
| TX 1.00, 2.8 mm | 6.809378 | 7.84 | 13.15 % | meet |

The TX cap that keeps 2.6 mm at or above 5 percent is 0.663 mm2 [HAND from GDS].
