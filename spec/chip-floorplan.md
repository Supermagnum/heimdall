# One-chip floorplan, 2.8 mm

P4.7 WIP. One SX1255-pin chip covers 130-175 MHz and 400-480 MHz. The die is 2.8 x 2.8 mm. VHF is cross-band only. There is no VHF TX far-out noise gate. The 5 percent floor is judged on a measured top-level route. `decisions.md` is not edited here.

Detail: `analog/chip/layout/p47/out/summary_p47_floorplan.txt`, `summary_p47_coupling.txt`, `summary_p47_lvs.txt`. Picture: `analog/chip/layout/p47/out/chip_p47.png`.

## Pinout

The 32-lead map stays the SX1255 map in `spec/rf-frontend.md` section 2. The pad ring uses the IHP `sg13g2_io` cells, PDK `a49358cc` [GDS]. Pad depth is 180.00 um. Corner cells are 180.62 um. The edge assignment follows `spec/p27-floorplan.md`: north carries pins 1-8, south carries pins 25-32, so RF_IN pin 27 and RF_OP pin 30 sit on the south edge.

| Edge | Pins |
|---|---|
| North, west to east | 1 VR_PA, 2 VBAT1, 3 VR_ANA1, 4 GND, 5 VR_DIG, 6 XTA, 7 GND, 8 XTB |
| East, north to south | 9 RESET to 16 VBAT2 |
| South, west to east | 25 VR_ANA2, 26 GND, 27 RF_IN, 28 GND, 29 RF_ON, 30 RF_OP, 31 GND, 32 VBAT3 |
| West, south to north | 24 DIO3 to 17 SCK |

The exposed pad is ground. Supply domains: VR_ANA1 feeds the VCO, LO and CP through the VR_ANA1 LDO. VR_ANA2 feeds RX baseband and TX. VR_DIG feeds phase1l and the PLL digital cells. VR_PA feeds the PA driver. The LDO, bandgap, POR and level-shifter rectangles are HAND. They have no layout.

## Placement

Signed leaf GDS cells are unchanged. `lo_vhf_top` is rotated 180 degrees. `rx_mixer_vhf` and the VHF TX modulator sit on its west face with a 20.00 um gap [GDS]. The VHF TX modulator uses the `rx_mixer_vhf` box, 0.144494 mm2 [HAND from GDS]. TX baseband, UHF modulator, TX_ATT and PA driver are one HAND rectangle of 0.7272 mm2. phase1l is a 582.77 um square from 339617 um2 [HAND].

The placed rectangles do not overlap and the synth blocks sit inside 2800 um [GDS]. The signed P2.7.8c `synth_top` outline, y to 2930.15 um, is not used. The re-placed synth outline is y 483.78 to 2772.94 um [GDS].

| Block | x0 | y0 | x1 | y1 | Tag |
|---|---:|---:|---:|---:|---|
| rx_lna | 0.00 | 0.00 | 1220.04 | 583.43 | GDS |
| tx_uhf_path | 1230.04 | 0.00 | 2750.04 | 478.42 | HAND |
| rx_mixer_vhf | 773.32 | 620.00 | 1267.30 | 912.51 | GDS |
| tx_mod_vhf | 773.32 | 932.51 | 1267.30 | 1225.02 | HAND from GDS |
| lo_vhf_top | 1287.30 | 620.00 | 2780.00 | 1387.14 | GDS |
| rx_tia_aaf_iq | 0.00 | 593.43 | 510.86 | 1950.26 | GDS |
| rx_ctsd_q | 643.06 | 1235.30 | 1279.36 | 1761.05 | GDS |
| rx_ctsd_i | 950.00 | 1770.00 | 1586.30 | 2295.75 | GDS |
| lo_uhf_top | 606.01 | 1772.72 | 949.08 | 2748.20 | GDS |
| vco_top | 2172.82 | 1448.76 | 2800.00 | 2184.22 | GDS |
| pll_analog_top | 1620.34 | 2233.84 | 2603.95 | 2772.94 | GDS |
| phase1l | 1587.30 | 1440.06 | 2170.07 | 2022.83 | HAND |

The full table is in the floorplan summary.

## Keep-outs

| Check | Result | Tag |
|---|---|---|
| D28, VHF RX mixer on the lo_vhf west face | gap 20.00 um, on face | GDS |
| D28, VHF TX modulator on the same face | gap 20.00 um, on face | GDS |
| CP to L2n0 | 264.68 um, gate 250, PASS | GDS |
| LF to L2n0 | 142.08 um | GDS |
| phase1l to L2n0 | 163.43 um | GDS / HAND |
| Integer-boundary raw spur, worst path phase1l to tank | -71.3 dBc, gates -35 / -15, PASS | HAND / PEX-RC-bound |

The Phase 2 note asked for about 500-800 um from the inductor to digital. This placement leaves 163.43 um. The raw spur still passes the Phase 2 gate. `rx_mixer_uhf` is beside `lo_uhf_top`. It is not on the UHF LO south face.

## Pad ring

The core inside the 180 um pad ring is 2440 x 2440 um, 5.9536 mm2 [GDS]. The placed block rectangles are 6.5273 mm2. Twelve blocks enter the pad ring. The pad-ring fit fails. A placement that keeps every block inside the core is not possible with these boxes, because the rectangle sum already exceeds the core.

The pad-ring bbox is 1.8864 mm2 [GDS]. The earlier pad allowance was 0.55 mm2 [HAND].

## Rough route

The route is a TopMetal2 supply grid and supply feeds at 10 um, plus Metal3 signal nets at 1-4 um [GDS]. It is a length and area measure. It is not a DRC-clean chip route.

| Item | mm2 | Tag |
|---|---:|---|
| Drawn route metal | 0.4501 | GDS |
| Route metal outside block rectangles | 0.0706 | GDS |
| P4.6 route budget for the 5 percent floor | 0.3655 | HAND |

Drawn route metal is over the 0.3655 mm2 budget by 0.0846 mm2. The counted savings were not started.

| Counted save | mm2 | Covers the 0.0846 mm2 excess alone |
|---|---:|---|
| lo_vhf_top re-place, equal phase loads | 0.0584 | no |
| rx_tia_aaf_iq parent | 0.0570 | no |
| LNA join | 0.0793 | no |
| Mixers, leaf-extent pull | 0.0192 | no |
| LNA join and mixer pull | 0.0985 | yes |
| TIA parent and lo_vhf re-place | 0.1154 | yes |

## Die margin

Occupied union is the block rectangles, the pad-ring bbox, and route metal outside the blocks. That union is 7.0950 mm2. Margin at 2.8 mm is 9.50 percent [GDS / HAND]. The 5 percent floor needs occupied area at or below 7.448 mm2. The union meets that number. The union counts blocks that sit in the pad ring, so it is not a legal pad-ring placement.

## synth_top LVS

The re-placed synth cell uses the signed leaves and new parent straps. KLayout LVS fails. netgen fails pin matching. Schematic 21307 devices and 10789 nets. Extract 20929 devices and 12140 nets [TOOL]. The signed P2.7 synth_top unique LVS is unchanged. The re-placed cell is not unique-LVS clean.

## Decisions needed

1. Pad ring: keep the 180 um IHP IO cells, or accept a shallower pad before the core can hold these boxes.
2. Whether to start the counted savings that cover the 0.0846 mm2 route excess.
3. phase1l to L2n0 distance, 163.43 um against the Phase 2 500-800 um note.
4. Assembly-house confirmation of a 2.8 mm die on the 3.00 mm minimum exposed pad.
