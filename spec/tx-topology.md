# TX topology, UHF-only chip

P4.7 WIP. The chip is the one dual-band chip in `spec/chip-floorplan.md`. VHF TX is cross-band only. There is no VHF TX far-out noise gate. The VHF modulator box sits on the `lo_vhf_top` west face. No VHF TX schematic is drawn.

P4.5 WIP. The owner accepted the P4.0 topology direction and set the reconstruction to a semi-digital FIR DAC plus a low-order analog filter. This file records the architecture study, the P4.2 schematic check, the P4.3 weighted-FIR check, the P4.4 differential boxcar check, and the P4.5 totals, retiming skew, and schematic corners. `decisions.md` is not edited here.

The chip is the UHF-only SX1255-pin chip in `spec/uhf-chip.md`. Band 400-480 MHz. Laid TX cap 0.66 mm2.

## Requirements used by the study

| Item | Value | Source |
|---|---|---|
| Output | -5 dBm, 0.316 mW, single-ended RF_OP | `spec/rf-frontend.md` section 4 |
| Gain control | 0 to 30 dB, 2 dB steps, after the reconstruction filter | `TX_ATT` |
| DAC input | `dac_bit_i`, `dac_bit_q`, 1 bit at 32 or 36 MHz | `spec/analog-digital-interface.md` |
| Digital modulator | 2nd-order 1-bit sigma-delta, I and Q | `rtl/digital/tx_chain.sv` |
| UHF duplex offset | 2 MHz | `spec/derived-limits.md` |
| LO at 2 MHz, 480 MHz | -143.7 dBc/Hz | `spec/pll-topology.md` `[MODEL]` |
| Baseband noise | at or below -150 dBc/Hz, 6 dB under the LO | owner P4.0 noise target |
| Total noise | at or below -142 dBc/Hz | same |
| Image | >= 40 dB after host calibration | `spec/rf-frontend.md` section 4 |
| LO leakage | <= -30 dBc before calibration | same `[PROP]` |
| TX current, whole chip | <= 60 mA typ | `spec/rf-frontend.md` section 6 |
| MIM density | 1.5 fF/um2 | PDK `cap_carea` `[DS]` |

The older -146 dBc/Hz RFIC noise line remains in `spec/rf-frontend.md`. The P4.1 check uses the LO-limited target above. `spec/rf-frontend.md` is a read-only snapshot and is not edited.

## Chosen chain

Back-end bitstream, retimed, into a semi-digital FIR DAC. The FIR is two cascaded moving averages. The first null is placed at 2 MHz, so the tap length follows the reference clock.

| Clock | FIR | Taps | Unit cells per channel | Composite weights |
|---|---|---:|---:|---|
| 32 MHz | 16 + 16 | 31 | 256 | triangle, peak 16, sum 256 |
| 36 MHz | 18 + 18 | 35 | 324 | triangle, peak 18, sum 324 |

A 16+16 FIR at 36 MHz leaves -131.66 dBc/Hz at 2 MHz [MODEL]. The tap set is selected by `ref_36`.

The analog filter is first order, corner 1.0 MHz, R 2000 ohm, C 79.6 pF per channel [HAND from DS]. One corner serves every IQ rate. Droop is 0.114 dB at 100 kHz and 0.711 dB at 250 kHz [MODEL].

Level plan: the -6 dBFS differential tone is 0.231 V rms at the filter [SCH]. The pin at -5 dBm is 0.1257 V rms. The path after the filter has 5.28 dB loss at `TX_ATT` 0. `TX_ATT` then adds 0 to 30 dB. The earlier 0.28 V rms figure is a single-ended tone and is not the present plan. The -147 dBm/Hz gate is 9.99 nV/rtHz at the pin and 18.3 nV/rtHz at the filter output [HAND].

After the filter: gain control, UHF modulator on the four 25 percent LO phases, single-ended PA driver on RF_OP and VR_PA.

## Model result

Script `analog/tx/model/run_p41_fir_dac.py`. Detail `analog/tx/model/out/summary_p41.txt`. Tone -6 dBFS, 5 kHz. Integer sigma-delta matching `tx_chain`.

| fs MHz | Raw 2 MHz dBc/Hz | Chain 2 MHz dBc/Hz | Chain 600 kHz dBc/Hz | Tag |
|---:|---:|---:|---:|---|
| 32 | -86.22 | -173.22 | -110.75 | MODEL |
| 36 | -87.67 | -175.85 | -113.96 | MODEL |

The 600 kHz column is the VHF offset. This chip is checked at 2 MHz.

