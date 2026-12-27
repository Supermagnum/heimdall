# Decisions

Human decisions for the SG13G2 VHF/UHF RFIC. An entry is added only after a person approves it.

## 2026-12-16 — LNA peaking coil rejected; NF by gain / noise split (P3.4c)
- 68 nH PDK octagon (N 11, Dout 449 µm, SRF 1.92 GHz, Q 4.9 at 435 MHz, 0.201 mm²) plus keep-out puts the die at ≈ 6.79 mm² (margin ≈ −0.5 % vs 5 % floor) [HAND / MODEL]: on-chip peaking rejected.
- With the 50 kΩ / 4 pF AAF in the chain, chip NF ≤ 4 dB needs R ≲ 0.25 kΩ (≈ 3.2 mm² MIM): the gain ahead of the AAF is too low.
- UHF chip NF to be met by: main AA pole in the TIA feedback with the CT Σ-Δ STF taking the rest (AA margin 9 / 15 dB available), the separate AAF shrunk or removed; and lower TIA input noise / more TIA gain from the spare D26 current (≈ 3 mA), within the own-TX blocker headroom. A small coil (≤ ≈ 25 nH, ≤ ≈ 0.06 mm², away from L2n0) only if needed; larger die is the owner's last resort.
- VHF board match re-tuned: 130 / 146 / 175 MHz ≥ 9 % and UHF ≥ 45 MHz windows pass [SCH].

## 2026-12-16 — UHF NF by LNA shunt peaking (P3.4b)
- LNA load 240 Ω + 68 nH shunt peaking: UHF Av 13.4 dB, chip NF 3.05 dB tt / 3.69 dB worst corner, VHF 1.68 dB [SCH + HAND Friis, AAF excluded]; Id 3.47 mA; IIP3 −15.4 / −10.2 dBm; UHF window 76.5 MHz.
- Not accepted until: the 68 nH is a real PDK inductor (area, Q, SRF well above 480 MHz) with a die re-total and keep-out from the VCO coil; chip NF includes the AAF; VHF board match re-tuned to ≥ 9 % windows.

## 2026-12-16 — TIA / AAF and CT Σ-Δ architecture (P3.4)
- VHF mixer on-chip HR3 budget value 24.9 dB (worst corner; MC200 min 30.1 dB, HR5 min 24.3 dB) [SCH]; board VHF rejection ≥ 35 dB at 390–525 MHz to reach ≥ 60 dB total.
- CT Σ-Δ: 3rd-order CIFB, 1-bit, RZ DAC, fs = f_ref [MODEL]. TIA: inverter-based with switched Rf / Cf PGA; AAF 50 kΩ / 4 pF; TIA + AAF ≤ 2.88 mA; AA 49 / 85 dB at ±8–9 / ±32–36 MHz [SCH].
- UHF chip NF 4.35 dB vs ≤ 4 dB: closed before CT Σ-Δ sizing, first by UHF LNA gain, then by TIA gain / AAF R; relaxing the UHF NF target is the owner's last resort.

## 2026-12-15 — D29 fallback; VHF mixer (P3.3f)
- 8-path 12.5 % per-path-weighted mixer (HR3 22.3–23.1 dB) and Weldon with split RF drive (≤ 29.6 dB; split gm Id ≈ 5.9 mA) do not beat the shared-RF Weldon [SCH, correlation method].
- VHF mixer: shared-RF Weldon 1 : √2 : 1 on the 50 % LO, no extra LO driver (CMOS + PEX HR3 31.7 dB nominal). On-chip HR3 is a budget number (MC min to be recorded), not a ≥ 40 dB gate.
- D29 amended: VHF 3 × LO (and 5 × LO) rejection to ≥ 60 dB total is carried by the board. The VHF harmonic filter (7th-order elliptic, ≥ 65 dB from 256 MHz, MC) meets it if it sits in the receive path on the antenna side of the T/R switch; module and LinHT to confirm.

## 2026-12-13 — LNA first pass (P3.1)
- First LNA schematic (D30 cell) not accepted: S11 ≈ −1 dB (gate < −10 dB); NF 0.63 / 0.80 dB not consistent with that match and to be re-run on the same realistic bench (board Lg with real Q); IIP3 not converged; Id 4.52 mA at ff / 85 °C over 4.5 mA with fixed bias.
- Next pass: Cex across gate–source to set a practical input Q, real off-chip Lg Q in NF and S11, tracking bias, on-chip gain steps per D30 (no input pad), IIP3 by transient two-tone or QPSS.
- If S11 < −10 dB with NF ≤ 2.5 dB is not reachable in both bands, D30 returns to the owner with an option B (shunt-feedback / common-gate) comparison. P3.2 waits.

## 2026-12-13 — RX-mode digital power; current limit; D7 basis (P3.0d)
- RX-mode VCD power [TOOL]: phase1l 6.196 mA (SRAM 0.094; clock tree 1.60), pll_dig_slow 1.564 mA (clock tree 0.617) at 1.20 V.
- D7 counts the LO, VCO and PLL analogue only (VR_ANA1 / VR_LO); pll_dig_slow is counted in the digital (VR_DIG) row. D7 VHF ≈ 11.2 mA ≤ 11.5 mA; PLL analogue ≈ 0.9 mA ≤ 1.8 mA. Corrects the P2.7.9 basis; no design change.
- Whole-chip RX-mode limit raised from 25 mA [PROP] to ≤ 34 mA typ: fixed share ≈ 19.7 mA [TOOL / SCH / HAND] + RX analogue ≤ 13.5 mA (D26) + ≈ 0.8 mA reserve. Chip NF target ≤ 4 dB unchanged. Board check: LinHT supply to the chip footprint must deliver this.
- Digital clock gating (idle bandcal / clk_cal, lockdet after lock, SPI in steady RX; ≈ 0.2–0.5 mA) deferred to the next digital revision.

## 2026-12-13 — Fixed currents measured (P3.0c)
- Measured fixed RX-mode share: phase1l 3.61–7.33 mA (activity basis open; SRAM power not counted), pll_dig_slow 3.17 mA, LDO Iq 0.23 mA, bandgap / POR + I/O 0.45 mA [TOOL / SCH / HAND]. RX analogue remainder ≈ 2.5–6.2 mA vs a 13.5 mA chain estimate.
- Correction to P2.7.9: the PLL current used the [HAND] 0.1–0.2 mA digital figure. With pll_dig_slow measured at 3.17 mA, the PLL share (≤ 1.8 mA) and D7 VHF (≤ 11.5 mA) are not met. D7 / pll-topology §1 reopened.
- D26 path not chosen until RX-mode SAIF power (incl. SRAM) with a per-block breakdown exists. Options: digital power reduction (clock gating of idle blocks, MMD counters), raise the 25 mA [PROP] limit, lower-current LNA (worse NF), lower ADC order.

## 2026-12-13 — RX budgets (P3.0b)
- Whole-chip RX-mode tally (provisional [HAND]): fixed share ≈ 15.1 mA VHF incl. D7 11.31 mA → RX analogue remainder ≈ 9.9 mA VHF / ≈ 10.8 mA UHF against ≤ 25 mA typ. RX chain estimate 13.5 mA does not fit; D26 stays open until the fixed share is measured.
- phase1l and AFE digital currents from gate-level power analysis; LDO quiescents from their designs. The 25 mA [PROP] limit is reviewed by the owner after that.
- Die tally with bandgap / POR / LDO rows: ≈ 6.24 mm², margin ≈ 7.7 % — provisional working margin. Re-total as each estimate is replaced; compaction or die change mandatory below 5 %. Replaces the 9.5 % trigger.

## 2026-12-13 — RX topology (D25–D31)
- Accepted: D25 (LNA → passive IQ mixer, VHF 8-phase HR / UHF 4-phase 25 % → TIA / AAF → 1-bit CT Σ-Δ at f_ref), D28 (VHF mixer on the lo_vhf_top west face), D29 (on-chip HR3 ≥ 40 dB untrimmed; board VHF preselection ≥ 20 dB at 390–525 MHz to reach ≥ 60 dB), D30 (inductively degenerated cascode NMOS LNA, off-chip per-band match, 0 / −6 / −12 / −24 dB steps), D31 (CT 1-bit Σ-Δ IQ at the reference rate).
- D26 amended: the RX current envelope is set from a whole-chip RX-mode tally (D7, digital back end, AFE digital, LDO quiescents, bandgap / references / POR, I / O) against ≤ 25 mA typ; the RX analogue gets the remainder. Not 13.5 mA until that tally exists.
- D27 amended: the RX area target is ≤ 0.90 mm², as already counted in the p27-floorplan §8 die tally. Bandgap, POR and the remaining LDOs get die-tally rows. At RX placement: die re-total; compaction only if the margin < 9.5 %.
- P3.2 reports HR3 with the as-built VHF LO phase error (incl. MC).

## 2026-12-13 — Phase 2 accepted
- Phase 2 (P2.0–P2.7.9) accepted on reports/phase2-review/p27-result-review.md: synthesizer (VCO, dividers, VR_LO, PLL analog, fast and slow digital) passes all gates post-layout; synth_top unique LVS on KLayout and netgen with the real pll_dig_slow GDS; xschem exports complete.
- Thin margins acknowledged and carried forward: D7 VHF 0.19 mA, wake 1 µs, UHF divider floor 0.1 dB, VHF phase 0.017°, die margin 9.7 % (compaction at < 9.5 % or at RX / TX placement).
- Phases 3–5 unlocked. Phase 3 starts with the RX-chain topology memo.

## 2026-12-13 — P2.7.9 post-layout system checks
- cml_nor_core_vhf and cml_pair_loads_vhf re-proven under the lvsdb arbiter (combined Mdum spice fix); all layout runners on the arbiter [TOOL].
- Duplex PN worst VHF 175 MHz −137.8 dBc/Hz (+1.8 dB); reference / fractional / raw IB spurs −109 / −123 / −84.1 dBc; wake incl. band calibration 128–149 µs ≤ 150 µs; D7 VHF 11.31 / UHF 10.41 mA typ ≤ 11.5 mA; PLL ≈ 1.0 mA ≤ 1.8 mA [PEX-RC lumped + MODEL / SCH].
- Thin margins carried into the gate: D7 VHF 0.19 mA, wake 1 µs, UHF floor 0.1 dB, VHF phase 0.017°, die 9.7 %.
- Synthesizer ready for the Phase 2 gate.

## 2026-12-13 — LVS flow fixes; bandcal re-confirmed
- Bandcal sims used the generator netlist (W = 6 / 12), matching layout; re-run passes (tt / ss / ff counts, MC 100 / 100, q0 swing 1.117 V at ss / 2.2 GHz); incrementer timing unchanged [SCH / TOOL].
- KLayout status is taken from the lvsdb (arbiter). Wrapper false passes found on pll_bandcal_rip (re-proven), cml_nor_core_vhf and cml_pair_loads_vhf (covered by synth_top flat unique LVS; leaf re-prove pending).
- synth_top.spice regenerated by gen_synth_top.py; unique LVS passes both tools; PEX unchanged. Synthesizer layout ready for P2.7.9.

## 2026-12-13 — synth_top unique LVS
- synth_top passes unique LVS on KLayout (21309 devices match, 0 net mismatch) and netgen (21306 = 21306); non-density DRC is SVaricap M1.b only; full PEX written [TOOL].
- Committed pll_bandcal_rip spice was stale (b0 Q W = 3 / 6 vs generator and layout 6 / 12). The bandcal checks of 2026-12-12 to be re-confirmed on the regenerated netlist before P2.7.9.
- The KLayout wrapper reported PASS with lvsdb mismatches: status to be taken from the lvsdb, and earlier wrapper passes re-checked. synth_top.spice to be regenerated by gen_synth_top.py (no hand patches).

## 2026-12-13 — synth_top DRC clean; KLayout prep
- TM1.a / TV1.a fixed (TV1 0.42 µm, TM1 1.70 µm); non-density DRC is SVaricap M1.b only. netgen unique passes (21306 = 21306; 21309 is netgen device combining) [TOOL].
- KLayout dig prep fixed (X → M, n → µm units). The 7-net KLayout residual in rip is closed before the gate (no device-complete acceptance): same device combining / simplification as the rip leaf run, named-net pinning only for symmetric ambiguity.

## 2026-12-13 — synth_top shorts cleared
- gnd | vout | vref came from the nbias / vref M4 escape corridors: nbias moved to pin-x M4, vref to TM1, landing on child M2 only. clr | gate fixed by west-face pin order. All straps on, no device drop; netgen unique passes [GDS / TOOL].
- Unique-LVS gate for synth_top remains KLayout and netgen both. TM1.a / TV1.a on the new routing fixed now (not deferred to fill); M1.b covered by the SVaricap decision.
- Full PEX re-run after KLayout passes and the DRC fixes.

## 2026-12-13 — synth_top escapes and straps (P2.7.8n)
- Escape bisect (straps off): nbias and vref M4 north runs were the `gnd|vout|vref` source — nbias `escape_x=980.59` hit `lo_vhf` M4 spine; vref M4 crossed johnson/supply bars. Fixed: nbias on pin-x M4; vref escape on TM1; land only on child M2 (no Via1 into M1).
- dig→rip: clr rip pin is `(1817.58, 2874.33)` (same west face as gate); old east spine entered rip M2 (`clr|gate|vdd`). Spines stay west of rip; west net uses higher gap Y so corridors do not cross.
- vdd M3 spine north of rip (not y=2870 through rip). Island-face straps: staggered island-north M2 westbound (south of PLL bottom), M3 north on west-of-PLL columns; vref long run on TM1 (M2 crossed dig↔PLL `up`; M3 crossed `div0`).
- With all straps: extract pipes only `gnd|gnd_dig` (substrate equate); layout devices **21309** stable (no strap device drop). netgen unique **PASS**. KLayout compare still FAIL (open). Full Magic PEX wrote `out/pex_synth_top/synth_top.pex.spice`.

## 2026-12-13 — synth_top strap bisect
- Moscap overlay negative test passes (tap removed → LVS fails); documented in spec/p27-layout-notes.md.
- Bisect: a gnd | gnd_dig | vout | vref short exists with straps off; the vdd strap joins it; dig → rip adds clr | gate.
- The gnd | vout | vref short is cleared first in the island (vr_lo area, supply-star spines) by short-path trace, straps off. Parent escapes and straps land on child M2 pins only (no via stacks into child M1).

## 2026-12-13 — moscap bulk LVS deck
- moscap_p / moscap_n have real Cont + M1 bulk taps; pll_lf, vr_lo_cout and pll_analog_top pass DRC, KLayout and netgen without TEXT-63 NW / SUB aliases.
- Project LVS overlay lvs_moscap_metal_bulk.py accepted as standard for moscap cells, on condition that it connects through real tap geometry only (well ∩ tap diffusion ∩ Cont → M1) and a negative test (one tap removed → LVS fails) passes. Overlay kept in the repo and documented in spec/p27-layout-notes.md; Phase 5 sign-off against the foundry deck.
- synth_top device loss (21306 vs 21106) treated as strap shorts; straps bisected group by group.

## 2026-12-13 — moscap_p well taps; island face pins
- moscap_p nwells had no n+ → vdd tap; earlier pll_lf / pll_analog_top LVS passes relied on a text label on the nwell layer (NW TEXT-63). Real vdd taps to be added in the leaf; pll_lf and pll_analog_top re-proven without text aliases.
- All leaves audited for net-naming text on well / substrate layers; each found is replaced by real taps.
- MMD flattening collisions fixed (mmd0_* / mmd1_*). Remaining true nets (vdd, hold, nbias, vref, …) reach the parent through island face-pin escapes; no parent metal over children.

## 2026-12-12 — synth_top LVS equates
- Metal-only gnd ↔ gnd_dig check passes (0 µm²); gnd_dig → gnd substrate equate accepted [GDS / TOOL].
- NW → vdd not accepted as a global alias: each moscap_p nwell must have a real n+ tap on vdd metal and bulk on vdd in the schematic.
- div0 / div_out made one net by schematic naming, not an LVS equate.
- Each of the 14 named fragments is classified before strapping: flattening name collisions are fixed in the LVS reference (instance-path names); only true single nets get parent straps.

## 2026-12-12 — synth_top ground domains
- Dig ↔ PLL re-routed with no parent metal inside pll_dig_slow; dig supplies on VR_DIG / gnd_dig; supply short cleared; devices 21306 = 21306 [GDS / TOOL].
- No deep nwell for pll_dig_slow. gnd and gnd_dig are joined in LVS only through the substrate (real taps), kept as separate metal nets and pins; a metal-only connectivity check must show no gnd ↔ gnd_dig metal path. Dig ↔ VCO guard ring kept.
- Remaining net delta (10785 vs 10800) to be fully explained before unique LVS passes. Density deferred to Phase 5 fill.

## 2026-12-12 — synth_top dig landing and supply
- pll_dig_slow: LibreLane unique LVS passes; flattened into the top LVS reference via IHP stdcell spice. Parent Via1 removed (V1.a cleared).
- Parent metal does not enter the pll_dig_slow footprint; dig ↔ PLL routes land on the dig boundary pins from outside, on each pin's own layer.
- pll_dig_slow VPWR / VGND go to VR_DIG and the digital ground return (spec/analog-digital-interface.md §2), not to island vdd / gnd.
- Top M1.b ×3 covered by the SVaricap decision. The P2.7.8h full PEX is void (LVS not passing); it is re-run after unique LVS passes.

## 2026-12-12 — synth_island LVS deltas cleared
- Fab vs LVS island GDS XOR outside l2n0_em: 0 µm². x_r* merges, en_lodiv / nbias opens fixed; nets 389 = 389, devices 697 = 697; KLayout LVS passes [GDS / TOOL].
- netgen unique LVS remains a gate before top LVS and PEX (no KLayout-only acceptance).
- Island M1.b is covered by the SVaricap M1.b decision only where every hit is inside sg13_hv_svaricap instances.

## 2026-12-12 — synth_island unique LVS; top LVS method
- synth_island unique LVS passes on KLayout and netgen (X-prefix / cap_rfcmim prep; vco_vgn is internal). Island M1.b 3 / 3 inside SVaricap: covered by the SVaricap decision.
- synth_top LVS reference: pll_dig_slow flattened to devices through the IHP standard-cell spice, to match the flat extract.
- Parent V1.a ×4 fixed by removing Via1 from the parent (M2 / M3 only, per p27-layout-notes); not waived.

## 2026-12-12 — synth_island netgen unique (8g)
- Island netgen unique PASS after vco_top-style X-prefix / rfcmim→cap_rfcmim prep. Bare multi-terminal C/R were misread so gnd / vco_vgn looked like device classes; vco_vgn is an internal flat net, not a missing island pin [TOOL].
- All island M1.b markers sit in sv_pair_j / SVaricap$1 (SVaricap class) [GDS/TOOL].

## 2026-12-12 — synth_island LVS: inductor handling
- The ct | tn | tp join was the l2n0_em spiral itself (a geometric flood through the coil), not a parent short. The island LVS uses a pin-only synth_island_lvs.gds for the inductor, as vco_top does; fab GDS is kept for DRC and PEX. The LVS GDS must XOR-match the fab GDS outside the inductor footprint.
- Remaining island deltas (merged x_r* nets, split en_lodiv / nbias, 389 vs 391 nets) are treated as possible layout shorts / opens until shown to be text errors.

## 2026-12-12 — synth_island LVS: pin/net deltas (8f)
- `v_x_r*|x_r*` pipes were misplaced parent stub texts (`v_x_r*` vs sch `x_r*`); renamed only those texts [GDS].
- `en_lodiv$1` / `nbias$1` were real opens (VHF↔UHF). Fixed with parent M2 west of LO cell left edges; nbias crosses the en spine on M3 because UHF/VHF pin order swaps [GDS]. Corridor must not use pin_x−8 (that landed on the LO M2 apron and shorted en|nb).
- After 8f: XOR outside l2n0_em PASS; KLayout+SUB-alias PASS; nets 389=389; netgen still fails pin matching (prove-prep / naming — not the closed deltas).

## 2026-12-12 — synth_island LVS short
- 50 ps clock uncertainty accepted: post-route STA with propagated f2 clock, skew counted separately; jitter only [TOOL].
- PLL east-escape M2.b fixed; supply star joined into the island on TM2; flat device LVS reference (714 devices) in place. Die margin 9.7 %.
- Island unique LVS fails on a real parent short ct | tn | tp (tank nodes and centre tap joined); to be located geometrically and fixed before top LVS and PEX.

## 2026-12-12 — synth_top LVS method; die floor
- pll_dig_slow ss STA closed (WNS 0, WS +0.154 ns). Clock uncertainty 250 → 50 ps is legitimate: post-CTS/post-route STA with `set_propagated_clock` on f2; path reports expand the clock tree; unpropagated empty; skew metric separate — 50 ps is jitter-only.
- Unique LVS reference: leaf spices flattened to devices (as for vco_top); standard cells kept as cells. No black-boxing of analog children.
- PLL east-face escape M2.b fixed in place.
- Die margin 9.7 % accepted. Compaction when margin < 9.5 % or when RX / TX blocks are placed, whichever comes first.

## 2026-12-12 — PLL fast digital cells
- MMD program / swallow counters stay in standard cells (setup +0.187 ns at ss / 125 °C, 550 MHz) [TOOL]. pll_mmd23 (TSPC 2/3,
  0.01832 mm² each) accepted: divides to 2.9 GHz at ss, MC 100 / 100, start-up correct [SCH / TOOL]. Slow LibreLane core
  0.0532 mm²; die ≈ 6.043 mm², ≈ 10.6 % margin on 2.6 × 2.6 mm (provisional).
- Band-calibration counter: one more ripple bit in the custom prefix (÷8), so the synchronous incrementer runs at ≈ 275 MHz in
  standard cells; first ripple stage sized like pll_mmd23 so every edge is counted at ss / 2.2 GHz (exact count, MC N = 100);
  D20 landing re-checked with the real count quantization.

## 2026-12-12 — Bandcal counter fixed; package pad allows 2.6 mm die
- pll_bandcal_rip: first ripple stage sized like pll_mmd23; third ripple bit added (÷8). Exact counts at tt/ss/ff to 2.2 GHz;
  MC 100/100 at ss/2.2 GHz; layout prove PASS; area 0.11307 mm² [SCH/GDS/TOOL]. bandcal_hi @ 275 MHz STA PASS
  (setup +1.173 ns, hold +0.296 ns). D20 landing with ±1 count quantization PASS inside P2.7.2c windows [MODEL].
  Die ≈ 6.087 mm², margin ≈ 10.0 % on 2.6 × 2.6 [GDS/HAND].
- SX1255 MLPQ-W 5×5 / 32-lead datasheet: exposed pad D1/E1 = 3.00 mm min / 3.10 nom / 3.20 max [DS]
  (Semtech SX1255 Rev 3.0/3.1 §7.1). A 2.6 × 2.6 mm die fits on that pad with ≥ 0.2 mm clearance per side at the
  minimum pad. Assembly-house die-attach confirm still recommended; die target 2.6 × 2.6 mm is no longer blocked by
  the package outline drawing.

## 2026-12-12 — Die size final; band-calibration counter
- Die 2.6 × 2.6 mm final: SX1255 MLPQ-W exposed pad 3.00 / 3.10 / 3.20 mm [DS] takes the 2.6 mm die with ≥ 0.2 mm clearance at
  the minimum pad. Assembly-house die-attach confirmation optional.
- pll_bandcal_rip with ÷8 prefix and first stage sized like pll_mmd23 accepted (0.11307 mm²; exact counts tt / ss / ff to
  2.2 GHz; MC 100 / 100 at ss / 2.2 GHz); synchronous incrementer at 275 MHz: setup +1.173 ns, hold +0.296 ns; D20 landing
  passes with ±1 count quantization [SCH / TOOL / MODEL].
- Die ≈ 6.087 mm², margin ≈ 10.0 %: every block growth from here gets a die re-total.

## 2026-12-12 — LO route EM; VCO tank feed
- Buffer → CML divider clock routes 5–15 µm [GDS]; CML swing ≥ 0.5 V / side at 4.20 GHz, ss, passes with EM loading. VHF LO stubs 135.96 µm already in PEX.
- Tank feed tp / tn as drawn (≈ 3.3–3.4 mm, ≈ 400 fF / side [EM sample + HAND]) rejected: ≈ 550 MHz top-band shift vs 102 MHz trimmed margin; cannot be absorbed by cfix.
- Tank feed to be shortened by floorplan (UHF-around-VHF path or closer placement; ≤ ≈ 700 µm / side budget), then re-extracted, cfix re-trimmed and VCO PSS re-run before the band margin is treated as real.

## 2026-12-12 — VCO tank feed shortened; cfix re-trim
- Tank feed tp / tn redrawn on TM1 at 676.61 µm / side (VHF divider R180 east of VCO, UHF south of VHF); Ceq ≈ 72–74 fF / side, Magic and Palace agree [EM / PEX-RC].
- cfix trimmed 14.5 → 13.0 µm (157.7 → 126.8 fF): band margin top 100.9 MHz, bottom 98.8 MHz; VCO PN ss / 85 °C −118.2 dBc/Hz @ 1 MHz (gate ≤ −116) [SCH / EM].
- Die ≈ 6.087 mm², margin ≈ 10.0 % unchanged.

## 2026-12-12 — Floorplan clean-up after tank-feed shorten
- cfix 13.0 µm / 126.8 fF written to range.json and vco_core.sch. vr_lo placed at (200.000, 713.100), no VCO overlap. Supply star re-placed; DRC, KLayout LVS, netgen and IR (Vmin 1.219 V) pass [GDS / TOOL].
- VHF LO wrap (3934 µm / phase, ≈ 590 fF / phase [HAND]) not accepted: est. ≈ 1.2 mA extra against ≈ 0.67 mA D7 headroom and the 0.017° VHF phase margin. Shortest VHF LO path that keeps the 676.61 µm tank feed to be found (orientation / mirror or mixer-edge placement), then PEX'd.

## 2026-12-12 — synth_top flat DRC; dig GDS; die margin
- Flat DRC found a real PLL ↔ VHF overlap; PLL moved to (200.000, 2156.330). Remaining non-density errors: SVaricap M1.b ×2 only. CP → L2n0 538.64 µm. Coupling re-check passes (worst raw −84.1 dBc).
- Real LibreLane pll_dig_slow GDS placed. Die margin 9.8 % accepted; no compaction now — the next block growth triggers a compaction pass.
- Before unique LVS: ss setup STA closed on pll_dig_slow (GDS re-streamed if changed); dig ↔ PLL parent routing drawn; synth_island schematic written from design intent, layout fixed where they differ.

## 2026-12-12 — Synthesizer top assembly (partial)
- synth_top assembled: PLL origin (200.000, 1862.460) in synth_island; TM1.a fixed; CP → L2n0 251.53 µm; die ≈ 6.087 mm², margin ≈ 10.0 % [GDS].
- Assembled coupling re-check passes: raw −83.2 dBc, Σ-Δ −123 / −126 dBc, after loop at RF −143 / −163 dBc.
- Not yet closed: flat DRC (hierarchical-only Cnt.b / M1.b on lo_johnson_vhf, pll_bias), synth_top schematic + unique LVS, full flattened PEX, real pll_dig_slow GDS. P2.7.9 waits for these.
- Density deferred to the Phase 5 fill step (not waived). SVaricap M1.b as recorded.

## 2026-12-12 — Integer-boundary coupling; SVaricap M1.b
- P2.7.7 passes: worst raw coupling at VCO −83.2 dBc (gate ≤ −35 / −15) [HAND]; LO → tank feed ≤ −100.5 dBc [PEX-RC]; Σ-Δ fractional spurs on hit channels −123.0 / −126.0 dBc (≤ −95) [MODEL]; coupling after loop at RF −143 / −163 dBc. Hit channels: VHF 144.0125 / 144.0250; UHF 431.750 / 431.875 / 432.125 / 432.250 / 436.250 MHz.
- CP → L2n0 spacing 250.1 µm (rule ≥ 250 µm) is a keep-out for assembly.
- SVaricap M1.b accepted as a PDK pcell issue (drawing vs filler inside sg13_hv_svaricap, not project routing) [DS / GDS]; tape-out close-out in Phase 5 by PDK fix or foundry waiver.
- Coupling to be re-checked on the P2.7.8 assembled extraction (substrate and UP/DN ↔ V_tune).

