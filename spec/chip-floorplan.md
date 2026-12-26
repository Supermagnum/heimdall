# One-chip floorplan, 2.8 mm

P4.8 WIP. One SX1255-pin chip covers 130-175 MHz and 400-480 MHz. The die is 2.8 x 2.8 mm. VHF is cross-band only. There is no VHF TX far-out noise gate. The 5 percent floor is judged on the top-level channel area outside the block rectangles. `decisions.md` is not edited here.

Detail: `analog/chip/layout/p48/out/summary_p48_floorplan.txt`, `summary_p48_coupling.txt`, `summary_p48_lvs.txt`. Picture: `analog/chip/layout/p48/out/chip_p48.png`.

## Pinout

The 32-lead map stays the SX1255 map in `spec/rf-frontend.md` section 2. The IHP `sg13g2_io` cells, PDK `a49358cc`, sit only at the pin sites [GDS]. There is no filler ring and no corner cell. Pad depth is 180.00 um. North carries pins 1-8. South carries pins 25-32, so RF_IN pin 27 and RF_OP pin 30 sit on the south edge.

| Edge | Pins |
|---|---|
| North, west to east | 1 VR_PA, 2 VBAT1, 3 VR_ANA1, 4 GND, 5 VR_DIG, 6 XTA, 7 GND, 8 XTB |
| East, north to south | 9 RESET to 16 VBAT2 |
| South, west to east | 25 VR_ANA2, 26 GND, 27 RF_IN, 28 GND, 29 RF_ON, 30 RF_OP, 31 GND, 32 VBAT3 |
| West, south to north | 24 DIO3 to 17 SCK |

Drawn pad cells are 0.4679 mm2 [GDS]. They are counted once and are not in the other-block allowance. The even pin-site gap is 238.90 um. The widest free gap on an edge is 239.52 um. An ESD bus of 8 um TopMetal2 runs in the inter-pad gaps. Per-domain clamp rectangles are reserved. Phase 5 draws the clamps.

The exposed pad is ground. VR_ANA1 feeds the VCO, LO and CP through the VR_ANA1 LDO. VR_ANA2 feeds RX baseband and TX. VR_DIG feeds phase1l and the PLL digital cells. VR_PA feeds the PA driver. The LDO, bandgap, POR and level-shifter rectangles are HAND. They have no layout.

## Placement

Signed leaf GDS cells are unchanged. `lo_vhf_top` is rotated 180 degrees. `rx_mixer_vhf` and the VHF TX modulator sit on its west face with a 20.00 um gap [GDS]. `rx_mixer_uhf` sits on the `lo_uhf_top` south face with a 20.00 um gap [GDS]. The VHF TX modulator uses the `rx_mixer_vhf` box, 0.144494 mm2 [HAND from GDS]. TX baseband, UHF modulator, TX_ATT and PA driver are one HAND rectangle. phase1l is a 582.77 um square [HAND].

The placed rectangles do not overlap [GDS]. The placement is not pad-clear. A rectangle can enter a pad-depth gap only when the side parallel to that edge fits the gap. Fifteen blocks have both sides wider than 239.52 um. Those rectangles sum to 6.2524 mm2. The inset core inside the 180 um pad depth is 5.9536 mm2. Shortfall 0.2988 mm2 [GDS / HAND]. A pad-clear placement of the current rectangles is not possible. Eighteen blocks collide with a pin-site pad on this placement.

The full table is in the floorplan summary.

## Keep-outs

| Check | Result | Tag |
|---|---|---|
| D28, VHF RX mixer on the lo_vhf west face | gap 20.00 um, on face | GDS |
| D28, VHF TX modulator on the same face | gap 20.00 um, on face | GDS |
| rx_mixer_uhf on the lo_uhf south face | gap 20.00 um, on face | GDS |
| CP to L2n0 | 1417.39 um, gate 250, PASS | GDS |
| LF to L2n0 | 1060.69 um | GDS |
| phase1l to L2n0 | 975.52 um, place rule 500 if free | GDS / HAND |
| Integer-boundary raw spur, worst path | VHF -84.8 dBc, UHF -86.8 dBc, PASS | HAND / PEX-RC-bound |

## Route channel

The route is a TopMetal2 supply grid and supply feeds at 10 um, plus Metal3 signal nets at 1-4 um [GDS]. It is a length and area measure. It is not a DRC-clean chip route.

| Item | mm2 | Tag |
|---|---:|---|
| Drawn route metal, record only | 0.5711 | GDS |
| Route metal outside block rectangles | 0.0845 | GDS |
| Counted channel area | 0.2953 | GDS |

Counted channel is route metal outside the block rectangles, plus TopMetal1 / TopMetal2 over the inductor, VCO tank, varactor and RF / LO keep-outs. TopMetal1 / TopMetal2 over other blocks does not count. Counted block savings were not started.

## Die margin

Occupied estimate = block rectangles + pin-site pad cells + counted route channel.

| Item | Value | Tag |
|---|---:|---|
| Block rectangles | 6.5352 mm2 | GDS / HAND |
| Occupied | 6.8069 mm2 | GDS / HAND |
| Die | 7.8400 mm2 | HAND |
| Margin | 13.18 percent | HAND |

The 5 percent floor needs occupied area at or below 7.448 mm2. The arithmetic meets that number. The placement is not pad-clear, so this is not a legal floor pass.

## Chip art

| Item | Value | Tag |
|---|---:|---|
| Chip art die cost | 0 mm2 | HAND |
| Cell | `chip_art_p48`, 215.00 x 239.32 um | GDS |
| Place | (2407.00, 1530.34)-(2622.00, 1769.66) um | GDS |
| Window | (2405.00, 1405.00)-(2624.00, 1895.00) um, inset 2.00 um | GDS |
| P4.8 margin | 13.18 percent, unchanged | HAND |

The art is TopMetal2 in a free window. It is outside the occupied tally. Detail: `spec/chip-art.md`.

## synth_top LVS

The re-placed synth cell uses the signed leaves and new parent routes. The connectivity probe joins most parent nets and leaves `lo_uhf_top.nbias`, `pll_dig_slow.up` and `pll_dig_slow.dn` open. `gnd` and `div0` share one extracted net [TOOL]. KLayout LVS fails. netgen fails pin matching. Schematic 21307 devices and 10789 nets. Extract 21306 devices and 10793 nets [TOOL]. The signed P2.7 synth_top unique LVS is unchanged.

## Decisions needed

1. Pad-clear core: cluster pin sites, shrink the wide blocks, or accept pad collisions. The current rectangles do not fit the 5.9536 mm2 inset.
2. Assembly-house confirmation of a 2.8 mm die on the 3.00 mm minimum exposed pad.
3. Counted block savings stay parked until a measured route exceeds the channel budget.