Thermal noise uses two 2000 ohm resistors, 8.14 nV/rtHz at the filter and 3.66 nV/rtHz at the pin, -150.73 dBc/Hz [HAND]. The worse SDM residual is -173.22 dBc/Hz. The baseband sum is -150.71 dBc/Hz. With the LO at -143.7 dBc/Hz the total is -142.91 dBc/Hz [MODEL/HAND]. Both meet the targets, with less than 1 dB of margin. The thermal figure is a hand budget. The schematic has to hold it.

| TX_ATT dB | Signal dBm | SDM dBc/Hz | Thermal dBc/Hz | Baseband dBc/Hz | Total dBc/Hz | Tag |
|---:|---:|---:|---:|---:|---:|---|
| 0 | -5 | -173.22 | -150.73 | -150.71 | -142.91 | MODEL/HAND |
| 2 to 30, every 2 dB | -7 to -35 | -173.22 | -150.73 | -150.71 | -142.91 | MODEL/HAND |

In that table the attenuator follows the filter, so the SDM noise and the filter noise fall with the signal. The dBc values stay constant.

A driver noise floor does not fall with `TX_ATT`. With a 10 dB noise figure, floor -164 dBm/Hz [HAND], the total meets -142 dBc/Hz through `TX_ATT` 8 dB and misses from 10 dB. At 30 dB the total is -128.83 dBc/Hz [HAND].

## Area

RX laid-to-content ratios from P4.0 [GDS]: MIM leaf 1.41, rx_ctsd 4.93, TIA 5.12.

| Block | C or cells | Content or plate mm2 | Laid mm2 | Tag |
|---|---|---:|---:|---|
| FIR DAC, 36 MHz, I+Q | 648 unit cells, 70 flops | 0.0066 | 0.0325 at 4.93 | HAND |
| Analog filter | 159.2 pF | 0.1061 plate | 0.1496 at 1.41; 0.5432 at 5.12 | HAND from DS/GDS |
| Modulator, driver, gain | allowance | | 0.1793 | HAND from GDS |
| TX sum, filter at 1.41 | | | 0.3614 | HAND |
| TX sum, filter at 5.12 | | | 0.7550 | HAND |

The 0.66 mm2 cap holds if the filter packs near the MIM-leaf ratio. It misses if the filter packs at the TIA ratio. The FIR cell area of 8 um2 is a hand estimate, not a layout.

## Current, leakage, image

FIR full-scale current is 0.198 mA per channel, 0.396 mA for I and Q, if the 2000 ohm load sets the 0.28 V rms tone [HAND]. Filter, modulator and driver current are not simulated. Recorded UHF LO current is 10.41 mA typical [SCH]. The whole-chip TX limit is 60 mA.

| Case | Image rejection | Tag |
|---|---:|---|
| Uncalibrated, 1.215 degree | 39.5 dB | MODEL, matches `spec/rf-frontend.md` |
| Uncalibrated, 1.5 degree MC limit | 37.7 dB | HAND |
| After host calibration, residual 0.2 degree and 0.05 dB | 49.5 dB | HAND assumption |

The uncalibrated image misses 40 dB. Host I/Q calibration is required. LO leakage of -30 dBc is a DC offset of 3.16 percent of full scale [HAND]. No transistor leakage was simulated. Host DC calibration removes the static offset.

## Decisions needed

1. FIR tap set: 16+16 at 32 MHz and 18+18 at 36 MHz, selected by `ref_36`.
2. Analog filter: first order, 1.0 MHz, R 2000 ohm, C 79.6 pF per channel, packed as a MIM leaf.
3. Level plan: 0.28 V rms filter tone at -6 dBFS, 6.95 dB path loss at `TX_ATT` 0.
4. Far-out dBc target at every gain step: accept that a fixed driver floor misses -142 dBc/Hz from `TX_ATT` 10 dB, or require the driver noise to fall with the attenuation.
5. The schematic must hold pin thermal noise at or below 3.66 nV/rtHz. The present margin to -150 dBc/Hz is 0.71 dB.

No transistor schematic starts until those decisions are recorded.

## P4.2 mismatch and schematic

Script `analog/tx/model/run_p42_fir_mismatch.py`. Detail `analog/tx/model/out/summary_p42_mismatch.txt` and `analog/tx/sch/out/summary_p42_sch.txt`.
Cell Monte Carlo is 400 runs at the 36 MHz unit current, tt, 27 C [SCH]. The chosen cell is W/L 8 um / 8 um. The worse-clock 99 percent 2 MHz total with the P4.1 thermal budget and the LO is -147.42 dBm/Hz, margin 0.42 dB [SCH/MODEL]. Drawn MOS content of both banks, I and Q, is 0.1578 mm2 [HAND]. FIR full-scale current stays 0.396 mA per channel [HAND].