## 2026-12-12 — LO clean-up; vco_top LVS
- VHF LO stubs redrawn on M2, 2.00 µm equal-L, 0.209 fF / phase [PEX-RC]; no parent M1, assembly guard passes.
- vco_top unique LVS passes (144 = 144): a core-gnd M3 line through bank_cell_b2 shorted bank_a2 to gnd after the 13.0 µm MIM repack; the column moved to x = −216.3 [GDS / TOOL].
- sch/out/range.json cfix 126.8 fF. The SVaricap M1.b waiver is pending the owner's review of its basis.

## 2026-12-12 — VHF LO path; mixer edge
- VHF divider stays R180 with the 676.61 µm tank feed. VHF mixer abuts the west / north face of the VHF divider; RF-south rejected (would need a tank-feed redraw).
- VHF LO stubs 2.00 µm, 0.251 fF / phase [PEX-RC]; VHF phase 0.983° ≤ 1°, D7 VHF 10.83 mA ≤ 11.5 mA [SCH / PEX-RC].
- RX / TX floorplan to route VHF mixer RF / IF from the west-face position.

## 2026-10-17 — Phase 0 review

Approved:

- Container `hpretl/iic-osic-tools:2026.10`.
- PDK commit `a49358cc0b20635fcb53c0940505e3563763fc7a`, the commit named in that image. It contains the RF MOSFET LVS change (pull request 1246, merge `f7bca326`) and is 26 hours before `dev` `89d42ee`. `89d42ee` is not pinned. The two commits have diverged: 43 commits are only on `dev`, and 48 commits are only in the image, mostly the `sg13g2_stdcell_hv` library.
- KLayout DRC flag `--minimum_drc`.
- EM workflows `gds2palace` `v0.8.2` (`ed063dc9`) and `gds2openEMS` `v0.5.0` (`99d8bd18`). Stack-up XML is taken from the pinned PDK commit.
- CACE `fossi-foundation/cace` 2.13.0.
- cocotb 2.1.0 from the image. No project venv.
- Rejections: `efabless/cace`, `AliSahafi/Analog_OpenSource_ihp`, QUCS-COPEN.
- ngspice 47 experimental PSS is allowed. Phase-noise results stay lower confidence.
- Supply assumption replaced by regulated host rails, with buck ripple and spur tolerance required. See `spec/baseline-decisions.md`.
- PLL references 32 MHz and 36 MHz. Spur map: `spec/integer-boundary-spurs.md`.
- I2S slot width 16 or 32 bits, MSB-justified, 16-bit baseline.
- LinHT facts stay provisional. USB-A part numbers wait.

Recorded after those approvals, not a new topology decision: `SG13_Octagon_L2n0` L and Q at 2.4 GHz and 3.5 GHz are in `reports/phase0-review/em-l2n0.md`. That file is a regression baseline. It is not a pass or fail against a specification.

Not approved at that point: any analog topology, and any push.

## 2026-10-17 — Phase 0 EM review

Approved:

- Stay on PDK `a49358cc`. Do not follow `dev`. Reconsider the PDK pin only at a phase review gate.
- The image commit does contain the RF MOSFET LVS change. `rfmos_extraction.lvs` extracts `rfnmos`. `rfmos_model_mapping.lvs` is not in the image.
- Both EM solvers use the pinned-PDK openEMS stack-up `SG13G2_200um.xml`, sha256 `5d452943`. The Palace workflow XML in the same commit is a different stack and is not used. Hashes are in `reports/phase0-review/em-l2n0.md`.
- Matched mesh, shared port de-embedding, and a comparison to a compact model or IHP measured data are required before Phase 2. They are not a Phase 1 blocker. No compact model and no `L2n0` measured file were found in this PDK commit.
- Provisional tank Q is the openEMS value: 11.8 at 2.4 GHz and 14.9 at 3.5 GHz. See `spec/provisional-tank-q.md`.
- Phase 1 digital back end may start. Analog topology is still not approved.

## 2026-10-17 — Phase 1 review, not approved

The first Phase 1 submission was not approved. The resubmission is on `phase1/digital` and is waiting for review. It is not an approval and it is not a topology decision.

Recorded in `reports/phase1-review/summary.md`:

- SPI frame approved. Register map frozen at this gate, addresses `0x00` through `0x13`.
- I2S master by default, and the b14/b15 direction change, approved as a proposal. 16-bit slots at 500 kHz are the repeater recommendation. The 36 MHz three-clock BCLK cells miss the i.MX93 S12 pulse-width window. The K3 datasheet publishes no slave pulse-width limit.
- Proposed signoff junction temperature is 100 °C. The PDK liberty has no 85 °C or 100 °C corner. The 125 °C slow corner is reported from the post-CTS database.
- The 45 dB alias limit stays provisional pending Phase 3 modulator co-design.
- LinHT IQ stays provisional.
- Placed area is above the 0.25 mm² target. See the review for the measured core and cell area.
- The matched-mesh inductor study may run in parallel. It has not been started. Phase 2 has not been started and still needs approval.


## 2026-10-18 — Hold clock uncertainty
Setup uncertainty stays at CLOCK_UNCERTAINTY_CONSTRAINT (0.25 ns). Hold uncertainty is 0.05 ns
(`set_clock_uncertainty -hold 0.05`), because clocks are propagated after CTS and the
TCXO/VCTCXO reference jitter is in the picosecond range. The previous 0.25 ns on hold, plus
the 0.1 ns resizer margin and 5 % derate, drove 6,449 hold buffers.

## 2026-10-18 — SPI mode 0 and power-up reset
MISO changes on the SCLK falling edge; the host samples on the rising edge (mode 0).
Previously MISO changed on the rising edge, which would have shifted every read by one
bit on a real host. Board requirement: rst_n must be held low at power-up until the
supplies and the reference clock are stable (asynchronous reset, level-sensitive).

## 2026-10-18 — CACE version and maximum IQ rate
CACE: use 2.11.0, the version in hpretl/iic-osic-tools:2026.10 (manifest updated).
Maximum RFIC IQ sample rate: 500 kHz (25/50/100/200/500 kHz). README updated from 1 MHz /
32 MHz BCLK to 500 kHz / about 16 MHz BCLK. Matches the LinHT 500 kHz target, keeps BCLK
within the i.MX93 SAI slave limits, and keeps the Sigma-Delta oversampling ratio at 64/72.

