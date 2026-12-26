Superseded: the project is one dual-band chip (130–175 MHz and 400–480 MHz). See spec/chip-floorplan.md.

# UHF-only chip

Superseded by the one-chip floorplan in `spec/chip-floorplan.md`. The text below is the P4.5 UHF-only study and is not the current chip.

P4.5 WIP. The dual-band die misses the 5 percent floor. This chip is the first of two single-band chips. The package pinout stays the SX1255 pinout in `spec/rf-frontend.md` section 2. No chip GDS is streamed in this run. The TX architecture and the FIR schematic check are `spec/tx-topology.md`. The TX area cap used there is 0.66 mm2. The whole-TX estimate is 0.7272 mm2 [HAND].

`decisions.md` does not yet contain the 2026-12-23 heading for this split. This spec records the layout tally. It does not edit `decisions.md`.

## Block list

The UHF path stays. The VHF divider and the VHF mixer are absent.

| Block | Count | Box mm2 | Tag |
|---|---:|---:|---|
| rx_lna | 1 | 0.711810 | GDS |
| rx_mixer_uhf | 1 | 0.104316 | GDS |
| rx_tia_aaf_iq | 1 | 0.693150 | GDS |
| rx_ctsd | 2 | 0.334532 each | GDS |
| lo_uhf_top | 1 | 0.334654 | GDS |
| pll_analog_top | 1 | 0.530264 | GDS |
| vco_top | 1 | 0.461266 | GDS |
| vr_lo | 1 | 0.177807 | GDS |
| pll_dig_slow | 1 | 0.069152 | GDS |
| pll_mmd23 | 2 | 0.018321 each | GDS |
| pll_bandcal_rip | 1 | 0.113073 | GDS |
| TX | 1 | 0.65 or 1.00 | HAND |
| VR_ANA1, VR_ANA2, VR_DIG, VR_PA, bandgap, POR, phase1l, pads | | 1.02000 | HAND / SCH |

Absent on this chip: `lo_vhf_top`, `lo_johnson_vhf`, `rx_mixer_vhf`.

## Pinout

The 32-lead MLPQ-W 5 x 5 mm pin map is unchanged. RF_IN stays pin 27. RF_OP and RF_ON stay pins 30 and 29. VR_ANA1 stays pin 3. VR_ANA2 stays pin 25. VR_DIG stays pin 5. VR_PA stays pin 1. The exposed pad stays ground.

The current LinHT board and the repeater 70 cm side use this pinout at 400-480 MHz. VHF on the current LinHT board still needs a board revision. That board work is outside this repository.

## VHF-only control paths

These paths stay in the pinout and in the digital map. They have no VHF load on this chip.

| Path | UHF-only use |
|---|---|
| `band_sel` | Held at 0, the UHF divide-by-8 setting. A write of 1 has no VHF divider and no VHF mixer. |
| FILT bit 3, harmonic-reject mixer enable | No VHF mixer. |
| FILT bit 4, 8-phase LO enable | No 8-phase LO. |
| `lo_vhf_top` west-face LO pins, D28 | Not placed. |
| VHF board match and VHF IIP3 | Not part of this chip. |

## Die tally

Boxes are the current laid GDS, measured in this run [GDS]. RX is LNA + UHF mixer + TIA + two P3.12b `rx_ctsd` boxes: 0.711810 + 0.104316 + 0.693150 + 2 x 0.334532 = 2.178340 mm2. Phase 2 without `lo_vhf_top` is 1.722858 mm2. Other blocks stay 1.02000 mm2. Routing is 15 percent of the block sum. Margin is (limit - die) / limit. Limits are 6.76 mm2 at 2.6 mm and 7.84 mm2 at 2.8 mm. The 5 percent floor needs the die at or below 6.422 mm2 at 2.6 mm, and at or below 7.448 mm2 at 2.8 mm [HAND].

TX has no layout. The 0.65 mm2 row is the hand estimate. The 1.00 mm2 row is the owner cap case [HAND].

| Case | Phase 2 mm2 | RX mm2 | TX mm2 | Die mm2 | Limit mm2 | Margin | 5 % floor |
|---|---:|---:|---:|---:|---:|---:|---|
| TX 0.65, 2.6 mm | 1.722858 | 2.178340 | 0.65 | 6.406878 | 6.76 | 5.22 % | meet |
| TX 0.65, 2.8 mm | 1.722858 | 2.178340 | 0.65 | 6.406878 | 7.84 | 18.28 % | meet |
| TX 1.00, 2.6 mm | 1.722858 | 2.178340 | 1.00 | 6.809378 | 6.76 | -0.73 % | miss |
| TX 1.00, 2.8 mm | 1.722858 | 2.178340 | 1.00 | 6.809378 | 7.84 | 13.15 % | meet |
| TX 0.7272, 2.6 mm | 1.722858 | 2.178340 | 0.7272 | 6.4956 | 6.76 | 3.91 % | miss |
| TX 0.7272, 2.8 mm | 1.722858 | 2.178340 | 0.7272 | 6.4956 | 7.84 | 17.15 % | meet |

The TX area that keeps the 2.6 mm die at or above the 5 percent floor is 0.663 mm2 [HAND from GDS]. TX at 0.65 mm2 meets that cap. TX at 1.00 mm2 misses it and needs the 2.8 mm die.

The tally uses laid boxes. It is not a placed chip outline. The RX fit-to-box rectangles are still missed by the laid RX boxes.

## Floorplan

Placement, LO path, RF path and supply domains are in `spec/rx-floorplan.md`, section P3.14.

## VHF-only chip, later

Not started. The later chip needs the signed `lo_vhf_top` at 1.145110 mm2, the signed VHF Monte Carlo result mean+3 sigma 0.983 degree, and `rx_mixer_vhf` at 0.144494 mm2 [GDS]. It drops `lo_uhf_top` and `rx_mixer_uhf`.

A preview tally on the same method, with the current laid boxes, gives die 7.385107 mm2 at TX 0.65 mm2 and 7.787607 mm2 at TX 1.00 mm2 [HAND from GDS]. At 2.6 mm both miss the package figure. At 2.8 mm, TX 0.65 mm2 is 5.80 percent under 7.84 mm2 and meets the 5 percent floor. TX 1.00 mm2 is 0.67 percent under 7.84 mm2 and misses the floor. The TX cap that keeps 2.8 mm at or above 5 percent is 0.705 mm2 [HAND from GDS]. The later die size is 2.8 mm unless the laid boxes shrink.