Offsets 1, 3, 5, 7 and 9 MHz stay above -147 dBm/Hz in the mismatch model. Even offsets from 2 MHz to 10 MHz meet [MODEL].

The schematic is `analog/tx/sch/tx_fir_dac.sch`. Filter corner at tt / 27 C is 1.000 MHz and resistance is 1995 ohm [SCH]. Analog droop at 100 kHz is -0.043 dB at tt / 27 C and -0.095 dB at ss / -40 C [SCH]. Pin thermal noise at 2 MHz meets 3.66 nV/rtHz at the nine listed corners. At 1 kHz it misses at tt / 85 C and at every ss corner [SCH].

tt / 27 C full-scale current is 0.394 mA per channel [SCH]. ss / -40 C full-scale current is 0.334 mA [SCH]. The 5 kHz cycle swing was not simulated. The endpoint estimate is 0.278 V rms [HAND from SCH].

The 512-bit tt / 27 C spectrum at 2 MHz is -141.24 dBc/Hz at 32 MHz and -147.66 dBc/Hz at 36 MHz [SCH]. With schematic thermal noise and the LO, the totals are -144.23 dBm/Hz and -147.11 dBm/Hz. Both miss -147 dBm/Hz.

## P4.3 weighted FIR, null fill and reference bias

Scripts `analog/tx/model/run_p43_weighted_fir.py` and the schematic `analog/tx/sch/tx_fir_dac.sch`. Detail `analog/tx/model/out/summary_p43_model.txt` and `analog/tx/sch/out/summary_p43_sch.txt`.

The boxcar FIR is replaced by a weighted low-pass. 32 MHz uses 63 taps, signed sum 4700, 4940 unit cells per channel. 36 MHz uses 71 taps, signed sum 5914, 6082 unit cells per channel. Peak weight is 256. Cell W/L stays 8 um / 8 um. `ref_36` selects the bank. Negative taps use the complementary bit.

| Clock MHz | Droop dB | Ideal worst dBc/Hz | Mismatch 99% total dBm/Hz | Mismatch and skew 99% total dBm/Hz | Tag |
|---:|---:|---:|---:|---:|---|
| 32 | -0.102 | -156.32 | -147.64 | -146.22 | MODEL |
| 36 | -0.128 | -156.48 | -147.57 | -146.59 | MODEL |

Mismatch alone meets -147 dBm/Hz. Mismatch with the mapped 642.5 ps switch-delay spread misses. Drawn MOS of both banks, I and Q, is 2.998 mm2. The laid TX sum at the P4.1 ratios is 15.109 mm2 against the 0.66 mm2 cap [HAND]. The 1.0 MHz pole is kept.

The 4096-bit boxcar schematic at 32 MHz gives a 2 MHz total of -148.49 dBm/Hz with ideal tap timing and -147.36 dBm/Hz with the drawn delay line [SCH]. The drawn total misses -147 dBm/Hz by 0.36 dB. The P4.2 512-bit fill is not reproduced by the long ideal-timing record. The remaining gap is the drawn tap timing.

The weighted schematic, ideal tap timing, 4096 bits, misses -147 dBm/Hz at 2 MHz and 3 MHz on 32 MHz and at 2 MHz on 36 MHz [SCH]. The 32 MHz 2 MHz total is -139.24 dBm/Hz. The 36 MHz 2 MHz total is -142.38 dBm/Hz. The integer-weight model on the same 4096-bit stream is -153.04 dBc/Hz at 32 MHz [MODEL]. The schematic stopband does not match that model.

The reference bias holds a replica resistor at vref. vref is an ideal 0.786 V source until the Phase 5 bandgap. DC span stays within +0.28 dB and -0.06 dB of tt / 27 C at the nine corners and both clocks [SCH]. Pin thermal at 2 MHz meets 3.66 nV/rtHz at those corners. tt / 27 C bias plus I and Q is 2.254 mA at 32 MHz [SCH]. The 5 kHz tone is 0.054 V rms at 32 MHz and 0.048 V rms at 36 MHz, against the 0.28 V rms level plan [SCH]. The 100 kHz to 5 kHz ratio is +0.75 dB and +1.00 dB. The schematic droop gate stays open.

## P4.4 differential boxcar and third-order filter

