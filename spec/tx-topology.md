# TX topology memo, UHF-only chip

P4.0. Memo only. No schematic is started. The owner records the topology. `decisions.md` is not edited here.

The chip is the UHF-only SX1255-pin chip in `spec/uhf-chip.md`. Band 400-480 MHz. TX area cap 0.66 mm2, so the 2.6 mm die stays at or above the 5 percent floor. The 2.8 mm die is the fallback if that cap cannot be met. The tally cap that keeps 2.6 mm at 5 percent is 0.663 mm2 [HAND from GDS]. This memo uses the 0.66 mm2 cap.

## Requirements

| Item | Value | Source |
|---|---|---|
| Band | 400-480 MHz | `spec/uhf-chip.md` |
| Pinout | RF_OP pin 30, RF_ON pin 29. VR_ANA2 pin 25. VR_PA pin 1 | `spec/rf-frontend.md` section 2 |
| Board use | RF_OP drives the GRF5604 match. RF_ON is AC-grounded with 27 pF | `spec/rf-frontend.md` section 2 |
| Output | -5 dBm average, 0.316 mW, single-ended. Differential 100 ohm is allowed | `spec/rf-frontend.md` section 4 |
| P1dB | >= +2 dBm | same |
| Saturated output | >= +4 dBm | same |
| OIP3 at -5 dBm | >= +13 dBm | same |
| Gain control | >= 30 dB analogue, <= 2 dB steps, after the reconstruction filter | same; `TX_ATT` in `spec/analog-digital-interface.md` |
| DAC input | `dac_bit_i`, `dac_bit_q`, 1 bit at the reference clock. A retiming flop sits at the DAC | `spec/analog-digital-interface.md` |
| Digital modulator | 2nd-order 1-bit sigma-delta, separate on I and on Q | `rtl/digital/tx_chain.sv` |
| Reconstruction, baseline | >= 51 dB at 600 kHz and >= 71 dB at 2 MHz, IQ rate <= 200 kHz | `spec/rf-frontend.md` section 4; `spec/derived-limits.md` section 8 |
| Reconstruction, LNA option | >= 54 dB at 600 kHz and >= 74 dB at 2 MHz | same |
| Recorded corners | fc 50 kHz at IQ rate <= 100 kHz, 100 kHz at 200 kHz, 250 kHz at 500 kHz. 4th-order Butterworth was the model | `spec/derived-limits.md` section 4 |
| Repeater IQ rate | <= 200 kHz. 500 kHz is simplex only | same |
| Noise at the duplex offset | <= -146 dBc/Hz at the RFIC output, 25 W baseline. <= -149 with the LNA option | `spec/rf-frontend.md` section 4; `spec/derived-limits.md` R3 |
| LO leakage | <= -30 dBc before calibration | `spec/rf-frontend.md` section 4 `[PROP]` |
| Image | >= 40 dB after host I/Q calibration | same |
| Harmonics | <= -30 dBc at the RFIC output. The board filter takes the rest | same |
| TX current, whole chip | <= 60 mA typ | `spec/rf-frontend.md` section 6 |
| Supplies | DAC, filter, gain and modulator on VR_ANA2. PA driver on VR_PA | `spec/analog-digital-interface.md` |
| RX analogue rail used so far | 1.20 V | RX decks, including the P3.12b `rx_ctsd` run |
| MIM density | 1.5 fF/um2 typical | PDK `cap_carea` `[DS]` |
| rhigh sheet | 1360 ohm/sq typical | PDK `rsh_rhigh` `[DS]` |

The block-allocation line in `spec/rf-frontend.md` section 7 says >= 54 / 74 dB. That is the LNA-option row. The baseline row is 51 / 71 dB.

`spec/rf-frontend.md` is a read-only snapshot. This memo does not edit it.

## Signal levels

-5 dBm into 50 ohm is 0.126 V rms and 0.178 V peak [HAND]. A 1.20 V driver can make that swing.

The baseline noise limit -146 dBc/Hz at -5 dBm is 6.30 nV/rtHz at the 50 ohm pin [HAND]. The LNA-option limit -149 dBc/Hz is 4.46 nV/rtHz [HAND].

One resistor noise density at 300 K is 5.76 nV/rtHz at 2 kohm, 12.9 nV/rtHz at 10 kohm, 40.7 nV/rtHz at 100 kohm, and 81.4 nV/rtHz at 400 kohm [HAND]. A reconstruction filter has more than one resistor. A high-R filter misses the pin noise budget on this hand check. A low-R filter meets the noise direction and misses the area cap. See the area plan.

