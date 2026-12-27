# HT13G-M project status

Legend: ✓ = done, ☐ = open.

## Waiting for

☐ Reply from IHP (email sent 2026-12-27): packaging of a 2.8 × 2.8 mm die in the SX1255 QFN-32 (3.00 mm minimum exposed pad), bond-wire angle / length limits, down-bonds, die thickness, and whether IHP offers a design review. The bond-wire limits in the floorplan (45°, 2.50 mm, 1.05 mm outward run) are provisional until then.

## Chip

✓ One chip covering 130–175 MHz and 400–480 MHz, SX1255 pinout (drop-in for LinHT and the repeater)
✓ Die planned at 2.8 × 2.8 mm; SX1255 exposed pad 3.00 / 3.10 / 3.20 mm (min / nom / max), datasheet Rev 3.1 p. 46
✓ SX1255-compatible KiCad footprint and package dimensions (package/)
✓ Package drawing PDF with chip art (package/heimdall-package.pdf)
✓ VHF is cross-band only: no VHF TX far-out noise gate
✓ Pads only at the 32 pin sites (IHP IO cells), digital / supply pads clustered, RF pads on straight bond sites
✓ ESD bus as one continuous TopMetal2 ring, four clamp rectangles reserved
✓ Synthesizer blocks seated inside 2.8 mm: CP → L2n0 ≥ 250 µm, phase1l → L2n0 ≥ 250 µm, mixers on their LO faces (D28)
✓ Top-down floorplan method: fixed blocks on the edges, flexible blocks get target outlines (P4.17: occupied 6.46 mm², margin 17.6 % with all blocks)
✓ MIM over active allowed in re-laid blocks, grounded Metal4 shield
☐ Floorplan acceptance: second ADC copy (rx_ctsd_q) still needs its seat (P4.18)
☐ Re-layouts to target outlines: rx_ctsd I / Q, rx_tia_aaf_iq, phase1l (re-hardened in LibreLane)
☐ Re-placed synth_top parent routes, unique LVS (KLayout + netgen), parent-route DRC, integer-boundary spur check
☐ Chip art: scaled cell placed, TopMetal2 width / spacing still failing; rebuild on a legal pixel grid
☐ Total chip MIM (≈ 0.505 mm²) above the PDK recommendation (0.175 mm²): raise with IHP, revisit in Phase 5

## Phase 1 — digital back end and specs

✓ Digital back end (phase1l), register map, analog–digital interface spec

## Phase 2 — synthesizer (accepted 2026-12-13)

✓ VCO (tapped inductor, bank, amplitude cal), post-layout phase noise −118.2 dBc/Hz @ 1 MHz
✓ LO dividers (UHF ÷2 / ÷4, VHF ÷3 / Johnson ÷8), VR_LO regulator
✓ PLL analog (CP, PFD, loop filter), fast digital (MMD, band-cal ripple), slow digital (LibreLane)
✓ synth_top unique LVS (KLayout + netgen), full PEX, post-layout system checks (duplex PN, spurs, wake, current)
✓ Signed lo_vhf_top kept (VHF MC 0.983°); compact version tried and reverted

## Phase 3 — receive chain (in progress)

✓ RX topology and budgets (RX mode ≤ 34 mA)
✓ LNA (cascode, PMOS current-source load, DC servo; VHF chip NF ≤ 4 dB, UHF ≈ 8.5 dB typical)
✓ Mixers (VHF Weldon 1 : √2 : 1 on 50 % LO, UHF 4-phase 25 %); validated HR3 method
✓ Baseband (FD two-stage Miller TIA, one RC pole)
✓ CT Σ-Δ ADC (CIFB-3, 1-bit, NRZ); P3.12b post-layout SNDR 71.7 dB (200 kHz), 0.562 ns, 1.556 mA; supply closed
✓ LNA, mixer, TIA / RC and CT Σ-Δ layouts: DRC and unique LVS clean
☐ RX assembly (both bands), full PEX, post-layout system checks, Phase 3 gate
☐ VHF board match meeting S11 and IIP3 at all corners
☐ Magic rfcmim substrate warnings: extractor limitation, settle against the foundry deck in Phase 5

## Phase 4 — transmit chain (in progress)

✓ TX topology memo: output −5 dBm into the board PA
✓ UHF TX noise gate: ≤ −147 dBm/Hz at the pin at every offset 5–10 MHz, every TX_ATT step
✓ Differential semi-digital FIR DAC (shared 84-cell bank, boxcar 5 + 13 / 6 + 14 taps, per-tap retiming)
✓ Third-order 1.0 MHz filter; level 0.216 / 0.203 V rms differential at −6 dBFS
✓ TX baseband noise (UHF): −147.63 / −148.29 dBm/Hz over 5–10 MHz
✓ TX-mode current budget 40 mA typical
✓ VHF TX modulator topology: passive 8-phase Weldon on the lo_vhf_top pins
☐ LO phase noise at 5–10 MHz in the budget; ff / 85 °C filter noise re-judged
☐ Passband flatness from AC + FIR response (± 0.5 dB to 100 kHz) at all corners
☐ TX_ATT (0–30 dB, 2 dB steps), UHF and VHF modulators, PA driver (−5 dBm on RF_OP): schematics and layouts
☐ TX checks: output power, linearity, LO leakage, image after host I / Q calibration (≥ 40 dB), harmonics
☐ TX layout to its floorplan outlines, DRC / unique LVS, PEX, post-layout checks, Phase 4 gate

## Phase 5 — chip top and tape-out prep

☐ Pads / ESD clamps, POR, bandgap (replaces the ideal TX vref), LDOs, level shifters
☐ MISO tri-state pad, digital clock gating
☐ Metal fill, full-chip DRC / LVS, foundry-deck sign-off, SVaricap M1.b close-out
☐ Design review (IHP, if offered)

## Handover

☐ Host I / Q calibration, design report with all performance data
