# HT13G-M project status

Legend: ✓ = done, ☐ = open.

## Phase 1 — digital back end and specs

- ✓ Digital back end (phase1l), register map, analog–digital interface spec

## Phase 2 — synthesizer (accepted 2026-12-13)

- ✓ VCO (tapped inductor, bank, amplitude cal), post-layout phase noise −118.2 dBc/Hz @ 1 MHz
- ✓ LO dividers (UHF ÷2 / ÷4, VHF ÷3 / Johnson ÷8), VR_LO regulator
- ✓ PLL analog (CP, PFD, loop filter), fast digital (MMD, band-cal ripple), slow digital (LibreLane)
- ✓ synth_top unique LVS (KLayout + netgen), full PEX, post-layout system checks (duplex PN, spurs, wake, current)

## Phase 3 — receive chain (in progress)

- ✓ RX topology and budgets (D25–D31, RX mode ≤ 34 mA, D7 analogue-only basis)
- ✓ LNA schematic (cascode, PMOS current-source load, DC servo; VHF chip NF ≤ 4 dB, UHF ≈ 8.5 dB typical)
- ✓ Mixers schematic (VHF Weldon 1 : √2 : 1 on 50 % LO, UHF 4-phase 25 %); validated HR3 method (IF correlation)
- ✓ Baseband re-plan (FD two-stage Miller TIA, one RC pole, I + Q MIM 0.112 mm²)
- ✓ CT Σ-Δ ADC schematic (CIFB-3, 1-bit, NRZ, k_eld 0) and all-transistor loop
- ✓ LNA, mixer and TIA / RC layouts: DRC and unique LVS clean
- ✓ CT Σ-Δ rebuilt layout: post-layout SNDR 71.7 dB (200 kHz band), 0.562 ns, 1.556 mA
- ☐ RX area compaction and chip-fit decision (dual-band at 2.6 / 2.8 mm vs single-band split)
- ☐ lo_vhf_top re-place (Phase 2 block) with LVS / PEX / VHF phase checks redone
- ☐ VHF board match meeting S11 and IIP3 at all corners on the final LNA layout
- ☐ RX assembly, full PEX, post-layout system checks, Phase 3 gate

## Phase 4 — transmit chain (not started)

- ☐ TX topology study written (`spec/tx-topology.md`). FIR DAC and first-order filter chosen in the model. Schematic not started. Output −5 dBm / 0.316 mW, TX on VR_ANA2, laid TX cap 0.66 mm2
- ☐ DAC from the back-end Σ-Δ bitstream (1-bit at the reference clock), I and Q. Model tap set 16+16 at 32 MHz and 18+18 at 36 MHz
- ☐ Reconstruction filter. Model choice is a first-order 1.0 MHz filter, 159.2 pF I+Q
- ☐ TX gain control: ≥ 30 dB analogue, ≤ 2 dB steps, after the reconstruction filter
- ☐ IQ modulator / up-converter, VHF and UHF, driven from the existing LO dividers
- ☐ PA driver at −5 dBm into the board PA
- ☐ TX checks: output power, linearity, LO leakage and image (host I / Q calibration), far-out noise at the duplex offset, harmonics into the board filters
- ☐ TX layout (packed leaves, TopMetal supply grid), DRC / unique LVS, PEX, post-layout checks, Phase 4 gate

## Phase 5 — chip top and tape-out prep

- ☐ Pads / ESD, POR, bandgap, LDOs, level shifters
- ☐ MISO tri-state pad, digital clock gating
- ☐ Metal fill, full-chip DRC / LVS, foundry-deck sign-off, SVaricap M1.b close-out, chip art

## Handover

- ☐ Host I / Q calibration, design report with all performance data