The recorded UHF LO phase noise at 2 MHz is -145.3 dBc/Hz at 400 MHz and -143.7 dBc/Hz at 480 MHz [MODEL], `spec/pll-topology.md`. The mixer copies LO phase noise to the TX output. At 400 MHz the recorded LO is 0.7 dB inside the -146 dBc/Hz TX baseline. At 480 MHz it misses that baseline by 2.3 dB. The RX LO limit is -136 dBc/Hz, which the same model meets. This memo does not change the LO.

## Candidate topologies

No candidate below has a TX schematic or a TX simulation in this run. Current, noise, linearity and leakage figures are hand estimates unless a tag says otherwise.

### DAC

| Option | What it is | Fit to the contract | Area and current |
|---|---|---|---|
| A | 1-bit current switch, I and Q, retimed at the DAC | Matches `dac_bit_i/q` and the full digital back end | Small MOS. Current is the switch bias, not yet drawn |
| B | Multi-bit DAC after a new digital requantizer | The back end has 383 um2 left and already emits 1 bit | Needs a back-end change. Not available on the signed `phase1l` |
| C | Switched-capacitor 1-bit DAC into the filter | Same bits. Clock feedthrough lands on the filter input | Small caps. Settling at 32 or 36 MHz is unproven |

Proposal: A. The bits, the clock and the retiming flop are already specified.

### Reconstruction filter

The 4th-order model gives 62 dB at 600 kHz when fc is 100 kHz and the IQ rate is 200 kHz [HAND from the Butterworth formula]. A 3rd-order filter at the same corner gives 47 dB and misses the 51 dB baseline. The recorded model order stays 4 unless a later check shows another order.

| Option | What it is | Noise and linearity | Capacitors at fc 50 kHz |
|---|---|---|---|
| A | Active-RC, two biquads, I and Q, switched C for the corner | Resistor noise is set by R. Low R is the quiet choice | 8 integrator caps. See the area table |
| B | gm-C or MOSFET-C, tunable corner | Noise is set by gm and current. Linearity at the DAC swing is the risk | C = gm / (2 pi fc). Small gm keeps C small |
| C | Passive RC only | The DAC must drive the filter. Rejection and swing are both hard | Same C-R product as A, without the amplifier isolation |
| D | 3rd-order active filter | Less rejection. Hand check misses 51 dB at the 200 kHz rate | Fewer caps than A. The rejection miss remains |

Proposal: keep order 4 and the recorded corners. Choose B if the area cap holds, and require the later schematic to show noise, linearity and the three corners. Choose A only with R low enough for the 6.30 nV/rtHz budget, and then the MIM bank does not fit. Do not choose D for the repeater rates.

Corner switching follows `FILT` and the IQ rate. Rates at or below 100 kHz share fc 50 kHz, as in the recorded table. A lower corner is not required by that table, and it multiplies the capacitor total.

### Gain control

`TX_ATT` is 0 to 30 dB in 2 dB steps, reset at maximum attenuation. The step sits after the reconstruction filter, so a lower output also lowers the noise.

| Option | What it is | Step accuracy | Area |
|---|---|---|---|
| A | Resistor ladder or switched divider after the filter | Set by resistor match. 2 dB steps are a matching check, not yet simulated | Small rhigh or rppd area |
| B | Switched tail current in the modulator | Current ratio sets the step. Also changes modulator bias | Small MOS |
| C | Digital scaling of the IQ samples | Breaks the rule that lowering power lowers noise | No analogue area. Does not meet the requirement |

Proposal: A or B, after the filter. Not C.

### IQ modulator

This chip has the UHF divider only. `lo_uhf_top` provides the four 25 percent phases. Harmonic-reject 8-phase mixing is a VHF function and is not placed here.

| Option | What it is | Headroom on 1.20 V | LO leakage |
|---|---|---|---|
| A | Double-balanced Gilbert cell, current commutating, 25 percent LO | A stacked cell is tight on 1.20 V. Needs a schematic check | Balance and the later host calibration set the leakage |
| B | Passive mixer, then driver gain | No stacked headroom. The driver must supply the gain | Switch mismatch sets the leakage |
| C | Harmonic-reject mixer | Not required on the UHF-only chip | Extra LO phases and area |

Proposal: A if the 1.20 V schematic holds the swing and the OIP3. Otherwise B. Not C on this chip.

