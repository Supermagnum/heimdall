# One-chip floorplan, 2.8 mm

P4.6 WIP. One SX1255-pin chip covers 130-175 MHz and 400-480 MHz. `spec/uhf-chip.md` is superseded. The die target is 2.8 x 2.8 mm, about 7.84 mm2. The 5 percent floor needs the occupied estimate at or below 7.448 mm2. No chip GDS is streamed. `decisions.md` is not edited here.

Detail: `analog/tx/model/out/summary_p46_area.txt` and `analog/tx/model/out/summary_p46_vhf_noise.txt`.

## Pinout

The 32-lead MLPQ-W 5 x 5 mm pin map stays the SX1255 map in `spec/rf-frontend.md` section 2. RF_IN is pin 27. RF_OP and RF_ON are pins 30 and 29. VR_ANA1 is pin 3. VR_ANA2 is pin 25. VR_DIG is pin 5. VR_PA is pin 1. The exposed pad is ground. `band_sel` selects the VHF or UHF LO and mixer path.

## Blocks

| Block | Count | Box mm2 | Tag |
|---|---:|---:|---|
| vco_top | 1 | 0.461266 | GDS |
| lo_uhf_top | 1 | 0.334654 | GDS |
| lo_vhf_top | 1 | 1.145110 | GDS |
| vr_lo | 1 | 0.177807 | GDS |
| pll_analog_top | 1 | 0.530264 | GDS |
| pll_dig_slow | 1 | 0.069152 | GDS |
| pll_mmd23 | 2 | 0.018321 each | GDS |
| pll_bandcal_rip | 1 | 0.113073 | GDS |
| rx_lna | 1 | 0.711810 | GDS |
| rx_mixer_vhf | 1 | 0.144494 | GDS |
| rx_mixer_uhf | 1 | 0.104316 | GDS |
| rx_tia_aaf_iq | 1 | 0.693150 | GDS |
| rx_ctsd | 2 | 0.334532 each | GDS |
| TX, both bands | 1 | 0.8717 | HAND from GDS |
| VR_ANA1, VR_ANA2, VR_DIG, VR_PA, bandgap, POR, phase1l, pads | | 1.02000 | HAND / SCH |

Phase 2 is 2.8680 mm2. RX is 2.3228 mm2. The block sum with both TX bands is 7.0825 mm2 [HAND from GDS].

TX both bands is the P4.5 UHF path 0.7272 mm2 plus a VHF modulator at the laid `rx_mixer_vhf` box 0.144494 mm2. The DAC, filter, TX_ATT and PA driver are shared. The VHF modulator has no schematic in this run.

## Die tally

The historical tally adds 15 percent routing.

| Case | Block mm2 | Die mm2 | Margin 2.8 mm | 5 percent floor |
|---|---:|---:|---:|---|
| UHF TX path only, 15 percent | 6.9380 | 7.9787 | -1.77 % | miss |
| Both TX bands, 15 percent | 7.0825 | 8.1449 | -3.89 % | miss |

The 15 percent tally misses the 7.84 mm2 package figure. The owner recovery target of about 0.45-0.5 mm2 was for the UHF TX path against the 5 percent floor. With the VHF modulator added, the 15 percent floor needs a block save of 0.6060 mm2 [HAND].

## Placement

Hand placement of the current boxes on 2800 x 2800 um [HAND from GDS]. `lo_vhf_top` and `rx_tia_aaf_iq` are rotated 90 degrees. The placed boxes do not overlap and the bbox fits 2800 um. `synth_top` as placed in P2.7.8c reaches y = 2930.15 um [GDS] and does not fit this die. The other-block allowance has no rectangle. `rx_mixer_vhf` does not abut `lo_vhf_top` in this pack, so D28 is not met. TX is a rectangle, not a layout.

Drawn rectangles are 6.0625 mm2. With the 1.020 mm2 other allowance, leftover inside 7.84 mm2 is 0.7575 mm2 [HAND from GDS]. That leftover is available area. A routed-metal total was not measured.

The 5 percent floor needs spare at or above 0.3920 mm2. The current placement meets that spare only if top-level routing and placement error use at most 0.3655 mm2, 5.16 percent of the block sum [HAND]. At 15 percent routing the floor misses.

## Area recovery

Counted saves keep the signed VHF phase match and the P3.12b SNDR. P3.13 boxes are stretch saves and are not counted.

| Item | Counted save mm2 | Risk |
|---|---:|---|
| lo_vhf_top re-place, equal phase loads | 0.0584 | Phase C must stay 67.29-67.89 fF. P3.13 saved 0.1678 mm2, phase C rose to 102.74-106.83 fF, MC 1.296 deg failed |
| rx_tia_aaf_iq parent | 0.0570 | P3.10 side-by-side pack shorted vdd to vss. I and Q match |
| LNA join | 0.0793 | NF and S11. The P3.8n join at 0.3464 mm2 missed those gates |
| rx_ctsd, keep SNDR 71.7 dB | 0.0000 | P3.13 reached 0.3046 mm2 and SNDR fell to 65.9 dB |
| Mixers, leaf-extent pull | 0.0192 | Capacitor pack and LO pin face |
| Counted sum | 0.2139 | |

Counted save 0.2139 mm2 is short of the 0.6060 mm2 needed at 15 percent routing, by 0.3921 mm2 [HAND from GDS]. After the counted save, the 15 percent die is 7.8989 mm2 and still misses the floor. The same save raises placement spare from 0.7575 mm2 to 0.9714 mm2 [HAND]. That spare still assumes the other allowance fits and that routing is not yet measured.

## VHF TX scope

Proposal, not a schematic: a passive 8-phase Weldon upconverter on `lo_vhf_top` pins `x_r1`..`x_r4` and `x_r1b`..`x_r4b`, matching the RX VHF mixer and the signed 8-phase LO. Area estimate 0.144494 mm2 from the laid RX mixer [HAND from GDS]. A 4-phase TX mixer would drop the harmonic-reject weights and is not proposed.

The VHF duplex offset is not set. The current FIR and third-order filter, ideal tap timing, 131072 bits [MODEL]:

| Clock MHz | 0.6 MHz dBc/Hz | 1 MHz dBc/Hz | 2 MHz dBc/Hz | 5 MHz dBc/Hz |
|---:|---:|---:|---:|---:|
| 32 | -108.20 | -104.53 | -119.42 | -159.59 |
| 36 | -110.31 | -106.69 | -118.25 | -159.00 |

The drawn tap-delay file is not in the tree. P4.5 found that those delays did not change the 5-10 MHz worst residual at the reported precision. No VHF gate is applied. The 0.6-2 MHz residuals sit well above the UHF -147 dBm/Hz pin gate. VHF LO phase noise is not added.

## Decisions needed

1. VHF same-band duplex offset, and the VHF TX far-out noise gate.
2. Whether the 5 percent floor is judged on the 15 percent tally or on a measured top-level route.
3. Accept or reject the 8-phase Weldon VHF TX modulator proposal.
4. Assembly-house confirmation of a 2.8 mm die on the 3.00 mm minimum exposed pad.
