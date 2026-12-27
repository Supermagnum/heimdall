# One-chip floorplan, 2.8 mm

P4.15 WIP. One SX1255-pin chip covers 130-175 MHz and 400-480 MHz. The die is 2.8 x 2.8 mm. VHF is cross-band only. There is no VHF TX far-out noise gate. The 5 percent floor is judged on total occupied area at or below 7.448 mm2. `decisions.md` is not edited here.

Detail: `analog/chip/layout/p415/out/summary_p415_floorplan.txt`. Picture: `analog/chip/layout/p415/out/chip_p415.png`. Target outlines: `analog/chip/layout/p415/out/p415_hand.json`.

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

Fixed-shape blocks sit on the die edges and corners. `rx_lna` is rotated 270 at RF_IN. The `rf_in` pin to the RF_IN pad inner edge is 21.96 um [GDS]. The PA driver stays the 223.61 um HAND square at RF_OP [HAND].

`lo_vhf_top` is rotated 180 on the south edge. `rx_mixer_vhf` and the VHF TX modulator sit on its west face with a 20.00 um gap [GDS]. The UHF group sits on the west edge. `rx_mixer_uhf` sits on the `lo_uhf_top` south face with a 20.00 um gap [GDS]. `tx_uhf_mod` sits beside the LO face with an 8.00 um gap [HAND].

`vco_top` and `pll_analog_top` sit on the north edge, both rotated 90. CP to L2n0 is 527.20 um [GDS]. `vr_lo` is rotated 90 on the south-east edge. `pll_bandcal_rip` and the two MMDs sit against the south pads. Small HAND blocks sit in the corners and pad gaps. Block spacing is 8 um. The placed rectangles do not overlap and do not collide with a pad [GDS / HAND].

Before the TIA outline, the free area after 8 um halos is 2.7234 mm2 [GDS / HAND]. The largest free rectangle is 1148 x 660 um at (820, 960)-(1968, 1620) [GDS]. `rx_tia_aaf_iq` is cut from that rectangle as 1056.70 x 656.00 um, 0.6932 mm2, aspect 1.61 [HAND from GDS].

The placement is partial. After the TIA outline, the largest free rectangle is 728 x 412 um, 0.2999 mm2 [GDS]. `tx_dac_filter` needs 0.5061 mm2 and misses that rectangle by 0.2062 mm2. Each `rx_ctsd` copy needs 0.3345 mm2. `phase1l` needs 0.3396 mm2 and 250 um from L2n0. Those three outlines have no seat. A coarse simple-L scan found no `tx_dac_filter` outline after the TIA cut. No re-layout was started.

The full table is in the floorplan summary.

## Keep-outs

| Check | Result | Tag |
|---|---|---|
| D28, VHF RX mixer on the lo_vhf west face | gap 20.00 um, on face | GDS |
| D28, VHF TX modulator on the same face | gap 20.00 um, on face | GDS |
| rx_mixer_uhf on the lo_uhf south face | gap 20.00 um, on face | GDS |
| tx_uhf_mod beside the lo_uhf LO face | gap 8.00 um | HAND |
| CP to L2n0 | 527.20 um, pass | GDS |
| phase1l to L2n0 | not checked, phase1l unplaced | HAND |
| Integer-boundary raw spur | not checked | HAND |

## Route channel

The route channel was not rebuilt. The P4.12 counted channel remains 0.2485 mm2 on the P4.12 placement [GDS]. That figure is not a P4.15 channel measure.

## Die margin

Occupied estimate = block rectangles + pin-site pad cells + counted route channel. The 5 percent floor is judged on total occupied area at or below 7.448 mm2.

| Item | Value | Tag |
|---|---:|---|
| Block and outline area, placed only | 5.0206 mm2 | GDS / HAND |
| Pin-site pad cells | 0.4679 mm2 | GDS |
| Occupied, placed only, channel not rebuilt | 5.4886 mm2 | GDS / HAND |
| Unplaced DAC, CTS I and Q, phase1l | 1.5148 mm2 | GDS / HAND |
| Die | 7.8400 mm2 | HAND |
| Margin, placed only | 29.99 percent | HAND |

The placed-only figure is not a floor pass. Adding the missing outline areas gives 7.0034 mm2 before the route channel. The seat miss remains.

## 2.9 mm comparison

The same edge topology was measured on a 2900 um die. North and east pads, `rx_lna`, the PA driver, `vco_top`, `pll_analog_top` and `pll_dig_slow` moved out by 100 um [HAND from GDS]. After a central `rx_tia_aaf_iq` outline, the largest remaining rectangle is 972 x 512 um, 0.4977 mm2. `tx_dac_filter` misses that rectangle by 8436 um2. The 2.9 mm comparison does not close the plan.

## Chip art

The chip-art window was not rescanned. The art was not moved. Die cost stays 0 mm2.

## synth_top LVS

The synth parent routes were not rebuilt. `tx_dac_filter`, `rx_ctsd_i`, `rx_ctsd_q` and `phase1l` are unplaced. The P4.8 re-placed synth cell still leaves `lo_uhf_top.nbias`, `pll_dig_slow.up` and `pll_dig_slow.dn` open, and `gnd` shorted to `div0` [TOOL]. The signed P2.7 synth_top unique LVS is unchanged.

## Decisions needed

1. The edge plan cuts `rx_tia_aaf_iq` and misses `tx_dac_filter`, `rx_ctsd_i`, `rx_ctsd_q` and `phase1l`. The 2.9 mm comparison also misses the DAC rectangle. A 2.9 mm die, a further re-layout, or another floorplan rule is an owner decision.
2. Assembly-house confirmation of the provisional bond-wire limits, and of a 2.8 mm die on the 3.00 mm minimum exposed pad.
3. Counted block savings stay parked. The floor is judged on total occupied area. Re-layout starts only after every block has a legal seat or outline.