LO leakage limit before calibration is -30 dBc `[PROP]`. No TX mixer has been simulated. The estimate stays open.

### PA driver

The used board path is single-ended from RF_OP. RF_ON is AC-grounded. The driver sits on VR_PA. The VR_PA voltage is the existing LDO rail. This run does not re-derive it.

| Option | What it is | Board fit |
|---|---|---|
| A | Single-ended driver, RF_OP driven, RF_ON AC-grounded on chip or left for the board capacitor | Matches the LinHT path |
| B | Differential driver into 100 ohm, board balun or the existing match | Allowed by the requirement. The LinHT board does not use RF_ON as a driven output |

Proposal: A. Targets stay -5 dBm average, P1dB >= +2 dBm, OIP3 >= +13 dBm, saturated output >= +4 dBm. Harmonics at or below -30 dBc are a later check. The board filter is outside this repository.

## Estimates still open

These are budgets for the later schematic. They are not measured TX results.

| Item | Estimate | Tag |
|---|---|---|
| Output | -5 dBm, 0.126 V rms in 50 ohm | HAND |
| Pin noise at max output | 6.30 nV/rtHz at -146 dBc/Hz | HAND |
| Filter order and corners | 4th order, fc 50 / 100 / 250 kHz | HAND from `spec/derived-limits.md` |
| DAC, filter, modulator, driver current | Not simulated. Whole-chip TX limit 60 mA. Recorded UHF LO current 10.41 mA typical | SCH for the LO; TX analogue current open |
| OIP3, P1dB, leakage, harmonics | Limits above. No TX simulation in this run | open |
| LO contribution at 480 MHz, 2 MHz offset | -143.7 dBc/Hz, 2.3 dB above the -146 TX baseline | MODEL |

## Area plan

Drawn content below is the MIM plate from C / 1.5 fF/um2, plus a resistor allowance where stated. It is not a layout.

RX laid-to-content ratios, Activ 1/0 + SalBlock 28/0 + MIM 36/0, measured on the current GDS in this run [GDS]:

| Block | Box mm2 | Content mm2 | Box / content |
|---|---:|---:|---:|
| rx_lna | 0.711810 | 0.089510 | 7.95 |
| rx_mixer_uhf | 0.104316 | 0.021940 | 4.75 |
| rx_tia_aaf_iq | 0.693150 | 0.135320 | 5.12 |
| rx_ctsd | 0.334532 | 0.067866 | 4.93 |

The P3.12b MIM leaf is 1.41 times drawn content [GDS]. The small `rx_ctsd` leaves are 23 to 34 times content. The parent ratio 4.93 is the block figure. A TX laid estimate that uses the MIM-leaf ratio assumes the filter packs like that leaf. A TX laid estimate that uses 5.12 assumes the filter packs like the TIA parent.

### Active-RC capacitor total, fc 50 kHz, 8 integrator capacitors

| R | C each pF | I+Q pF | MIM plate mm2 | Plate x 1.41 mm2 | Plate x 5.12 mm2 |
|---|---:|---:|---:|---:|---:|
| 2 kohm | 1592 | 12732 | 8.488 | 11.97 | 43.46 |
| 10 kohm | 318 | 2546 | 1.698 | 2.39 | 8.69 |
| 100 kohm | 31.8 | 255 | 0.170 | 0.239 | 0.869 |
| 400 kohm | 7.96 | 63.7 | 0.042 | 0.060 | 0.217 |

All four plate-times-5.12 rows except 400 kohm already exceed 0.66 mm2 before the other TX blocks. The 2 kohm and 10 kohm plates exceed 0.66 mm2 before any layout ratio. The 400 kohm row can fit the area and misses the noise hand check.

32 rhigh resistors of 400 kohm at 1 um width are 0.0094 mm2 [HAND from DS]. The resistor area is not the limit. The capacitor area is.

A 12.5 kHz corner at the same R multiplies C by 4. The recorded 50 kHz corner is the one that belongs in this budget.

### gm-C capacitor total, fc 50 kHz, 8 integrator capacitors

| gm uS | C each pF | I+Q pF | MIM plate mm2 | Plate x 1.41 mm2 | Plate x 5.12 mm2 |
|---|---:|---:|---:|---:|---:|
| 5 | 15.9 | 127 | 0.085 | 0.120 | 0.435 |
| 10 | 31.8 | 255 | 0.170 | 0.239 | 0.869 |
| 20 | 63.7 | 509 | 0.340 | 0.479 | 1.739 |

