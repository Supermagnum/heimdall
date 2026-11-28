# Glossary

Short definitions for abbreviations and technical terms used in heimdall / HT13G-M. Aimed at a reader who knows electronics but not chip design. Project-specific entries cite `decisions.md` or a `spec/` file where useful. Where the repo does not fix a meaning, the entry says so.

## Index

- [Design flow and verification](#design-flow-and-verification)
- [Layout](#layout)
- [Devices](#devices)
- [Circuits](#circuits)
- [Performance terms](#performance-terms)
- [Tools](#tools)
- [Project names](#project-names)
- [Source tags](#source-tags)

---

## Design flow and verification

**Density / fill.** Foundry rules require a minimum fraction of metal (and sometimes poly) in each area. Empty regions get dummy fill shapes so the density rules pass. In this repo, metal-density DRC is often waived at block level with fill deferred to chip level (Phase 5); see `decisions.md` and `spec/p27-layout-notes.md`.

**DRC (design-rule check).** Automated check that drawn shapes obey the process minimum widths, spacings, enclosures, and density rules. Run with KLayout (and Magic for some digital views). Failures must be fixed or formally waived before tape-out.

**EM simulation.** Electromagnetic field solve of a passive structure (here mostly the tank inductor) to get L, Q, and parasitics. OpenEMS and Palace are used; results are tagged `[EM]`. See P2.0 and `spec/provisional-tank-q.md`.

**Extraction (PEX).** From a finished layout, tools compute parasitic R and C (sometimes L) of wires and devices so post-layout simulation can include them. Magic is used for VCO RC extraction; tags `[PEX-RC]` and `[PEX-RC lumped]` mark those numbers.

**GDS (GDSII).** The binary layout exchange format sent to a foundry or opened in KLayout/Magic. Area and geometry figures marked `[GDS]` are measured from drawn cells.

**Layout.** The physical drawing of devices and wires on the process layers. Phase 2 layout work is under `analog/*/layout/` and is summarised in `spec/p27-layout-notes.md`.

**LVS (layout versus schematic).** Compares the extracted device netlist from layout to the schematic netlist (KLayout LVS and/or netgen). Clean LVS means connectivity and device sizes match; it does not by itself prove RF performance.

**Netlist.** A text list of devices and how their terminals connect. Produced by xschem from schematics, by LVS extractors from layout, or by digital tools from RTL.

**Pcell (parameterized cell).** A PDK layout generator that draws a device from parameters (W, L, fingers, etc.) instead of hand polygons. Preferred for MOS, MIM, resistors, and vias in this project.

**PDK (process design kit).** The foundry’s device models, layer maps, DRC/LVS decks, and pcells. This chip uses IHP SG13G2, pinned to commit `a49358cc` in the container image.

**PEX.** See Extraction (PEX).

**Post-layout.** Simulation or checks that use extracted parasitics (and/or EM models) instead of ideal schematic wires. P2.7.3 is the VCO post-layout gate.

**Schematic.** The circuit drawing (xschem `.sch`) that defines connectivity and device parameters before layout. Numbers from schematic-level simulation are tagged `[SCH]`.

**Tape-out.** Submitting final GDS to a foundry for fabrication. Nothing in this repository has been submitted; waivers and open PDK issues must be cleared before any tape-out.

**Waiver.** A documented acceptance of a DRC (or similar) violation that will not be fixed at this block, usually with a plan to clear it later (chip-level fill, PDK fix, or foundry waiver). Density and some SVaricap M1.b hits are waived at block level today.

---

## Layout

**Abutment.** Placing cells so matching faces touch and share rails or pins without extra routing through the child. LO and VCO joins prefer abutment or short stubs in gaps (`decisions.md`, P2.7.4).

**Contact.** Vertical connection from active (diffusion) or poly up to Metal1. Distinct from vias between metal layers.

**Dummy device.** Extra transistor, capacitor, or poly/metal shape placed for matching, density, or process uniformity, often tied off so it does not switch. Capacitor-bank centroids use dummy devices tied to gnd.

**Face pin.** A port drawn on the outer edge of a cell so a parent can connect by abutment or a short stub without routing through the child’s interior. Used heavily in VCO/LO packs (`spec/p27-layout-notes.md`).

**Finger (ng).** One gate stripe of a multifinger MOSFET. `ng` is the finger count; total width is often `W_finger × ng`. Layout finger counts are checked against the schematic.

**Footprint / bounding box (bbox).** The rectangular outline of a cell including its drawn shapes (and sometimes reserved pockets). Island and die budgets in D23 use `[GDS]` bbox figures.

**Guard ring.** A continuous diffusion/metal ring around a block, usually substrate or well taps to a quiet supply, to reduce substrate noise coupling. Used around DAC arrays and between domains.

**Keep-out.** A region where certain layers or blocks must not be placed. Examples: inductor EM keep-out, chip-art TopMetal2 keep-out over RF routing (`decisions.md`).

**Metal layers (M1–M5, TopMetal1 / TopMetal2).** SG13G2 interconnect stack: thin metals M1–M5 for local routing; thick TopMetal1 (TM1) and TopMetal2 (TM2) for low-resistance RF and power. The tank inductor and chip art use the top metals.

**Multiplier (m).** Parallel copy count of an identical device instance in the netlist (`m=16` means sixteen in parallel). Related to, but not the same as, finger count `ng`.

**Substrate.** The bulk silicon under the die; usually p-type here, contacted by substrate taps and guard rings to chip ground.

**Via.** Vertical connection between adjacent metal layers (e.g. M1–M2). Generated with PDK via cells where possible.

**Well / n-well.** Implanted region that forms the body of PMOS (n-well) or isolates devices. Well taps and rings set the local body bias.

---

## Devices

**HBT (heterojunction bipolar transistor).** SiGe bipolar device in SG13G2. Considered as a VCO-core alternative under D1; NMOS was kept after comparison (`spec/vco-topology.md`, `decisions.md`).

**Inductor (L2n0, centre tap).** PDK octagon inductor `SG13_Octagon_L2n0` (nominal ~2 nH class). The VCO tank uses a tapped EM layout with a centre tap for bias/supply; L and Q come from P2.0 EM (`spec/provisional-tank-q.md`).

**LDO (low-dropout regulator).** On-chip regulator that makes a quiet ~1.2 V rail from the battery/board supply. Under D21, one LDO feeds VR_ANA1 through 10 Ω to the pad.

**MIM capacitor (cmim, rfcmim).** Metal–insulator–metal capacitor between top metals. `cmim` / `rfcmim` are PDK device names used for the tank bank, AC coupling, and filters; density ~1.5 fF/µm² `[PDK]`.

**MOSFET (NMOS / PMOS).** Voltage-controlled silicon FET. NMOS (n-channel) and PMOS (p-channel) are the main switches and amplifiers; the VCO core is NMOS cross-coupled (D1).

**rhigh resistor.** High-sheet-resistance poly (or similar) PDK resistor used for bias filters and peak-detector networks.

**Triode.** MOSFET operating region where V_DS is small and the device acts like a voltage-controlled resistor rather than a saturated current source. Noted when CML tails run out of headroom (`decisions.md`, LO ÷3 work).

**Varactor (SVaricap).** Voltage-tuned capacitor. This design uses `sg13_hv_svaricap` AC-coupled into the tank (D11) for fine PLL tuning.

**V_DS.** Drain-to-source voltage of a MOSFET. Headroom budgets compare V_DS to V_dsat.

**V_dsat.** Drain–source voltage needed to keep a MOSFET at the edge of saturation for a given gate drive. If V_DS << V_dsat, the device is in triode.

**W / L.** Drawn MOSFET channel width and length. Current and speed scale with W; matching and output resistance improve with larger L (within RF limits).

---

## Circuits

**8-phase.** Eight LO phases spaced 45°, generated on VHF by ÷3 then a Johnson ÷8 (D4), for a harmonic-reject mixer.

**Buffer.** Amplifier that isolates a sensitive node (VCO tank, CML clock) from a heavy load. The LO buffer sits after the VCO before the dividers.

**Capacitor bank (thermometer / binary, LSB).** Switched capacitors that set the VCO coarse frequency. D24 uses 5 binary LSBs plus 7 thermometer MSB units (32 LSB each). LSB is the smallest capacitance step.

**Charge pump.** PLL block that sources/sinks current pulses into the loop filter according to PFD UP/DOWN. Linearised with offset current and replica matching (D18).

**CML (current-mode logic).** Differential logic steered by a constant current; used for the first LO dividers at multi-GHz. Needs adequate clock swing at slow corners.

**Comparator.** Circuit that compares two voltages and outputs a digital decision. Used in D22 amplitude calibration and D20 V_tune window monitors.

**Cross-coupled pair.** Two transistors with gates and drains cross-connected to form a negative resistance that sustains oscillation in the LC tank (D1 NMOS core).

**DAC (digital-to-analogue converter).** Turns a digital code into current or voltage. `VCO_BIAS` is a tail-current DAC; the charge pump has an I_cp DAC.

**Divider.** Circuit that outputs a lower frequency related to its input by an integer (or multi-modulus) ratio. LO chain: ÷8 UHF, ÷24 VHF; PLL feedback uses an MMD.

**Fractional-N.** PLL mode where the feedback divide ratio is a non-integer on average, set by a Σ-Δ modulator, for fine frequency resolution.

**Harmonic-reject mixer.** Mixer that cancels response at odd LO harmonics by combining several LO phases. VHF plan uses 8-phase LO (D4); Phase 3 sizes the mixer.

**I/Q.** In-phase and quadrature (90°) signal pair. LO outputs and baseband IQ use matched I and Q paths; image rejection depends on I/Q balance.

**Johnson counter.** Ring of flip-flops that produces multiphase clocks at a submultiple of the input. Used after CML ÷2/÷3 for UHF quadrature and VHF 8-phase.

**LC tank.** Parallel inductor and capacitor that set the VCO oscillation frequency. Q of the tank dominates phase noise.

**LO (local oscillator).** The RF clock that drives the mixers. Here: VCO plus dividers/buffers covering 130–175 MHz and 400–480 MHz.

**Loop filter.** Passive RC network that turns charge-pump current into V_tune and sets PLL bandwidth and spur filtering (D19).

**MMD (multi-modulus divider).** Programmable feedback divider whose ratio changes under Σ-Δ control. Implemented as a pulse-swallow CMOS block clocked from the first CML stage (D16).

**OTA (operational transconductance amplifier).** Voltage-in, current-out amp. Used in the V_DS-matched `VCO_BIAS` DAC mirror.

**Peak detector.** Rectifies and holds the VCO tank amplitude for D22 calibration.

**PFD (phase-frequency detector).** Compares reference and divider edges and issues UP/DOWN pulses to the charge pump.

**PLL (phase-locked loop).** Feedback system that locks the VCO (via dividers) to a reference. Phase 2 builds the fractional-N synthesizer (`spec/pll-topology.md`).

**Q (quality factor).** For a resonator, energy stored over energy lost per cycle. Higher tank Q lowers VCO phase noise; EM Q is set in P2.0.

**Σ-Δ (sigma-delta).** Modulator that shapes quantisation noise of a fractional divide sequence (MASH 1-1-1 here) or of a data converter. Same family of idea as the RX/TX Σ-Δ converters in later phases.

**Tail current.** Bias current sunk from a differential pair’s common source node. VCO and CML stages use tails; D12 caps VCO tail at 4 mA.

**Tail-less CML.** CML latch style without a series tail current device, used so the ÷3 still toggles at low VR_ANA1 headroom (`decisions.md`).

**TSPC (true single-phase clock).** Dynamic CMOS flip-flop family used after the first CML stage (D14) for lower current than full CML.

**VCO (voltage-controlled oscillator).** Oscillator whose frequency is steered by V_tune (varactor) and coarse band bits. Core range 3.12–4.20 GHz (`spec/vco-topology.md`).

---

## Performance terms

**Band coverage / margin.** Whether every required RF frequency is reachable with spare MHz at the top and bottom of the VCO range after parasitics and corners. P2.7.2c trims fixed C so margins stay ≥ ~40 MHz class targets.

**Corners (tt / ss / ff, temperature).** Process corners: typical-typical, slow-slow, fast-fast, often combined with supply and temperature (−40 °C, 85 °C, 125 °C). Gates must pass the agreed corner set, not only tt.

**dBc/Hz.** Phase-noise spectral density: dB relative to the carrier, in a 1 Hz bandwidth.

**Duplex offset.** Frequency spacing between a repeater’s RX and TX (Norwegian plan: 600 kHz on 2 m, 2 MHz on 70 cm). Phase-noise and spur limits are evaluated at this offset (`spec/derived-limits.md`).

**INL / DNL.** Integral / differential non-linearity. For the charge pump, INL of the UP/DOWN transfer (in time) sets fractional spur levels.

**Jitter.** Timing uncertainty of a clock edge; related to integrated phase noise. Reference jitter enters hold-time budgeting in the digital flow.

**K_VCO.** VCO gain in Hz (or MHz) per volt of V_tune. Lower K_VCO per band reduces loop-filter noise; bank bit width (D8/D20/D24) sets it.

**Lock time.** Time for the PLL to settle within frequency/phase limits after enable or a large step. Budgeted inside the wake time (model ~125 µs linear lock at 150 kHz BW).

**Monte Carlo.** Many randomised mismatch (and sometimes process) runs to estimate yield of INL, phase error, or calibration. Used in P2.4/P2.5 and post-layout amp-cal checks.

**Noise floor.** Far-from-carrier phase-noise level set by thermal noise of dividers, buffers, and the LO chain rather than the VCO 1/f² region.

**Offset.** Frequency distance from the carrier at which phase noise or a spur is quoted (e.g. 1 MHz, 600 kHz duplex).

**Overlap.** Adjacent capacitor-bank bands must overlap in frequency so calibration can always land inside the V_tune window.

**Phase noise.** Random phase fluctuation of an oscillator or LO, usually plotted as L(f) in dBc/Hz versus offset. Primary LO budget driver (`spec/phase2-plan.md` §2.1).

**PSS / pnoise.** Periodic steady-state analysis and the small-signal noise analysis around it (VACASK), used for VCO/LO phase noise.

**Slew rate.** How fast a voltage can change; limits comparator and PFD timing. meaning to be confirmed for any project-specific numeric slew limit beyond ordinary circuit use.

**Spur.** Discrete unwanted tone (reference, fractional, integer-boundary) relative to the carrier, in dBc. Integer-boundary spurs at the duplex offset are a D6 concern.

**Swing.** Peak or differential amplitude of an RF or CML waveform. D22 targets ~1.25 V differential tank swing; CML needs enough V-per-side clock swing at slow corners.

**Transient noise.** Time-domain noise simulation (as opposed to PSS/pnoise). Used where periodic methods fail or for large-signal checks.

**Wake time.** Allowed time from power-up or band change to a usable LO, including band/amplitude calibration (about 150 µs budget).

---

## Tools

**cocotb.** Python framework for HDL testbenches. Used for the digital back end and AFE RTL (`rtl/cocotb/`, `rtl/afe/cocotb/`). Version 2.1.0 in the image.

**KLayout.** Layout viewer/editor and DRC/LVS runner for GDS. Primary physical-verification tool for analogue blocks.

**Magic.** Layout tool used here for parasitic extraction (and some digital DRC views). VCO `[PEX-RC lumped]` comes from Magic full-RC with lumped C/R per net.

**netgen.** Netlist comparison tool used alongside KLayout LVS for unique matching of schematic vs extracted layout.

**ngspice.** Open-source SPICE simulator; used for cross-checks. Image includes ngspice 47; experimental PSS is allowed with lower confidence than VACASK for phase noise.

**openEMS / Palace.** Open-source EM solvers. Workflows `gds2openEMS` and `gds2palace` drive inductor studies; stack-up from the pinned PDK openEMS XML.

**Pinned container.** Docker image `hpretl/iic-osic-tools:2026.10` with the frozen PDK commit and tool versions. All reproduce steps assume this image (`README.md`, `docs/HANDOFF.md`).

**VACASK.** Analogue simulator used for PSS/pnoise and most transistor-level LO/VCO/PLL decks (`analog/pn-validation/`, `analog/vco/`, `analog/lo/`, `analog/pll/`).

**xschem.** Schematic capture tool; `.sch` sources and SPICE netlists for analogue blocks.

---

## Project names

### Decisions (D1–D24)

One line each; full text in `decisions.md` (also summarised in `spec/phase2-plan.md` §5).

| ID | Summary |
|---|---|
| **D1** | VCO core: NMOS cross-coupled first; HBT as comparison (NMOS kept). |
| **D2** | One wide-range VCO with a capacitor bank (bit width later raised). |
| **D3** | Σ-Δ / AFE–LO control in a separate small digital block; back end stays ~0.34 mm². |
| **D4** | VHF LO: 8 phases (÷3 then Johnson ÷8) for harmonic-reject mixing. |
| **D5** | PLL loop bandwidth 100–150 kHz (P2.2 chose 150 kHz). |
| **D6** | Integer-boundary channels must meet spur limits in the PLL; host avoidance only if the model cannot. |
| **D7** | LO current ≤ 10 mA typical of the RX budget. |
| **D8** | Capacitor bank 7 bits (later 8-bit under D20); lowers K_VCO vs D2. |
| **D9** | VCO tail: NMOS current source, RC-filtered bias, tail capacitor. |
| **D10** | Dedicated VCO LDO (isolation reading later updated by D21). |
| **D11** | AC-coupled `sg13_hv_svaricap` so the pump stays on ~1.2 V devices. |
| **D12** | VCO tail current capped at 4 mA within the D7 LO budget. |
| **D13** | UHF LO: four phases at 25 % duty. |
| **D14** | Flip-flops after the first divider stage: CMOS TSPC (CML only if needed). |
| **D15** | Sequenced divider enable after VCO start-up / band change. |
| **D16** | MMD clocked from the LO chain’s first CML stage. |
| **D17** | Loop-filter C1/C2 as MOS caps, C3 as MIM. |
| **D18** | Charge-pump offset current plus replica up/down matching. |
| **D19** | Loop filter retuned to ~60 kHz / 55° (corrects P2.2 2π sizing). |
| **D20** | Band calibration: 8-bit bank, nearest-code search, V_tune window monitor. |
| **D21** | Pin 3 VR_ANA1 = filtered VCO+LO+CP rail (LDO → 10 Ω → pad → 100 nF). |
| **D22** | Amplitude calibration: peak detector + comparator + `VCO_BIAS` search. |
| **D23** | Synthesizer floorplan (Option A) and VCO island / die-level area gates. |
| **D24** | Segmented bank: 5 binary LSB + 7 thermometer MSB units; offset off in hold. |

No D-number above D24 appears in `decisions.md` at glossary time.

### Phase 2 steps

| Step | Role |
|---|---|
| **P2.0** | Matched-mesh EM inductor study and flicker/pnoise method; tank Q accepted. |
| **P2.1** | Owner decisions D1–D7 recorded. |
| **P2.2** | Linear PLL / spur / lock-time system model (`analog/pll-model/`). |
| **P2.3** | VCO schematic topology and pnoise (`spec/vco-topology.md`). |
| **P2.4** | LO dividers and phase generation (`spec/lo-divider-topology.md`). |
| **P2.5** | PFD, charge pump, loop filter, MMD, Σ-Δ, lock/band-cal RTL (`spec/pll-topology.md`). |
| **P2.6** | Closed-loop PLL (behavioural + transistor pieces); D19/D20; circuit noise and spurs. |
| **P2.7** | Layout, DRC/LVS, PEX, and post-layout gates for the synthesizer. |
| **P2.7.0 / P2.7.1 / P2.7.1b / P2.7.1c** | Pre-layout VCO/bank/bypass sizing and checks before drawing. |
| **P2.7.2 / a / a2 / a3 / b / c** | VCO island layout: LVS flow, compact packs, core/tank/bank/tail/D22, join and die gate. |
| **P2.7.3 / a / b / c** | VCO post-layout: extraction, phase noise, swing and amplitude-cal checks. |
| **P2.7.4 / a / a2 / a3 / b / c** | LO divider/buffer layout, clock-load budgets, band-top assembly. |
| **P2.7.5–P2.7.10** | Later P2.7 sub-steps named in plans/logs; meaning to be confirmed for any step not yet spelled out in `spec/phase2-plan.md` / `spec/p27-layout-notes.md`. |

Plan table: `spec/phase2-plan.md` §3. Live status: `decisions.md`, `docs/HANDOFF.md`.

### Named blocks and product names

**Amplitude calibration (D22).** Digital search over `VCO_BIAS` using a tank peak detector and comparator so differential swing lands near 1.25 V (±0.10 V, hard 1.40 V). Runs with band calibration; bypass closed during the search. Spec: `spec/vco-amplitude-cal.md`.

**Band calibration (D20).** Coarse search of the capacitor-bank code so V_tune lands inside the charge-pump window after wake or band change (~39 µs nearest-code). Counter on f_VCO / P; window monitor flags drift.

**heimdall.** Repository and project name for the open HT13G-M RFIC work. Chip-art text remains **HEIMDALL X1**.

**HT13G-M.** Part / chip name for this VHF/UHF RFIC on IHP SG13G2 (130–175 MHz and 400–480 MHz).

**SX1255 compatibility.** Package and pinout aimed at Semtech SX1255 drop-in (Option P): same MLPQ-W 5×5 mm 32-lead footprint and SPI frame idea, not register-compatible. See `spec/rf-frontend.md`.

**VCO_BIAS.** SPI register (0x2C) and DAC code that sets VCO tail current: I_tail = 1.52 mA + code × 0.08 mA (5 bits to 4.00 mA under D12/D22).

**VR_ANA1.** Analogue pad/rail (pin 3) that carries the filtered ~1.2 V supply for VCO, LO, and charge pump after the on-chip LDO and 10 Ω (D21). RX moved to VR_ANA2.

---

## Source tags

Tags on numbers say where a figure came from and how far to trust it. Combinations (e.g. `[GDS/TOOL]`, `[SCH]+[MODEL]`) mean more than one source was used. Primary tags:

| Tag | Meaning | Trust |
|---|---|---|
| **[SCH]** | From schematic-level circuit simulation (VACASK/ngspice), or—in `spec/rf-frontend.md`—a value read from the LinHT board schematic. | Good for pre-layout design; board-schematic uses are as trustworthy as that drawing. Does not include layout parasitics unless stated. |
| **[PEX-RC]** | From layout parasitic RC extraction used in simulation. | Closer to silicon than `[SCH]` for wiring; still depends on extractor assumptions. |
| **[PEX-RC lumped]** | Magic full-RC with capacitance/resistance lumped per net (used when a full distributed/device-accurate netlist is not available—e.g. 2-terminal SVaricap extract). | Accepted for P2.7.3 VCO gates; note the lumping approximation in `decisions.md`. |
| **[PEX-C]** | Capacitance-oriented extraction provenance (listed in handoff/agent tags). | meaning to be confirmed for distinct use versus `[PEX-RC]` in current logs (rarely appears alone). |
| **[EM]** | From electromagnetic simulation (openEMS/Palace) of a passive. | Best available for inductor L/Q until silicon; solver and mesh assumptions remain. |
| **[MODEL]** | From a behavioural or linear system model (e.g. `analog/pll-model/`), not full transistor PSS. | Useful for budgets and landing checks; not a substitute for circuit sim where non-linear effects matter. |
| **[HAND]** | Hand calculation or engineering estimate. | Lowest grade for sign-off; often a bound until sim/PEX replaces it. |
| **[GDS]** | Measured from layout geometry (area, length, bbox). | Exact for what was drawn; not an electrical measurement. |
| **[TOOL]** | Reported by a CAD tool (LVS device resize, DRC, extractor rounding, build script). | Trust the tool’s report; interpret against known PDK/LVS issues. |
| **[PDK]** | Taken from process docs, models, or pcell equations (sheet R, C density, limits). | As good as the pinned PDK commit; not a chip measurement. |
| **[DS]** | From a vendor datasheet (often SX1255 or similar). | External reference; confirm critical numbers against the PDF. |
| **[PROP]** | Proposal or target not yet frozen by an owner decision. | Do not treat as a hard requirement until accepted. |
| **[DER]** | Derived in `spec/derived-limits.md` from system assumptions. | As solid as those assumptions; tracks the derivation script/docs. |
| **[RTL]** | From HDL simulation (cocotb/Verilator/Icarus) or existing RTL behaviour. | Good for digital timing/counts; not analogue accuracy. |
| **[LIT]** | From literature or tool documentation (e.g. solver user guide). | Context only unless cross-checked. |
| **[LAYOUT]** | From layout construction or a geometry check script (e.g. finger counts). | Confirms drawing intent; not electrical. |
| **[SVG]** | From the chip-art SVG sources under `graphic/`. | Artwork geometry only. |
| **[LVS]** / **[DRC]** | Directly from LVS or DRC tool output used as a cited fact. | Confirms that check’s result, not RF performance. |

Composite tags inherit the weakest link for electrical trust unless the text says which part applies to which quantity.
