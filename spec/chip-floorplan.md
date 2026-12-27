# One-chip floorplan, 2.8 mm

P4.17 WIP. One SX1255-pin chip covers 130-175 MHz and 400-480 MHz. The die is 2.8 x 2.8 mm. VHF is cross-band only. There is no VHF TX far-out noise gate. The 5 percent floor is judged on total occupied area at or below 7.448 mm2. `decisions.md` is not edited here.

Detail: `analog/chip/layout/p417/out/summary_p417_floorplan.txt`. Picture: `analog/chip/layout/p417/out/chip_p417.png`. Target outlines: `analog/chip/layout/p417/out/p417_hand.json`.

## Pinout

The 32-lead map stays the SX1255 map in `spec/rf-frontend.md` section 2. The IHP `sg13g2_io` cells, PDK `a49358cc`, sit only at the pin sites [GDS]. There is no filler ring and no corner cell. Pad depth is 180.00 um. Pad edges follow the package land: pins 1-8 west, 9-16 south, 17-24 east, 25-32 north. RF_IN pin 27 and RF_OP pin 30 sit on the north edge.

| Edge | Pins |
|---|---|
| West, north to south | 1 VR_PA, 2 VBAT1, 3 VR_ANA1, 4 GND, 5 VR_DIG, 6 XTA, 7 GND, 8 XTB |
| South, west to east | 9 RESET to 16 VBAT2 |
| East, south to north | 17 SCK to 24 DIO3 |
| North, west to east | 32 VBAT3, 31 GND, 30 RF_OP, 29 RF_ON, 28 GND, 27 RF_IN, 26 GND, 25 VR_ANA2 |

Digital and supply pads on the west, south and east edges stay clustered as in P4.9. RF pads and their ground neighbours stay within 1 um of the straight bond site. Drawn pad cells are 0.4679 mm2 [GDS]. They are counted once. The cluster gap is 20.00 um. The widest free gap on an edge is 1076.14 um. A continuous 8 um TopMetal2 ESD ring runs just inside the pad cells. Four clamp rectangles are reserved. Phase 5 draws the clamps.

Provisional bond-wire limits: angle at most 45 deg from the edge normal, length at most 2.50 mm, outward run 1.05 mm from the die edge to the package pad centre [HAND]. Measured worst angle 44.96 deg. Measured worst length 1483.9 um. Every pad stays in SX1255 pin order. No pad was moved in this run.

The exposed pad is ground. VR_ANA1 feeds the VCO, LO and CP through the VR_ANA1 LDO. VR_ANA2 feeds RX baseband and TX. VR_DIG feeds phase1l and the PLL digital cells. VR_PA feeds the PA driver. The LDO, bandgap, POR, level-shifter, PA-driver and TX HAND regions have no layout. Their areas stay at the estimates.

## Seat outlines

The outline floor is twice the stacked content, the larger of the MIM area and the device plus routing area. `rx_tia_aaf_iq` floor 223403 um2. `rx_ctsd` floor 116566 um2 per copy [GDS]. The grounded shield is Metal4. Device wiring uses Metal1 through Metal3 under the MIM.

`tx_dac_filter` keeps the P4.16 outline, 540.00 x 837.61 um, 452308.8 um2. The bias capacitor was already in the P4.16 MIM plate. Buffer MOS gate area is 6240 um2 and bias MOS gate area is 29552 um2 [SCH]. Laid at 4.93 that is 176455 um2. Analog FIR plus this MOS area is 289095 um2, below the laid MIM area 390679 um2, so the DAC need stays 452308.8 um2 and the outline still fits [HAND].

## Placement

Fixed-shape blocks stay on the P4.16 seats. `rx_lna` is rotated 270 at RF_IN. The `rf_in` pin to the RF_IN pad inner edge is 21.96 um [GDS]. CP to L2n0 is 527.20 um [GDS]. `phase1l` stays at (1374.00, 958.00)-(1956.77, 1540.77), 802.63 um from L2n0 [HAND from GDS].

`rx_tia_aaf_iq` takes the east free rectangle, 652.00 x 412.00 um, 268624 um2, aspect 1.58, 1.202 times its floor [HAND]. `rx_ctsd_i` takes the east pad gap, 224.00 x 648.00 um, 145152 um2, aspect 2.89, 1.245 times its floor [HAND]. The same outline has no second seat. After those outlines, the largest free rectangle is 204 x 560 um, 114240 um2, which is 2326 um2 below the `rx_ctsd` floor. The placement is partial. No re-layout was started.

The full table is in the floorplan summary.

## Keep-outs

| Check | Result | Tag |
|---|---|---|
| D28, VHF RX mixer on the lo_vhf west face | gap 20.00 um, on face | GDS |
| D28, VHF TX modulator on the same face | gap 20.00 um, on face | GDS |
| rx_mixer_uhf on the lo_uhf south face | gap 20.00 um, on face | GDS |
| tx_uhf_mod beside the lo_uhf LO face | gap 8.00 um | HAND |
| CP to L2n0 | 527.20 um, pass | GDS |
| phase1l to L2n0 | 802.63 um, pass | HAND from GDS |
| Integer-boundary raw spur | not checked | HAND |

## Route channel

The counted channel is parent route metal outside the block rectangles, plus TopMetal1 and TopMetal2 over the RF and LO keep-outs. The `bb_q` link is skipped because `rx_ctsd_q` is unplaced. Counted route channel 0.3171 mm2 [GDS].

## Die margin

Occupied estimate = block rectangles + pin-site pad cells + counted route channel. The 5 percent floor is judged on total occupied area at or below 7.448 mm2.

| Item | Value | Tag |
|---|---:|---|
| Block and outline area, placed only | 5.5332 mm2 | GDS / HAND |
| Pin-site pad cells | 0.4679 mm2 | GDS |
| Counted route channel | 0.3171 mm2 | GDS |
| Occupied, placed only | 6.3182 mm2 | GDS / HAND |
| Unplaced rx_ctsd_q outline | 0.1452 mm2 | HAND |
| Occupied with rx_ctsd_q | 6.4634 mm2 | GDS / HAND |
| Die | 7.8400 mm2 | HAND |
| Margin with rx_ctsd_q | 17.56 percent | HAND |

The area stays under 7.448 mm2. The floorplan is not accepted while `rx_ctsd_q` has no seat.

## Chip art

A 10 um TopMetal2 scan finds a free rectangle of 480 x 480 um at (910, 410)-(1390, 890) [GDS]. The scaled art, about 219 x 244 um, fits that rectangle. The art was not moved. Die cost stays 0 mm2.

## synth_top LVS

The synth parent routes were not rebuilt. `rx_ctsd_q` is unplaced. The P4.8 re-placed synth cell still leaves `lo_uhf_top.nbias`, `pll_dig_slow.up` and `pll_dig_slow.dn` open, and `gnd` shorted to `div0` [TOOL]. The signed P2.7 synth_top unique LVS is unchanged.

## Decisions needed

1. `rx_ctsd_q` has no seat for the identical 224 x 648 um outline. The largest remaining rectangle is 204 x 560 um, 2326 um2 below the CTS floor. A smaller identical outline cannot meet the floor on that rectangle. Another seat, a split outline, or a die change is an owner decision.
2. Assembly-house confirmation of the provisional bond-wire limits, and of a 2.8 mm die on the 3.00 mm minimum exposed pad.
3. Counted block savings stay parked. Re-layout starts only after every block has a legal seat or outline.
