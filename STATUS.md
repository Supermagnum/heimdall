# HT13G-M project status

Legend: ✓ = done, ☐ = open.

## Chip family

- ✓ Split into two single-band SX1255-pin-compatible chips that together cover the specified bands: UHF-only (400–480 MHz) first, VHF-only (130–175 MHz) second
- ✓ UHF-only die plan: ≈ 6.41 mm² with TX ≤ 0.66 mm² fits 2.6 mm at ≥ 5 % margin; 2.8 mm is the fallback
- ☐ Assembly-house confirmation of a 2.8 mm die on the 3.00 mm minimum exposed pad (fallback only)
- ☐ VHF-only chip (signed lo_vhf_top, VHF mixer, likely 2.8 mm) — after the UHF chip

## Phase 1 — digital back end and specs

- ✓ Digital back end (phase1l), register map, analog–digital interface spec

## Phase 2 — synthesizer (accepted 2026-12-13)

- ✓ VCO (tapped inductor, bank, amplitude cal), post-layout phase noise −118.2 dBc/Hz @ 1 MHz
- ✓ LO dividers (UHF ÷2 / ÷4, VHF ÷3 / Johnson ÷8), VR_LO regulator
- ✓ PLL analog (CP, PFD, loop filter), fast digital (MMD, band-cal ripple), slow digital (LibreLane)
- ✓ synth_top unique LVS (KLayout + netgen), full PEX, post-layout system checks (duplex PN, spurs, wake, current)
- ✓ lo_vhf_top compaction tried and reverted (phase gate failed); signed layout kept (VHF MC 0.983°)

## Phase 3 — receive chain (in progress)

- ✓ RX topology and budgets (D25–D31, RX mode ≤ 34 mA, D7 analogue-only basis)
- ✓ LNA schematic (cascode, PMOS current-source load, DC servo; VHF chip NF ≤ 4 dB, UHF ≈ 8.5 dB typical)
- ✓ Mixers schematic (VHF Weldon 1 : √2 : 1 on 50 % LO, UHF 4-phase 25 %); validated HR3 method (IF correlation)
- ✓ Baseband (FD two-stage Miller TIA, one RC pole, I + Q MIM 0.112 mm²)
- ✓ CT Σ-Δ ADC (CIFB-3, 1-bit, NRZ, k_eld 0); layout P3.12b: post-layout SNDR 71.7 dB (200 kHz), 0.562 ns, 1.556 mA
- ✓ CT Σ-Δ supply closed: worst DC drop 11.9 mV at device sources
- ✓ LNA, mixer, TIA / RC and CT Σ-Δ layouts: DRC and unique LVS clean
- ✓ Layout generator set to PDK-level margins (leaf overhead fix)
- ☐ UHF chip RX assembly, full PEX, post-layout system checks, Phase 3 gate (UHF)
- ☐ RX block areas toward their floorplan rectangles
- ☐ VHF board match meeting S11 and IIP3 at all corners (VHF chip)
- ☐ Magic rfcmim substrate warnings: extractor limitation, settle against the foundry deck in Phase 5

## Phase 4 — transmit chain (in progress, UHF chip)

- ✓ TX topology memo (spec/tx-topology.md): output −5 dBm into the board PA, area cap ≤ 0.66 mm²
- ✓ TX far-out noise target set LO-limited, gated in absolute terms: ≤ −147 dBm/Hz at every offset from 2 MHz to 10 MHz and every TX_ATT step
- ✓ Architecture study: semi-digital FIR DAC and first-order 1.0 MHz filter (2 kΩ / 79.6 pF per channel)
- ✓ FIR current-cell mismatch Monte Carlo: 8 um / 8 um cell. The boxcar FIR misses −147 dBm/Hz away from the 2 MHz nulls
- ☐ Differential boxcar FIR DAC and third-order filter: drawn, with the retiming clock tree. Whole-TX estimate 0.727 mm² misses the 0.66 mm² cap. 2.6 mm die margin 3.91 %. Drawn tap-delay model meets −147 dBm/Hz from 5 MHz to 10 MHz. tt / 27 C 32 MHz tone 0.216 V rms. 100 kHz to 5 kHz ratio +0.85 dB misses 0.25 dB. tt / 27 C 36 MHz tone 0.203 V rms, ratio +0.69 dB. Several droop records abort. Remaining schematic corners open. Then TX gain control (0–30 dB, 2 dB steps), UHF modulator (25 % LO), PA driver
- ☐ TX checks: output power, linearity, LO leakage, image after host I / Q calibration (≥ 40 dB), harmonics
- ☐ TX layout (packed leaves, TopMetal supply grid), DRC / unique LVS, PEX, post-layout checks, Phase 4 gate

## Phase 5 — chip top and tape-out prep

- ☐ Pads / ESD, POR, bandgap, LDOs, level shifters
- ☐ MISO tri-state pad, digital clock gating
- ☐ Metal fill, full-chip DRC / LVS, foundry-deck sign-off, SVaricap M1.b close-out, chip art

## Handover

- ☐ Host I / Q calibration, design report with all performance data
