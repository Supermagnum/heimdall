# HT13G-M project status

Legend: ✓ = done, ☐ = open.

## Chip family
✓ One SX1255-pin chip covering 130–175 MHz and 400–480 MHz
☐ Die plan at 2.8 × 2.8 mm with area recovery; the 15 percent tally is 8.14 mm² and misses 7.84 mm²
☐ Assembly-house confirmation of a 2.8 mm die on the 3.00 mm minimum exposed pad
☐ VHF TX duplex offset and far-out noise gate

## Phase 1 — digital back end and specs
✓ Digital back end (phase1l), register map, analog–digital interface spec

## Phase 2 — synthesizer (accepted 2026-12-13)
✓ VCO (tapped inductor, bank, amplitude cal), post-layout phase noise −118.2 dBc/Hz @ 1 MHz
✓ LO dividers (UHF ÷2 / ÷4, VHF ÷3 / Johnson ÷8), VR_LO regulator
✓ PLL analog (CP, PFD, loop filter), fast digital (MMD, band-cal ripple), slow digital (LibreLane)
✓ synth_top unique LVS (KLayout + netgen), full PEX, post-layout system checks (duplex PN, spurs, wake, current)
✓ lo_vhf_top compaction tried and reverted (phase gate failed); signed layout kept (VHF MC 0.983°)

## Phase 3 — receive chain (in progress)
✓ RX topology and budgets (D25–D31, RX mode ≤ 34 mA, D7 analogue-only basis)
✓ LNA schematic (cascode, PMOS current-source load, DC servo; VHF chip NF ≤ 4 dB, UHF ≈ 8.5 dB typical)
✓ Mixers schematic (VHF Weldon 1 : √2 : 1 on 50 % LO, UHF 4-phase 25 %); validated HR3 method (IF correlation)
✓ Baseband (FD two-stage Miller TIA, one RC pole, I + Q MIM 0.112 mm²)
✓ CT Σ-Δ ADC (CIFB-3, 1-bit, NRZ, k_eld 0); layout P3.12b: post-layout SNDR 71.7 dB (200 kHz), 0.562 ns, 1.556 mA
✓ CT Σ-Δ supply closed: worst DC drop 11.9 mV at device sources
✓ LNA, mixer, TIA / RC and CT Σ-Δ layouts: DRC and unique LVS clean
✓ Layout generator set to PDK-level margins (leaf overhead fix)
☐ UHF chip RX assembly, full PEX, post-layout system checks, Phase 3 gate (UHF)
☐ RX block areas toward their floorplan rectangles
☐ VHF board match meeting S11 and IIP3 at all corners (VHF chip)
☐ Magic rfcmim substrate warnings: extractor limitation, settle against the foundry deck in Phase 5

## Phase 4 — transmit chain (in progress)
✓ TX topology memo (spec/tx-topology.md): output −5 dBm into the board PA
✓ TX far-out noise gate: ≤ −147 dBm/Hz at the pin at every offset 5–10 MHz (5 MHz / 7.6 MHz shifts), every TX_ATT step
✓ Differential semi-digital FIR DAC: shared 84-cell bank (8 µm / 8 µm cells), boxcar 5 + 13 taps at 32 MHz and
  6 + 14 at 36 MHz, reference scaled with tap count, per-tap retiming flip-flops (branch skew ≤ 2 ps)
✓ Third-order 1.0 MHz reconstruction filter; level 0.216 / 0.203 V rms differential at −6 dBFS
✓ TX baseband noise: long-record pin totals −147.63 / −148.29 dBm/Hz over 5–10 MHz (schematic matches model)
✓ TX-mode current budget: 40 mA typical for the whole chip
☐ One-chip floorplan and counted area recovery toward the 2.8 mm floor
☐ VHF TX modulator proposal; VHF reconstruction noise at 0.6 / 1 / 2 / 5 MHz reported, gate not set
☐ LO phase noise at 5–10 MHz in the budget; ff / 85 °C filter noise re-judged
☐ Passband flatness from AC + FIR response (± 0.5 dB to 100 kHz) at all corners
☐ TX_ATT (0–30 dB, 2 dB steps), UHF modulator (four 25 % LO phases), PA driver (−5 dBm on RF_OP)
☐ TX checks: output power, linearity, LO leakage, image after host I / Q calibration (≥ 40 dB), harmonics
☐ TX layout (packed leaves, TopMetal supply grid), DRC / unique LVS, PEX, post-layout checks, Phase 4 gate

## Phase 5 — chip top and tape-out prep
☐ Pads / ESD, POR, bandgap (replaces the ideal TX vref), LDOs, level shifters
☐ MISO tri-state pad, digital clock gating
☐ Metal fill, full-chip DRC / LVS, foundry-deck sign-off, SVaricap M1.b close-out, chip art

## Handover
☐ Host I / Q calibration, design report with all performance data