## 2026-10-18 — I2S format: Philips (standard I2S)
Master and slave use Philips I2S: LRCLK low = left (I), high = right (Q), changing one bit
before each MSB; data and LRCLK change on the BCLK falling edge, sampled on the rising edge.
Previously data changed on the rising edge (the host's sampling edge) in both modes.
Reset: clk domain released through a 2-flop synchroniser; SCLK must stay idle >= 1 us after rst_n rises.
Test note: logic on gated clocks updates after clk's rising edge in RTL simulation, so
testbenches drive inputs on clk's falling edge.

## 2026-10-18 — Continuous I2S BCLK
BCLK runs without gaps at every rate: frame = 2 * slot * bit_cell reference clocks.
36 MHz / 500 kHz enabled (BCLK 18 MHz: over the 16 MHz repeater-backplane cap, which applies
to the 32 MHz repeater modules, but within the i.MX93 SAI slave limits for LinHT).
36 MHz / 200 kHz: no 50 % split exists (180 = 2*18*5); 40/60 duty, exactly on the i.MX93 limit.
Accepted and documented; LinHT should prefer 100 kHz or 500 kHz.

## 2026-10-18 — Frequency coverage 130–175 MHz + 400–480 MHz; duplexer confirmed

- **Decision:** the RFIC tunes 130–175 MHz and 400–480 MHz, covering amateur bands, land mobile and PMR446. This replaces the amateur-only baseline (README 11.1).
- **Owner input:** repeater sites share one antenna between RX and TX through a duplexer on 2 m and on 70 cm.
- **Norwegian offsets:** 600 kHz (2 m) and 2 MHz (70 cm), taken from the repeater list.
- **Limits:** derived in `spec/derived-limits.md` and replace the provisional ones.
- **Consequences, Phase 3 analog:**
  - harmonic-reject VHF mixer and/or preselector;
  - LO plan with a VCO at 3.12–4.20 GHz, ÷8 for UHF and ÷24 for VHF (as `band_sel` in the RTL);
  - analog anti-alias of ≥ 40 dB at ±8/9 MHz and ≥ 70 dB at ±32/36 MHz;
  - selectable TX reconstruction filter.
- **Consequences, system:**
  - the host picks the 32 or 36 MHz clock per channel by the harmonic table;
  - 500 kHz TX is for simplex use only.
- **Digital backend:** unchanged.

## 2026-10-18 — Area: calibration moved to the host, target ≤ 0.34 mm²

- **Metric.** Real cell area = `design__instance__area__stdcell` + `design__instance__area__macros` (no filler). Phase1i: 0.434 mm². The earlier 0.708 mm² figure included 0.274 mm² of filler cells. Checked by `tools/check_area.py` (limit 340 000 µm²).
- **Decision (a).** DC and IQ correction for RX and TX are done by the host software. The digital chain is linear, so host-side correction is equivalent. Removed: `iq_cal`, `dc_offset`, the TX calibration stage, and registers 0x04–0x07 and 0x0D–0x12 (now reserved, read 0). `BLOCK_PD[2:1]` and `CLK_GATE[2]` are reserved. `CHIP_ID` 0x11 → 0x12. All other addresses keep their numbers.
- **Other reductions.** `sample_fifo` depth 8 → 4. TX integrators and the shared `cic4` adders 40 → 28 bits (maximum value 32767 × 720 < 2²⁵). One RAM address generator in `fir_seq` (bit-identical: 0 mismatches over 120 000 random cycles against the old module). `relock_cnt` sized from `RELOCK_CYCLES`.
- **Not done.** 0.30 mm² is not reachable without removing functions. CIC1 narrowing (bypass path uses 16-bit input) and reserved-bit trimming were judged not worth the risk.
- **Tests.** `phase_cross_term` and `dc_retained_across_sleep` removed with the blocks they tested. `filter_response_limits` now also checks the duplex-offset (≥ 100 dB) and on-channel (≥ 65 dB) alias limits; `tx_image_and_noise` checks the bitstream noise at 600 kHz and 2 MHz against `spec/derived-limits.md`.

## 2026-10-19 — Timing-driven placement and post-route setup repair

- Phase1j missed setup by 0.050 ns (slow corner, 4 endpoints: SRAM `A_DOUT` → half-band MAC). The same path had +0.80 ns in phase1i; the difference is placement and routing, not the RTL. Everything else in phase1j passed (LVS, DRC, antenna, max-cap 0; gate-level 5/5; Magic 7 818, all inside the SRAM).
- Setup was never repaired with real routing loads (`RUN_POST_GRT_RESIZER_TIMING` false, `PL_TIMING_DRIVEN` false). Both are now on, with a 0.1 ns setup margin and a 0.1 ns post-route hold margin (keeps the 0.08 ns hold guard).

## 2026-10-19 — RF front end: SX1255-compatible drop-in, repeater RX default, phase-noise tool

- **Option P:** the RFIC is pin-compatible with the SX1255 (MLPQ-W 5 × 5 mm, 32 leads), so the LinHT can take it without a respin for UHF. The SPI frame is already identical (mode 0, write bit + 7-bit address + data). IQ uses the SX1255 "mode B2" I2S pins. Not register-compatible: the host driver changes.
- **LinHT Rev C facts (schematic, 2026-07-14):** 32 MHz TCXO; the 2× PE4312 attenuators are in the RX path, TX power is set inside the transceiver; the SX1255 TX output is used single-ended. IQ is 500 kSa/s, 16-bit I/Q as left/right audio (M17 project).
- **Reset:** the SX1255 RESET pin is active-high and floats in normal operation. The RFIC needs an internal pull-down and an on-chip power-on reset.
- **Repeater RX front end:** the 2× PE4312 attenuators are the default (system NF ≈ 8 dB); an external LNA is a module-designer option (≈ 5 dB). Limits re-derived in `spec/derived-limits.md` §8.
- **TX output:** −5 dBm nominal into the existing GRF5604 match; ≥ 30 dB analogue gain control after the reconstruction filter (digital scaling would break the duplex-noise budget).
- **Phase noise:** VACASK `pnoise` validated (`analog/pn-validation/`); use `pss_minpts` ≥ 8000 for close-in offsets.
- Requirements: `spec/rf-frontend.md` (draft for human review).

## 2026-10-19 — Interface pins, duplex module, five slots, VHF filter, 100 W parts
- **`ref_36`:** strap on SX1255 pin 11 (CLK_IN), sampled while RESET is active, internal pull-down: open = 32 MHz (LinHT unchanged), high = 36 MHz. Readable in a status bit. Changing it needs a reset, consistent with the static false path.
- **Backplane c2 (PTT) → RFIC DIO3:** hardware PTT gate with pull-down, ignored unless `ptt_pin_en` is set (default: SPI-only TX, as the SX1255 and the LinHT). **Backplane c1 (IRQ) ← RFIC DIO1:** active-low IRQ, enabled by register; open-drain buffer on the module. RTL change together with the other Option P pin-map changes (Phase 5).
- **LinHT I2S format confirmed** (read-only, `meta-linht-hardware` `sbc-mcm-imx93.dtsi`): `format = "i2s"`, SX1255 is bit-clock and frame master on both links. Matches the chip default.
- **Same-band repeater = one duplex module in one slot:** two RFICs, shared reference; RX RFIC is I2S master, TX RFIC is slave on the same port; TX RFIC chip select on b5 (SWR ADC then I²C); two front-panel ports to the cavity duplexer; no T/R switch. EEPROM types 0x0005 (2 m duplex), 0x0006 (70 cm duplex).
- **Five slots, A–E** (README is canonical): `iq_E` / `tx_E` and `module_id` 4 added in `zeromq-messages.md`, `ht-module-daemon.md` and `RF-modules.md`.
- **VHF harmonic filter covers 130–175 MHz (owner decision):** 7th-order elliptic-type ladder with traps at about 263 / 309 / 511 MHz, ≥ 70 dB from 256 MHz; values and part stress in `docs/rf-switches-and-filters.md`; check with `tools/vhf_lpf_check.py`.
- **100 W parts:** MACOM MSW2040-204 (symmetrical) for band switching, MSW2050-205 (asymmetrical) for T/R; 125 V reverse bias needed at VHF; orderable, quote needed. ATC 100B: 3 W dissipation limit; two in parallel (or 100C/100E) at the 100 W shunt positions until the ESR chart is read.

## 2026-10-19 — Pin-map RTL (block level)
- `ref_36` is latched while the reset synchroniser is in reset (pin-11 strap); `INFO[0]` reads it back.
- `CTRL[3]` (was reserved) enables the hardware PTT gate: in TX mode the core holds standby unless `ptt_pin` (DIO3) is high. Default off.
- `IRQ_EN` (0x14) masks FIFO overflow, FIFO underflow, clk_error and PLL-not-locked onto `irq_n` (DIO1), a registered active-low level. New input `pll_lock` from the analogue PLL.
- `INFO` (0x15, read only): latched `ref_36`, synchronised `ptt_pin` and `pll_lock`.
- CHIP_ID 0x12 → 0x13. New ports: `ptt_pin`, `pll_lock` (in), `irq_n` (out); SDC false paths added for them.
- Chip-top items unchanged in this block: active-high RESET with pull-down and power-on reset, I2S word select on DIO2, `clk_req` on DIO0.
- Tests: RTL suite 14/14 on Icarus (new `pinmap_ref36_ptt_irq`, also in the gate-level list); `master_frame_lengths` now resets after changing `ref_36`. `verilator -Wall` clean. Needs a new layout run (`phase1l`).

## 2026-10-19 — PLL spur limits; 100B capacitors at 100 W
- Spur limits in `spec/derived-limits.md` §9: duplex offset ≤ −95 dBc (25 W) / −88 dBc (5 W) for RX LO and TX; TX elsewhere −67 dBc design target (regulatory −57 dBc); RX elsewhere −84 dBc and adjacent channels −65 dBc as proposals to confirm against the applicable standard.
- Integer-boundary spurs on the duplex offset (**corrected the same day**: the first count divided the spur offset by N; division keeps the offset and only lowers the level). With both references: 2 of 161 2 m channels (144.0125, 144.025 MHz) and 5 of 801 70 cm channels (431.750, 431.875, 432.125, 432.250, 436.250 MHz). Whether the PLL meets the limit there is decided by the Phase 2 model (`spec/phase2-plan.md` P2.2).
- ATC 100B ESR read from the datasheet chart: two 100B in parallel at C3 and C5 of the VHF filter at 100 W; single parts elsewhere and at 5–20 W.

## 2026-10-19 — phase1l signed off; Phase 2 plan drafted
- `phase1l` (pin-map RTL): sign-off pass — setup +3.99 ns, hold +0.089 ns (guard 0.08), LVS match, antenna 0, KLayout DRC 0, Magic DRC 7 815 (unchanged, inside the SRAM, waived), real area 339 617 µm² of 340 000. Gate level 6/6. The digital back end has no area left.
- `spec/phase2-plan.md`: LO budgets (VCO ≤ −116 / −115 dBc/Hz at 1 MHz), loop proposal (100–150 kHz, MASH 1-1-1, fPFD = reference), steps P2.0–P2.7, decisions D1–D7 for the owner.

## 2026-10-19 — Phase 2 owner decisions D1–D7; P2.2 model
Accepted as proposed in `spec/phase2-plan.md` §5:
- D1 VCO core: NMOS cross-coupled (the validated case), SiGe HBT version as comparison.
- D2 one wide-range VCO with a 5–6-bit capacitor bank.
- D3 the Σ-Δ modulator goes in a separate small digital PLL block; the back end stays at 0.34 mm².
- D4 VHF LO: 8 phases (÷3, then 8-phase ÷8) for the harmonic-reject mixer.
- D5 loop bandwidth 100–150 kHz.
- D6 the integer-boundary channels must meet the spur limit in the PLL; host avoidance only if the model shows it cannot.
- D7 LO current ≤ 10 mA of the 25 mA RX budget.

P2.2 linear model (`analog/pll-model/`, all inputs `[PROP]`): passes at 150 kHz (lock 125 µs; 100 kHz needs 187 µs, so 150 kHz is chosen within D5). Duplex-offset phase noise −137.2 dBc/Hz (VHF) and −139.4 (UHF); the VCO term dominates and L(1 MHz) must stay ≤ −115 dBc/Hz. Boundary spurs on the hit channels pass if the raw spur is ≤ −35 dBc (VHF) / −20 dBc (UHF), so D6 holds on this model. Loop filter ≈ 400 pF.
- `phase1l`: IHP full KLayout DRC (maximum rule set, antenna, no density) 0 violations (2026-10-19). Phase 1 is complete pending the human review gate.

## 2026-10-19 — Analogue–digital interface (draft)
- `spec/analog-digital-interface.md`: the signed-off back end keeps its converter, `band_sel` and `pll_lock` interface; the analogue enables, RX/TX gain words, filter selects, PLL frequency word, frac-N Σ-Δ and VCO band calibration go in a new AFE/LO control block (D3) on the same SPI bus at 0x20–0x3F, MISO ORed at chip top.
- Proposed small back-end change for the next layout run: expose `rx_on` / `tx_on` so the enable sequencer follows the effective mode (PTT gate, duty cycling).

## 2026-10-19 — P2.0 stage 1 (EM tank Q)
- Palace (surface conductors) converged at 2 µm: L 1.672 nH, Q 19.70 at 3.65 GHz. openEMS not converged (Q 14.60 → 15.26 from 2 to 1 µm; extrapolated 15.5–15.9).
- The upstream L6n2 measured-vs-simulated data (gds2palace v0.8.2) shows this Palace setup (surface conductors, merged vias without fill-factor correction) reading Q 24 % high at 3.5 GHz; scaled, L2n0 Q ≈ 15.6–15.9, matching openEMS. Provisional design Q 14.9 kept until stage 2 (filled metals + via correction, openEMS 0.7 µm).

## 2026-10-20 — P2.0 EM result accepted (tank Q)
- Design tank Q and L of SG13_Octagon_L2n0 from P2.0 stage 2 (`reports/phase2-review/p20-stage2.md`): Palace, filled metals + via fill-factor correction, 1 µm (converged), de-embedded. Q 14.2 / 15.3 / 15.5 / 16.9 at 3.12 / 3.5 / 3.65 / 4.2 GHz; L 1.69 nH. Replaces the provisional 14.9 (`spec/provisional-tank-q.md`).
- openEMS 0.7 µm agrees within 1.6 % in Q; L differs by a constant 3 %, carried as ±3 % L uncertainty for VCO tuning (P2.3).
- Stage 3 not run (not needed for the decision). The flicker-region pnoise check remains open in P2.0.

## 2026-10-20 — VCO topology (P2.3), D8–D10
Accepted as proposed in `spec/vco-topology.md` §5, after a comparison with common industry practice:
- D8 capacitor bank 7 bits instead of D2's 5–6: KVCO 14–47 MHz/V instead of 29–94; at 94 MHz/V the loop-filter resistor noise failed the VHF duplex limit (P2.2 rerun: −135.3 against −136 dBc/Hz) unless the loop filter grew to about 950 pF. `VCO_BAND` becomes [6:0].
- D9 VCO tail: NMOS current source, RC-filtered bias (pole ≤ 10 kHz), tail capacitor 5–10 pF; class-C biasing evaluated as a variant in P2.3. New register `VCO_BIAS` (0x2C) for the tail-current DAC.
- D10 dedicated LDO for the VCO, voltage set by the LV device limits (about 1.0–1.2 V).
- Core as D1 (NMOS cross-coupled, HBT comparison); varactor `sg13_hv_svaricap`; CML buffer before the dividers. Next: device checks (`spec/vco-topology.md` §6).

## 2026-10-20 — VCO step 1 results; D11 varactor bias
- Step 1 device checks (`spec/vco-topology.md` §8): 1.5 V differential swing at a 1.1 V centre tap (LV oxide limit with 10 % margin); bank cell about 100 µm of switch per 60 fF with 200 kΩ bias resistors (bank keeps 0.89–0.97 of tank Q, +226 fF budget margin); tail LV NMOS ≥ 160/4 µm; L2n0 lumped model within 0.71 %.
- D11: **AC-coupled varactor** (option A): `sg13_hv_svaricap` behind coupling MIMs of about 5×, gates biased through ≥ 200 kΩ, so the steep part of the C–V curve falls in the 1.2 V charge-pump range. Option B (charge pump and loop filter on the 2.7–3.6 V supply) not chosen: about twice the loop-filter area.

## 2026-10-20 — P2.3 VCO result review
- Accepted: about 5 % more switched capacitance in the bank (`spec/vco-topology.md` §9, point 2), so the bottom edge keeps margin below 3.12 GHz at the MIM best-case corner with the ± 3 % inductance uncertainty. Step 2 sizing target 955 → 1003 fF; steps 2–3 to be rerun.
- Not chosen at this review: the 4 mA cap on the tail current (the bottom bands keep 5 mA; the LO current budget D7 is checked again with the dividers in P2.4) and an amplitude calibration. The remaining items of §9 (supply pushing, real buffer and divider load, HBT comparison, tapped-inductor EM) stay open.
- Rerun after the review (2026-10-20): range 2.90–4.41 GHz; bottom edge at the MIM best-case corner 3.036–3.047 GHz (73–84 MHz margin); phase noise unchanged within 1 dB, worst margin +3.6 dB (4.20 GHz, slow corner, 85 °C). P2.3 schematic phase closed; open points in `spec/vco-topology.md` §9.

## 2026-10-20 — P2.4 divider topology, D12–D14
- Topology as proposed in `spec/lo-divider-topology.md`: CML buffer after the VCO; UHF CML ÷2 then a Johnson ÷4 (quadrature); VHF CML ÷3 then a Johnson ÷8 (8 phases, D4); one chain powered per band.
- D12: the LO current budget stays ≤ 10 mA (D7); the **VCO tail current is capped at 4 mA** (this reverses the P2.3 review, where the cap was not chosen). Bottom-band phase noise about 2 dB worse, expected margin still about 6 dB; VCO step 3 to be rerun.
- D13: UHF LO as **four phases at 25 % duty**.
- D14: flip-flops after the first stage in **CMOS TSPC**; CML only if step 1 shows less than 1.3× speed margin at the slow corner, 1.08 V, 125 °C.

## 2026-10-20 — P2.4 step 2: divider start-up, D15
- Finding: with the dividers on while the VCO starts up, the CML ÷3 free-runs and at the slow corner stays there (VHF 4.20 GHz failed in the full chain; stand-alone `div3s` fails at 4.41 GHz with any clock ramp, also with 0.6–0.75 V final swing). Clock shape, duty cycle, load and latch current were ruled out (`div3x`).
- D15: **sequenced divider enable** — the AFE sequencer raises `en_lodiv` about 1 µs after `en_vco` and pulses it low again after a band change or a failed PLL lock; both chains. With the divider enabled after start-up the VHF slow 4.20 GHz case divides correctly (8 phases, errors ≤ 0.12°). Circuit-level removal of the free-running state was not chosen.

## 2026-10-20 — VCO rerun with the 4 mA cap; P2.4 step 2 done
- VCO step 3 rerun with D12 (`analog/vco/step3/out/summary_4ma.txt`): range and corners unchanged (2.90–4.44 GHz typical, bottom edge 3.040–3.050 GHz at the MIM best case); bottom-band phase noise 0.3–0.7 dB worse than with 5 mA, worst margin still +3.6 dB (4.20 GHz, slow, 85 °C).
- P2.4 step 2: all 8 cases (UHF / VHF, typical / slow, two frequencies) divide correctly with D15; phase errors ≤ 0.46° (UHF), ≤ 0.12° (VHF); UHF retiming output PMOS 2× for the 25 % duty (22.6–25.0 % at slow); LO current about 9.7–10.1 mA at VHF worst case, at the D7 limit.

## 2026-10-21 — P2.4 step 3: circuit fixes from corners and Monte Carlo
- VHF ÷3 could lock into a low-swing ÷2 mode (ff 125 °C; slow corner with mismatch). Fixed by a 1.5× regenerative pair and 0.5 V CML swing (reference tracking the swing); more latch current did not help.
- UHF counter failures traced to the CML-to-CMOS converter's duty (23–37 % at 1.92 GHz, slow); converter rebuilt as AC-coupled self-biased inverters (duty 47–52 %, slightly less current).
- Buffer middle stage AC-coupled and self-biased (bottom-band margin at 125 °C).
- Result: all corners divide (the ss −40 °C bottom-band case needs 0.33 V tank swing per side, the VCO gives about 0.43 V); 100/100 Monte Carlo samples; UHF raw image rejection 35.4–39.5 dB at 3σ; VHF phase σ ≤ 0.28°. LO total ≈ 9.65 mA typical, ≈ 10.3 mA at ff 1.32 V — for the result review. Noise floor still open.

## 2026-10-21 — D7 reading (LO current)
- Accepted (owner): D7 (LO ≤ 10 mA) is a **typical** figure, like the RX budget it is part of (≤ 25 mA against the SX1255's 18 mA typ, `spec/rf-frontend.md` §6). The LO meets it at typical (≈ 9.65 mA, VHF 4.20 GHz). The ±10 % supply corners are robustness checks; the LO runs from the on-chip regulator `VR_ANA1`, so the 1.32 V figure (≈ 10.3 mA) is recorded as a maximum, not held against D7. The margin depends on the PLL's hand estimate (1.5 mA) and is checked again with the real PLL in P2.5; above about 1.8 mA the LO buffer or converter has to give back current.

## 2026-10-21 — P2.4 step 3: noise floor
- Driven pss/pnoise on the divider edge path gave flat, corner-inverted results (−107 to −130 dBc/Hz) at both a floating and a driven node: method not usable for dynamic CMOS logic. Hand estimate used: σ ≈ 0.1 ps → ≈ −157 dBc/Hz (UHF, 480 MHz) and ≈ −161 dBc/Hz (VHF, 175 MHz) at the LO output, target ≤ −150. Simulation of the floor moves to P2.6.

## 2026-10-21 — P2.4 accepted; P2.5 topology proposed
- P2.4 (LO dividers and phase generation) accepted by the owner as in `spec/lo-divider-topology.md` §9. Carried forward: divider noise-floor simulation (P2.6), the −40 °C bottom-band swing margin (relies on the VCO's cold swing), layout (P2.7).
- P2.5 topology memo `spec/pll-topology.md` with proposals D16 (feedback divider clocked from the LO chain's first CML stage), D17 (MOS loop-filter capacitors C1/C2, MIM C3), D18 (charge-pump offset current and replica matching); estimated PLL current 0.8–1.3 mA.

## 2026-10-21 — P2.5 topology, D16–D18
Accepted as proposed (the owner accepted them as common industry practice):
- D16: the PLL's multi-modulus divider takes its clock from the LO chain's first CML stage (÷2 UHF / ÷3 VHF); MMD in CMOS. Σ-Δ quantisation noise +6 / +9.5 dB, still ≥ 17 dB below the total (`pll_model.py --presc`); the first divider stage runs whenever the PLL runs. Fallback: own CML prescaler (+1–1.5 mA).
- D17: loop-filter C1 and C2 as MOS capacitors, C3 as MIM (≈ 0.06 mm²).
- D18: charge pump with an offset current of about 5–10 % of I_cp and replica-feedback up/down matching.
Next: step 1 device and block checks (`analog/pll/step1/`).

## 2026-10-21 — P2.5 step 1 results
- Tuning window corrected to 0.25–0.95 V (one bank step is 0.45–0.52 V of V_tune).
- Charge pump: cascoded sources do not reach the window on 1.2 V; plain long-channel (L = 2 µm) sources do at typical and fast (slow 1.08 V: up side to 0.80–0.85 V → wider PMOS source in step 2, regulated supply). Replica amplifier must correct up to ±30 % mismatch.
- Loop-filter C1/C2 as complementary thin-oxide MOS pairs (within D17); leakage a few µA at 125 °C, reference spur ≤ −102 dBc (model).
- MMD first 2/3 cell in TSPC passes (÷3 to 2.9 GHz at the slow corner; 10/10 mismatch samples).

## 2026-10-22 — P2.5 step 2a: PFD and charge pump core
- Transistor-level PFD (static flip-flops, power-on reset) and charge pump (long-channel sources, current steering with matched complementary switch drivers, Miller-compensated replica loop, offset-current sink) pass at tt / ss / ff: no dead zone, INL ≤ 1 ps over a 4 ns range on the locked side, lock point 2.9–4.0 ns with a 10–16 µA offset current.
- Lessons from the eight runs: switch pairs must be driven by complementary signals of equal delay; an ideal fast replica amplifier makes the loop oscillate (needs Miller compensation); the PFD needs a power-on reset.

## 2026-10-25 — P2.5 step 2a done
- Replica amplifier and dummy-node buffer at transistor level as rail-to-rail symmetric transconductors; a matching offset-current source into the dummy node; all mirror devices built from unit fingers (ratios as finger counts).
- Result: INL 0.2–3.6 ps on the locked side at tt / ss / ff over 0.25–0.95 V, except slow corner at 0.95 V (19 ps; the up source runs short of headroom at 1.08 V). Recorded as the window limit at the slow corner (about 0.85 V); not fixed, since the calibration centres V_tune near 0.6 V and the pump supply is regulated. Bias currents of the amplifiers are still ideal (bias generator to come).

## 2026-10-25 — P2.5 step 2b: MMD structure
- The multi-modulus divider is a pulse-swallow divider (divide-by-4/5 prescaler from two 2/3 cells + program and swallow counters at ≤ 550 MHz) instead of a six-cell Vaucher chain with range extension: the chain mixed program bits of two ratios when the ratio changes every cycle and the chain length changes within the operating range. D16 (clocking from the LO chain's first stage) is unchanged. RTL `rtl/afe/mmd.sv`; every ratio 16–127 and 786 cycles with a new ratio each cycle pass.

## 2026-10-25 — P2.5 step 2c: Σ-Δ, lock detector, band calibration (RTL)
- Σ-Δ MASH 1-1-1 with dither, including the division of {N_INT, N_FRAC} by P (D16); bit-exact against the Python reference model.
- Lock detector with a sampling window of about 6.5 ns (covers the D18 locked UP pulse plus Σ-Δ wander).
- Band calibration counts the prescaler output (not the MMD output) for 128 reference cycles per step: 29 µs in total; with the 125 µs lock this is at the 150 µs wake budget (K = 64 is the reserve).

## 2026-10-25 — Repository contents
- All files needed to build the chip go on GitHub: schematics (xschem `.sch` with an SVG/PDF export each, from P2.7), netlists, simulation decks, run summaries (`out/summary_*.txt`), layouts (`.gds.gz`), DRC/LVS reports and rendered chip pictures (PNG/SVG from the GDS with KLayout). Regenerable bulk output (waveforms, raw data, build directories) stays out. A full-chip GDS too large for a normal commit goes to a GitHub Release.
- Chip art on the die: deferred until the owner has chosen the graphic (Phase 5).

## 2026-10-25 — P2.5 step 3: Monte Carlo, spurs, current
- Charge pump with full transistor mismatch (10 samples, tt 0.25 / 0.6 / 0.95 V and ss 0.6 V): INL ≤ 3.9 ps, lock point within ±0.09 ns, loop-gain spread ≤ 0.6 %.
- Boundary spur from the measured nonlinearity in a cycle-by-cycle PLL model with the real Σ-Δ sequence: ≤ −117 dBc VHF, ≤ −122 dBc UHF at RF against −95 dBc.
- PLL current ≈ 1.0 mA (0.43 mA schematic, rest estimated) of the 1.8 mA left in the LO budget.

## 2026-10-25 — P2.5 accepted; step 4
- P2.5 result review: accepted by the owner, with a step 4 before P2.6 for the blocks still ideal or missing: amplifier and I_cp bias generator, lock-detector window delay cell, V_tune hold switch.
- Found while designing the delay cell: the step-2c lock detector sampled DN only at the reference strobe and missed an early divider below ≈ 21 ns; now two-sided (DN sampled at divider + window, a second identical delay cell).
- Band calibration: first trial settles 64 reference cycles (hold switch), 30.5 µs in total; counting resolution corrected to 0.08–0.11 % at P = 3.

## 2026-10-25 — P2.5 step 4 results
- Bias generator (V_REF / R_B master current, I_cp DAC 25–200 µA, amplifier tails): I_cp within 2 % of V_REF / R_B over corners and ±10 % supply; start-up within 0.6 µs. First run's start-up circuit did not turn off (fixed).
- Window delay cell 5.5–10.0 ns over corners, MIM corners, R_B ±20 % and supply (allowed 5–12 ns).
- V_tune hold switch: time constant 0.4 µs, V_tune within 2.2 mV during the first count, leakage ≤ 8 nA at fast-hot; held voltage 0.50–0.64 V depending on corner.
- Pump linearity with the real bias as with ideal sources (INL ≤ 2.1 ps). P2.5 complete; next P2.6.

## 2026-10-25 — P2.6 step 1: D19, D20
Findings of the behavioural closed loop (`spec/pll-topology.md` §13): the P2.2 loop filter was sized with a 2π error (the built loop is about 42 kHz with 35° phase margin, not 150 kHz / 55°); a true 150 kHz loop fails the VHF phase noise at 600 kHz; with the 7-bit bank and the calibration as designed V_tune lands outside its window on 9–32 % of channels. Accepted by the owner as proposed:
- D19: loop filter, corrected design at 60 kHz, 55° actual (C1 30.8 pF, C2 465 pF, R1 22.9 kΩ, R3 108 kΩ, C3 3.1 pF; 499 pF). Model: VHF phase noise −137.0 dBc/Hz at 600 kHz with the planned VCO (−140 with the simulated one); wake 83–120 µs.
- D20: 8-bit capacitor bank, calibration counter on f_VCO / P, nearest-code rule (38.8 µs), V_tune window monitor. Model: V_tune lands in 0.34–0.82 V at all corners.
- The divider starts in phase with the reference when the hold is released (MMD `run`).

## 2026-10-25 — P2.6 step 2: noise from the circuits
- Charge-pump noise FoM −204 dBc/Hz (P2.2 assumed −218): half from the bias generator copied up by the I_cp DAC, half from the pump's sources. Accepted as it is (duplex-offset margin −0.8 dB, no in-band requirement); options recorded in `spec/pll-topology.md` §13.
- LO-chain floor by transient noise: VHF −154 dBc/Hz (P2.4 estimate −161); UHF does not converge, taken as about −150 dBc/Hz.
- Total phase noise at the duplex offset meets −136 dBc/Hz at all band edges; worst +2.8 dB at VHF 175 MHz.

## 2026-10-31 — P2.6 accepted

P2.6 (steps 1–4, `spec/pll-topology.md` §13; review `reports/phase2-review/p26-result-review.md`) accepted by the owner.

Before P2.7 layout:
1. Open point **2** first: start-up bypass on all VCO bias resistors, plus the wake sequence in the sequencer (`spec/analog-digital-interface.md` §6). One prompt-06 run.
2. Open point **1** next: V_tune window monitor comparators (D20). One prompt-06 run.
3. Open point **3** (UHF LO floor): one attempt with another method after (1) and (2). Does **not** block P2.7; must be closed or recorded as a known gap before the Phase 2 review gate.
4. Open point **4** (charge-pump in-band noise): no action unless an in-band requirement appears.

P2.7 may start with open IHP LVS issues #861, #753 and #512: document a workaround for each in the P2.7 notes and re-check when the PDK pin moves. Before the first P2.7 run, re-run the VACASK VCO, LO and PLL schematic results that prompt 01 only checked against their files (`reports/status-2026-10-30.md`).

## 2026-10-31 — Pre-P2.7 SCH re-run and open points 1–3

Open points 2, 1, then 3 closed (bypass; V_tune monitor option B 0.28/0.775 V; UHF LO floor **−150.1 dBc/Hz full chain** ÷2+Johnson at noisefmax 5 GHz — at the −150 limit, optimistic because noisefmax is only 5 GHz). VACASK SCH re-run (`reports/sch-rerun-2026-10-31.md`): VCO range, LO, PLL smoke, UHF floor pass. VCO PSS broken by off-state **bank** bypass MOS; bank-omitted PN (tt −122.7 / ss85 4.20 −119.4 dBc/Hz @ 1 MHz) accepted to start VCO layout. Linear off-state bank equivalent abandoned (PSS fails). Switch-noise bound vs bank bias R (`summary_bound_bank_switch.txt`): **closed 2026-11-01** under owner gate (positive margin everywhere; worst point ss85 4.20 moves < 0.5 dB). tt recorded as **+0.59 dB** worst-case bound (margin **+6.1 dB**); ss85 Δ = +0.006 dB, margin +3.4 dB. Draft VACASK issue (not posted): `reports/upstream-issues/vacask-pss-off-nmos-tank.md`. **P2.7:** layout may start; post-layout PN = bank-omitted PEX + this bound.

## 2026-11-01 — D21 VR_ANA1 filtered LO rail

Owner decision after the D10 LDO noise STOP (`analog/vco/ldo/out/summary_ldo_analyse.txt`, `summary_opt2_vrana1.txt`, `summary_d21_vrana1.txt`):

- **D21:** Pin 3 **VR_ANA1** is the filtered **VCO + LO + charge-pump** rail: one on-chip LDO → **R = 10 Ω** → pad → bond → board **100 nF**. VCO, LO dividers/buffer and charge pump are fed from the **pad** (chip side of the bond). **No Kelvin sense** — the LDO regulates its own output (before R). Set V_LDO so V_pad ≈ **1.2 V** at typical LO current (VHF 4.20 GHz ≈ 9.65 mA) → V_LDO ≈ **1.297 V** (IR ≈ 96.5 mV). **RX moves to VR_ANA2** (pin 25, with TX/DAC). Pins 12 and 14 stay n.c. (LinHT drop-in). **No option (1)** (no bare-LDO feedback-R cut).
- Supersedes the isolation reading of D10 only in so far as the VCO no longer has a private filtered node: the dedicated LDO remains, but its quiet node is the shared VR_ANA1 pad after R.
- Pad voltage [HAND]: UHF→VHF ΔV_pad ≈ **13.5 mV**; within VHF ≈ **1.5 mV**. Worst-case V_pad with ±5% LDO and ±20% R at I_max 10.3 mA ≈ **1.108 V** ≥ 1.08 V (PASS). Tighter ±5%/±30% still ≈ 1.098 V.
- Noise [SCH]: earlier S_v(pad) ≈ **9.5 nV/√Hz** was taken on an OP that **did not hold in transient** — mark that figure **UNVERIFIED**. After the compensation fix below, re-run: S_v(pad) @ 1 MHz, R=10 Ω, I=10 mA ≈ **3.0 nV/√Hz** (PASS vs ≤ 11); typ 9.65 mA ≈ **2.95 nV/√Hz**. `analog/vco/ldo/out/summary_ldo_verify.txt`.
- Stability [SCH]: open-loop DC polarity was already correct for the PMOS pass (mid↑→vg↑; VACASK W∠≈0° = NEG-FB in 1/(1+W)). Drift to Vin was **not** a second stable state — it was the Miller-to-mid compensation path. Fix: replace `cc(vg,mid)` with **Rz=500 Ω + Cg=100 pF to gnd**. Transient HOLD from OP; soft-start from 0 V and from Vin both settle ≈ 1.295 V. stb PM ≥ 60° with R=10/bond/100 nF (**64.4°**) and with C missing (**61.4°**). Load +1 mA and VBAT +0.3 V steps damped. Board 100 nF remains mandatory for the noise filter. **Cg area:** ≈ 0.0125 mm² MOS (8 fF/µm²) or ≈ 0.067 mm² MIM (1.5 fF/µm²) — prefer MOS; see `spec/p27-layout-notes.md`.

## 2026-11-02 — D22 VCO amplitude control

Accepted as proposed in `spec/vco-amplitude-cal.md` (option C), with two changes:

- **D22:** peak detector + comparator on the tank and a digital search over `VCO_BIAS`, run with the band calibration (**start-up bypass closed during the search**) and held during operation. Target **1.25 V ± 0.10 V** differential, hard limit **1.40 V**. Re-run with every band calibration (wake, band change, V_tune-monitor flag).
- `VCO_BIAS` DAC with an offset: **I_tail = 1.52 mA + code × 0.08 mA** (1.52–4.00 mA, 5 bits; D12 cap at code 31) instead of code/31 × 4 mA.
- Bottom bands: where 4 mA does not reach the target, the search ends at the top code and sets a **"target not reached"** flag; expected, not a fault (D12 unchanged).
- Interim until C is designed: option **A2** (per-band table, top bands derated for margin to 1.5 V).

## 2026-11-11 — D22 step 1c results

- Amplitude limit clarified: ≤ 1.40 V differential in steady state; ≤ 1.50 V for transients
  during the amplitude search (≈ 1 µs per step, calibration only). Step 1c peaks of
  1.402–1.448 V on four hot top-band cases accepted on that basis.
- VCO_BIAS DAC (V_DS-matched OTA, wide mirror) accepted: code 31 within ±3 % of 4.0 mA at all
  corners, INL ≤ 0.43 LSB, monotonic in MC; ss major-carry DNL 0.84 LSB noted.
- Bottom bands end at code 31 with tnr = 1 (0.85–1.09 V, above the LO minimum): expected.
- Detector phase noise: [HAND] ≈ 0 dB powered down; SCH check deferred to post-layout (PSS does
  not converge with the detector devices), like the bank-bypass bound.
- Interim A2 retired once the on-chip search runs on the single-ended comparator (step 1d).

## 2026-11-11 — P2.3 real LO load (open point 6) closed
- Accepted closed on: band shift ≤ 0.285 %, bottom margin 63.3 MHz (3.057 GHz), carries even,
  divider pull ≤ 55 ppm, kick-back ≤ −107 dBc, reverse isolation 67.8 dB [SCH]; ΔL(1 MHz)
  ≤ +0.14 dB buffer [SCH] + ≤ 0.3 dB dividers [HAND] ≤ 0.5 dB.
- PSS with the CML dividers attached does not converge in VACASK; confirmation by post-layout
  phase noise with the extracted load (P2.7), with the bank-switch and detector bounds.

## 2026-11-11 — HBT core comparison (D1): keep NMOS
- Owner confirms the NMOS core (D1 unchanged). HBT at 1.2 V / 4 mA: amplitude 0.99 V vs 1.16 V,
  L(1 MHz) ≈ equal by fair Leeson [HAND], band top 4.10 GHz misses 4.20 GHz [SCH]. The paper
  ≈ 5 dB gain needs ≈ 1.6 V swing and ≈ 1.8–2.5 V centre tap, which conflicts with D21 (1.2 V
  VR_ANA1) and exceeds BV_CEO margins [DS].
- VACASK VBIC PSS ≈ 35 dB optimistic against Leeson: not used for the decision. P2.3 open items
  closed; next is P2.7 layout.

## 2026-11-11 — D23 synthesizer floorplan
- D23: Option A of spec/p27-floorplan.md — tapped L2n0 in the NW corner next to pin 3
  (VR_ANA1, D21); VCO east of it; LO buffer and dividers south; PLL, loop filter and monitors
  NE; AFE digital SE. ≈ 0.50 mm² [HAND]. Chosen for the inductor-to-digital / charge-pump
  spacing (integer-boundary target ≤ −35 dBc VHF / −15 dBc UHF) and the short VR_ANA1 path.
- P2.7 sub-step order and pass numbers as in spec/p27-layout-notes.md.
- To add to the floorplan memo: a rough whole-die area tally (synthesizer, digital, RX, TX,
  LDOs, pads) against the package, so a squeeze shows before Phase 5.

## 2026-11-11 — P2.7.1 results
- xschem capture of VCO, D22 detector/comparator and D21 LDO accepted (3f116aa); LDO DC and
  D22 search reproduce from the xschem netlist.
- VCO range from the current deck misses range.json (25 Oct) — also with plain run_step2, so
  it is a deck change since then, not the xschem capture. Before P2.7.2: find the cause,
  re-baseline range.json from the current circuit, and re-run the 15-corner range and the
  band steps. Layout only if 3.12–4.20 GHz is still covered at every corner.
- Die size: the whole-die tally (spec/p27-floorplan.md §8) needs ≈ 3.5 mm²; a 1.6 × 1.6 mm
  core does not fit, ≈ 2.5 × 2.5 mm does and fits the QFN-32 5 × 5 mm package. Die outline
  decided in Phase 5 with refined RX/TX areas; P2.7 block layout proceeds.

## 2026-11-11 — P2.7.1b results; bank bypass sizing
- Cause of the VCO range shift: off-state capacitance of the start-up bypass switches on the
  bank plates (−14.5 MHz at code 0) and varactor bias (−3.4 MHz); PDK pinned a49358cc.
  range.json re-baselined (old kept as range_2026-10-25.json); 15 corners cover 3.12–4.20 GHz
  (top margin 39 MHz, bottom 186 MHz).
- Band steps fail with equal-size bank bypass switches (127→128: 1.06 V of V_tune). Fix: bank
  bypass switches sized in proportion to their bit (minimum width for the small bits), wake
  charging still ≥ 6–7 τ within 1 µs; then re-trim. D20 window unchanged.
- Amplitude +0.06 V against the archive noted; D22 sets the amplitude in operation.

## 2026-11-11 — P2.7.1c results
- Bank bypass switches binary-sized (W = max(0.15 µm, 5 µm × 2^(k−7))), re-trimmed: tt carries
  0.97–1.02×, steps ≤ 0.296 V of V_tune — accepted (inside D20's 0.23–0.30 V). 15 corners cover
  3.12–4.20 GHz (top margin 140 MHz, bottom 77 MHz), peak V_GS / V_GD ≤ 1.48 V.
- ss 85 °C carry 127→128 ratio 1.52: accepted only if the D20 landing with corner-specific steps
  keeps V_tune inside the window (checked at the start of P2.7.2).
- Amplitude +0.06 V against the archive: not from the bypass; D22 sets the amplitude. Open note.

## 2026-11-11 — P2.7.2 gate finding (no layout)
- Gate [SCH]+[MODEL] (`analog/vco/step3/out/summary_p272_gate.txt`): ss85 127→128 ratio 1.52,
  ΔV 0.542 V; ff−40 127→128 ratio 0.56, ΔV 0.117 V.
- D20 nearest landing with corner banks/holds: tt PASS (0.333–0.919 V); ss FAIL
  (0.206–0.860 vs 0.25–0.85); ff FAIL (0.456–0.962 vs 0.25–0.95). Layout blocked.
- Owner decision open: re-trim at ss85, amend D20 window/hold, or exclude edge channels.

## 2026-11-12 — D24 segmented capacitor bank
- P2.7.2 gate failed (analog/vco/step3/out/summary_p272_gate.txt): the 127→128 carry is
  corner-dependent (ratio 1.52 at ss 85 °C, 0.56 at ff −40 °C), so the D20 landing leaves the
  window at ss (0.206–0.860 V) and ff (up to 0.962 V). A trim at one corner cannot fix both.
- D24: the 8-bit bank becomes segmented — the 3 MSBs as 7 identical thermometer unit cells
  (32 LSB each) plus 5 binary LSB cells — with a 3→7 decoder in the AFE digital. 8-bit code,
  VCO_BAND register and D20 unchanged. Supersedes the "binary" in D8 for the MSBs.
- The D18 offset current is switched off during the V_tune hold, so the hold voltage sits
  closer to mid-window.
- The P2.7.2 gate (all carries at ss 85 °C / ff −40 °C, D20 landing inside the window at every
  corner) must pass before layout.

## 2026-11-12 — P2.7.2b gate finding (D24 implemented; no layout)
- D24 bank + offset-off hold implemented. Holds [SCH]: tt 0.577 / ss 0.512 / ff 0.649 V.
- tt steps: max 0.298 V PASS; 95→96 ratio 0.90 sole miss vs 0.94–1.07.
- Landing [MODEL] (`summary_p272b_gate.txt`): tt PASS (0.355–0.942 V); **ss FAIL**
  (max 0.882 vs 0.85); **ff FAIL** (max 0.997 vs 0.95). ss85 127→128 now ratio 1.01.
- Owner decision open: widen ss/ff high window slightly, host-exclude edge channels, or
  further bank/hold work. Layout still blocked.

## 2026-11-12 — P2.7.2b results; gate corners after D21
- D24 works: ss 85 °C 127→128 ratio 1.01 (was 1.52); RTL decoder and offset-off-in-hold pass.
- Remaining gate misses are high-side only (ss −32 mV, ff −47 mV). The gate corners still use
  1.08 / 1.32 V supplies; since D21 the VCO, LO and charge pump are on VR_ANA1 (≈ 1.2 V at the
  pad, worst ≥ 1.108 V, high end from the LDO tolerance). The gate is re-run with VR_ANA1
  corners: window edges (pump compliance) and hold voltages at those supplies.
- If it still fails: (a) a fixed signed bias on the calibration target to centre the landing
  in the window (varactor curvature), (b) a longer count (K = 512) for the final nearest-code
  decision only, wake ≤ 150 µs. No window widening, no channel exclusion.

## 2026-11-12 — P2.7.2c gate PASS (VR_ANA1 pad supplies)
- Pad corners [HAND]: ss 1.108 / tt 1.200 / ff 1.295 V (`summary_vrana1_pad_corners.txt`).
- Compliance 10 % [SCH]: tt 0.265–1.150, ss 0.202–1.050, ff 0.341–1.250 V.
- Holds offset-off [SCH]: tt 0.577 / ss 0.524 / ff 0.636 V.
- D20 landing [MODEL]: PASS all corners (tt 0.361–0.936, ss 0.244–0.897, ff 0.457–0.970 V).
  No cal-target bias, no K=512. Layout unblocked → P2.7.2 VCO layout.

## 2026-11-12 — P2.7.2c results; VR_ANA1 corners
- Gate re-run on VR_ANA1 pad supplies (ss 1.108 / tt 1.200 / ff 1.295 V): landing tt 0.361–0.936,
  ss 0.244–0.897, ff 0.457–0.970 V; 15 corners cover; D22 search passes. No target bias, no K=512.
- Window definition for the landing gate: the charge pump at the locked V_tune must keep
  INL ≤ 30 ps (boundary spur ≥ 10 dB inside −95 dBc), I_cp within 10 %, and the D18 lock point
  on the UP side — not only a 10 % current drop. Checked at the landing extremes before layout.
- Recorded results on 1.08 / 1.32 V for VR_ANA1 blocks stay valid as conservative bounds (the
  pad range lies inside); re-run with pad corners only post-layout.

## 2026-11-12 — P2.7.2 pump-linearity finding (no layout)
- Landing-extreme lin gate (`summary_p272_lin.txt`): INL / ΔI_cp / UP lock PASS everywhere.
- **FAIL:** ss 1.108 V / 85 °C / V_tune 0.897 V — VHF boundary spur **−102.9 dBc** [MODEL]
  vs ≤ −105 dBc (still 7.9 dB inside −95). Layout not started.
- Owner decision open: accept the −102.9 figure, improve the pump at ss high V_tune, or
  pull the ss landing high extreme down before layout.

## 2026-11-12 — P2.7.2 pump-linearity gate
- Accepted: boundary spur −102.9 dBc (VHF) at ss 1.108 V / 85 °C, V_tune 0.897 V (landing top
  extreme), INL 18.1 ps [SCH/MODEL] — 7.9 dB inside the −95 dBc limit. The 30 ps / −105 dBc gate
  was a margin target. All other cases ≤ −117.9 dBc; INL ≤ 3.1 ps; ΔI_cp ≤ 8.1 %; lock point UP.
- Re-check post-layout with pump mismatch at that point (target ≤ −100 dBc).
- VCO layout (P2.7.2) may start.

## 2026-11-12 — P2.7.2 layout finding
- Placement-only layout (d4284fc) not accepted for PEX: no partial tank PEX; P2.7.3 needs a
  routed, DRC- and LVS-clean VCO.
- DRC: metal-density violations waived at block level (fill at chip level, Phase 5). TV2.a on
  the EM inductor is not waived: replace with PDK-legal via arrays and confirm L / Q change
  < 1 % by EM. Cnt.b / M1.b / M5.b are fixed in the routed respin.
- P2.7.2 is split into smaller runs: (a) LVS flow (netgen IHP setup, full vco_top.sch hierarchy)
  proven on small cells, inductor via fix, area breakdown; (b) routed sub-blocks one per run
  (core + tank, D24 bank, tail / DAC / OTA, varactor, D22 detector), each DRC / LVS clean;
  (c) VCO top assembly, DRC / LVS clean.
- VCO island 0.4457 mm² against the D23 budget 0.15–0.20 mm²: (a) gives an area breakdown and a
  plan to meet the budget, or a finding for D23 and the die-size tally.

## 2026-11-12 — P2.7.2a result
- D23 amended: VCO island budget raised from 0.15–0.20 mm² to ≤ 0.30 mm² (P2.7.2a compact
  estimate 0.22–0.28 mm²). The tank / inductor is not redesigned. Die-size tally
  (spec/p27-floorplan.md §8) is updated to match and must still fit the die.
- Inductor via fix: ΔL ≤ 0.02 % accepted. The Q change (−3.3 to −3.8 %, one EM run) is not yet
  accepted: confirm with a second EM run and try wider via arrays. Accept if the remaining
  Q loss is < 2 %, or, if it is larger, if the bottom-band swing (ff, MIM worst, 85 °C) stays
  ≥ 0.54 V differential and the worst-corner VCO phase-noise margin stays positive, both with
  the new Q.
- LVS flow accepted for MOS cells (dac_unit). bank_unit (MIM + switch + resistors + bypass) and
  dac_unit DRC must be clean before P2.7.2b; use PDK pcells and via generators, not hand
  via stacks.

## 2026-11-12 — P2.7.2a2 result
- Area: VCO island ≤ 0.30 mm² and die re-total ≈ 3.6–3.7 mm² on ≈ 2.5 × 2.5 mm accepted.
- Order kept: bank_unit DRC / LVS clean and the inductor Q gate (2026-11-12 "P2.7.2a result")
  come before P2.7.2b. Finished in P2.7.2a3.
- If the finer-mesh EM does not finish within the run, the Q gate is decided by the swing /
  phase-noise check using the worst recorded Q loss (−3.8 %).

## 2026-11-12 — P2.7.2a3 result, inductor Q gate
- LVS flow proven on dac_unit and bank_unit (DRC clean, KLayout LVS and netgen topology clean).
  netgen property warnings (AS / AD / ng) are resolved or explained before sign-off; W / L / ng
  must be compared, not only topology.
- Inductor via fix accepted: ΔQ −3.5 to −3.6 % [EM, mesh1], ΔL negligible, |V_CT / V_diff| pass.
  Bottom-band swing at ff / MIM worst / 85 °C / 4 mA = 0.6435 V ≥ 0.54 V [SCH]. VCO phase-noise
  margin ≈ +3.3 dB [HAND, Leeson from ΔQ]; schematic PSS did not converge.
- The simulated phase-noise confirmation with the new Q moves to P2.7.3 (post-layout VCO PN).
  Wider via arrays are not pursued.
- Next: P2.7.2b, first routed sub-block (core + tank).

## 2026-11-12 — P2.7.2b core + tank, first attempt
- Not accepted: DRC (M1.b, M2.b, V1.a) and LVS fail; tn and tp are shorted, so the pair
  extracts as one W = 64 device. The D24 bank sub-block waits.
- Re-spin core + tank built bottom-up: the cross-coupled pair with dummies as its own cell,
  LVS clean first, then the inductor, tank capacitance and guard ring added one at a time
  with LVS after each.
- Area 0.107 mm² and the tank RC (C_add ≈ 15–25 fF / side, Rs ≈ 0.2 Ω [HAND]) accepted as
  reported.
- Metal current limits: take them from the IHP SG13G2 process specification if it gives
  them; otherwise [HAND] with the source stated.

## 2026-11-12 — P2.7.2b core + tank, re-spin
- Pair cell and stage a (L2n0 + centre tap) accepted: DRC, KLayout LVS and netgen clean.
- Stage b (fixed tank capacitance) and later not accepted: MINUS merged with TIE / gnd, right
  PLUS open, rhigh tied to gnd at both ends. Re-spin stage b, then c / d, before the D24 bank.
- MIM type follows the schematic: keep rfcmim if the design needs it; otherwise schematic and
  layout move to cmim (as in bank_unit), with a check that tank frequency and swing do not
  change.
- Inductor in LVS: use the PDK inductor recognition if the deck has it; otherwise pin-only, plus
  a scripted check that fab GDS and LVS GDS differ only in the inductor's own shapes.
- Current density [HAND]: 5 mA/µm on TM1 (no table found in the process specification); tank
  1.0 mA/µm, centre tap 0.50 mA/µm at 4 mA accepted.
- ng not extracted: accepted when total W matches and the finger count is checked in the
  layout.

## 2026-11-12 — P2.7.2b core + tank accepted
- Core + tank accepted: stages a–d DRC clean (density waived), KLayout LVS and netgen clean;
  pair 2 × W = 32; area 0.1102 mm² [GDS]; fab / LVS GDS differ only in l2n0_em [TOOL].
- Fixed tank capacitance stays rfcmim (its M1 shield is TIE; fx routed on M2, M1 drops only
  outside the shield).
- Open for P2.7.2c: the centre tap is not checked by LVS today (pin-only inductor, ct not
  extracted). The top assembly must make ct a labelled, LVS-checked pin.
- Next: P2.7.2b, D24 bank sub-block.

## 2026-11-12 — P2.7.2b D24 bank
- Bank connectivity, centroid order [0,1,2,D,3,4,5,6] and binary row accepted: DRC clean,
  KLayout LVS and netgen clean (property noise as core + tank). Decoder stays in AFE RTL.
- Before the next sub-block, a short bank fix run:
  - finger count: schematic and layout must agree (ng ≤ 100 per device, or the switch split),
    then re-check band range at the worst corner;
  - dummy cell in the empty centroid slot, tied to gnd and in the schematic;
  - area forecast for the remaining VCO sub-blocks against ≤ 0.30 mm² (core + tank + bank =
    0.2611 mm²): denser bank packing, or a D23 finding.
- P2.7.3 gate: extracted thermometer / binary boundary step ≤ ½ LSB from ideal and monotonic
  codes (today 0.69 LSB step [SCH / HAND]).

## 2026-11-12 — P2.7.2b bank fix
- Bank fix accepted: ng = 100 in schematic and layout; band range at least-margin corners
  pass (top +130 MHz, bottom +76 MHz [SCH]); centroid dummy tied to gnd; DRC, KLayout LVS and
  netgen clean; bank 0.1514 mm² [GDS].
- Island forecast ≈ 0.29 mm² of ≤ 0.30 mm² accepted, subject to the D9 50 pF filter capacitor
  being counted at its real type and area (checked first in the tail / DAC / OTA run).
- Full 15-corner band-coverage re-run moves to P2.7.3.

## 2026-11-12 — P2.7.2b D9 finding (tail blocked; no layout)
- D9 `cbf` is still an ideal 50 pF in `vco_tail_dac.sch`. As MIM (1.5 fF/µm² [PDK]): rfcmim
  bbox 0.03757 mm² [TOOL] → island ≈ 0.316 mm² > D23 ≤ 0.30 — does not fit.
- Thin-ox `moscap_n` 5×30/30 µm fits area (C≈53 pF @ 0.6 V; island ≈ 0.279 [HAND]) but fails
  the noise gate: VCO ΔL = **+0.516 dB @ 100 kHz**, +0.080 dB @ 1 MHz vs ideal [SCH]
  (pass was < 0.2 dB). Amp also fell 1.20 → 0.93 V. Schematic not changed; tail layout not
  started. Summary: `analog/vco/layout/p272b_tail/out/summary_d9_finding.txt`.
- Owner must choose before the next sub-block: (A) raise D23 VCO island to ≤ 0.34 mm² and
  keep MIM `cbf` (die §8 → ≈ 3.64–3.74 mm², still fits 2.5×2.5); (B) keep ≤ 0.30 and accept
  MOS with a relaxed 100 kHz gate; (C) smaller `cbf` / higher pole; (D) place the 50 pF MIM
  outside the VCO island.

## 2026-11-13 — D9 filter capacitor (D23 amended)
- cbf (50 pF) stays MIM (cmim / rfcmim as the PDK model suits). MOS capacitor rejected: PN
  +0.52 dB at 100 kHz and swing 1.20 → 0.93 V [SCH]. Smaller cbf and placing it outside the
  island are not taken.
- D23 amended: VCO island ≤ 0.34 mm² (die re-total ≈ 3.64–3.74 mm², fits ≈ 2.5 × 2.5 mm).
  Placing the MIM over the DAC / OTA devices is tried to save area; 0.34 mm² is the ceiling.
- Schematic: cbf becomes a real PDK MIM device before layout.

## 2026-11-13 — P2.7.2b tail / DAC, first attempt
- cbf: 16 parallel rfcmim tiles (50 pF), in schematic and layout. Gate passed against ideal:
  ΔL −0.014 / 0.000 dB, swing +0.02 % [SCH]. Single 182 µm plate not used (breaks PSS).
- MOS swing-drop finding accepted (moscap C(V) / conductance under large signal, not gate
  leakage) [SCH].
- DAC array (0.112 mm² [GDS]) not accepted: island would exceed ≤ 0.34 mm² before OTA, cbf,
  varactor and detector. Re-spin compact (abutted cells, shared rails, one guard ring around
  the array), with the vdd / code-bus LVS fix in the same re-spin. Target ≤ 0.015 mm², set by
  unit-current matching.

## 2026-11-13 — P2.7.2b DAC array
- dac_unit W = L = 2 µm kept (Pelgrom minimum ≈ 0.36 µm² [PDK / HAND]). cbf as 16 rfcmim tiles
  of 45.644 µm in the schematic.
- Compact array area 0.0064 mm² accepted; its DRC / LVS (shorted code buses, split vdd,
  pbias / xraw merge) not. Fix by opening the pitch within ≤ 0.015 mm² and a planned routing
  scheme (one direction per layer, fixed track per code bit, vdd mesh), built incrementally
  with LVS after each net group.

## 2026-11-13 — P2.7.2b DAC array and tail transistor
- dac_array accepted: built incrementally (vdd → b0…b4 → dummies → all), DRC / KLayout LVS /
  netgen clean at each step, 55 nets, centroid kept; 0.0068 mm² [GDS].
- tail_mt (480 µm / 4 µm, ng = 96) accepted: DRC / LVS / netgen clean; 0.0058 mm² [GDS].
- Island placed ≈ 0.274 mm² [GDS]; forecast with cbf beside ≈ 0.33 of ≤ 0.34 mm². cbf tiles go
  over the DAC / tail / OTA where M5 is free, to keep slack.

## 2026-11-13 — P2.7.2b OTA and D9 RC
- ota_vds accepted: DRC (density waived), KLayout LVS, netgen and finger counts clean;
  0.0017 mm² [GDS].
- d9_rc not accepted: bypass gate not contacted (en_vco_bias_bp not extracted), bulk on nb, not
  gnd; Gat.b / M1.b. Finish it before cbf and the join.
- Where KLayout LVS and netgen disagree, the cell fails until the cause is found and recorded.
- cbf: 16 tiles kept, mostly beside the devices (only ≈ 1 fits over dac_array). Smaller tiles
  only if the joined island exceeds ≤ 0.34 mm².

## 2026-11-13 — P2.7.2b d9_rc / cbf done; join + island gate
- d9_rc accepted after fix: Cont on bypass gate west of Activ (bank pattern); no PCell GR
  (prior GR M1 shorted gnd→nb); continuous M1 ptap→gnd pin. DRC (density waived), KLayout
  LVS, netgen, fingers (ng=4) clean; 0.0039 mm² [GDS].
- cbf accepted: 16× rfcmim 45.644 µm, all beside (0 over dac — rfcmim M1 shield shorts
  non-gnd M1) [PDK/LVS]. DRC (density waived incl. M5.k), KLayout LVS, netgen clean;
  0.0574 mm² [GDS]. LVS spice m=16 @ w/l=45.64u (extract rounding) [TOOL].
- tail_block join not accepted: DRC M1.b/M2.b/V1.b; LVS nets merged (child pin texts +
  straps). Island sum 0.3372 ≤ 0.34 [GDS] but headroom ≈ 0.0028 mm² before varactor/D22/top
  route — stop for decision (32 tiles would save ≈ 0.029 mm² [HAND]).

## 2026-11-14 — P2.7.2b tail block, cbf area
- d9_rc accepted (DRC, KLayout LVS, netgen, ng = 4; 0.0039 mm² [GDS]).
- cbf as 16 rfcmim tiles (0.0574 mm² [GDS], ≈ 70 % overhead over the MIM area) not accepted
  for area. cbf becomes compact cmim tiles (largest pcell size, tight array, one ring around
  the group), schematic and layout, after the PN / swing gate against ideal (ΔL < 0.1 dB,
  swing < 2 %). If cmim fails the gate, keep rfcmim in the tightest legal array.
- D23 island stays ≤ 0.34 mm²; ≤ 0.36 mm² allowed only if the compact cbf and the forecast for
  varactor, D22 and top routing still exceed 0.34 (die re-total in spec/p27-floorplan.md §8).
- Next: cbf re-spin and the tail_block join fix, before varactor and bias.

## 2026-11-14 — P2.7.2b cbf as cmim
- cbf accepted as 7 cmim tiles of 69.007 µm (50 pF): ΔL −0.011 / 0.000 dB, swing +0.02 % against
  ideal [SCH]; layout 0.0431 mm², DRC / KLayout LVS / netgen clean [GDS / TOOL]; schematic
  re-netlisted with the real tiles.
- Island laid-out cells 0.3234 mm² [GDS]; that figure excludes the ≈ 0.017 mm² [HAND]
  forecast for varactor, D22 and top routing → with forecast ≈ 0.340 mm², at the ≤ 0.34
  limit. ≤ 0.36 mm² not needed unless the forecast or join packing grows.
- tail_block join not accepted (filter / tail merged with gnd, nb with vdd / xraw). Finish it
  before varactor and bias, with a per-cell layer-usage map and routing only on free layers or
  around cells, LVS after each net group.

## 2026-11-14 — P2.7.2b tail_block join
- tail_block join accepted: built power → tail → filter → nb → xraw → bypass → codes, DRC clean
  (density waived), KLayout LVS and netgen clean (69 nets), 17 top ports, no child pin texts
  [TOOL].
- Island area is counted from placed block footprints, not cell sums. The join bbox
  0.2352 mm² [GDS] against ≈ 0.061 mm² of cells is reconciled first; if the tail block is
  that large, it is compacted before varactor and bias.
- Varactor in LVS: PDK recognition if the deck has it; otherwise pin-only plus a scripted
  fab / LVS GDS diff, as for the inductor.

## 2026-11-14 — P2.7.2b D23 finding (footprint island; not accepted)
- Area reconciliation [GDS]: join 0.2352 mm²; children union 0.2088; cell sum 0.0618;
  corridor empty join−union 0.0264. Packing floor of accepted cells (d9 beside mt) ≥ 0.168 mm²
  [HAND from GDS sizes] vs tail budget 0.0613 @ ≤ 0.34 / 0.0813 @ ≤ 0.36. Corridor compact
  cannot meet the gate; known-good join left at 0.2352 (no compact LVS re-prove).
- Island footprints: core+tank 0.1102 + bank 0.1514 + tail 0.2352 + forecast 0.017 = 0.5139 mm²
  [GDS/HAND] vs ≤ 0.34 — over by 0.1739. Details: `analog/vco/layout/p272b_tail/out/summary_d23_finding_footprint.txt`.
- Die re-total if VCO island ≤ 0.52: synth ≈ 0.80–0.84; total ≈ 3.81–3.91 mm²; still fits
  ≈ 2.5 × 2.5 mm (~2.3–2.4 mm² slack) [HAND].
- Owner must choose before varactor/bias: (A) raise D23 to ≤ 0.52 mm²; (B) redesign d9/mt
  extents to fit ≤ 0.34; (C) reject footprint accounting. Varactor not started.

## 2026-11-14 — D23 footprint finding
- Island area is counted from block footprints (and, once placed, the island outline), not
  cell sums.
- Tail block (footprint 0.2352 mm², cells 0.0618 mm² [GDS]) is re-laid out by reshaping cell
  aspect ratios, without circuit changes: d9_rc resistor folded (serpentine, same squares),
  tail_mt as 2–4 rows (same W / L / ng), cbf tiles as a block, not a row. Target ≈ 0.08 mm²
  for the tail block. D23 stays ≤ 0.34 mm², with ≤ 0.36 mm² allowed (2026-11-14).
- A (≤ 0.52 mm²) not taken. If the reshaped island still exceeds 0.36 mm², the owner decides
  on the numbers.

## 2026-11-14 — P2.7.2b reshape stop (island still over ≤ 0.36)
- Reshape PASS: d9_rc folded b=16 (R 963k→999k [PDK]); tail_mt 2×2×(120u/4u ng=24);
  cbf 3×3 cmim; each DRC/LVS/netgen clean [TOOL]. Place-only tail ≈ 0.0805 mm² [GDS].
- Island footprint sum with place-only tail: 0.1102+0.1514+0.0805+0.017 ≈ 0.359 [GDS/HAND]
  at ≤ 0.36; power corridors alone push join ≈ 0.091 → island ≈ 0.370 > 0.36. Filter join
  still merges nbf|gnd|vdd — full join not finished.
- Owner decides on the numbers before varactor (further squeeze vs raise D23).

## 2026-11-14 — D23 final island ceiling
- Reshaped tail cells accepted: d9_rc (R 962.9 → 998.7 kΩ [PDK], filter pole ≈ 4 % lower,
  accepted), tail_mt, cbf block; each DRC / KLayout LVS / netgen / finger-count clean. Tail
  block place-only 0.0805 mm² [GDS].
- D23 amended, final: VCO island outline ≤ 0.38 mm². Any further overrun comes to the owner as
  a finding with numbers, not a further raise.
- Next: finish the tail join (filter-node merge), then place the island outline in GDS.

## 2026-11-14 — D23 island outline finding
- tail_block join accepted (reshaped): DRC clean (density waived), KLayout LVS and netgen clean,
  69 nets, 17 ports; footprint 0.0950 mm² [GDS].
- Island outline 0.3906 mm² [GDS] (blocks 0.3737 mm² incl. reserved pocket) accepted as a
  finding; no further re-pack of core + tank or bank.
- D23 island number replaced by a die-level gate: at P2.7.2c the island outline as built
  (with inter-block routing) is re-totalled into spec/p27-floorplan.md §8 and must fit the
  ≈ 2.5 × 2.5 mm die with pad ring. If it does not, a finding to the owner.
- d9_rc schematic carries the layout resistor geometry (serpentine l / b) so LVS compares it.
- Next: varactor and bias.

## 2026-11-16 — Chip art
- Graphic: `graphic/graphic.svg` (text “HEIMDALL X1”). Build a **standalone** art cell on
  TopMetal2 before Phase 5; its area feeds the P2.7.2c die re-total. Do **not** place the
  cell on the die until Phase 5.
- Phase 5 placement: not over the inductor EM keep-out, and not over VCO / LO / RF routing.
- Pin-1 orientation: a filled TopMetal2 dot in the art cell marks the pin-1 corner of the die
  when the cell is placed.

## 2026-11-16 — P2.7.2b varactor and bias
- vco_var accepted: DRC clean (density and SVaricap M1.b waived), KLayout LVS and netgen clean,
  fingers checked; 0.0066 mm² [GDS], 0.0004 mm² over its pocket strip, within the full pocket.
- d9_rc schematic carries the layout geometry (l = 21.285 µm, b = 16; R 998.7 kΩ [PDK]).
- SVaricap M1.b (PDK pcell) waived at block level; open item for Phase 5: cleared by a PDK fix
  or a documented foundry waiver before any tape-out.
- Varactor dimensions must be compared in LVS (netgen property or script), not a placeholder
  (today W = vt in the export).
- Next: D22 detector + comparator.

## 2026-11-16 — P2.7.2b D22 detector, first part
- hold_caps and det_sf_pair accepted (DRC, KLayout LVS, netgen, fingers). Tank load
  ≈ 0.5–1 fF / side [HAND / PDK] against ≤ 10 fF.
- cmp_se M2.b is fixed, not waived.
- ampcal_det.sch is updated to the devices in the layout (MOS current sinks, cmim hold caps,
  rhigh, en, vthn), and the D22 detector accuracy is re-simulated over corners before
  bias_pd and the join. Pass: target 1.25 ± 0.10 V kept, steady ≤ 1.40 V / transient
  ≤ 1.50 V.
- D22 area forecast follows the layout; the joined cell must fit the remaining pocket
  (0.0121 mm² after vco_var).

## 2026-11-16 — D22 detector with fab devices
- ampcal_det.sch uses fab devices (cmim, rhigh, MOS sinks + en, vthn) [SCH]; cmp_se accepted
  (M2.b fixed; DRC, KLayout LVS, netgen, fingers clean; 0.0023 mm² [GDS]).
- Fab re-simulation fails the target: tt 27 °C top band, code 20, 1.377 V (ideal: code 14,
  1.250 V) [SCH]; cause: I_hold ≈ 12.5 µA against 4 µA, I_tt ≈ 22 µA against 20 µA. The window
  (1.25 ± 0.10 V) is not widened.
- Bias is retuned so hold and replica sinks track (same mirror / reference, or a stated
  reason otherwise), then the full corner set and the comparator Monte Carlo are run before
  bias_pd and the join.

## 2026-11-16 — D22 bias retune
- Retune accepted [SCH]: absolute I_hold sets the amplitude error (span 0.169 V against 0.046 V
  for the ratio); hold and replica sinks on one nbias mirror, rbias l = 78 µm; I_hold ≈ 4.0 µA,
  I_tt ≈ 19.9 µA at tt 27 °C. Full corners: tops within 1.25 ± 0.10 V (worst 1.335 V, ff / bcs /
  85 °C), bottoms at code 31 with tnr = 1, steady ≤ 1.40 V; comparator MC amplitude 3σ = 16 mV.
- Transient peak 1.493 V against ≤ 1.50 V: confirm with Monte Carlo at the worst-peak corner
  (peak + 3σ). A small overrun comes to the owner as a finding (process limit 1.65 V).
- bias_pd not accepted: en transistor D = G = en short, M1.b × 11, rhigh extracted 74.19 µm
  against 78 µm. Fixed in the same floorplan; layout and schematic resistor length must agree.

## 2026-11-16 — D22 transient peak and bias_pd LVS
- Transient peak accepted: ss / bcs / 85 °C top band, peak + 3σ = 1.4935 V ≤ 1.50 V [SCH, MC];
  peak at search bit 3 / trial code 24, not moved by comparator offset. Re-checked post-layout
  in P2.7.3.
- bias_pd: en short fixed (gate contact on poly only, off active), rhigh drawn l = 78 µm =
  schematic; KLayout LVS and netgen clean. M1.b (gate-contact M1 to S/D M1) fixed in the same
  floorplan, then the ampcal_det join.

## 2026-11-16 — D22 bias_pd M1.b done; ampcal_det join open
- bias_pd M1.b accepted: Cont west of Activ on poly extension; DRC (density waived), KLayout
  LVS, netgen, fingers PASS; rhigh extract 78 µm [GDS].
- ampcal_det join **not** accepted: place+hold+bias DRC clean; power vias M1.b/M2.b/V1.b;
  ports extract short `gnd|hold|rep`; bbox 0.0151 mm² > pocket 0.0121 mm² [GDS]. D22 still
  not done.

## 2026-11-16 — D22 bias_pd accepted, join open
- bias_pd accepted: gate contact off active (west), rhigh l = 78 µm extracted = schematic;
  DRC clean (density waived), KLayout LVS, netgen, fingers; 0.0037 mm² [GDS].
- ampcal_det join not accepted: gnd | hold | rep short (TM1 ↔ M1 via stack on hold_caps) and
  power DRC (M1.b / M2.b / V1.b). Hold / replica nodes leave the MIM on TopMetal1; via stacks
  only outside the MIM bottom plate.
- D22 footprint over its pocket (0.0151 against 0.0121 mm² [GDS]): compacted where the
  re-route allows; the rest goes to the P2.7.2c die-level gate.

## 2026-11-17 — D22 join method
- ampcal_det join stays open. Recorded causes (same-layer H / V crossings on TM1 and M2, M1
  through the SF gnd ring and across cells, bias hold + rep both on M2) are fixed by a written
  routing plan first: one direction per layer, no inter-cell M1, TopMetal1 only for MIM
  top-plate nodes, a fixed track per net.
- bias_pd ports may be moved (hold and rep leaving on different sides or layers) so the dual
  tap needs no crossing; bias_pd is re-proven after the change.
- Footprint ≈ 0.0166 mm² [GDS] carried to the P2.7.2c die-level gate.

## 2026-11-17 — D22 join, comparator isolation
- bias_pd with moved ports accepted (hold W / rep E; DRC, KLayout LVS, netgen, rhigh 78 µm;
  0.0041 mm² [GDS]). Join power → nbias → hold DRC clean.
- Full join not accepted (M3.a / V1.b / V2.b; cmp | en | gnd | hold | rep merged). cmp / en get
  their own east M3 columns clear of hold landings and gnd spines (option A). cl_cmp is not
  deferred to P2.7.2c.
- Every net group is checked with DRC and both LVS tools before the next is added.
- D22 footprint (0.0180 mm² [GDS]) counted at the P2.7.2c die-level gate once LVS is clean.

## 2026-11-17 — D22 join, internal-net shorts
- Join with comparator isolation: DRC clean (density waived), top ports distinct; KLayout LVS
  and netgen fail (extract: n1 ↔ vdd, ttail / ss2 ↔ nbias). Not accepted.
- Port checks do not replace LVS: each net group passes only when both LVS tools match,
  including internal nets.
- Footprint 0.0186 mm² [GDS] carried to the P2.7.2c die-level gate.

## 2026-11-17 — D22 detector layout accepted
- ampcal_det accepted (576e048): DRC clean (density waived), KLayout LVS and netgen uniquely
  match the retuned schematic, fingers checked [TOOL]. n1 ↔ vdd and ttail / ss2 ↔ nbias fixed
  (routing plan amended).
- The full-join unique LVS is the sign-off gate; per-group LVS is a debug aid only.
- Footprint 0.0186 mm² [GDS] goes to the P2.7.2c die-level gate. Tank load ≈ 0.5–1 fF / side
  [PDK / HAND]; extracted in P2.7.3.
- cl_cmp: design and layout values compared, and the D22 result confirmed, before P2.7.2c.
- Order: chip art cell next (its size feeds the P2.7.2c die re-total), then P2.7.2c.
  prompts/06 is updated to follow the 2026-11-16 chip art decision.

## 2026-11-17 — Chip art cell
- Art cell accepted (8e89130): TopMetal2 only, 1.150 µm / px, 884.35 × 984.40 µm (0.8706 mm²),
  TM2 density 30.7 %, TM2.a / b clean; empty-layer fill rules waived on the art cell (chip-level
  fill in Phase 5).
- Full graphic kept. The art is an overlay on TopMetal2, not added die area: the floorplan
  keeps a TM2-free region of ≈ 0.9 × 1.0 mm (no TM2 power straps, inductors or RF below). If
  no such region exists, the text-only version (≈ 0.17 mm² [HAND]) is used.
- Pin 1: the top-left dot; in Phase 5 the art is placed so the dot is nearest the pin-1 corner.

## 2026-11-17 — P2.7.2c first assembly
- First vco_top assembly (57a9232, outline 0.5029 mm² [GDS]) not accepted: DRC (M2.b, M3.b,
  TM1.a / b, V1.b) and both LVS fail.
- Re-pack before the join, with tank routing as the target: bank, varactor and detector placed
  around the tank ports; tn / tp short and symmetric. Target added routing C ≤ 30 fF / side
  [HAND] (first pack ≈ 90 fF / side).
- Join one net group at a time with both LVS tools; full-assembly unique LVS is the gate.
- Die still fits at 0.5029 mm² (≈ 2.3 mm² slack [HAND]). The chip-art TM2-free region is
  reserved in the chip floorplan and checked at the synthesizer top / Phase 5, not in the VCO
  island. AFE control buses connect at the synthesizer top; the island exports ports.
- vco_top.lvsdb is git-ignored; text DRC / LVS reports stay in git.

## 2026-11-17 — P2.7.2c re-pack result
- Re-pack (97cfc1e, outline 0.5743 mm² [GDS]) not accepted: full LVS mega-short (shared M3
  columns, tail ring on the vdd rail); DRC M2.b / TM1.a.
- Tank routing C ≈ 59 / 59 fF per side, ΔL 5.2 µm, R ≈ 3 Ω [HAND]. Accepted as the routing
  budget only if band coverage at the least-margin top corners, with island routing + bank
  wiring + core-internal parasitics added, keeps ≥ 1 % (≈ 40 MHz) margin [SCH]. Otherwise
  re-pack with direct bank–core pin access.
- The core + tank TM1.b notches are fixed in the core cell and re-proven, not in the
  assembler; the fab GDS is exactly the verified cells.
- Hierarchical spice and the inductor black-box LVS path are reconciled before sign-off.

## 2026-11-17 — Tank parasitics and band margin
- Band-margin gate (≥ 1 %, ≈ 40 MHz at both ends after parasitics) is kept.
- The hand bounds for the bank wiring and core-internal tank C are replaced by RC extraction
  of the accepted core + tank and bank cells.
- The fixed tank capacitance in core + tank is trimmed to absorb the measured parasitics
  (island routing for the direct bank–core pack + extracted bank + extracted core), balancing
  top and bottom margins. Band overlap over corners and the D20 V_tune window are re-checked.
  If the fixed capacitor is too small to absorb the parasitics, a finding to the owner.
- P2.7.2c continues with the direct bank–core re-pack (≈ 32–37 fF / side [HAND]), after the
  trim.

## 2026-11-17 — Fixed tank capacitor trim
- Extracted tank parasitics [PEX-RC]: core 20.6 / 23.7 fF, bank wiring 28.1 / 36.9 fF; budget
  97.5 fF / side with island routing 37 fF [HAND].
- Fixed tank capacitor trimmed 16 → 14.5 µm (192 → 157.7 fF): band margins top 102 / bottom
  93 MHz, overlap pass [SCH]. Accepted.
- D20 V_tune landing re-checked before the join; worst-corner PN [HAND] until P2.7.3.
- P2.7.3 extracts the inductor pad C and the bank MIM top-plate parasitics left out here.
- Chip work continues in github.com/Supermagnum/heimdall.

## 2026-11-17 — D20 landing with trimmed cfix
- With cfix 157.7 fF, D20 nearest-code landing: tt / ss within 0.25–0.95 V; ff 0.469–0.955 V
  [MODEL / SCH]. PN margin +4.5 dB [HAND].
- The landing gate is the per-corner compliance window accepted in P2.7.2c (pump INL ≤ 30 ps,
  |ΔI_cp| ≤ 10 %, lock UP, spur within limit), not the nominal 0.25–0.95 V. The ff landing at
  0.955 V is accepted if it is inside the ff compliance window with the spur within limit;
  otherwise cfix is nudged and band margins re-checked.

## 2026-11-17 — D20 ff landing, direct pack
- D20 ff landing 0.955 V accepted: inside the ff compliance window 0.457–0.970 V, INL 3.0 ps,
  spur −118.2 dBc [MODEL / SCH].
- Direct bank–core pack kept: DRC clean per group; island routing C 32.1 / 34.8 fF per side
  [HAND] within the 37 fF budget; outline 0.5733 mm² [GDS].
- Unique LVS not met. ct | tn | tp at placement is checked first against the LVS setup (the
  assembly must use the pin-only inductor GDS, as for core + tank); cmp | gnd | vdd soft
  connects are traced through the KLayout soft-connect report (well / guard-ring merging
  between blocks placed closer).

## 2026-11-17 — P2.7.2c tail escape
- Pin-only inductor LVS flow and power soft-connect fixes accepted; full direct pack DRC clean
  (density and SVaricap M1.b waived); island routing C 27.9 / 28.9 fF per side [HAND],
  outline 0.5225 mm² [GDS].
- Unique LVS blocked by the tail route (crosses core / bank). Fix: move the core + tail port
  to face the tail block (core + tank re-proven); no corridor between core and bank. Tail route
  length and C reported for P2.7.3.
- Final sign-off of vco_top includes the varactor dimension and finger scripts.

## 2026-11-17 — Tail route rejected, tail block next to the core
- Core + tank with east tail pin accepted (228a61b): DRC, KLayout LVS (pin-only), netgen,
  fab / LVS diff.
- Tail route of ≈ 1171 µm (w 2 µm, ≈ 117 fF [HAND]) rejected on electrical grounds: IR drop at
  4 mA, current density, tail-node C. The tail block is placed next to the core tail pin; small
  blocks and control ports move if needed. Low-current lines may be long; the 4 mA tail line
  may not.
- Tail-line targets [HAND, confirmed with PDK values]: length ≤ ≈ 150 µm, R ≤ ≈ 2.5 Ω,
  current density within the PDK limit at 125 °C, C ≤ ≈ 20 fF.

## 2026-11-17 — VCO island pack: varactor and detector
- tail_block west-face pin and the short tail line accepted (53b069e): L ≈ 69–91 µm,
  R ≈ 2.04 Ω at 125 °C, J 1.0 mA/µm, C ≈ 6.9 fF [PDK / HAND]. tail_block stays east of the core;
  not reshaped again.
- The varactor sits next to the tank (short, wide tn / tp, face pins where needed). The
  detector may sit further away with thin tap lines (gate loads only); its tap C counts in the
  island budget.
- Island tank C budget raised to ≤ 50 fF per side if needed, absorbed by a cfix re-trim with
  band margins (≥ 40 MHz both ends) and the D20 landing re-checked. Above 50 fF, a finding to
  the owner.
- gnd | vbp after the power step is root-caused before the join continues.

## 2026-11-17 — Varactor pins for symmetric tank routing
- Join place / power / ct / tail DRC clean; gnd | vbp fixed; ct on TM2 west of the spiral.
  Outline 0.4029 mm² [GDS]; tail line L 91 µm, R 2.70 Ω (125 °C), J 1.0 mA/µm [PDK / HAND].
- tn_tp mega-short caused by vco_var tn / tp pins at the same X (crossing, split layers). vco_var
  is re-proven with separate, mirror-placed tn / tp pins; both tank stubs on the same layer,
  equal length, no M1 taps. Detector moves if its power drops still block them.
- cfix re-trimmed for the resulting island C (≈ 39 fF per side, ≤ 50 fF allowed), with band
  margins and D20 landing re-checked.

## 2026-11-17 — Detector re-pin
- vco_var with mirror-placed pins accepted (ad495c2): DRC, KLayout LVS, netgen, dimensions,
  fingers. Equal TM1 tank stubs: C ≈ 49.2 / 49.2 fF per side, mismatch ≈ 0 [HAND].
- tn tap short (tn | vdd) caused by ampcal_det's vdd M2 at the tn site. ampcal_det is re-pinned:
  tn / tp face pins clear of vdd and hold, re-proven. Detector taps at minimum width.
- Island tank C stays ≤ 50 fF per side including taps; above that, a finding to the owner.

## 2026-11-17 — Detector re-pin accepted, rfcmim count
- ampcal_det with face pins accepted (2650677, 558cb20): DRC, KLayout LVS, netgen, fingers,
  rhigh. Detector taps at minimum width; island tank C 35.6 / 35.6 fF per side, mismatch ≈ 0
  [HAND], under the 37 fF that cfix 157.7 fF was trimmed for: no re-trim; band margins and D20
  landing re-checked at 35.6 fF.
- Unique LVS blocked by one missing rfcmim (24 schematic, 23 layout) and duplicate g1 / g2 pins;
  root-caused before the join continues.

## 2026-11-18 — rfcmim 24=24 and g1/g2 unique
- 24→23 at power: ampcal_det.gnd M3 column at det.left−4 (x≈−147) crossed two west-edge bank
  rfcmim (local x≈60); mids shorted to gnd → tp-gnd-gnd m=2 [TOOL / POWER_DROPS bisect].
  Fix: column at bank.left−6 (x≈−215); gnd spine extended west. Power extract 24 rfcmim, no m=2.
- Duplicate g1/g2: SVaricap PCell texts G1/G2 (layer 63/0) promoted as top ports and collided
  with bank g1/g2 under case-insensitive netgen [TOOL]. Fix: rename to vgp/vgn in assemble load;
  hierarchical spice ports match sch. No netgen duplicate-pin warning.
- Band at island 35.6 fF, cfix 157.7: top margin 104.0 MHz, bot 92.1 MHz [SCH]. D20 direction
  favorable (ΔC −1.4 fF vs trim); no cfix change.

## 2026-11-18 — VCO top LVS reference
- rfcmim 24 = 24 (detector gnd M3 moved out of the bank) and duplicate pins fixed. Band margins
  at island C 35.6 fF: top 104.0 / bottom 92.1 MHz [SCH], D20 OK; cfix unchanged.
- Sign-off reference for vco_top is the netlist exported from vco_top.sch, flattened, against
  the flattened extraction; not a netlist assembled from leaf LVS spice. Leaf mappings needed
  (SVaricap pins, inductor black box) live in the LVS setup, identical for KLayout and netgen.
- Every unmatched device or net is listed and explained; netlists are not edited to force a
  match.

## 2026-11-18 — One schematic for simulation, LVS and layout
- Flattened vco_top.sch reference and lvs_setup.tcl accepted (466de51); m-weighted placement
  counts match except one NMOS.
- vco_top.sch (bank b0..b2 cmim + rhigh, tail as dac_array units) is the design. The
  simulation netlist is generated from it; ideal or equivalent parts remain only where a tool
  does not converge, each listed with its reason. Band margins (≥ 40 MHz both ends), overlap,
  bank boundary step and D20 are re-run on it.
- Count differences are fixed where the error is (W snaps into the schematic; dummies in both
  or neither; layout-only devices removed or added as schematic dummies); netlists are not
  edited to force a match.

## 2026-11-18 — Last NMOS: LVS setup
- Simulation netlist from vco_top.sch accepted (0a2bb37); band margins at 35.6 fF top 106.6 /
  bottom 91.0 MHz [SCH]. Remaining ideals are test-bench inputs from outside the VCO (L2n0 EM
  model, CML stand-in load, DAC master current) and are supplied by real blocks at the
  synthesizer top; vvb_bias 0.3 V needs a stated on-chip source.
- Post-merge NMOS difference (65 vs 64, inventory 67 = 67) fixed in the shared LVS setup
  (source / drain permutation for every MOS device name and wrapper), applied to KLayout and
  netgen alike, after showing the circuits are identical. Fallback: D / S label swap on the
  schematic device, documented. A device is removed only if shown not to belong.

## 2026-11-18 — Varactor bypass merge, vvb_bias
- MOS identity 67 = 67 accepted [TOOL]; D / S permutation in lvs_setup.tcl.
- Extract drains of M$888 / M$899 are **separate** ($507 ≠ $571) [TOOL]. SVaricap remap does
  not join them. Merge cause: orphan shared gate `$589` (duplicate `vbp` pin text vs bank) plus
  shared S, and (under PDK parallel) hold mdtp/mdtn orphan sources `$551`/`$564` vs named
  tp/tn until tn_tp joins. Not a drain short. See `summary_p272c_varactor_bypass_stop.txt`.
- vvb_bias 0.3 V has no on-chip source: finding. Requirement written in `spec/vco-topology.md`
  §9 and `spec/pll-topology.md` §12 (≤ 8 nV/√Hz @ 100 kHz / 1 MHz, ±30 mV, ≈ 0 DC);
  supplied by the PLL bias generator at the synthesizer top unless the owner decides otherwise.

## 2026-11-18 — Intermediate LVS checks, vvb_bias requirement
- Varactor bypass merge root-caused [TOOL]: drains separate; gate net orphan (bank.vbp ↔
  var.vbp not yet joined) and hold sources floating until tn_tp. No setup rule added.
- Intermediate net groups pass when no two named nets merge; nets not yet routed may be open.
  Unique KLayout + netgen match is required only for the full join (as decided 2026-11-17).
- bank.vbp ↔ var.vbp is joined (one net name, duplicate pin text removed).
- vvb_bias requirement accepted: 0.3 V ± 30 mV, ≈ 0 DC load, ≤ 8 nV/√Hz at 100 kHz and 1 MHz,
  supplied by the PLL bias generator at the synthesizer top.

## 2026-11-18 — vbp join accepted, tail misroute
- vbp join accepted (8a06b8b): one vbp label, west strap, M$888 / M$899 gates on vbp, drains
  separate [TOOL]. Full join: 239 = 239 devices, 144 = 144 nets after merge.
- Tail misroute: tail_block.tail reaches tn; core.tail open. Fixed by routing the tail line
  clear of tn, a via stack to core.tail, one tail label; tail line L / R / C re-reported.
- Intermediate net-group check adds pin fan-out: each routed net reaches the same child pins
  as in the schematic.

## 2026-11-18 — Tail fixed, netgen unique; KLayout difference
- Tail line accepted: L 99 µm, R 2.35 Ω (125 °C), J 0.80 mA/µm, C ≈ 9.9 fF [HAND / PDK / GDS].
  Pin fan-out check in the join gate.
- Full join: DRC clean; netgen unique (239 devices / 144 nets); ct port and inductor
  fab / LVS check pass. KLayout unique fails.
- KLayout mismatches are listed with schematic and layout values. Case / reader differences
  are fixed in the KLayout setup; grid-level differences get a PDK-based tolerance in both
  tools; real size differences are fixed. If only a recorded KLayout limitation remains and
  every parameter is matched by script, netgen + connectivity is the gate.

## 2026-11-18 — P2.7.2c closed
- VCO top assembly accepted (e0b5e5a): DRC clean (density and SVaricap M1.b waived); KLayout and
  netgen uniquely match the flattened vco_top.sch (242 devices, 31 pins); inductor fab / LVS and
  varactor checks pass. KLayout setup: spice reader on both sides; PDK 0.01 µm grid tolerance in
  both tools.
- Step-2 checks at island C 35.6 fF pass [SCH]; PN [HAND] (PSS does not converge with island
  parasitics).
- Die tally uses the full-cell bbox 0.4624 mm² [GDS].
- P2.7.3 split: (a) extraction and frequency checks, (b) phase noise, (c) swing, D22 calibration
  and transient peak on the extracted netlist.

## 2026-11-18 — P2.7.3a accepted
- Magic full-RC extraction of vco_top; frequency checks on schematic devices + extracted wiring
  C / R lumped per net [PEX-RC lumped] (Magic svaricap is 2-terminal, full netlist not
  simulated). Tank wiring 62.5 / 68.2 fF, R 0.24 Ω (hand 96.2 fF).
- 15 corners pass (worst top 143 / bottom 78 MHz), overlap, boundary step and D20 pass.
  Accepted.
- Open for P2.7.3b: tail-node C (31.4 fF extracted, mixed with cbf area) separated from the
  filter node; varactor mapped to the 4-terminal PDK device where a fuller netlist is needed;
  inductor pad C separated from the substrate / MIM mix.

## 2026-11-18 — P2.7.3b accepted
- Post-layout VCO PN [PEX-RC lumped]: all five PSS / pnoise points converge and pass; worst ss
  85 °C 4.20 GHz −118.2 dBc/Hz at 1 MHz (+2.2 dB with bank +0.59 [SCH] and CML +0.5 [HAND] bounds;
  detector off in operation). L(100 kHz) −88.1 dBc/Hz.
- Duplex-offset PN worst VHF 175 MHz −137.8 dBc/Hz, +1.8 dB against −136 (was +2.8 dB [SCH])
  [MODEL]. The remaining 1.8 dB is the budget for the PLL / divider / LO-routing post-layout
  effects; those checks report against it.
- Tail-node C 9.55 fF (filter node separate). Full 17.5k-element PSS and in-PSS bank / CML
  devices not required for the gate.

## 2026-11-19 — P2.7.3c, VCO post-layout
- Accepted [PEX-RC lumped]: bottom-band swing ff / MIM worst / 85 °C 0.658 V ≥ 0.54 V; all
  corners ≤ 1.40 V steady; detector tank load ≈ 4.6 fF / side; D22 search 30 / 30 pass; wake
  130 µs ≤ 150 µs [MODEL].
- Transient peak (1.250 V, against 1.4935 V [SCH] at the same corner) not yet accepted: the
  measurement point (search trial bit 3 / code 24) and the test-bench changes (Rtb_op 1 MΩ,
  Cctl omitted) are explained, or the peak is re-run as in the schematic case.
- P2.7.4 starts with a plan run; the UHF LO-chain noise floor (−150.1 dBc/Hz against −150 [SCH /
  HAND]) is estimated with layout parasitics before the divider is drawn.

## 2026-11-19 — P2.7.3 VCO complete; divider noise floor
- Transient peak accepted: measured mid-search (bit 3 / code 24), peak + 3σ 1.249 V ≤ 1.50 V
  [PEX-RC lumped, MC N = 5; N = 20 re-run as a check]. Rtb_op only on the detector SF bias in the
  test bench; Cctl included. P2.7.3 VCO post-layout complete.
- Dividers are captured in xschem (real CML tails and bias, SVG / PDF) before layout; the
  simulation netlist is generated from it.
- UHF LO-chain floor with estimated clock wiring C (≈ 12–15 fF / side) fails (≈ −147.8 dBc/Hz
  [HAND scale] against ≤ −150). Fix chosen from a per-stage noise breakdown on the xschem
  netlist; current added only to the dominant stage(s). Target ≤ −151 dBc/Hz with C_ck 15 fF;
  total LO current reported against D7 (≤ 10 mA).

## 2026-11-19 — Divider floor fix sizing
- UHF floor with C_ck 15 fF reaches −154.7 dBc/Hz at I_latch 0.75 mA [HAND-scale / TIE], but
  LO current at VHF is 10.69 mA against D7 ≤ 10 mA. Not accepted; D7 is not raised.
- Current is sized to the target (UHF ≤ −151 dBc/Hz with C_ck 15 fF) and added only on UHF-path
  stages; VHF-only stages keep their current if the VHF floor meets its own requirement.
- VHF chain at ss is checked first (divides, maximum frequency, duty cycle, phase errors).
- The VCO peak MC is re-run once at N = 20 after the parse fix; stray background jobs are
  stopped.

## 2026-11-19 — VHF ÷3 headroom at ss
- With real MOSFET tails, the CML ÷3 latch does not toggle at ss / 1.08 V / 125 °C [SCH]
  (34eb638); ideal tails passed. Cause: headroom.
- Fix order: (1) headroom budget per device at the failing corner, and the divider supply's
  real slow-corner value (LDO simulated corner if it is an LDO rail); (2) tail transistor
  resized for lower V_dsat; (3) lower swing via R_L if the next stage keeps ≥ 0.5 V-per-side
  clock; (4) topology change (unstacked ÷3 logic) only with owner approval.
- Then the divider current sizing continues (2026-11-19 "Divider floor fix sizing").

## 2026-11-19 — VHF ÷3: clock common-mode first
- Headroom budget [SCH]: ÷3 latch tail in triode (V_DS ≈ 83 mV against V_dsat ≈ 215 mV) at
  ss / 125 °C; tail widening (×6) and lower latch R_L do not fix it. Divider supply is the
  VR_ANA1 pad (ss ≈ 1.108 V [HAND]); checks at 1.108 and 1.08 V.
- Before any topology change, the clock common-mode at the ÷3 clock pair is tested (ideal
  level-shift sweep). If raising it fixes the divider, it is set by lower buffer swing (≥ 0.5 V
  per side kept) or AC coupling with a gate bias. A topology change (unstacked / folded / MCML)
  only if the clock CM does not fix it, with numbers, for the owner.

## 2026-11-19 — VHF ÷3: combined fix before topology
- Clock CM alone (ideal shift 0.35–0.80 V) does not fix the ÷3 at ss / 125 °C: tail V_DS
  0.05 → 0.18 V against V_dsat ≈ 215 mV [SCH]. Tail widening alone does not fix it either.
- Next: both together — wider tail (lower V_dsat) and raised clock CM — first with an ideal
  shift, then as a schematic change (AC coupling into the ÷3 clock pair with gate bias, wider
  tail). ÷3 only; ÷2 stages unchanged.
- If the combination fails: topology change on the ÷3 only; owner preference tail-less clock
  pair, provided floor and D7 hold at every corner; otherwise folded PMOS-load. Boosted sink
  and MCML not preferred.

## 2026-11-19 — VHF ÷3: diagnosis before topology
- Wide tail + raised clock CM fails at all points [SCH]. Tail-less ÷3 divides at ss 3.12 GHz
  (1.108 and 1.08 V) but not at 1.05 V or at 4.20 GHz, where the buffer delivers 0.38 V / side.
  Higher VCO swing is not allowed (D22, 1.40 / 1.50 V limits).
- Next run diagnoses before any build: ÷3 pass / fail and buffer swing against clock frequency
  at ss (tailed and tail-less); the re-ordered VHF chain (÷2 first, ÷3 at ≤ 2.1 GHz) including
  whether it can provide the phases the VHF mixer needs; an option table (corners, supply
  margin, current against D7, area, phases / duty) for tail-less + faster buffer, folded
  PMOS-load and the re-ordered chain. The owner chooses from that table.

## 2026-11-19 — VHF ÷3 topology: tail-less CML
- VHF ÷3 becomes a tail-less CML latch (common low-voltage high-speed divider practice); chain
  order kept (÷3 first, Johnson ÷8 for the 8 phases). Folded PMOS-load and re-ordering not
  taken.
- Supply margin from the real VR_ANA1 minimum: LDO simulated at ss / 125 °C with the
  divider / buffer load, plus IR drop of the supply route; replaces the 1.08 V / 30 mV
  assumptions.
- LO buffer sized to deliver ≥ 0.5 V / side at 4.20 GHz at that minimum; VCO swing unchanged
  (D22).
- LO current against D7 reported after the UHF-path-only sizing; an overrun comes to the owner
  with numbers.

## 2026-11-19 — Tail-less ÷3 accepted, D7 deferred
- Tail-less ÷3 accepted [SCH]: VR_ANA1 V_min 1.181 V (ss / 125 °C, VHF load, route IR), V_max
  1.208 V; buffer B2 = 4 gives 0.516 V / side at 4.20 GHz at V_min; all UHF / VHF corners
  divide, UHF I/Q ≤ 0.33°, f_max ≈ 5.2 GHz, MC 20 / 20. Floors UHF −154.7, VHF −158.6 dBc/Hz.
- D7 not decided yet: VHF 10.69 mA [HAND] uses an estimated tail-less ÷3 current and 0.75 mA in
  every latch. First the tail-less current is simulated and latch / converter / logic currents
  are sized down to the floor targets with ≈ 1 dB margin; the owner decides D7 only if VHF is
  still over 10 mA.
## 2026-11-19 — Divider current sizing accepted
- Measured currents and sizing accepted [SCH]: VHF I_latch 0.30 mA, UHF 0.75 mA, B2 = 4. LO
  totals UHF 8.18 mA, VHF ss 8.66 mA (D7 ≤ 10 mA met). Floors UHF −154.7, VHF −159.1 dBc/Hz.
  f_max at ss ≈ 4.8 GHz. Noise test bench fixed (60 ps was a test-bench error).
- Before layout: VHF ff / 125 °C re-checked at the final currents; the Monte Carlo phase error
  (max 0.51° against 0.46° from P2.4) is assigned to its path (UHF I/Q or VHF 8-phase) and
  compared with the derived image / harmonic-rejection requirement.
- Divider layout gate: extracted wiring C per clock net ≤ 15 fF / side (the floor assumption).
## 2026-11-19 — Divider pre-checks, first latch layout
- VHF ff / −40 and ff / 125 °C at V_min / V_max, 3.12 / 4.20 GHz: all divide, max |φ| ≤ 0.08°,
  LO ≤ 9.79 mA [SCH]. MC 0.51° is the VHF 8-phase error, within ≈ 1° for HR3 (60 dB with board
  filtering); UHF I/Q ≤ 0.33°. Accepted.
- cml_latch_uhf not accepted: DRC M1.b, LVS shorts (same class as the first vco_xc_pair).
  Re-built with the documented VCO method (pair cell first, pcell S / D order checked, no M1
  across opposite S / D, gates contacted off active).
- Divider leaf cells get xschem schematics (SVG / PDF) matching lo_vhf_top; their netlists
  are the LVS reference.

## 2026-11-19 — Divider leaf cells, latch progress
- Leaf xschem cells accepted (cml_latch_uhf, cml_latch_vhf_tl, cml_diff_pair, lo_buffer,
  lo_bias; SVG / PDF). cml_diff_pair and cml_pair_loads accepted (DRC, KLayout LVS, netgen,
  fingers; clock C ≈ 2.29 fF / side [HAND / GDS]).
- Divider tops become real hierarchies of the leaf cells (converter, Johnson / phase, TSPC
  leaves added); simulation netlist and LVS reference generated from them, checked once against
  the accepted flat netlist, which then stops being a source.
- Latch continues bottom-up: tail, regenerative pair, full latch; then the tail-less ÷3 latch.

## 2026-11-20 — CML latch join method
- cml_tail accepted standalone (DRC, KLayout LVS, netgen). Divider hierarchy accepted: tops
  built from leaf cells, flat netlist superseded; VHF tt / ss sanity |φ| 0.09° / 0.11° [SCH].
- Latch sub-cell joins use a pin plan made before drawing: each shared net on one face and
  layer of each sub-cell, joins by abutment or straight stubs in the gaps, no metal through
  child cells.

## 2026-11-20 — CML latch sub-cells
- Pin plan accepted; cml_diff_pair, cml_pair_loads, cml_tail re-proven; pair_loads + tail join
  clean (s = tail drain, no merges, pin fan-out unique); cml_regen_xc proven.
- Regenerative pair placed so its E-face d1 / d2 pins meet pair_loads directly; pin plan updated.
  Re-face to W only if that placement breaks output symmetry, the 15 fF budget, or the tail /
  clock / output access.


## 2026-11-20 — Divider cells: pins on the cell boundary
- cml_clk_pair accepted (DRC, KLayout LVS, netgen, fingers). cml_latch_uhf not yet accepted
  (qn | qp merge on join).
- Leaf cells get their join pins on the bounding-box face given by the pin plan; parents join
  with short gap stubs only, no reach-in. cml_pair_loads, cml_regen_xc (E face kept), cml_clk_pair
  and cml_tail are updated and re-proven. All remaining divider cells are drawn this way from the
  start.
- Longer qn / qp stubs (≈ 6–9 µm) accepted if the latch stays within the 15 fF budget.


## 2026-11-20 — cml_latch_uhf accepted (connectivity)
- cml_latch_uhf accepted for DRC, KLayout LVS, netgen and fingers; gap stubs only, qn / qp stub
  1.5 µm [GDS]. Leaf face-pin cells re-proven.
- Wiring C on the clock, qn / qp and tail nets is extracted per net (wiring only, devices
  excluded) before more divider cells are drawn. Clock nets must leave room within ≤ 15 fF / side
  for the assembly; otherwise the latch is tightened first.


## 2026-11-20 — Divider latches accepted
- cml_latch_uhf and cml_latch_vhf_tl accepted: DRC (density waived), KLayout LVS, netgen,
  fingers, render. Clock wiring C ≈ 0.6–0.7 fF / side per latch, + ≈ 0.9 fF assembly [PEX-RC /
  HAND], within 15 fF / side.
- Wiring C for divider cells includes wire-to-substrate and coupling C; only device C
  (gate / junction, in the schematic) is excluded.
- Remaining divider cells in order: cml_nor_vhf, cml_conv, tspc_dff, Johnson / phase, lo_buffer,
  then the band tops; same method (xschem leaf, pin plan, pins on face, gap stubs, both LVS tools,
  fingers, wiring C per net, render).


## 2026-11-20 — Divider wiring C, NOR rebuild
- Wiring C with substrate + coupling accepted as the method [PEX-RC]: latch clock nets
  ≈ 3.4–8.4 fF / side (+ 0.87 fF assembly [HAND]) within 15 fF; qp / qn ≈ 18–23 fF, ta ≈ 17.5 fF.
- The UHF / VHF floors are re-simulated with the extracted wiring C on all latch nets (clock,
  qp / qn, tail), since latch outputs drive the next stage. Pass: UHF ≤ −151 dBc/Hz (≥ 1 dB
  margin to −150), VHF at its requirement; otherwise the latch outputs are tightened before more
  cells are drawn.
- cml_nor_vhf rebuilt with the latch method; each new cell starts with a written check against
  the rules in spec/p27-layout-notes.md.


## 2026-11-21 — cml_conv leaves
- Inverter leaves accepted (lo_inv_05_1 … lo_inv_45_9, lo_inv_9_18 as 2 × 45_9): DRC, KLayout LVS,
  netgen. The 9 / 18 inverter is two parallel half-size devices in schematic and layout.
- cml_conv assembly not accepted (parent stubs / rails across child faces; TM1.a / b on cmim stubs).
  Re-assembled by a pin plan with gap stubs only; MIM connections at legal TM1 width / spacing.
  Assembly scripts check that no parent shape overlaps a child cell's area.

## 2026-11-21 — cml_conv parent routing
- lo_inv_9_18 as m = 2 in schematic and layout; assembler guard accepted (no parent metal in
  child areas).
- cml_conv parent-to-parent shorts (gnd | vcv merge) are fixed by the VCO routing rule: no parent
  M1; supplies on their own layer; one direction per signal layer; gap stubs down to child
  pins. Then rebuilt net group by net group with LVS after each.

## 2026-11-21 — cml_conv connectivity, DRC
- cml_conv connectivity accepted: built power → ac_p → ac_n → xc → taper with no merges; KLayout LVS
  and netgen unique; area 0.01589 mm² [GDS]; running divider ≈ 0.0456 mm².
- Non-density DRC (M1.b, M2.b, TM1.b, V1 / V2 width / space) is fixed, not waived, before cml_conv
  is accepted.
- Wiring-C extraction fixed so gnd is bound (gnd showed 0 fF).

## 2026-11-21 — cml_conv accepted
- cml_conv accepted (72818ba): DRC clean (density waived), KLayout LVS and netgen unique, fingers,
  render; 0.01591 mm² [GDS]. Wiring C [PEX-RC]: dp / dn 3.49 fF, y 10.24 fF, vcv 52.1 fF, gnd bound
  as substrate reference; cmim plate C (3 × 50 fF) listed separately.
- Finger-count script counts each device once and compares for equality.
- Running divider area 0.04565 mm² [GDS].

## 2026-11-21 — tspc_dff accepted
- tspc_dff accepted (6241dc7): DRC clean (density waived), KLayout LVS and netgen unique, fingers
  (equality), render; 0.00600 mm² [GDS]; wiring C ck 12.4, d 13.2, q 22.4 fF [PEX-RC]. Running
  divider 0.05165 mm².
- At the Johnson / retimer assembly, the total extracted load on the converter output y (all TSPC
  clock inputs + routing) is compared with the floor and phase-error simulations; if higher, the
  UHF / VHF floors and the I/Q / 8-phase errors are re-run with it.

## 2026-11-21 — Johnson leaves, clock load on y
- lo_nand2 (0.00105 mm², y 7.56 fF) and tspc_dff_r (Wp = 4, ck 12.39 fF, 0.00630 mm²) accepted
  [PEX-RC]. Running divider 0.05900 mm² [GDS].
- The load on the converter output y (≈ 74 fF from six TSPC clocks + spine [PEX-RC × HAND], against
  15 fF assumed) is simulated against the UHF / VHF floors and phase errors before the Johnson
  layout continues. If it fails, the cheapest fix (tighter TSPC clock wiring, larger converter
  output stage, or local clock buffers) is chosen on current and floor.
- lo_johnson_uhf netgen device loss (inverter NMOS W = 0.5) root-caused and fixed in the existing
  floorplan.

## 2026-11-22 — Divider band-top blockers
- cml_dff_uhf (0.03305 mm²), cml_dff_vhf (0.02620 mm²), cml_div3_vhf (0.07618 mm²) accepted (DRC,
  KLayout LVS, netgen) [GDS / TOOL].
- Leaves with inset join pins (lo_buffer ckp / ckn, Johnson x_clk / x_p* / vdg, cml_div3_vhf ck /
  nb_lo) get face escapes inside the leaf and are re-proven; the parent / child guard is not
  relaxed.
- lo_bias added to the divider inventory; its orphan PMOS bulk (n-well without a vdd tap) is fixed.
  The inventory is checked against every instance in the divider tops.
- Divider footprint re-totalled against the floorplan estimate (0.05–0.08 mm²) and the die.

## 2026-11-22 — Divider area and clock load
- Leaf face escapes and lo_bias accepted; inventory complete. lo_johnson_vhf proven (DRC, LVS,
  fingers) but x_clk wiring C 450.73 fF [PEX-RC], against ≈ 74 fF estimated when the y-load check
  passed: that pass no longer stands.
- Divider leaf sum 0.548 mm² [GDS] not accepted; the floorplan estimate is not replaced yet. The
  y-load the divider tolerates is found by simulation (floors, I/Q, 8-phase), and the Johnson cells
  and cml_div3_vhf are compacted to meet it (short clock spine, tight placement). If no compact
  layout meets it: local clock buffers or a stronger converter output stage, with current against
  D7, for the owner.
- face_allow 0.55 µm allowed only for stubs landing on face pins.

## 2026-11-22 — Johnson VHF clock trunk: C still over budget
- Clock-load sweep [SCH]: UHF max PASS Cy **300 fF**, VHF **450 fF**; clock-net budget
  **250 fF** (= 300/1.20) [SCH×HAND]. See `analog/lo/layout/p274b/out/summary_p274c_clk_sweep.txt`.
- lo_johnson_vhf rebuilt with per-row M2 → vertical M3 trunk: DRC (density waived) / KLayout LVS /
  netgen / fingers PASS; area 0.23869 mm² [GDS]; x_clk **327.00 fF** [PEX-RC] (was 450.73).
  Still **+77 fF over** the 250 fF budget. GAP=3 and folded ring not landed (M3.b / parent-child).
- **Stop for owner (D7):** (a) local ck buffers (~+0.15–0.3 mA [HAND]), (b) stronger converter
  output (~+0.1–0.2 mA [HAND]), (c) further layout pack, or re-sweep SCH at 327 fF and revisit
  the budget. Do not raise D7 without the owner. UHF Johnson / div3 compact deferred until this
  gate clears.

## 2026-11-23 — Clock load: stronger converter output
- lo_johnson_vhf with M3 trunk proven (ab06825; DRC, LVS, netgen, fingers); x_clk 327.00 fF
  [PEX-RC] against the 250 fF budget (sweep limit −20 %).
- Fix (D7 option b): larger last stage of the converter output taper; the load sweep is re-run
  with it and the budget re-set at the new limit −20 %. Measured x_clk + band-top routing estimate
  must fit it. Added current reported against D7 (≤ 10 mA). Margin is not reduced.
- Also: TSPC internal clock wiring tightened if it lowers x_clk without other changes.
- Local clock buffers (a) only if (b) cannot meet the budget, for the owner.

## 2026-11-23 — CKDRV=2 tried; UHF Cy limit not raised — stop for (a)
- Converter taper ×2 (cv3 6/12, cv4 18/36 µm): cml_conv DRC/LVS/netgen/fingers PASS; area
  0.02020 mm² [GDS]. ΔI_conv +0.26 mA UHF / +0.19 mA VHF [SCH]; D7 still PASS (≤ 10 mA).
- Sweep with CKDRV=2: UHF max PASS Cy **250 fF** (phase FAIL at 327/400/450); VHF PASS to 450.
  Budget **208.3 fF** [SCH×HAND] — worse than the prior 250 fF. Need 327+40≈367 fF FAIL.
- TSPC bay shorten: ck **12.383 → 11.938 fF** [PEX-RC] (~−5 fF on 12× Johnson if applied).
- **(b) does not meet the budget.** Local buffers (a) evaluated [HAND]: converter sees ~15–25 fF;
  ΔI ~0.15–0.3 mA; skew/noise risk on 8-phase / I/Q. Owner chooses (a) with a skew gate, or
  another path. Do not raise D7. See `summary_p274c_ckdrv2_stop.txt`.

## 2026-11-23 — Clock budget per band
- cml_conv with CKDRV = 2 (0.02020 mm²) and tightened TSPC ck (11.94 fF) proven [PEX-RC / TOOL]; LO
  typ 9.20 / 9.70 mA (D7 met).
- The clock-load budget is set per band (own converter and Johnson per band), not as the minimum
  of both. UHF: passes to 250 fF (functional edge) → ≈ 208 fF budget. VHF: passes to ≥ 450 fF; the
  sweep is extended to find its limit.
- lo_johnson_vhf x_clk 327 fF + band-top estimate checked against the VHF budget; lo_johnson_uhf
  compacted and extracted against the UHF budget. Local clock buffers only for a band that fails
  its own budget. CKDRV = 2 kept only if it helps the band that needs it.

## 2026-11-23 — Per-band Cy budgets met; CKDRV=1 kept
- VHF Cy extend 450–600 fF: both CKDRV=1 and 2 **PASS** all points → budget **500 fF** each
  [SCH×HAND]; hard fail limit not found above 600. Chosen CKDRV=1 (2 does not raise budget).
- UHF stays CKDRV=1 budget **250 fF** (CKDRV=2 → 208). `cml_conv` reverted to CKDRV=1
  (**0.01591 mm²**) [GDS/TOOL].
- `lo_johnson_vhf` x_clk **319.93 fF** + 40 = **359.93** ≤ 500 **PASS**; `lo_johnson_uhf`
  **183.68** + 40 = **223.68** ≤ 250 **PASS** [PEX-RC×HAND]. Local buffers **not** required.
- `cml_div3_vhf` GAP=3 **0.07432 mm²** PASS. Next: band tops. See
  `summary_p274c_perband_budget.txt`.

## 2026-11-23 — Per-band clock budgets met
- Both bands at CKDRV = 1, no local clock buffers; LO typ 8.93 / 9.51 mA (D7 met) [SCH].
- UHF: x_clk 183.68 fF [PEX-RC] + 40 fF band-top estimate = 223.68 fF against 240 fF (300 fF limit
  −20 %). VHF: 319.93 + 40 = 359.93 fF against 500 fF (passes to ≥ 600 fF) [SCH / PEX-RC / HAND].
- lo_johnson_uhf, lo_johnson_vhf and cml_div3_vhf (0.07432 mm²) accepted (DRC, KLayout LVS, netgen,
  fingers).
- Band-top gates: extracted y-net C per band within its budget (UHF ≤ 240 fF); LO phase outputs
  with matched routing, C per phase and worst mismatch reported.
- One `cml_conv` (CKDRV=1) cell, instanced twice (UHF and VHF tops).

## 2026-11-23 — Band-top placement
- lo_uhf_top first build (0.462 mm² [GDS]; M3.b; LVS 92 vs 88 nets) not accepted.
- Band tops re-placed compactly before debugging: converter beside the Johnson (shortest y),
  Johnson phase outputs facing the mixer edge (south), buffer toward the VCO, bias tucked in.
  Footprint target close to the sum of the leaf cells plus channels.
- Built one net group at a time with DRC + both LVS tools after each; first merge stopped and
  traced.

## 2026-11-27 — UHF top: missing device, footprint
- lo_uhf_top DRC clean, no mega-shorts; unique LVS fails (layout 87 NMOS / 91 nets against 88 / 92).
  Likely cause: y joined directly to x_clk where the schematic has a device between them. Fixed so
  layout and schematic agree (layout corrected, or schematic corrected and re-simulated); the gap
  is not accepted.
- Footprint 0.599 mm² against 0.192 mm² of leaf cells not accepted. Supplies as a mesh on upper
  metal over the cells, channels sized by track count; target ≈ 1.3–1.5 × the leaf sum.

## 2026-11-27 — UHF top floorplan
- y and x_clk are one net in the schematic; the 88 / 87 NMOS difference was an m = 2 merge (87 = 87
  after merge). Schematic and layout y-join kept.
- Supplies on a TM2 mesh over the cells (leaves use no TM2), with vias dropped onto cell supply face
  pins, no separate via columns. TM2 mesh kept out of the inductor EM keep-out and the chip-art
  TM2-free region.
- Buffer placed against cml_dff_uhf so the CML clock is a gap stub.

## 2026-11-28 — UHF top supplies and stack
- Over-cell TM2 mesh dropped for the band tops: with several supply domains it merges domains or
  crosses children. Supplies as straps in the channels, one track per domain (as in cml_conv).
- Buffer stacked north of cml_dff_uhf, ck pins moved to the N / S faces (both leaves re-proven);
  footprint target ≈ 0.27 mm².

## 2026-11-28 — VHF top and die accepted
- lo_vhf_top accepted (4c9fb61): equal-length phase routing; unique LVS; 0.76004 mm² [GDS]; x_clk
  330.49 fF. Phase C 48.2–57.2 fF (16.7 %, leaf Johnson spread); Δφ 0.263° [HAND] → 0.773° linear /
  0.574° RSS with MC, ≤ ≈ 1°. Leaf Johnson matching only if the P2.7.4d simulated phase error
  exceeds 1°.
- Die re-total ≈ 4.92 mm² of 6.25 (21 % margin) accepted as provisional: RX / TX, PLL and pads are
  [HAND]. Divider compaction slack (UHF ≈ 0.20, VHF ≈ 0.42 mm²) kept in reserve. VCO and divider
  placement coordinates recorded.

## 2026-12-10 — VR_LO start-up, amp pair
- VR_LO start-up robust without the sequencer bypass [SCH]: regulates at ss / 125 °C, tt, ff / −40 °C in ≈ 201–208 µs;
  supply-dip re-enable recovers; no start-up aid. The DC-OP miss is a solver issue. Normal wake uses the bypass.
- Amp pair collapse (d1 | gnd | t | vg | vref) from coincident north pins, M1 gate / tap corridors, and tap M1 into the
  active area. Re-built with separated pins, gates contacted off active, and a closed p+ tap ring with gnd M1 on the
  ring only (taps stay tied to gnd in metal).

## 2026-12-10 — P2.7.4d: VHF phase and division
- Parent (supply star + tops) accepted: DRC clean, KLayout LVS and netgen unique after fixing overlapping tops; 3.59393 mm²
  [GDS]; IR minimum 1.2316 V.
- P2.7.4d passes corners, f_max (4.83 GHz at ss), VHF all-16 start-up, UHF MC (100 / 100, 0.817°) [SCH + PEX-RC]. VHF MC
  N = 100 at ss / 4.20 GHz / V_min fails: 8-phase mean + 3σ 1.823° (≈ 1° gate) and 99 / 100 division.
- The deferred VHF Johnson true-phase C matching is now done (trigger met); target a few-percent spread. The failing seed is
  diagnosed by waveforms and per-block mismatch bisection and fixed. The ≈ 1° gate and 100 / 100 division are kept.

## 2026-12-11 — P2.7.4 dividers complete
- P2.7.4d passes on the extracted tops [SCH + PEX-RC]: VHF ÷3 I_latch 0.35 mA (seed 1596387604 wrong-mode fixed); VHF
  Johnson phase C matched (leaf 1.00 %, top 0.89 %); VHF MC 100 / 100, 8-phase mean + 3σ 0.983°; UHF MC 100 / 100; floors
  UHF −151.1 / VHF −157.4 dBc/Hz; swing 0.611 V / side; D7 typical VHF 10.83 mA; UHF random start 16 / 16. P2.7.4 complete.
- Thin margins carried forward: UHF floor 0.1 dB to the −151 gate; VHF 8-phase 0.017° to ≈ 1°. Later steps re-check them if
  they touch the dividers.
- Die re-total with the matched VHF top (1.14511 mm²) before the die-size decision.

## 2026-12-11 — P2.7.5a plan; die size deferred
- Die re-total with the matched VHF top ≈ 5.41 mm², margin ≈ 13.5 % [GDS / HAND]. Target stays 2.5 × 2.5 mm; if the margin
  falls below ≈ 10 % after the PLL layout, the divider compaction reserve (≈ 0.6 mm²) is used first; die growth decided after
  RX / TX estimates firm up.
- PLL plan accepted: analog cells (CP, PFD, OTA, bias, hold, monitor, LF with C2 465 pF thin MOS ≈ 0.062 mm²) by the leaf
  method; digital (MMD, Σ-Δ, lock detector, band calibration) through LibreLane (Yosys + OpenROAD). Placement NE of the VCO;
  CP on VR_ANA1.
- pll_cp rebuilt from proven leaves (pins on M2 faces, parent M2 / M3 only).

## 2026-12-11 — pll_cp core accepted
- pll_cp rebuilt from leaves (mir, ref, sw) accepted: DRC clean, KLayout LVS and netgen unique, fingers; 0.0945 mm² [GDS].
  drv (0.0318) and rr_ota (0.0303 mm²) proven as leaves.
- Full charge pump ≈ 0.19 mm² against ≈ 0.14 mm² budgeted for the whole PLL + LF; die margin re-totalled after the PLL is
  placed (trigger ≈ 10 %: divider reserve first).

## 2026-12-11 — PLL area; Miller caps in LVS
- Full pll_cp (0.2577 mm², 69 MOS) and pll_pfd (0.1794 mm², 68 MOS) pass DRC, KLayout LVS, netgen, fingers [TOOL].
- Area overhead from per-leaf rings and 10 µm gaps is reduced before further PLL blocks: gaps to the M2 / M3 rule minimum,
  shared gnd rings between neighbouring leaves; CP and PFD compacted; die re-totalled.
- OTA Miller capacitors (ccm, cdm) are drawn and checked in LVS, not omitted.

## 2026-12-11 — Die size 2.6 × 2.6 mm (provisional until package check)
- Die target changed from 2.5 × 2.5 to 2.6 × 2.6 mm (6.76 mm²). With the PLL at its placed bbox (pll_analog_top 0.5303 mm²
  after repack, 1.40 × leaf sum), the tally is ≈ 5.919 mm²: margin ≈ 12.4 % on 2.6 × 2.6 (≈ 5.3 % on 2.5 × 2.5) [GDS / HAND].
- Chosen over divider compaction: verified divider gates (UHF floor, VHF phase) stay untouched; RX / TX areas are still
  [HAND] and likely to grow.
- Provisional until the owner confirms the 2.6 mm die fits the SX1255-compatible package (MLPQ-W 5 × 5 mm, 32 leads,
  exposed pad) from the package datasheet / assembly house. If it does not, divider compaction is the fallback.
- Die area is counted at placed footprints (not leaf sums) for every block.
- PLL digital split: the MMD 2/3 cells (up to 2.2 GHz), the band-calibration measurement counter on f_VCO / P, and any
  counter that fails static timing at ss in standard cells are custom cells (TSPC / CML). LibreLane keeps Σ-Δ, lock detector,
  band-calibration SAR and the slow counters.

## 2026-12-11 — Dummy OTA layout matched step-2 b=3
- Dummy OTA output mirrors match step-2 `rr_ota("db", ..., b=3)`: mpa1o w=6, mnc2o w=3, mnb1o w=3, mpd2o w=6 (l unchanged, ng=1). Replica stays b=1. Layout matched step-2 b=3.

## 2026-12-11 — PLL analog blocks; die margin below trigger
- PLL analog blocks accepted (a965010): cp 0.1309, pfd 0.0098, hold 0.0067, bias 0.0785, window 0.0289, vtune_mon 0.0326,
  lf 0.1196 mm² (sum 0.407) [GDS]; dummy OTA matches step-2 (b = 3). Die ≈ 5.712 mm², margin ≈ 8.6 % [GDS / HAND].
- Order changed: the PLL is packed and assembled first (loop filter packing, shared rings), and the digital PLL area
  estimated, before touching the divider tops (their compaction would require a full P2.7.4d re-run on thin margins).
- If the margin is still below ≈ 10 % after that: owner decides between divider compaction and a larger die (e.g.
  2.6 × 2.6 mm, package cavity checked).
- `pll_rr_ota_db` and full `pll_cp` re-proved: DRC, KLayout LVS, netgen, fingers pass. CP area stays 0.1309 mm² [GDS].
- Hold leaf proved (0.0067 mm²). Wide TG PMOS is ng=3, W=19.98 µm (pcell max finger 10 µm, grid snap). Start-up pull-up l=20 µm is two series l=10 µm devices (pcell max L). Bias leaf proved at 0.0785 mm² (37 MOS, DAC included).

## 2026-12-11 — PLL analog top; LF packed; digital area; margin still under trigger
- pll_lf packed 0.1196 → **0.0909 mm²** (caps 0.0620) [GDS]; DRC / both LVS / fingers PASS. Floor near 0.091 from
  30 µm pcell clamp + 2 µm row pitch (tighter pitch merges columns in the extractor).
- pll_analog_top assembled (LEAF_GAP 2 µm, shared rings, parent M2/M3 only): DRC / KLayout LVS / netgen / fingers PASS;
  placed bbox **0.9672 mm²** [GDS]; leaf sum **0.3783** [GDS]. Die row uses the leaf sum until a tighter pack removes
  bias×LF whitespace.
- Digital PLL (MMD / Σ-Δ / lockdet / bandcal) LibreLane Classic through CTS: core **0.0568 mm²**, DEF **0.0674 mm²**
  [TOOL]. afe_seq and 2.2 GHz timing not in this estimate.
- Die re-total ≈ **5.744 mm²**, margin ≈ **8.1 %** of 2.5 × 2.5 [GDS / TOOL / HAND] — still under ≈ 10 % trigger.
  Package cavity / max die for 2.6 × 2.6 not stated in-repo (info only). **Owner decides** divider compaction vs larger die.

## 2026-12-11 — PLL compacted
- pll_cp 0.1309 mm² (incl. Miller caps Cccm 5 pF, Ccdm 10 pF, both in LVS) and pll_pfd 0.0098 mm² after compaction (leaf gap
  2 µm, shared p+ rings): DRC, KLayout LVS, netgen, fingers pass [GDS / TOOL]. Die ≈ 5.55 mm², margin ≈ 11.2 % [GDS / HAND].
- Remaining PLL blocks use the compact method from the start.
- Dummy OTA resolved: layout matched step-2 b=3 (see the entry above).

## 2026-12-10 — Divider supply star; P2.7.4d before parent LVS
- Divider supply star from VR_LO: IR worst 16.5 mV (VHF vdv), domain minimum 1.2312 V at ss / 125 °C (V_LO 1.2415 V, TM2
  10 µm) [SCH / PDK]; band tops (UHF 0.33465, VHF 1.07907 mm²) unique LVS with apron pins.
- P2.7.4d runs now on the extracted band tops at V_min 1.231 V. The parent (star + tops) LVS is fixed in parallel: the 458
  / 453 device difference named and resolved, M3.b near lo_buffer fixed in the parent routing, port names aligned.
  P2.7.4 closes only when both are done.

## 2026-12-10 — VR_LO assembled; die margin
- VR_LO assembled (parent gnd on M4, via stacks at gnd face pins; M2 / M3 signals): every net group clean; full join
  KLayout LVS and netgen unique; fingers; 0.1778 mm² [GDS]; leaf gap 10 µm.
- Die margin 14.7 % (5.33 of 6.25 mm²) accepted for now. Die size is decided when the PLL layout and RX / TX estimates are
  firmer: divider-top compaction reserve (≈ 0.2 + 0.4 mm²) or a larger die, owner decision.

## 2026-12-10 — VR_LO assembly: gnd on its own layer
- VR_LO assembly groups gnd → vin → vout → enables pass (DRC, guard, no named merges) (fbc4a30, edbd401); bias stops on
  gnd | vref, where the parent gnd M3 ladder crosses every M3 signal path.
- Parent gnd moves to its own layer (M4, after confirming it is free in the leaves), with via stacks only at the leaves'
  gnd face pins in the gaps; M2 / M3 stay for signals. Assembly re-run from the gnd step.
- **Done:** leaf M4 free in gaps (`summary_layer_check_vr_lo.txt`); parent gnd on M4; all eight groups
  gnd→…→caps DRC+guard+no named merges; full join KLayout LVS (SUB→gnd alias) + netgen unique PASS;
  fingers PASS; area **0.1778 mm²** [GDS]; LEAF_GAP=10 (gap=6 shorted).

## 2026-12-10 — VR_LO assembly net groups (closed)
- Assembler `--until=` net groups. Per-group merge table in `summary_join_table.txt`.
- Merges fixed along the way: gnd|mid (south trunks); en_bp|nref0|vref; gnd|vref (M4 gnd);
  ncg|vout / vg|vin / gnd|mid|vg / mid|vref / mid|vout (east-gap rails + M3 bridges).
- Full LVS: strip internal labels to top ports; prefer `{cell}_extracted.cir` (not dummy);
  wipe alias run_dir; sch rref L=21.595u matches extract.

## 2026-12-10 — VR_LO leaves on M2 faces; assembly
- All VR_LO leaves on M2 faces accepted (f986d7c): DRC clean, KLayout LVS and netgen unique.
- VR_LO assembly (b01153a, 0.1748 mm² [GDS]) not yet accepted: all-groups join merges most nets. Assembly continues one
  net group at a time with both LVS tools after each, stopping at the first merge.
- After unique LVS, die re-total; leaf gaps narrowed if margin < 15 %.

## 2026-12-10 — VR_LO amp accepted; all leaves to M2 faces
- vr_lo_amp accepted (28c38d5, 3fed884): DRC clean, KLayout LVS and netgen unique, fingers, join guard; 0.0536 mm² [GDS].
  Rz body on gnd as the other rhigh leaves; the ncg | gnd short was the Rz stub over the pair's gnd ring (fixed by
  placement and M2 routing).
- All VR_LO leaves (pass, ref, tg, rf, caps, cout) get signal pins on M2 faces under the join rule before assembly; no
  hybrid parent M1 rule.

## 2026-12-10 — VR_LO amp join, Rz body
- Amp leaves with M2 faces and the join guard accepted (parent Via12 = 0, no parent M1); full amp LVS separates every
  net except gnd | ncg at Rz.
- Rz uses the same rhigh body convention as the proven rhigh leaves (d9_rc, vr_lo_ref, rf): schematic
  `R… plus minus gnd rhigh` (3-terminal body = gnd); extract body soft-connects to gnd via substrate when p+ taps
  exist [SCH/TOOL].
- vr_lo_amp_rz alone: DRC clean, KLayout LVS pass (ncg ≠ body); short was in the join — Rz sat over the pair north
  gnd ring (M1 stub ↔ ring). Fixed by placing Rz east of all leaf bboxes; ncg routed on M2 (no Via23 on the face;
  Via23 pad had notched M2.b against the leaf Via12); amp DRC / KLayout LVS / netgen unique [TOOL].

## 2026-12-10 — VR_LO amp leaves; join rule
- vr_lo_amp pair (80 / 80 fingers), loads (25 / 25) and tail (2 / 2 / 4) accepted [TOOL]: DRC clean, KLayout LVS and netgen
  unique.
- Join rule for leaves with M1 tap rings: signal pins on M2 at the face (via to M1 inside the leaf, clear of the ring);
  rings M1 only and gnd only; the parent uses M2 / M3 and no Via12; leaves placed with a small gap, not abutted.

## 2026-12-10 — VR_LO TG body, rf value, amp leaf
- TG NMOS body on gnd accepted [SCH]: bypass charge 10.6 ns, kick ≤ 0.22 mV, noise 6.67 nV/√Hz, ramp minimum 1.2422 V,
  off-leakage ≤ 0.2 nA at 125 °C (a0d52f1).
- rf drawing corrected to the 200 kΩ design value (L 3.327 µm; was ≈ 419 kΩ) and re-proven (166b528); V_LO unchanged.
- VR_LO start-up robustness: power-up with the reference bypass already open at ss / 125 °C must reach regulation;
  if not, a start-up aid is added.
- vr_lo_amp built bottom-up (input pair → loads → tail), each step proven.

## 2026-12-10 — VR_LO leaves
- VR_LO leaves accepted: pass, cout, ref (real 1 MΩ: w 0.5 µm, b 16, R ≈ 1.015 MΩ [PDK]; simulations used ideal 1 MΩ, no
  re-run needed), tg, rf, caps (DRC, KLayout LVS, netgen, fingers where applicable).
- TG NMOS body set to gnd in the schematic (the substrate); bypass time and reference-node leakage re-checked.
- Feedback resistors: design value against the value from extracted geometry, per resistor; the drawing is
  corrected if they differ; the schematic is not adjusted to match the extraction.

## 2026-12-10 — VR_LO reference resistor geometry
- vr_lo_pass (9644d39) and vr_lo_cout accepted as leaves (DRC, KLayout LVS, netgen, fingers). PMOS n-well taps use n+.
- The reference-filter resistor drawn as rhigh w 5 µm × l 10 µm is not 1 MΩ. It takes a real 1 MΩ geometry (narrow
  serpentine as d9_rc), in schematic and layout. If the simulations computed R from the old geometry, VR_LO noise,
  the floors and the bypass timing are re-run.

## 2026-12-10 — VR_LO rebuilt from leaf cells
- NMOS substrate taps are tied to gnd in metal (no reliance on substrate soft-connect). Same-net M2 pad merges are
  allowed to clear M2.b; DRC is not waived.
- VR_LO is rebuilt from proven leaf cells with pins on faces and gap stubs only: pass device, error amplifier,
  reference filter + bypass, enable / transmission gates, feedback resistors (rf1 serpentine, rf2), Cfb / Cg / cref
  capacitors, vr_lo_cout. Each leaf has its own p+ ring tied to its gnd face pin. Schematic unchanged, split into
  matching leaf schematics; pin plan written first.

## 2026-12-10 — Substrate alias for LVS
- vr_lo_cout accepted (35f69f9): DRC, KLayout LVS, netgen, 10 / 10 fingers; 113.9 pF at V_LO [PDK]; 0.0141 mm² [GDS].
- LVS maps the substrate net (SUB) to gnd in the shared setup, identically in KLayout and netgen, only where the layout
  ties the substrate to gnd metal with p+ taps (guard rings); checked for vr_lo_cout and the VR_LO FETs.
- The VR_LO device-count difference (27 / 39) is fixed by matching fingers / multipliers in the schematic, not by
  netlist edits.

## 2026-12-10 — VR_LO output capacitor as a leaf cell
- rf1 serpentine accepted (07c82b7): b = 16, L = 8.061 µm; R 418 880 → 418 895 Ω (0.00 %) [PDK]; VR_LO ports unique
  apart from C_out; area ≈ 0.091 mm² [GDS].
- C_out (thin-oxide MOS, 100 pF) becomes its own leaf cell: gate (vout) on one face, diffusion / body (gnd) via its
  own ring on the opposite face; proven alone, then joined to the vout spine end and gnd rail by gap stubs only.
  Schematic and layout carry the same capacitor array so device counts merge alike.

## 2026-12-10 — VR_LO feedback resistor folded
- VR_LO layout: mid | vout and gnd | mid shorts traced to the 154 µm straight feedback resistor rf1 spanning the
  cell [TOOL]; Cfb / Cg / cref MIM rule in place (7034d24, 7be9229).
- rf1 re-laid out as a compact serpentine with the same squares, its mid end at the mid node and its vout end at
  the vout spine, so no route crosses the mid / vout / gnd columns. Schematic carries the new l / b; R checked on
  value (floors re-checked only if it moves).

## 2026-12-03 — VR_LO layout shorts
- Net-group LVS on `analog/vco/layout/p27_vr_lo` (JOIN_GROUPS bisect). Root causes recorded in
  `out/summary_vr_lo_lvs_netgroup.txt`: dense Via12 S↔D, Cont-on-neighbour, enable Cont-Y bridge,
  gnd-tied Cfb, TM1 via through M5, rref same-X / pair M1 through ref, west vout m3h vs vin,
  vertical rhigh M2 risers (mid|vout), long y_gnd M2h vs rf2 (gnd|mid).
- Open at stop of Prompt 06 resume: JOIN=gnd,en ports unique; JOIN=vin,vout still mid|vout when rf1
  top joins the east spine (`VOUT_BISECT=rf1,pin`). Unique LVS / DRC / tops / die / P2.7.4d not done.

## 2026-12-03 — VR_LO output capacitor: 100 pF MOS
- C_out 100 pF thin-oxide MOS (moscap_n 10 × 30 / 30 µm), Cg 300 pF, Rz 250 Ω accepted [SCH + PDK]: phase margin
  61.5°, ramp minimum 1.2415 V, S_v 14.62 nV/√Hz at ss / 125 °C, floors there UHF −151.7 / VHF −157.3 dBc/Hz.
  The earlier 500 pF was needed only for phase margin with the old compensation.
- Floors re-checked at all corners in P2.7.4d (UHF margin 0.7 dB at ss / 125 °C); MOS gate leakage counted in
  LO current.
- Divider supply domains stay separate, starred from the VR_LO output (schematic and layout).

## 2026-12-03 — VR_LO accepted; output capacitor area
- VR_LO noise at ≈ 10 nV accepted: floors pass at all corners (worst UHF −154.4 dBc/Hz, 3.4 dB margin; VHF ≥ 9 dB)
  [SCH]. Reference bypass 1.0 µs, open kick 0.19 mV; wake ≤ 150 µs [SCH / RTL / MODEL]. VCO re-confirmed on
  VR_ANA1 alone: LO-enable pad shift 0.00 mV; band margins 145 / 78 MHz; PN +2.2 dB (from the 1.108 V case).
- VR_LO output capacitor: the smallest value passing phase margin, ramp and floors is used; built as a MOS
  decoupling capacitor and / or MIM stacked over the divider blocks. Die margin stays ≥ 15 %; no die growth or
  waiver.

## 2026-12-03 — VR_LO noise accepted at ≈ 10 nV
- VR_LO noise breakdown at 1 MHz [SCH]: feedback resistor 71 %, pass device 13 %, mirrors 6 %, input pair 5 %.
- Low-noise VR_LO accepted (Cfb across the feedback resistor for HF unity gain, larger input pair, reference
  RC, ib 60 µA): ≈ 9.9 nV/√Hz at ss / 125 °C, ≈ 6.7 nV/√Hz at tt; phase margin ≥ 60°; D7 VHF 11.49 mA. Accepted
  if the floors pass with the simulated noise per corner (UHF ≤ −151 dBc/Hz, VHF at its requirement).
- Reference RC gets a start-up bypass switch (closed at enable, opened by afe_seq after settling), so wake
  stays ≤ 150 µs.
- D7 has ≈ 0.01 mA left; a post-layout overrun comes to the owner.

## 2026-12-03 — VR_LO noise
- Divider ramp accepted [SCH + RTL]: 16 steps / 24 µs, also on UHF / VHF change; divider supply minimum
  1.2056 V at ss / 125 °C; band calibration waits for lodiv_ramp_done (first CML on VR_LO); wake 128–149 µs.
- With VR_LO noise (85 nV/√Hz at 1 MHz) floors fail: UHF −137.9, VHF −145.9 dBc/Hz [SCH]. Limit ≈ 14 nV/√Hz
  [HAND].
- Low-noise VR_LO attempted [SCH]: baseline noise is ~72 % feedback R at 1 MHz (84.8 nV total). DC
  unity-gain NMOS fails at ss/125 (CM headroom). HF unity-gain via Cfb across rf1 + large pair + ref RC
  reaches ≤ 7 nV at tt, but **ss/125 needs ib ≈ 150 µA → D7 ≈ 11.76 mA > 11.5**. Best D7-compliant
  (ib=60 µA): **≈ 9.9 nV/√Hz** at ss/125, ≈ 6.7 nV at tt. Ref RC 1 MΩ×50 pF τ=50 µs does not fit wake
  alone. Owner accepted ≈ 10 nV if floors pass (2026-12-03). (`summary_vr_lo_lownoise.txt`).

## 2026-12-02 — VR_LO with soft current ramp
- VR_LO accepted as designed [SCH]: C_out 50 pF on-chip, phase margin ≥ 60° at all corners and loads,
  start-up 4.1 µs, I_q ≈ 60 µA, area ≈ 0.033 mm², divider supply 1.239 V at ss (≥ 1.181 V).
- A hard LO-enable current step collapses VR_LO; divider current is ramped instead: ≥ 20 µs at every corner
  (sequencer-stepped, not a process-dependent RC), also on UHF / VHF mode changes.
- Calibration path [RTL/SCH]: D22 amp SAR uses tank `amp_high` only (no LO dividers). D20 band SAR counts
  `f1 = f_VCO/P` from the **first CML** on VR_LO — not the Johnson / MMD path, but the first CML must be
  biased. Amp SAR overlaps the ramp; band SAR waits on `lodiv_ramp_done`. Wake [MODEL] ≤ 150 µs
  (≈ 128–149 µs with +19 µs ramp-wait).
- Ramp [SCH+RTL]: 16 steps / 864 cycles = 24 µs @ 36 MHz; worst V_div_min 1.2056 V (ss/125) margin
  +24.6 mV; UHF↔VHF same ramp. afe_seq + bandcal + cocotb PASS.
- Divider floors with VR_LO S_v = 85 nV/√Hz @ 1 MHz [SCH]: UHF **−137.9** vs ≤ −151 **MISS**; VHF
  **−145.9** vs ≤ −150 **MISS**. Binding S_v ≤ **≈ 14 nV/√Hz** [HAND] (`summary_floor_vr_lo_noise.txt`).
  Owner chose low-noise VR_LO redesign (2026-12-03).

## 2026-12-02 — Second on-chip LDO for the dividers (D21 amended)
- Pre-R divider feed from the VR_ANA1 LDO rejected: phase margin 55° at ss / 125 °C and < 60° without
  load capacitance or at light load [SCH]; LO enable still moves the VCO pad 33–49 mV.
- Dividers get their own on-chip LDO (VR_LO) from VBAT, with on-chip decoupling only. VR_ANA1 LDO → 10 Ω →
  pad supplies the VCO and charge pump only (D21 as designed).
- VR_LO: phase margin ≥ 60° at all corners and loads (light load and LO enable included); output so the
  divider minimum stays ≥ 1.181 V at ss / 125 °C (otherwise divider gates re-run at its minimum); output
  noise does not lift the divider floors; enabled by afe_seq before the LO, wake ≤ 150 µs. Its current
  counts in D7.

## 2026-12-02 — Divider supply separated from the VCO rail (D21 amended)
- Dividers today share the VCO's filtered VR_ANA1 node after the D21 10 Ω: ≈ 6.96 mA of divider current
  through the filter, domain minimum ≈ 1.08 V [HAND] at maximum load, LO-enable shift ≈ 70 mV
  (≈ 2–3.5 MHz VCO pushing [HAND]). Not accepted.
- D21 amended: divider domains (vbuf, vdv, vcv, vdg, vdd) fed from the VR_ANA1 LDO output before the 10 Ω,
  with their own on-chip decoupling; the 10 Ω + external 100 nF filter the VCO and charge pump only. No new
  pin (SX1255 pin compatibility). If the LDO cannot take the divider load stably, a second on-chip LDO for
  the dividers, for the owner.
- Divider gates are re-run at the new divider supply minimum; VCO post-layout results re-confirmed at its
  new supply.

## 2026-12-02 — Divider tops and current accepted; supply check
- LO current (D7, typical): UHF 10.41 mA, VHF 11.31 mA [SCH]; maxima 10.70 / 12.05 mA. Band tops UHF 0.33464,
  VHF 1.07900 mm²; die ≈ 5.24 mm², margin ≈ 16 % [GDS]. Accepted.
- Open before P2.7.4d results are accepted: the divider supply. Reported VR_ANA1 pad minimum ≈ 1.087 V at
  maximum load, while divider checks used V_min 1.181 V. The supply path of each divider domain (before or
  after the D21 10 Ω filter), its minimum at maximum load and corner, and the effect on the VCO rail are
  stated first.

## 2026-12-02 — VHF loads accepted; D7 basis
- VHF with measured loads accepted [SCH + PEX-RC, π-RC]: trunk 178.2 fF, branches 17.1 fF × 12; division at
  all corners, f_max ss 4.83 GHz, MC 100 / 100 (8-phase mean + 3σ 0.953°), all 16 start states legal,
  floor −161.3 dBc/Hz. No re-floorplan.
- D7 (LO ≤ 11.5 mA per mode) is a typical-conditions budget (tt, 27 °C, nominal supply), like the
  whole-chip RX / TX limits. Worst-corner currents (VHF ff / 4.20 GHz 12.05 mA) are recorded and checked
  against the VR_ANA1 LDO and pad capability.

## 2026-12-02 — UHF loads accepted; VHF trunk check
- UHF with measured loads accepted [SCH + PEX-RC]: f_max ss 4.50 GHz, MC I / Q mean + 3σ 1.417°, floor
  −154.1 dBc/Hz, I_LO 10.70 mA; buffer 6 / 12 µm kept (0681e30).
- lo_johnson_vhf with local buffers: unique LVS, 0.46232 mm² [GDS]; 12 branches ≈ 17.1 fF (pass); trunk
  178.2 fF against 65.3 fF.
- VHF is re-simulated with the measured loads. If it passes, the 178 fF trunk is accepted. If not, the
  trunk is shortened by placement (converter central to the buffers, balanced spine), not by more
  current (11.48 mA of 11.5).

## 2026-12-02 — UHF retimer clock branch
- lo_johnson_uhf with local buffers (8040a44): unique LVS, 0.11874 mm² [GDS]; x_ck_r 103.3 fF against
  59.8 fF target, x_ck_f1 / f2 22.6 fF, trunk 61.2 fF [PEX-RC].
- The common retimer buffer is kept (one clock edge for all I / Q retimers). The UHF schematic checks are
  re-run with the measured loads; if they pass, these are accepted as the UHF layout values; if not, the
  common retimer buffer is upsized (current ≤ 11.5 mA).
- VHF Johnson follows with buffers against their flip-flops; its branch C must meet target (no current
  headroom).

## 2026-12-02 — Divider layout update: local clock branches
- Leaves resized and proven; both Johnsons and band tops unique LVS [TOOL]. Trunk C within target (UHF
  21.6, VHF 66.3 fF [PEX-RC]).
- Not accepted: local clock branches UHF 238 fF / VHF 1014 fF against ≈ 88 / ≈ 169 fF (the load split the
  schematic was verified with); buffers placed away from their flip-flop groups. VHF Johnson 0.559 mm²,
  VHF top 1.252 mm², die margin ≈ 13 % (< 15 %).
- Each clock buffer is placed against its flip-flop group with a short branch; branch C per buffer
  within the load-split targets (≈ 14–29 fF). P2.7.4d runs only after that.

## 2026-12-01 — Divider schematic final
- VHF: ÷3 I_latch 0.35 mA with the self-correcting Johnson; MC N = 100 at ss: 100 / 100 divide, 8-phase
  mean + 3σ 0.819°; start-up all 16 states; floor, corners pass; I_LO 11.48 mA against 11.5 mA (no margin
  — a post-layout overrun comes to the owner).
- UHF: NAND 2 µm, retimer TSPC size 6, common retimer buffer 6 / 12 µm; MC 100 / 100, I / Q mean + 3σ
  1.352° ≤ 1.5° (host I / Q calibration covers the residual), f_max 4.50 GHz, floor −151.3 dBc/Hz,
  I_LO 10.19 mA. Accepted; no further upsizing.
- Next: layout updates of the changed cells and band tops, then P2.7.4d re-run.

## 2026-12-01 — LO divider schematic accepted (both bands)
- Superseded by **Divider schematic final** above. Defaults and leaves set to W × 2 UHF sizing;
  `circuit.py` re-binds step3 `tspc` so `TSPC_SZ` / explicit `sz=` (retimers) are not forced to sz = 2.

## 2026-12-01 — Self-correcting Johnson accepted; residual MC
- Illegal-cycle cause confirmed (8 / 16 start states) [SCH]. VHF Johnson self-correction
  D1 = Q4 & (¬Q2 | Q3) accepted: all 16 states reach the legal cycle (≤ 5 clocks [HAND]), φ ≤ 0.017°;
  hold margin ≥ 0.545 V at the lowest clock, ff / ss 125 °C; start-up 20 / 20; corners, floors and current
  pass (I_LO ≤ 10.99 mA).
- VHF MC 96 / 100 (seeds 41, 57, 59, 86): diagnosed by waveforms and per-block mismatch bisection (the
  correction gate as its own block); gate stays 100 / 100.
- UHF MC I / Q mean + 3σ 1.632° against 1.5°: retimer / NAND path upsized (≈ W × 2–3) to mean + 3σ
  ≤ ≈ 1.2°; retimer-buffer load and current (≤ 11.5 mA) re-checked. The gate is not relaxed.

## 2026-12-01 — VHF Johnson self-correction
- Without keepers: UHF Johnson ÷4 (4 states, all legal) passes start-up 20 / 20 and MC 100 / 100; VHF
  Johnson ÷8 (16 states, 8 legal) fails start-up 11 / 20 and MC 63 / 100 [SCH] — consistent with lock-in
  to the illegal cycle. D15 en_lodiv biases the CML only; it does not reset the Johnson.
- VHF Johnson becomes self-correcting (one feedback gate steering illegal states into the legal
  cycle); retimers keep the 8 phases aligned. Keepers stay removed.
- Hold margin without keepers is measured with a working test bench (lowest Johnson clock,
  ff / 125 °C).
- MC phase gates use mean + 3σ (N = 100), not the maximum sample: I / Q ≤ 1.5°, 8-phase ≤ ≈ 1°.

## 2026-12-01 — TSPC keepers removed
- VHF MC division failures traced by mismatch bisection to the TSPC keepers (staticizers) in the
  Johnson (W = 0.15 µm, |ΔVt| 50–100 mV) [SCH]; ÷3 healthy (earlier "÷3 dead" was a single-ended
  misread). Keeper upsizing peaks at 96 / 100; not accepted.
- TSPC flip-flops become dynamic without keepers (clock runs continuously at ≥ ≈ 1 GHz while the LO is
  on). Conditions: node hold at the lowest Johnson clock at ff / 125 °C with margin; correct phases
  from ≥ 20 random start states (reset at enable or self-correcting Johnson); MC N = 100 at ss with
  100 / 100 division.

## 2026-11-30 — VHF ÷3: standalone healthy, full-chain cause open
- UHF I / Q gate ≤ 1.5° and host I / Q calibration recorded (07ec53f).
- VHF ÷3 standalone [SCH]: A_min 0.20 V / side at 4.20 GHz, ss, against 0.516 V delivered; start-up
  0 / 20 wrong modes; latch-ratio changes do not affect the full-chain failures.
- No topology change yet. The failing seeds are diagnosed by mismatch bisection (mismatch removed
  per block) and by the ÷3 output / converter input waveforms (real wrong mode vs collapsed swing
  with feed-through). The fix targets the block found; MC N ≥ 100 then judges yield.

## 2026-11-30 — UHF I / Q gate, VHF ÷3 analysis
- UHF I / Q: option A accepted. The 0.46° was a schematic-stage target; the system relies on host-side
  I / Q calibration for ≥ 40 dB image rejection (RX and TX). Divider raw I / Q gate: MC ≤ 1.5°; current
  design 1.215° at 10.17 mA [SCH] passes. Host I / Q calibration is a required host feature (host code
  later, owner decides when). Uncalibrated image rejection ≈ 39.5 dB [MODEL].
- VHF ÷3: MC division failures are wrong-mode counts (outputs at 4.2 / 2.8 GHz) in cml_div3; a current
  increase did not help. Next: sensitivity curve (input amplitude vs frequency, ss, nominal and MC),
  start-up from random states, then clock-pair / latch-pair ratio and device-width tuning. Yield is
  judged on MC N ≥ 100; lower yield is not accepted.

## 2026-11-30 — Divider MC results
- VHF (one 2/4 µm buffer per flip-flop, 11.02 mA): MC 17 / 20 divide — not accepted. The failing
  stage in the three samples is identified before any change.
- UHF (common retimer buffer 4/8 µm, 10.17 mA): corners, f_max 4.50 GHz, floor −155.6 dBc/Hz pass; MC
  I / Q 1.215° against 0.46° — random datapath mismatch, not skew.
- Before deciding the UHF fix: the origin of the 0.46° requirement (image rejection, mode), what host-
  side digital I / Q correction would need (description only), and the device size / current / area
  for an analog fix to 0.46°.

## 2026-11-30 — D7 LO budget raised; divider clocking
- Divider timing at ss with real wiring needs ≈ 1 mA more than D7 allows [SCH + PEX-RC]. D7 amended:
  LO share ≤ 11.5 mA per mode (VCO / PLL shares unchanged). Budget moved from the receive chain;
  the whole-chip limits (RX ≤ 25 mA, TX ≤ 60 mA) are re-checked in Phase 3.
- Resized TSPC (W × 1.5) in both bands; xschem leaves updated to the simulated sizes.
- VHF: one 2/4 µm clock buffer per flip-flop (passes division, 8-phase and MC; 10.97 mA).
- UHF: per-group clock buffers with one common buffer for all retimers (I / Q edges from one
  clock); verified for division, I / Q ≤ 0.46° (MC N = 20 at ss) and current.
- MC division failures are gate failures.
- **MC acceptance open** — see **Divider MC results** (2026-11-30) above.

## 2026-11-29 — Divider: Johnson kept, faster TSPC
- UHF all-CML chain rejected [SCH]: 15.5 mA LO (D7), floor −146.5 dBc/Hz, MC I / Q 1.77°, no f_max
  margin; it would also replace the D13 25 % duty LO.
- Both bands keep the TSPC Johnson with resized flip-flops (W × 1.5): ss f_max 2.80 / 3.00 GHz
  [SCH + PEX-RC × HAND, internal C × 0.75]; also checked with today's internal C (× 1.0).
- Local clock buffers only if the converter-driven tree with the faster flip-flops fails at ss;
  then the smallest / shared option. MC division failures count as gate failures. D7 judged on
  measured currents only (VCO / PLL hand shares not trimmed).
- **Superseded for D7 and clocking** by **D7 LO budget raised; divider clocking** (2026-11-30).

## 2026-11-29 — Divider: CML / CMOS boundary
- Extracted TSPC f_max at ss / 125 °C / V_min: tspc_dff 1.60 GHz, tspc_dff_r 1.40 GHz [SCH + PEX-RC],
  against UHF 1.92 GHz and VHF 1.40 GHz Johnson clocks. CMOS flip-flops are used only where their ss
  f_max has ≥ 15 % margin.
- UHF: all-CML ÷2 chain (3.84 → 1.92 → 0.96 → 0.48 GHz), I / Q from the last master-slave CML ÷2,
  conversion to CMOS at the LO frequency; later CML stages scaled down in current. Accepted subject to
  D7 (≤ 10 mA), floors and I / Q ≤ 0.46° in simulation.
- VHF: TSPC flip-flop and retimer resized / internal wiring tightened to ≥ 1.61 GHz at ss. If that
  fails, a CML Johnson for VHF, with its current against D7, for the owner.
- The tspc_dff_r mid-band hole is re-swept finely.
- **Superseded for UHF path** by **Divider: Johnson kept, faster TSPC** (2026-11-29) above;
  all-CML rejected in sch.

## 2026-11-29 — Clock buffers: load split result
- Load split accepted as the clock-tree layout target [PEX-RC + HAND]: trunk 47.3 fF (UHF) /
  61.3 fF (VHF); buffer loads 13.9–28.8 fF. With 1/2 → 2/4 µm buffers, tt and ff pass; ss at the
  top frequency fails (UHF 3.84, VHF 4.20 GHz); D7 8.48 / 9.38 mA [SCH].
- Next: the extracted TSPC flip-flops' own maximum frequency at ss / 125 °C / V_min with an ideal
  clock. If above the needed rates with margin: buffer size / one buffer per flip-flop swept to the
  smallest passing option. If not: the flip-flop design changes (owner decision).
- No layout until the schematic passes.

## 2026-11-29 — Local buffer test set-up
- First local-buffer schematic run (9aa3c8e) not accepted: it kept the full measured x_clk load
  (219 / 331 fF) on the converter as well as adding buffers, so it does not test the fix.
- The test splits the extracted clock C: each buffer output carries its group's TSPC clock C +
  local routing; the converter carries buffer inputs + a planned trunk. This split is the layout
  target for the clock tree. Buffers are sized for sharp edges at ss / 125 °C / V_min.
- D7 with buffers 8.76 / 9.68 mA [SCH].

## 2026-11-29 — Divider clock fix: local buffers
- Slow-corner clock budgets [SCH + PEX-RC, π-RC]: UHF ≈ 100 fF (measured 219 fF), VHF division to
  ≈ 150 fF with φ ≈ 1.4°; UHF division non-monotonic with load at ss (TSPC edge-rate sensitivity).
  A shorter clock tree alone cannot reach these.
- Fix: local clock buffers per flip-flop group (identical cells, matched tree), plus shorter clock
  routing where cheap, and VHF leaf Johnson true-phase matching. Current against D7 at the worst
  corner (est. +0.6 / +0.8 mA); skew and phase errors checked with the buffers.
- VCO PN with the measured 16.1 fF CML load −117.5 dBc/Hz (+1.5 dB) replaces the hand bound;
  duplex-offset PN margin recomputed.

## 2026-11-29 — P2.7.4d failure: slow-corner division, VHF phases
- Divider post-layout [PEX-RC lumped]: floors pass (UHF −152.6, VHF −160.0 dBc/Hz), current pass
  (8.77 / 9.15 mA); division fails at ss (incl. UHF at x_clk 219 fF), f_max at ss fails at 4.20 GHz,
  MC 0 / 20; VHF 8-phase simulated 1.071° > ≈ 1°. Not accepted.
- Before fixes: the MC failure is checked for a test-bench / corner cause, and series R is injected
  on the clock nets (lumped C alone is not used for timing).
- Clock-load budgets are re-derived at ss / 125 °C / V_min with R, per band; the fix for slow-corner
  division (shorter clock tree, local clock buffers, or stronger converter with its earlier UHF
  behaviour explained) is chosen from those numbers.
- VHF leaf Johnson true-phase matching is done (deferred condition met). VCO PN re-run with the
  measured 16.1 fF CML load.
- The slow-corner division requirement and the ≈ 1° 8-phase budget are not relaxed.
- Superseded by **Divider clock fix: local buffers** above.

## 2026-11-28 — P2.7.4d stop (gates FAIL)
- Lumped PEX done (UHF Cy 219.24 / VHF 330.60 fF). Post-layout: **16 corner FAILs**; VHF tt 4.20
  simulated φ **1.071°** (> ≈ 1°) with extracted phase C (Cy-only 0.072°); UHF ss 3.84 Cy-only
  divide FAIL. Floors −152.6 / −160.0 PASS; D7 8.77 / 9.15 mA PASS. Buffer swing probe aborted
  [TOOL]; CML load 16.1 vs 15 fF → VCO PN re-run decision open.
- Superseded by **P2.7.4d failure: slow-corner division, VHF phases** (2026-11-29) above.

## 2026-11-28 — VHF band top
- lo_vhf_top connectivity accepted (4259c02): Johnson at R0; DRC clean (density waived); KLayout LVS
  and netgen unique (262 devices, 141 nets); fingers; render. Real shorts fixed (vbuf | vdg, ckp | ckn,
  q2p | gnd). x_clk 330.49 fF ≤ 500 fF [PEX-RC].
- 8-phase / area gates superseded by **VHF top and die accepted** (4c9fb61) above.

## 2026-11-28 — VHF top placement
- lo_vhf_top first build (2a07452): 1.52 mm² [GDS] against ≈ 0.55–0.65 mm² planned, Johnson at R270;
  not accepted. Re-placed with the Johnson at R0 before LVS debug.
- The 141 / 139 net gap is treated as a possible real short (as in the UHF top) until netgen's
  unmatched list shows otherwise.

## 2026-11-28 — UHF band top accepted
- lo_uhf_top accepted (f0eb61b): DRC clean (density waived); KLayout LVS and netgen unique (170
  devices, 92 nets); fingers; render; 0.37106 mm² [GDS]. The earlier gap was a real ckp | ckn short in
  the buffer–÷2 gap (fixed: 6 µm gap, private track per clock).
- Gates [PEX-RC]: x_clk 219.17 fF ≤ 240 fF; LO phases 24.03–24.14 fF, mismatch 0.47 %, Δφ ≈ 0.02°
  [HAND, 50 ps edge] ≤ 0.46°. No compaction.
- Carry-forward: the 50 ps edge in the Δφ HAND estimate is a band-top gate only; P2.7.4d simulates
  phase error on the extracted netlist. UHF y/x_clk margin is ≈ 21 fF (240 − 219.17); nothing else
  may be added to y / x_clk at the synthesizer top.
- Next: VHF band top, same method.

## 2026-11-28 — UHF top supplies fixed
- Supply domains gnd, vbuf, vdv, vcv, vdg, vdd kept separate (star from the VR_ANA1 pad); gnd | vbuf
  and vdg | x_p* merges fixed (cause recorded). Net groups gnd → lo_out pass; DRC clean.
- Full unique LVS (91 / 92 nets, 168 / 170 devices) is resolved before PEX: m-weighted after-merge
  counts and netgen's unmatched list decide whether it is a merge artefact or a real open.
- Footprint 0.370 mm² [GDS] accepted for now; the y / x_clk gate (≤ 240 fF) decides compaction.

## 2026-11-28 — UHF top area, supply domains
- Leaves with N / S clock pins accepted (lo_buffer ck 18.7 fF, cml_dff_uhf ck 40.5 fF [PEX-RC]).
- UHF top footprint ≈ 0.33 mm² accepted if the y / x_clk gate (≤ 240 fF) passes after extraction;
  otherwise compaction resumes.
- Supply domains of the band tops (gnd, vbuf, vcv, vdg, vdd …) are listed with their on-chip
  source. Domains that are the same rail may be joined at the band top in the schematic; domains
  separated for noise isolation stay separate, with the reason stated.
- gnd | vbuf merge traced to the joining shape and fixed in the channel-strap scheme.

## 2026-11-22 — P2.7.4c M2 escape ΔC gate replaced
- **Withdrawn:** absolute `|C_qp − C_qn| ≤ 0.5 fF` after the latch qp/qn M2 face
  escape. Pre-escape mismatch was already **3.84 fF** (`cml_latch_uhf` 19.49 /
  23.33 fF) — a leaf property (pair d1/d2 substrate), not an escape defect.
  Equal-length M2 escape cannot meet 0.5 fF absolute without leaf rebalance.
- **Recorded known:** pre-escape `|C_qp − C_qn| ≈ 3.84 fF` [PEX-RC] on
  `cml_latch_uhf`; VHF TL pre-escape ≈ 3.82 fF (18.42 / 22.24).
- **New gates (escape):**
  - (a) escape-added mismatch `|ΔC_qp,added − ΔC_qn,added| ≤ 1.0 fF` [PEX-RC].
    UHF measured **0.67 fF** → PASS.
  - (b) latch differential skew and duty-cycle error at max fin pre- vs
    post-escape [SCH×PEX-RC]; band-top I/Q and 8-ph max|φ| must stay within
    `lo-divider-topology` §8 (Prompt 07 step 4). Leaf rebalance only if (b)
    fails.

## 2026-11-21 — P2.7.4c resume: 0.52 mm² pack, y-load in-sample
- **LO row budget:** accept instance-true one-die pack ≈ **0.52 mm²** [GDS] + routing
  (4× `cml_latch_uhf`, 4× `cml_latch_vhf_tl`, NOR, 2× conv, both Johnsons, **2× `lo_buffer`**
  as in the schematic). No buffer sharing, no topology change. Split-die stays open; do not
  pack it. The old 0.42 figure was library footprint (one latch each), not instance count.
- **y-load model:** accept `C = N×leaf + spine_HAND + N×20.024 fF` for band-top sizing.
  The ±15% recal check was in-sample. Assembled-PEX comparison (P2.7.4c step 4) is the
  out-of-sample test; do not refit the model in that run.
- **Join cells first:** build and prove `cml_dff_uhf` and `cml_div3_vhf` before band tops.

## 2026-11-21 — P2.7.4b close: buffer C waiver, LO pack, y-load estimator
- **Buffer leaf 15 fF/side budget:** conditionally waived. Extracted ckp/ckn wiring is
  16.1 / 15.9 fF [PEX-RC]; swing at that load is **0.579 V/side** ≥ 0.50 at 4.20 GHz ss
  V_min [SCH×PEX-RC]. Criterion going forward is **swing ≥ 0.50 V/side at the final
  assembled PEX**, not the 15 fF leaf number. P2.7.4c reports the capacitance where swing
  falls to 0.50 V (the real budget) and re-checks after band-top routing adds wire on
  ckp/ckn.
- **LO row area:** the 0.20–0.30 mm² figure only fits a **split-die** (one band per die).
  One-die both bands before top routing [GDS]:
  - Johnsons + buffer only: 0.12807 + 0.23039 + **0.01783 ≈ 0.38 mm²**
  - Johnsons + outside leaves (no double-count): 0.12807 + 0.23039 +
    **0.06348 ≈ 0.42 mm²**. Outside = CML latches + NOR + conv + buffer.
    **CML latches are not inside the Johnson GDS** (Johnson is TSPC/inv/nand only;
    latches are the CML ÷2/÷3 cells). `tspc_dff` / nand / `tspc_dff_r` / inv sit
    inside Johnson bboxes — do not add their leaf areas again. The earlier 0.06948
    inventory included `tspc_dff` 0.006 → 0.43; pack uses **0.42**.
  Split-die is still open. **P2.7.4c packs the one-die both-bands case** unless the
  owner chooses a split.
- **y-load HAND estimator:** measured Johnson `x_clk` (= converter y at attach) was
  ~2× / ~2.5× the HAND estimate (94 → 187.66 fF UHF; 184 → 450.71 fF VHF) [PEX-RC].
  Floors still passed. The estimate was only **N × leaf ck + spine**; the PEX port
  also includes trunk / via stacks the HAND term never covered. Before P2.7.4c uses
  it for band tops: **split the PEX C into the same parts as the estimate**, then
  decide whether to scale leaf/spine or add a missing-wiring term — those two fixes
  do not give the same band-top result. VHF 450.70 vs 450.71 is the same net
  (rounding of 450.705 fF), not a paste error.

## 2026-12-22 — Area plan; VHF match parked; k_eld withdrawn (P3.10)
- Area plan [GDS / HAND] (spec/rx-floorplan.md, summary_p310_area*.txt): RX 2.1477 mm² as then estimated; die 7.6716 mm² with TX at its 0.65 mm² hand estimate, 2.15 % under the ≈ 7.84 mm² package limit (2.8 mm die); no case meets the 5 % floor.
- VHF board match search parked until the LNA layout is final: best candidate 68 nH / 15 pF / 330 nH / 0.3 pF passes IIP3 at 7 of 9 corners (tt / 85 °C −21.08, ss / 85 °C −22.69 dBm), worst S11 −6.814 dB.
- CT Σ-Δ k_eld 0.14 withdrawn (post-layout SNDR 63.5 dB vs 65.9 dB with k_eld 0); k_eld = 0 and R_ELD removed.

## 2026-12-22 — Phase 2 area audit (P3.11)
- Phase 2 laid 2.868 mm² vs drawn content ≈ 0.43 mm² (lo_vhf_top 0.0452 of 1.1451 mm², 3.9 %) [GDS / HAND]; the "realistic minimum" kept the existing leaves and is not a minimum. The scaled TX estimate (2.0087 mm²) inherits the same packing and is not used.

## 2026-12-22 — Leaf overhead is the area problem (P3.12)
- Packed rx_ctsd 0.5105 mm² (content 0.0744) [GDS]: per-leaf rings, pin bands and spacing dominated small leaves; supply pin-to-source up to 512 / 493 Ω; post-layout SNDR 64.3 dB, delay 2.323 ns, 0.791 mA [PEX-RC].

## 2026-12-22 — Leaf overhead fixed; rx_ctsd restored (P3.12b)
- Generator set to PDK-level margins (ring 0.40 µm, ring gap 1.80 µm, pins 0.50 µm outside the ring, DEV_GAP 0). rx_ctsd 0.3345 mm² (child sum 0.1970); DRC, KLayout and netgen unique LVS pass. Post-layout SNDR (200 kHz) 71.7 dB, clock-to-tap 0.562 ns, 1.556 mA [PEX-RC]. The per-leaf 3 × content target is dropped for small leaves; block totals are the target.

## 2026-12-23 — Compaction results; one dual-band chip (P3.13)
- Compaction [GDS / PEX-RC]: rx_ctsd 0.3046 mm² but SNDR 65.9 dB (P3.12b 71.7 dB); lo_vhf_top 0.97734 mm² but phase C 102.7–106.8 fF and VHF phase MC 1.296° (fails ≈ 1°). Both compact layouts archived; signed lo_vhf_top and P3.12b rx_ctsd stay current.
- Owner: one chip covering 130–175 MHz and 400–480 MHz in the SX1255 pinout; no split into single-band chips.

## 2026-12-23 — Restored layouts; extractor limitation (P3.14)
- Restored: signed lo_vhf_top 1.145110 mm² (VHF MC 0.983°, pass); rx_ctsd P3.12b 0.334532 mm², DRC / KLayout / netgen unique LVS pass, SNDR 71.7 dB [GDS / TOOL / PEX-RC]. spec/uhf-chip.md (UHF-only study) is superseded by the one-chip decision.
- rfcmim substrate warnings are a Magic resistance-extraction limitation; KLayout LVS (substrate terminal vss) is the check; no PDK edit; settled against the foundry deck in Phase 5.

## 2026-12-23 — rx_ctsd supply closed; TX topology (P4.0)
- rx_ctsd supply closed on the PEX DC operating point: worst drop 6.36 mV (vdd) / 11.87 mV (vss) at device sources, tt / 27 °C [PEX-RC].
- TX far-out noise: the UHF LO phase noise at 2 MHz (−143.7 dBc/Hz at 480 MHz [MODEL]) already exceeds the −146 dBc/Hz baseline. TX target set LO-limited; repeater duplexer isolation provides the rest.
- Reconstruction: 1-bit retimed semi-digital FIR DAC does the main Σ-Δ noise filtering; a low-order analog filter follows. Low-corner (50–250 kHz) active-RC / gm-C banks rejected (kT / C).
- Accepted: TX gain control after the filter, 0–30 dB in 2 dB steps; UHF modulator on the four 25 % LO phases; single-ended PA driver on RF_OP / VR_PA at −5 dBm.

## 2026-12-23 — TX FIR-DAC and filter chosen; absolute noise gate (P4.1)
- FIR DAC: two cascaded moving averages; taps 16 + 16 at 32 MHz and 18 + 18 at 36 MHz (ref_36). Analog filter: first order, 1.0 MHz, 2 kΩ / 79.6 pF per channel, packed as a MIM leaf; FIR current 0.396 mA per channel [HAND].
- TX far-out noise gate is absolute (dBm/Hz at the pin) at every TX_ATT step.
- Image after host I / Q calibration 49.5 dB (≥ 40 dB) [HAND]; uncalibrated 39.5 dB is not a gate. LO leakage still to be simulated.

## 2026-12-23 — FIR mismatch; reference bias (P4.2)
- FIR cell 8 µm / 8 µm (σ Id 0.844 %): 2 MHz 99 % total −147.42 dBm/Hz [SCH / MODEL]; boxcar peaks at odd offsets 1–9 MHz −114.5 to −139.3 dBm/Hz.
- Schematic tx_fir_dac: filter 1995 Ω / 1.000 MHz, droop −0.043 dB at 100 kHz; pin thermal at 2 MHz 1.20–2.07 nV/√Hz all corners [SCH].
- FIR full-scale current from a reference-derived bias. In-channel noise (1 kHz) is a separate TX in-channel SNR requirement.

## 2026-12-24 — UHF TX noise gate from 5 MHz; boxcar FIR + higher-order filter; retimed taps (P4.3)
- Owner: the smallest same-band duplex offset for UHF is 5 MHz. UHF TX noise gate: ≤ −147 dBm/Hz at the pin at every offset from 5 to 10 MHz (5 MHz and 7.6 MHz shifts), every TX_ATT step. Offsets below 5 MHz are not gated for UHF.
- Weighted FIR rejected for area (drawn MOS 2.998 mm², laid TX ≈ 15.1 mm²) [MODEL / HAND]. Boxcar FIR with nulls placed for 5–10 MHz, one shared cell bank with selectable tap length, and a higher-order analog filter near 1 MHz.
- Every FIR tap retimed by its own flip-flop on a common clock. vref is an ideal 0.786 V source until the Phase 5 bandgap.

## 2026-12-25 — Differential TX DAC; level plan; model-validated noise (P4.4)
- TX DAC made differential: complementary cell current into a matching third-order 1.0 MHz filter; shared 84-cell bank, boxcar 5 + 13 taps at 32 MHz and 6 + 14 at 36 MHz; reference scaled with the live tap count (levels within 0.26 dB) [SCH].
- Pin −5 dBm (0.1257 V rms) with 5.28 dB path loss at TX_ATT 0; filter noise budget 18.3 nV/√Hz at the filter output, 10.4 nV/√Hz after the recorded 2 MHz LO value [SCH / HAND].
- Noise gate (5–10 MHz) judged on the long-record model after the schematic matches it at equal record length [SCH / MODEL].

## 2026-12-26 — One chip at 2.8 mm; TX baseband closed (P4.5)
- Whole TX (UHF path) [HAND / HAND from GDS]: DAC + filter 0.5061 mm², UHF modulator 0.1043, TX_ATT 0.0667, PA driver 0.0500 → 0.7272 mm².
- One dual-band chip at 2.8 × 2.8 mm, subject to assembly-house confirmation of die attach on the 3.00 mm minimum exposed pad.
- Per-tap retiming flip-flops: branch skew 2.0 / 1.0 ps, rise spread 48.7 / 79.6 ps (32 / 36 MHz); long-record pin totals −147.63 / −148.29 dBm/Hz over 5–10 MHz (UHF) [SCH / MODEL].
- Passband flatness judged from AC analysis plus the computed FIR response, gate ± 0.5 dB to 100 kHz; the transient 100 / 5 kHz ratio is not used. Output level plan from tt: 0.216 / 0.203 V rms differential at −6 dBFS, gate ± 1 dB.
- TX-mode current budget 40 mA typical for the whole chip [HAND].

## 2026-12-26 — VHF cross-band only; measured top-level route; VHF TX modulator (P4.6)
- Owner: VHF is cross-band only (no 2 m receiver on the same site antenna while this chip transmits on 2 m); no VHF TX far-out noise gate. VHF TX far-out residual (−108 to −119 dBc/Hz at 0.6–2 MHz) is recorded only [MODEL].
- Owner: the 5 % die-margin floor at 2.8 mm is judged on a measured top-level route, not the 15 % allowance. Block sum with both TX bands 7.0825 mm² [HAND from GDS]; a hand placement of the current boxes fits 2800 × 2800 µm with 0.7575 mm² left; the floor holds if routed top-level metal ≤ ≈ 0.3655 mm².
- VHF TX modulator: passive 8-phase Weldon upconverter on the lo_vhf_top pins (≈ 0.1445 mm², rx_mixer_vhf box) accepted; whole TX both bands 0.8717 mm² [HAND from GDS].
- The floorplan must place synth_top inside 2.8 mm (P2.7.8c placement reaches y = 2930 µm: its signed blocks are re-placed and its unique LVS and coupling checks re-run) and keep rx_mixer_vhf and the VHF TX modulator on the lo_vhf_top face (D28). Further block compaction (counted 0.2139 mm²) only if the measured route exceeds the budget.

## 2026-12-26 — Pads at pin sites only; route area as channel area; phase1l spacing (P4.7)
- P4.7 (a42dc47) [GDS / HAND]: signed synth blocks re-placed inside 2.8 mm (y 483.78–2772.94 µm); D28 met (20.00 µm gap); CP → L2n0 264.68 µm (≥ 250, pass); worst integer-boundary raw spur −71.3 dBc (pass). Re-placed synth_top unique LVS fails on both tools (parent routes not connected); signed P2.7 LVS unchanged.
- Owner: no full IO ring. IHP 180 µm IO / ESD cells are placed only at the SX1255 pin sites; core blocks may sit between pads with keep-out. The floorplan reserves an ESD bus and per-domain ESD clamps (designed in Phase 5). Pad cells are drawn, not counted again in the other-block allowance.
- Route area for the 5 % floor is the top-level channel area outside the block rectangles. Routes on TopMetal1 / TopMetal2 over blocks do not count, except over keep-outs (inductor, VCO tank, varactors, RF / LO areas). Drawn route metal (0.4501 mm² in P4.7) is reported only. Counted block savings stay parked.
- Owner: phase1l → L2n0 is gated by the integer-boundary spur, not by distance; place phase1l ≥ 500 µm from L2n0 when the placement allows it at no area cost (P4.7: 163.43 µm, spur −71.3 dBc).
- rx_mixer_uhf goes on the lo_uhf_top LO south face, the same rule as D28.

## 2026-12-26 — Chip art scaled to the free TopMetal2 window (P4.8)
- Chip art cell (91fc030, 884.35 × 984.40 µm, 0.8706 mm², TopMetal2) is outside the die tally and does not fit any TopMetal2-free area of the P4.8 floorplan [GDS].
- Owner: scale the chip art to fit the largest free TopMetal2 window, (2405.00, 1405.00)–(2624.00, 1895.00) µm in P4.8, scale ≈ 0.2476 → ≈ 219 × 244 µm, ≈ 0.0534 mm² [HAND from GDS]. No die area is spent on chip art. If the scaled outlines fail TopMetal2 width or spacing, the art is re-rasterized at the new size. Its position follows the free window when the core is re-placed.

## 2026-12-26 — Pin-site pads; clustered digital / supply pads (P4.8)
- P4.8 (7399c9c) [GDS / HAND]: 32 IHP IO cells at pin sites, no filler or corner cells, pads 0.4679 mm² counted once; 36 TopMetal2 ESD bus segments, four clamp rectangles reserved. D28 and the UHF south face met (20.00 µm gaps). CP → L2n0 1417.39 µm; phase1l → L2n0 975.52 µm; worst integer-boundary spur −84.8 dBc VHF / −86.8 dBc UHF (pass). Counted channel 0.2953 mm²; drawn route metal 0.5711 mm² (record only).
- The 13.18 % margin is not a legal floor pass: evenly spaced pads leave a 239.52 µm gap; fifteen blocks are wider; their rectangles (6.2524 mm²) exceed the 5.9536 mm² pad-clear core by 0.2988 mm²; the placement collides with 18 pads.
- Owner: cluster the digital and supply pads to open wide gaps for the large blocks; RF pads keep short, straight bond wires near their natural sites. Pad offsets are bounded by provisional bond-wire angle and length limits, recorded with the floorplan, until the assembly house confirms them.
- Re-placed synth_top unique LVS fails on both tools: schematic 21307 devices / 10789 nets, extract 21306 / 10793; open lo_uhf_top.nbias, pll_dig_slow.up, pll_dig_slow.dn; gnd shorted to div0. Signed P2.7 LVS unchanged.

## 2026-12-26 — Clustered pads placed; partial core (P4.9)
- P4.9 (a553576) [GDS / HAND]: pins 1–8 west, 9–16 south, 17–24 east, 25–32 north; RF_IN (pin 27) and RF_OP (pin 30) on the north edge, RF pads and their ground neighbours within 1 µm of the straight bond site; cluster gap 20.00 µm; widest edge gap 1076.14 µm; ESD bus one continuous 8 µm TopMetal2 ring, four clamp rectangles reserved.
- Provisional bond-wire limits 45°, 2.50 mm length, 1.05 mm outward run (worst 44.96°, 1483.9 µm) until the assembly house confirms them.
- Partial core: placed rectangles 5.2936 mm², occupied 5.8394 mm²; rx_lna, vr_lo, pll_dig_slow, the MMDs, bandcal, LDOs, bandgap, POR, level shifter and clamps unplaced. The placed-only margin is not a floor pass; the floor needs occupied ≤ 7.448 mm². CP → L2n0 597.17 µm (pass); phase1l → L2n0 298.69 µm (no free ≥ 500 µm seat; spur rule applies); placed-path spur −76.5 dBc.
- Placement order: blocks fixed by the RF path are seated first (rx_lna at RF_IN, PA driver at RF_OP, then the LO and mixer groups); small blocks fill last.

## 2026-12-26 — Synth group seated early; floor judged on total occupied area (P4.10)
- P4.10 (adf02a6) [GDS / HAND]: rx_lna rotated 270 under RF_IN (rf_in pin 91.99 µm from the pad inner edge); PA driver 223.61 µm HAND square at RF_OP; D28 and UHF south face met (20.00 µm). Placed rectangles 5.4306 mm², counted channel 0.3989 mm², occupied (placed only) 6.0192 mm². vco_top (627.18 × 735.46 µm), pll_analog_top (983.61 × 539.10 µm) and pll_bandcal_rip (914.31 × 123.67 µm) have no pad-clear seat; largest free rectangle 335 × 475 µm.
- The 5 % floor is judged on total occupied area ≤ 7.448 mm² at 2.8 mm; the P4.6 channel figure (0.3655 mm²) is retired.
- Placement: the synthesizer group (vco_top, pll_analog_top, pll_bandcal_rip, MMDs, pll_dig_slow, lo_uhf_top, lo_vhf_top) is seated as a group directly after rx_lna and the PA driver, using a packing search over orientations and swaps. Reshaping any signed block (for example pll_bandcal_rip) is an owner decision and is not started without one.

## 2026-12-26 — Rigid blocks first; HAND boxes take free shape (P4.11)
- P4.11 (36a9f90) [GDS / HAND]: synthesizer group seated; CP → L2n0 813.52 µm (pass); rx_lna rotated 270 under RF_IN (rf_in pin 21.96 µm from the pad inner edge); D28 and UHF south face met. Placed rectangles 4.8252 mm², counted channel 0.3675 mm², occupied (placed only) 5.4292 mm². rx_tia_aaf_iq (510.86 × 1356.83 µm), tx_uhf_path (1209.29 × 560.00 µm, HAND) and phase1l (582.77 × 582.77 µm) unplaced, 1.7100 mm²; largest free rectangle 280 × 1110 µm.
- With all blocks in, blocks plus pads cover about 89 % of the 2.8 mm die before routing; fixed rectangles do not pack at that density.
- Owner: blocks without a layout (HAND: tx_uhf_path, PA driver, LDOs, bandgap, POR, level shifter, ESD clamps) take free shape to fit the space left; tx_uhf_path may be split into DAC + filter and modulator pieces. Their areas stay as estimated. Drawn and signed blocks keep their shape (rotation only); phase1l is not re-hardened and rx_tia_aaf_iq is not split without a further owner decision.
- Placement order: rx_lna, PA driver, synthesizer group, mixers on their LO faces, then the remaining rigid blocks (rx_tia_aaf_iq, phase1l, rx_ctsd and other drawn blocks), then the HAND boxes last.

## 2026-12-26 — rx_ctsd re-laid to fit; phase1l ≥ 250 µm from L2n0; compact TX regions (P4.12)
- P4.12 (cc8c86e) [GDS / HAND]: rx_tia_aaf_iq and phase1l seated; synthesizer group re-seated (CP → L2n0 378.18 µm, pass); TX split into tx_dac_filter 0.5061 mm² and tx_uhf_mod 0.1711 mm² as free regions; occupied (placed only) 6.7159 mm². rx_ctsd_q (636.30 × 525.75 µm, 0.3345 mm²) has no seat; with it, occupied ≈ 7.05 mm² (under the 7.448 mm² floor). phase1l sits 15.00 µm from L2n0.
- Owner: phase1l → L2n0 ≥ 250 µm is a hard rule (replaces "≥ 500 µm if free"); the integer-boundary spur check still applies.
- Owner: rx_ctsd I and Q are re-laid to a new outline that fits the floorplan; same circuit and schematic, both copies identical. Gates: DRC, KLayout and netgen unique LVS, post-layout SNDR (200 kHz, N = 8192) ≥ 71 dB, clock-to-tap delay and current reported against P3.12b (71.7 dB, 0.562 ns, 1.556 mA), supply drop at device sources reported.
- HAND regions must be buildable: tx_dac_filter is one compact region (rectangle or simple L, aspect ≤ 1 : 3) holding the FIR cell bank, retiming and filter; tx_uhf_mod sits next to the lo_uhf_top LO face; small HAND blocks are rectangles. Corridor-shaped regions are not used.

## 2026-12-27 — Top-down floorplan; phase1l and rx_tia_aaf_iq re-laid to target outlines (P4.13)
- P4.13 [GDS / HAND]: no full-core placement found with the signed outlines, 8 µm spacing, D28, the RF pin limits and phase1l → L2n0 ≥ 250 µm; with all blocks in, blocks plus pads cover about 90 % of the 2.8 mm die. The exhaustive seat search was stopped (out of memory, exit 137).
- Method: the chip floorplan is drawn top-down. Fixed-shape blocks (rotation only): rx_lna, the synthesizer group (vco_top, pll_analog_top, pll_bandcal_rip, MMDs, pll_dig_slow, lo_uhf_top, lo_vhf_top), vr_lo, both mixers and the VHF TX modulator, pads, ESD bus. Flexible blocks get target outlines from the space left: rx_ctsd I and Q (identical), rx_tia_aaf_iq, phase1l, and the HAND regions (compact, per P4.12).
- Owner: phase1l is re-hardened in LibreLane to its target outline (timing, DRC and LVS re-signed). rx_tia_aaf_iq is re-laid to its target outline (same schematic; DRC, unique LVS, PEX, noise, gain and I / Q match re-checked against the current layout). rx_ctsd per the P4.12 entry.
- Target outlines: area ≥ the block's current area, aspect ≤ 1 : 3. The floorplan is accepted when every block has a legal seat or outline and total occupied ≤ 7.448 mm²; re-layouts start after that.

## 2026-12-27 — Fixed blocks to the edges; one central region for flexible outlines (P4.14)
- P4.14 (881ac35) [GDS / HAND]: fixed-shape blocks seated pad-clear (CP → L2n0 314.58 µm, pass; D28, UHF south face, tx_uhf_mod at the lo_uhf_top LO face); outlines drawn for rx_tia_aaf_iq (607.74 × 1141.00 µm), tx_dac_filter (415.00 × 1220.00 µm), tx_uhf_mod (238.82 × 716.45 µm) and the small HAND blocks. Occupied (placed only, channel not rebuilt) 5.9951 mm²; with rx_ctsd I / Q and phase1l, 7.0038 mm² before channel. rx_ctsd I / Q (0.3345 mm² each, short side ≥ 334 µm) and phase1l (0.3396 mm², short side ≥ 337 µm) have no legal outline; largest free rectangle 226 × 894 µm. Free area is fragmented, not short.
- Method: fixed-shape blocks are placed along the die edges and corners, next to their pads and LO faces, leaving one contiguous central region; the flexible outlines (rx_ctsd I / Q, phase1l, rx_tia_aaf_iq, tx_dac_filter) are cut from that region. Outline rules unchanged (area ≥ current, aspect ≤ 1 : 3).
- If this plan also misses, the owner chooses between a 2.9 mm die (subject to the assembly house) and further re-layouts (rx_lna first candidate).

## 2026-12-27 — MIM over active in the re-laid blocks (P4.15)
- P4.15 (2f018ef) [GDS / HAND]: fixed-shape blocks on the die edges (CP → L2n0 527.20 µm, pass; D28, UHF south face, tx_uhf_mod at the lo_uhf_top LO face, no pad collisions); rx_tia_aaf_iq outline 1056.70 × 656.00 µm. tx_dac_filter (0.5061 mm²), rx_ctsd I / Q (0.3345 mm² each) and phase1l (0.3396 mm²) have no legal outline; free area after the TIA 2.0127 mm², largest free rectangle 728 × 412 µm. Occupied with all blocks ≈ 7.0034 mm² before channel. The 2.9 mm comparison only moved the north and east blocks out by 100 µm and is not a re-planned 2.9 mm floorplan.
- Owner: in rx_tia_aaf_iq, rx_ctsd I / Q and tx_dac_filter, MIM capacitors may be placed over the block's own analog devices, with a grounded metal shield between the devices and the MIM, within the PDK rules. Never over digital logic (phase1l, pll_dig_slow, MMDs, bandcal) or over the LO / VCO keep-outs.
- Outline rule: area ≥ the block's stacked area estimate (from its measured MIM and device / routing areas), aspect ≤ 1 : 3. Each re-laid block is re-checked against its current performance (rx_ctsd per the P4.12 entry; rx_tia_aaf_iq noise, gain and I / Q match).

## 2026-12-27 — Outlines from free seats; Metal4 shield; MIM total recorded (P4.16)
- P4.16 (8895a6c) [DS / GDS / HAND]: the PDK (section 6.11) does not forbid Activ, GatPoly, Cont or Metal1–Metal4 under cmim; MIM.f / MIM.g area 1.30–5625.00 µm² per capacitor; MIM.gR recommended chip total 174800 µm². Stacked estimates that keep the current layout gaps: rx_tia_aaf_iq 0.6345 mm², rx_ctsd 0.3025 mm² per copy, tx_dac_filter 0.4523 mm². Plan seats phase1l (802.63 µm from L2n0) and tx_dac_filter; rx_tia_aaf_iq misses by 85869 µm², each rx_ctsd copy by 33834 µm². Occupied with all blocks 6.8267 mm² before channel.
- Owner: target outlines for rx_tia_aaf_iq and rx_ctsd I / Q (identical) are taken from the free seats the floorplan gives, with a floor of 2 × the stacked content (max of MIM area and device + routing area): rx_tia_aaf_iq ≥ ≈ 0.223 mm², rx_ctsd ≥ ≈ 0.117 mm² per copy. tx_dac_filter keeps its P4.16 outline (MIM-dominated), with the bias capacitor and buffer / bias MOS added to its estimate. Aspect ≤ 1 : 3. The re-layouts must meet the current gates (rx_ctsd per the P4.12 entry; rx_tia_aaf_iq noise, gain, I / Q match).
- Owner: the grounded shield between devices and MIM is Metal4; device wiring uses Metal1–Metal3 under the MIM. Re-laid MIM capacitors are split into units within MIM.f / MIM.g.
- Total chip MIM ≈ 0.505 mm² exceeds the MIM.gR recommendation (0.175 mm²); recorded as a known deviation, raised with IHP and revisited in Phase 5.
