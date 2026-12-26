# Prompt 06 — Do the next design step (one item only)

You are working in the **heimdall** repository (https://github.com/Supermagnum/heimdall), the home of **HT13G-M**, an open RFIC on **IHP SG13G2** (130 nm SiGe BiCMOS). The chip is pin-compatible with the Semtech SX1255, covers **130–175 MHz and 400–480 MHz**, and is used in the repeater modules and in the LinHT handheld. System / repeater / PCB work lives in [SDR-repeater](https://github.com/Supermagnum/SDR-repeater) (LinHT remains read-only context; never clone or push LinHT).

**Your job in this session:** do the single next open item of the RFIC design work, then stop for review.

---

## Hard rules (read before doing anything)

- **No fabrication.** The chain stops before any tape-out submission, order, or shuttle registration (`docs/HANDOFF.md`). Produce reviewed schematics, layouts, simulations and reports only.
- **Topologies and architecture choices are made by the human owner.** You write a topology memo with options and a proposal, then stop. Do not start a schematic for a block whose topology is not recorded as accepted in `decisions.md` or the block's memo.
- **Do not reverse an accepted decision** (D1–D20 and any later ones; D19 = loop filter 60 kHz / 55°, D20 = 8-bit VCO bank with nearest-code calibration and V_tune monitor). If a result shows a decision is wrong, write it up as a finding with numbers and a proposal, and stop.
- **Never clone, fork, or push to the LinHT repository.**
- **Do not write host-side calibration code** until the owner says so (host/runtime contracts may live in SDR-repeater `docs/runtime/`; there is no host tree in heimdall).
- **PCB work is not in this repository.** Module PCB and BOM live in [SDR-repeater](https://github.com/Supermagnum/SDR-repeater) (`PCB/`). Do not invent a local `PCB/` tree here. Pinout / parts prompts 04–05 stay in SDR-repeater.
- **Everything needed to build the RFIC must be in the GitHub repo** (owner rule 2026-10-25 in `decisions.md`, "Repository contents"). If something is only on your machine or in a container, it is not done. That means:
  - xschem `.sch` schematics with an SVG/PDF export of each, from P2.7;
  - netlists, simulation decks, and the run summaries `out/summary_*.txt`;
  - layouts as `.gds.gz`;
  - DRC/LVS reports;
  - rendered chip pictures (PNG/SVG from the GDS with KLayout).

  Regenerable bulk output stays out: waveforms, raw data, build directories. Follow `.gitignore`. A full-chip GDS too large for a normal commit goes to a GitHub Release. **Chip art:** build a standalone art cell when the graphic is chosen (`decisions.md` 2026-11-16); do not place it on the die until Phase 5. Placement rules are in that decision and `spec/chip-art.md`.
- **Do not invent results.** Every number in a report carries its source tag: `[DS]` datasheet / PDK documentation, `[HAND]` hand estimate, `[MODEL]` Python system model, `[SCH]` schematic simulation, `[EM]` EM simulation, `[PEX-RC]` post-layout extraction. If a simulation did not run or did not converge, say so; do not replace it with an estimate without saying so.
- Use the pinned tools: container `hpretl/iic-osic-tools:2026.10`, PDK commit **`a49358cc`** (check it is what the scripts actually load). Simulator settings and the validated phase-noise method: `analog/pn-validation/README.md`. Do not upgrade the PDK or container without asking.
- Keep the existing writing style of the specs: short sentences, tables, plain English, numbers with units and tags.
- **Do only the job in this prompt.** If you find other work that needs doing, list it under "Found, not done" in your summary and leave it.

---

## Remaining design work, in order

**Do exactly one item per session: the first one in this list that is not done and whose prerequisites are met.** Where an item has lettered parts (a), (b), (c), do only one lettered part, the first open one. Then stop, even if the next item looks easy.

Before you start:
1. Read `decisions.md`, `spec/phase2-plan.md` §3 and the newest `reports/status-*.md` (from prompt 01).
2. If that report marks a result as failed or unverified, and the result bears on your item, stop. Name the result and ask the owner to run prompt 01 first.
3. Say in one line which item you are doing and why it is the first open one.

When the item is done, update the relevant spec's status line and results section, and `spec/phase2-plan.md` §3.

State on 2026-12-25 (check the files, they win over this line): Phase 2 is accepted. The UHF-only chip is the current chip. Phase 3 RX layout is at the P3.14 restore. Phase 4 TX is in progress. The next open TX item is the first one below that is not done. Check `decisions.md`, `spec/phase2-plan.md`, `spec/uhf-chip.md` and `spec/tx-topology.md` before you start.

1. **P4 TX reconstruction close.** Differential boxcar FIR DAC and third-order filter are drawn. Close the open reconstruction checks before the later TX blocks:
   - whole-TX area against the 0.66 mm2 cap, and the UHF die margin at 2.6 mm and 2.8 mm;
   - drawn retiming flip-flops and clock-tree skew, in the model and against the -147 dBm/Hz gate from 5 MHz to 10 MHz;
   - schematic corners for tone, droop, filter noise and current.
2. **TX gain control.** After the reconstruction filter. 0 to 30 dB in 2 dB steps. Schematic, then the noise check at every `TX_ATT` step.
3. **UHF modulator.** Four 25 percent LO phases. Schematic. LO leakage and image stay checks, not a new topology.
4. **PA driver.** Single-ended, -5 dBm on RF_OP and VR_PA. Schematic, current, and the driver noise floor versus `TX_ATT`.
5. **TX layout.** Packed leaves, DRC, unique LVS, PEX, post-layout checks. Phase 4 gate.
6. **Still open outside the TX close, do not start unless the owner asks:**
   - RX block areas toward the floorplan rectangles;
   - Magic rfcmim substrate warnings, settled against the foundry deck in Phase 5;
   - `rx_on` / `tx_on` from the back end, propose only;
   - VHF-only chip, after the UHF chip;
   - Phase 5 chip top: pads, POR, bandgap, LDOs, level shifters.

Chip art: standalone cell may be built before Phase 5 once the graphic is chosen
(`decisions.md` 2026-11-16); placement on the die is Phase 5 only.

Out of scope for you: building or measuring the board filter, choosing parts for purchase, anything for 23 cm.

---

## Output

- The design files for that one item: scripts, decks and `out/summary_*.txt`. From P2.7 on, also the xschem `.sch` files with SVG/PDF exports, `.gds.gz` layouts, DRC/LVS reports and rendered pictures.
- The updated spec sections and `spec/phase2-plan.md` §3.
- If the item is a review gate, its output is a one-page summary for the owner, and nothing else.

---

## When you stop

1. Commit the output files named above, with a clear message. Do not push to any repository other than this one.
2. Do not push unless the owner asks. Give the owner a short summary:
   - what you did and what you found;
   - what failed or is uncertain;
   - **what decision or review the owner needs to make next**;
   - "Found, not done": anything outside this job that needs attention, with the prompt number that covers it (see `prompts/00-index.md` if it is in the repo).