Detail `analog/tx/model/out/summary_p44_model.txt` and `analog/tx/sch/out/summary_p44_sch.txt`.

The FIR is two cascaded moving averages. 32 MHz uses 5+13, 17 taps, 65 cells. 36 MHz uses 6+14, 19 taps, 84 cells. One bank holds 84 cells. `ref_36` selects the length. Each tap is retimed by its own flip-flop. The complementary current has its own third-order filter.

The model droop is -0.027 dB at 32 MHz and -0.025 dB at 36 MHz [MODEL]. On the integer offsets the ideal worst residual is -158.85 dBc/Hz at 32 MHz and -159.00 dBc/Hz at 36 MHz [MODEL]. A 50 kHz scan of the same long record finds -150.19 dBc/Hz at 5.50 MHz and -157.21 dBc/Hz at 6.60 MHz [MODEL]. Mismatch 99 percent worst on the integer offsets is -156.82 dBc/Hz and -155.91 dBc/Hz [MODEL].

The schematic -6 dBFS differential tone is 0.244 V rms at 32 MHz and 0.231 V rms at 36 MHz [SCH]. The sum-to-filter passband loss is 0.59 dB. The 4096-bit band scan is -139.47 dBc/Hz at 5.60 MHz and -142.47 dBc/Hz at 6.80 MHz [SCH]. With schematic thermal noise and the recorded LO, the pin totals are -143.02 dBm/Hz and -144.93 dBm/Hz. Both miss -147 dBm/Hz. The 100 kHz droop is -0.113 dB and -0.157 dB [SCH]. ss / -40 C filter droop is -0.203 dB and misses 0.20 dB. Laid area estimate is 0.667 mm2 against 0.66 mm2 [HAND]. Clock-tree skew is not simulated. The P4.4 gates stay open.

## P4.5 totals, retiming skew, and corners

Detail `analog/tx/model/out/summary_p45_area.txt`, `analog/tx/model/out/summary_p45_model.txt`, and `analog/tx/sch/out/summary_p45_sch.txt`.

The P4.4 0.667 mm2 figure is the DAC, the filter, and the old allowance. It is not the whole TX. With compensation capacitors, flops, the modulator box, a TX_ATT leaf, and the driver allowance, the whole TX is 0.7272 mm2 [HAND]. That misses 0.66 mm2. The UHF die is then 6.4956 mm2, margin 3.91 percent at 2.6 mm and 17.15 percent at 2.8 mm [HAND from GDS].

The drawn clock-tree branch skew is 2.0 ps at 32 MHz and 1.0 ps at 36 MHz [SCH]. The switch-delay spread is 48.7 ps at 32 MHz and 79.6 ps at 36 MHz. With those delays the long-record pin totals are -147.63 dBm/Hz and -148.29 dBm/Hz [MODEL/HAND]. Both meet -147 dBm/Hz.

The drawn-flop 5 kHz tone at tt / 27 C and 32 MHz is 0.2162 V rms, and the 100 kHz to 5 kHz ratio is +0.847 dB [SCH]. At 36 MHz the tone is 0.2031 V rms and the ratio is +0.692 dB [SCH]. The measured ratios miss the 0.25 dB gate. tt / 27 C current is 6.507 mA at 32 MHz and 6.401 mA at 36 MHz [SCH]. The measured 32 MHz current is 3.521 mA at ss / -40 C and 9.473 mA at ff / 27 C [SCH]. ff / 85 C filter noise is 10.90 nV/rtHz differential and misses the 10.4 nV/rtHz budget after the LO [SCH]. Several droop records abort, and the remaining schematic corners stay open.

## P4.6 both bands

Detail `analog/tx/model/out/summary_p46_area.txt` and `analog/tx/model/out/summary_p46_vhf_noise.txt`.

The shared TX path stays the DAC, the third-order filter, TX_ATT and the PA driver. The UHF modulator stays the four 25 percent LO phases. The VHF proposal is a passive 8-phase Weldon upconverter on the `lo_vhf_top` pins. Its area estimate is the laid `rx_mixer_vhf` box, 0.144494 mm2 [HAND from GDS]. Both-band TX is 0.8717 mm2 [HAND from GDS]. No VHF TX schematic is drawn.

The current chain, ideal tap timing, gives VHF residuals of -108.20 / -104.53 / -119.42 / -159.59 dBc/Hz at 0.6 / 1 / 2 / 5 MHz on 32 MHz, and -110.31 / -106.69 / -118.25 / -159.00 dBc/Hz on 36 MHz [MODEL]. The VHF duplex offset and the VHF gate are not set.
