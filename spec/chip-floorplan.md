# One-chip floorplan, 2.8 mm

P4.14 WIP. One SX1255-pin chip covers 130-175 MHz and 400-480 MHz. The die is 2.8 x 2.8 mm. VHF is cross-band only. There is no VHF TX far-out noise gate. The 5 percent floor is judged on total occupied area at or below 7.448 mm2. `decisions.md` is not edited here.

Detail: `analog/chip/layout/p414/out/summary_p414_floorplan.txt`. Picture: `analog/chip/layout/p414/out/chip_p414.png`. Target outlines: `analog/chip/layout/p414/out/p414_hand.json`.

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

## Placement

The floorplan is drawn top-down. Fixed-shape blocks keep rotation only. `rx_lna` is rotated 270 at RF_IN. The `rf_in` pin to the RF_IN pad inner edge is 21.96 um [GDS]. The PA driver stays the 223.61 um HAND square at RF_OP [HAND].

`lo_vhf_top` is rotated 180. `rx_mixer_vhf` and the VHF TX modulator sit on its west face with a 20.00 um gap [GDS]. `lo_uhf_top` moved to the west core so `tx_uhf_mod` can sit beside its LO face. `rx_mixer_uhf` sits on the `lo_uhf_top` south face with a 20.00 um gap [GDS]. `tx_uhf_mod` is the 238.82 x 716.45 um rectangle, gap 8.00 um to `lo_uhf_top` [HAND].

`vco_top` is rotated 90. `pll_analog_top` is rotated 90. CP to L2n0 is 314.58 um [GDS]. `vr_lo` sits above the TIA outline. Block spacing is 8 um. The placed rectangles do not overlap and do not collide with a pad [GDS / HAND].

Target outlines keep area at or above the current block area and aspect at or below 1 : 3. `rx_tia_aaf_iq` is 607.74 x 1141.00 um, 0.6934 mm2 [HAND from GDS]. `tx_dac_filter` is 415.00 x 1220.00 um, 0.5063 mm2 [HAND]. Small HAND blocks are rectangles. ESD clamp rectangles are 56 x 36 um so the aspect stays inside 1 : 3.

The placement is partial. `rx_ctsd_i`, `rx_ctsd_q` and `phase1l` have no legal outline. Each `rx_ctsd` copy needs 0.3345 mm2 and a short side of at least 334 um. `phase1l` needs 0.3396 mm2, a short side of at least 337 um, and 250 um from L2n0. The largest free rectangle on this plan is 226 x 894 um at (2572, 1642)-(2798, 2536) [GDS]. An 8 um scan of legal outline rectangles finds no seat for either CTS copy and no seat for `phase1l`. No re-layout was started.

The full table is in the floorplan summary.

## Keep-outs

| Check | Result | Tag |
|---|---|---|
| D28, VHF RX mixer on the lo_vhf west face | gap 20.00 um, on face | GDS |
| D28, VHF TX modulator on the same face | gap 20.00 um, on face | GDS |
| rx_mixer_uhf on the lo_uhf south face | gap 20.00 um, on face | GDS |
| tx_uhf_mod beside the lo_uhf LO face | gap 8.00 um | HAND |
| CP to L2n0 | 314.58 um, pass | GDS |
| phase1l to L2n0 | not checked, phase1l unplaced | HAND |
| Integer-boundary raw spur | not checked | HAND |

## Route channel

The route channel was not rebuilt. The P4.12 counted channel remains 0.2485 mm2 on the P4.12 placement [GDS]. That figure is not a P4.14 channel measure.

## Die margin

Occupied estimate = block rectangles + pin-site pad cells + counted route channel. The 5 percent floor is judged on total occupied area at or below 7.448 mm2.

| Item | Value | Tag |
|---|---:|---|
| Block and outline area, placed only | 5.5272 mm2 | GDS / HAND |
| Pin-site pad cells | 0.4679 mm2 | GDS |
| Occupied, placed only, channel not rebuilt | 5.9951 mm2 | GDS / HAND |
| Unplaced rx_ctsd I and Q plus phase1l | 1.0087 mm2 | GDS / HAND |
| Die | 7.8400 mm2 | HAND |
| Margin, placed only | 23.53 percent | HAND |

The placed-only figure is not a floor pass. Three blocks have no seat. Adding their current areas gives 7.0038 mm2 before the route channel. The seat miss remains.

## Chip art

A 10 um TopMetal2 scan finds a free rectangle of 2400 x 1480 um at (200.00, 200.00)-(2600.00, 1680.00) um [GDS]. The same rectangle still holds TopMetal1 from the placed leaves. The scaled art, about 219 x 244 um, fits the TopMetal2 rectangle. The art was not moved. The free window is provisional while three blocks are unplaced and the flexible blocks are outlines only. Die cost stays 0 mm2.

## synth_top LVS

The synth parent routes were not rebuilt. `rx_ctsd_i`, `rx_ctsd_q` and `phase1l` are unplaced. The P4.8 re-placed synth cell still leaves `lo_uhf_top.nbias`, `pll_dig_slow.up` and `pll_dig_slow.dn` open, and `gnd` shorted to `div0` [TOOL]. The signed P2.7 synth_top unique LVS is unchanged.

## Decisions needed

1. Closest top-down plan: `rx_ctsd_i`, `rx_ctsd_q` and `phase1l` have no legal outline. A further move of a fixed-shape block, or a change to an outline rule, is an owner decision.
2. Assembly-house confirmation of the provisional bond-wire limits, and of a 2.8 mm die on the 3.00 mm minimum exposed pad.
3. Counted block savings stay parked. The floor is judged on total occupied area. Re-layout starts only after every block has a legal seat or outline.