At the TIA ratio, 10 uS already misses 0.66 mm2 on the filter alone. At the MIM-leaf ratio, 10 uS leaves room for the other blocks. The gm value is an owner choice because it sets area, current and noise together. No gm-C noise simulation was run.

### Other blocks, allowance only

| Block | Allowance | Basis |
|---|---|---|
| DAC I and Q | 0.020 mm2 laid | HAND. No TX DAC layout |
| Gain control | 0.025 mm2 laid | HAND. Resistor or current steps |
| UHF modulator | 0.104 mm2 laid | HAND from the laid `rx_mixer_uhf` box 0.104316 mm2 [GDS]. A reference box, not a TX layout |
| PA driver | 0.050 mm2 laid | HAND. No TX driver layout |
| Sum of these four | 0.199 mm2 | HAND |

Filter laid budget left under 0.66 mm2 after that 0.199 mm2 is 0.461 mm2 [HAND].

| Filter case | Filter laid mm2 | TX sum mm2 | 0.66 mm2 cap |
|---|---:|---:|---|
| Active-RC 400 kohm, plate x 5.12, plus 0.009 mm2 resistors | 0.226 | 0.425 | meet area, miss noise hand check |
| Active-RC 100 kohm, plate x 5.12 | 0.869 | 1.068 | miss |
| Active-RC 2 kohm, plate only | 8.488 | above 8 | miss |
| gm-C 10 uS, plate x 1.41 | 0.239 | 0.438 | meet if the leaf packs at 1.41 |
| gm-C 10 uS, plate x 5.12 | 0.869 | 1.068 | miss |
| gm-C 5 uS, plate x 5.12 | 0.435 | 0.634 | meet, with 0.026 mm2 left |

The 2.8 mm fallback raises the TX room. It does not make an 8 mm2 MIM bank fit. The cap is met only if the filter capacitors stay near or below the gm-C 5 uS row at the TIA ratio, or the gm-C 10 uS row at the MIM-leaf ratio, and the other blocks stay near the allowances above.

Choices needed to stay under 0.66 mm2:

1. Keep the 1-bit DAC. A multi-bit array is not the area path, and the back end cannot feed it.
2. Keep fc at 50 kHz for the low IQ rates. Do not add a 12.5 kHz corner.
3. Do not use a low-R MIM active-RC reconstruction filter.
4. If the filter is gm-C, set gm low enough that the laid filter plus the other blocks stay at or below 0.66 mm2, and prove the noise on the schematic.
5. Do not place a TX inductor. The board match stays on the GRF5604 path.
6. Do not place a VHF harmonic-reject modulator on this chip.
7. Pack the filter as a MIM leaf. A parent ratio near 5 times content consumes the cap.

If those choices cannot meet the noise limit, the 2.8 mm die is the fallback only for a modest overshoot of 0.66 mm2. It is not a fallback for a millimetre-scale capacitor bank.

## Proposed decisions

These are proposals. They are not accepted until the owner records them.

1. DAC topology: 1-bit current switch, I and Q, retimed at the DAC from `dac_bit_i` and `dac_bit_q`.
2. Reconstruction filter: 4th order, corners 50 kHz, 100 kHz and 250 kHz as in `spec/derived-limits.md` section 4. Baseline rejection 51 dB at 600 kHz and 71 dB at 2 MHz.
3. Reconstruction circuit: gm-C or MOSFET-C, with gm chosen so the laid TX stays at or below 0.66 mm2. Active-RC with MIM stays rejected unless a later noise check shows a high-R filter can meet 6.30 nV/rtHz.
4. Gain control: 0 to 30 dB in 2 dB steps after the filter, from `TX_ATT`. Not digital scaling.
5. Modulator: UHF only, four 25 percent LO phases from `lo_uhf_top`. Gilbert cell if the 1.20 V schematic holds. Otherwise a passive mixer.
6. PA driver: single-ended on RF_OP, RF_ON AC-grounded as on the LinHT board, supply VR_PA. Targets -5 dBm, P1dB >= +2 dBm, OIP3 >= +13 dBm.
7. TX area: laid TX at or below 0.66 mm2. The 2.8 mm die stays the fallback for a modest miss, after assembly-house confirmation of the exposed pad.
8. TX noise check: include the recorded UHF LO phase noise. At 480 MHz the model value -143.7 dBc/Hz misses the -146 dBc/Hz baseline. The owner decides whether the TX check uses that LO result or a tighter LO budget. This memo does not change the LO.

No schematic starts until these decisions are recorded.
