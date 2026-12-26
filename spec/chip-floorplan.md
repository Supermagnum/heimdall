# One-chip floorplan, 2.8 mm

P4.10 WIP. One SX1255-pin chip covers 130-175 MHz and 400-480 MHz. The die is 2.8 x 2.8 mm. VHF is cross-band only. There is no VHF TX far-out noise gate. The 5 percent floor is judged on the top-level channel area outside the block rectangles. `decisions.md` is not edited here.

Detail: `analog/chip/layout/p410/out/summary_p410_floorplan.txt`, `summary_p410_coupling.txt`, `summary_p410_lvs.txt`. Picture: `analog/chip/layout/p410/out/chip_p410.png`.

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

The exposed pad is ground. VR_ANA1 feeds the VCO, LO and CP through the VR_ANA1 LDO. VR_ANA2 feeds RX baseband and TX. VR_DIG feeds phase1l and the PLL digital cells. VR_PA feeds the PA driver. The LDO, bandgap, POR, level-shifter and PA-driver rectangles are HAND. They have no layout.

## Placement

Signed leaf GDS cells are unchanged. `lo_vhf_top` is rotated 180 degrees. `rx_mixer_vhf` and the VHF TX modulator sit on its west face with a 20.00 um gap [GDS]. `rx_mixer_uhf` sits on the `lo_uhf_top` south face with a 20.00 um gap [GDS]. The VHF TX modulator uses the `rx_mixer_vhf` box.

`rx_lna` is rotated 270 and sits under RF_IN. The `rf_in` pin to the RF_IN pad inner edge is 91.99 um [GDS]. The PA driver is a 223.61 um HAND square at RF_OP. `tx_uhf_path` is the remaining UHF TX rectangle, 1209.29 x 560.00 um, 0.6772 mm2 [HAND]. The two TX rectangles sum to the P4.5 UHF TX estimate 0.7272 mm2.

The placed rectangles do not overlap and do not collide with a pad [GDS]. The placement is partial. `vco_top` (627.18 x 735.46 um), `pll_analog_top` (983.61 x 539.10 um) and `pll_bandcal_rip` (914.31 x 123.67 um) have no pad-clear seat [GDS]. The largest free rectangle on this partial is 335 x 475 um [GDS]. A pad-clear placement of every current rectangle was not found.

The full table is in the floorplan summary.

## Keep-outs

| Check | Result | Tag |
|---|---|---|
| D28, VHF RX mixer on the lo_vhf west face | gap 20.00 um, on face | GDS |
| D28, VHF TX modulator on the same face | gap 20.00 um, on face | GDS |
| rx_mixer_uhf on the lo_uhf south face | gap 20.00 um, on face | GDS |
| CP to L2n0 | not checked, VCO and PLL unplaced | GDS |
| phase1l to L2n0 | not checked, VCO unplaced | GDS |
| Integer-boundary raw spur | not checked | HAND |

`pll_dig_slow` is placed. The spur check stays open until `vco_top` and `pll_analog_top` seat.

## Route channel

The route is a TopMetal2 supply grid and supply feeds at 10 um, plus Metal3 signal nets at 1-4 um [GDS]. It is a length and area measure. It is not a DRC-clean chip route. Nets that need an unplaced block are omitted. The drawn RF_IN route is a centre-to-centre length of 867.7 um. The pin-to-pad distance is 91.99 um.

| Item | mm2 | Tag |
|---|---:|---|
| Drawn route metal, record only | 0.5755 | GDS |
| Route metal outside block rectangles | 0.1327 | GDS |
| Counted channel area | 0.3989 | GDS |

Counted channel is route metal outside the block rectangles, plus TopMetal1 / TopMetal2 over the inductor, VCO tank, varactor and RF / LO keep-outs. TopMetal1 / TopMetal2 over other blocks does not count. Counted block savings were not started. The channel figure is not a floor measure while blocks remain unplaced. The placed-only counted channel is above the earlier 0.3655 mm2 budget.

## Die margin

Occupied estimate = block rectangles + pin-site pad cells + counted route channel.

| Item | Value | Tag |
|---|---:|---|
| Block rectangles, placed only | 5.4306 mm2 | GDS / HAND |
| Occupied, placed only | 6.0192 mm2 | GDS / HAND |
| Die | 7.8400 mm2 | HAND |
| Margin, placed only | 23.22 percent | HAND |

The 5 percent floor needs occupied area at or below 7.448 mm2. The placed-only arithmetic is not a legal floor pass. The three unplaced rectangles sum to 1.1048 mm2 and are not in the occupied figure.

## Chip art

A 10 um scan of the partial floorplan finds a TopMetal2-free rectangle of 420 x 480 um at (470.00, 410.00)-(890.00, 890.00) um [GDS]. That rectangle is a lower bound. The scaled art, about 219 x 244 um, fits that rectangle. The art was not moved. The free window is provisional while the core is partial. Die cost stays 0 mm2.

## synth_top LVS

The P4.10 synth parent routes were not rebuilt. `vco_top`, `pll_analog_top` and `pll_bandcal_rip` are unplaced. The P4.8 re-placed synth cell still leaves `lo_uhf_top.nbias`, `pll_dig_slow.up` and `pll_dig_slow.dn` open, and `gnd` shorted to `div0` [TOOL]. The signed P2.7 synth_top unique LVS is unchanged.

## Decisions needed

1. Pad-clear core: `vco_top`, `pll_analog_top` and `pll_bandcal_rip` have no seat on the current rectangles, 8 um spacing and clustered pads.
2. Assembly-house confirmation of the provisional bond-wire limits, and of a 2.8 mm die on the 3.00 mm minimum exposed pad.
3. Counted block savings stay parked until a measured route exceeds the channel budget. The placed-only counted channel is already 0.3989 mm2.
