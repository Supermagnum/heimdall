# Phase 2 gate — synthesizer review package

Date: 2026-12-13. Scope: P2.0–P2.7.9 (heimdall / HT13G-M).
**Accepted by the owner 2026-12-13** (`decisions.md` “Phase 2 accepted”).
Phases 3–5 unlocked; Phase 3 starts at `spec/rx-topology.md`.

Primary record: `decisions.md` (esp. 2026-12-13 P2.7.9); system check
`analog/lo/layout/p274b/out/summary_p279_system_checks.txt`; plan
`spec/phase2-plan.md` §3.

## pll_dig_slow abutment (cleared)

**Real LibreLane GDS**, not a DEF abstract.

Evidence: `build_synth_top.py` loads `analog/pll/layout/p275a/out/pll_dig_slow.gds.gz`
from run `p275a_pll_dig_slow_sta`; place note
“LibreLane STA-clean GDS (p275a_pll_dig_slow_sta)” in
`summary_build_synth_top.txt` / `synth_top_place.json`. Decision
2026-12-12 (8b) recorded the real GDS placement. The ~21k-device
synth_top unique LVS flattens that GDS through IHP stdcell spice.
Earlier “abstract only” lines in IB / Found-not-done notes are stale.

## Gate table P2.0–P2.7.9

| Gate | Result | Margin / note | Tag | File |
|---|---|---|---|---|
| **P2.0** EM tank Q | Q ≈ 15.3 @ 3.5 GHz accepted | vs provisional 14.9 | [EM] | `reports/phase2-review/p20-stage*.md`, `p20-flicker.md` |
| **P2.1** D1–D7 | Owner decisions recorded | — | — | `decisions.md` / `spec/phase2-plan.md` §5 |
| **P2.2** system model | Loop / PN / spur / lock budgets | D19 later corrected 2π error | [MODEL] | `analog/pll-model/` |
| **P2.3** VCO schematic | NMOS kept (D1); D22 / LDO / LO load | HBT rejected | [SCH] | `spec/vco-topology.md` §9 |
| **P2.4** LO dividers | Both bands accepted | φ / floor later tightened in P2.6–P2.7 | [SCH] | `spec/lo-divider-topology.md` §9 |
| **P2.5** PLL blocks | PFD/CP/MMD/Σ-Δ/bandcal/hold | PLL ≈ 1.0 mA ≤ 1.8 | [SCH] | `spec/pll-topology.md` §7–12 |
| **P2.6** closed loop | Accepted 2026-10-31 | duplex +2.8 dB SCH; open pts 1–3 closed | [SCH/MODEL] | `reports/phase2-review/p26-result-review.md` |
| **P2.7.0–.2** VCO layout / tank PEX | cfix trim; D20/D24 landing | — | [GDS/PEX-RC] | `spec/p27-layout-notes.md` |
| **P2.7.3b** duplex PN post-layout | −137.8 dBc/Hz worst | **+1.8 dB** vs −136 | [PEX-RC lumped+MODEL] | `analog/vco/step3/out/summary_pex_duplex_pn.txt` |
| **P2.7.4** LO layout | Leaves + band tops; D7 basis | — | [GDS/SCH] | `spec/p27-layout-notes.md` / LO summaries |
| **P2.7.5** PLL layout | `pll_analog_top` 0.530 mm²; dig 0.0532 | — | [GDS/TOOL] | p275a summaries |
| **P2.7.6–.7** island / IB / floor | Star, VR_LO, IB couple PASS | IB raw −84.1 vs −35/−15 | [GDS/PEX-RC/MODEL] | `summary_ib_coupling.txt` |
| **P2.7.8** synth_top | Unique LVS both tools; PEX written; dig GDS | 21309 devices; SVaricap M1.b only DRC | [TOOL/PEX-RC] | decisions 2026-12-13 unique LVS |
| **P2.7.8q** LVS flow / bandcal | lvsdb arbiter; bandcal re-confirm | W = 6/12 generator | [SCH/TOOL] | decisions 2026-12-13 LVS flow |
| **P2.7.9** system checks | All §1 / D7 gates PASS | thin margins below | [PEX-RC/MODEL/SCH] | `summary_p279_system_checks.txt` |

### P2.7.9 system numbers (vs `spec/pll-topology.md` §1 / D7)

| Check | Result | Limit | Spare | Tag | File |
|---|---:|---:|---:|---|---|
| Duplex PN VHF 175 | −137.8 dBc/Hz | −136 | **+1.8 dB** | [PEX-RC lumped+MODEL] | `summary_pex_duplex_pn.txt` |
| Ref spur worst RF | −109.3 dBc | −67 | +42 dB | [MODEL] | `summary_p279_spurs_rerun.txt` |
| Frac spur VHF/UHF | −123.0 / −126.0 dBc | −95 | ≥28 dB | [MODEL] | same |
| IB raw couple | −84.1 dBc | −35 / −15 | +49 / +69 dB | [PEX-RC-bound/HAND] | `summary_ib_coupling.txt` |
| Wake incl. bandcal | 128–149 µs | ≤ 150 | **1 µs** worst | [MODEL] | `wake_timing.py` |
| D7 VHF typ (analogue only) | ≈ **11.2** mA | ≤ 11.5 | **≈ 0.3 mA** | [SCH] | P3.0d basis; was 11.31 with dig HAND |
| D7 UHF typ (analogue only) | ≈ **10.3** mA | ≤ 11.5 | ≈ 1.2 mA | [SCH] | same (was 10.41) |
| PLL **analogue** | ≈ **0.9** mA | ≤ 1.8 | ~0.9 mA | [SCH] | P3.0d; `pll_dig_slow` is VR_DIG |
| UHF LO floor | −150.1 dBc/Hz | −150 | **0.1 dB** | [SCH] | p26 UHF floor |
| VHF 8-phase | 0.017° class to ≈ 1° | ≈ 1° | **0.017°** | [SCH] | decisions / LO MC |
| Die margin | ≈ 9.7 % on 2.6×2.6 | pad allows | — | [GDS] | decisions die floor |

## Thin-margin list (into Phase 3–5)

1. **D7 VHF ≈ 0.3 mA spare** (P3.0d analogue-only ≈ 11.2 mA) — still thin;
   `pll_dig_slow` is not in D7 (VR_DIG).
2. **Wake 1 µs** — host `WAKE` must cover the full **150 µs**.
3. **UHF floor 0.1 dB** — at the −150 gate.
4. **VHF phase 0.017°** — to the ≈ 1° 8-phase budget.
5. **Die ≈ 9.7 %** — compaction when margin < 9.5 % or RX/TX place.

## Open items carried to Phase 3–5

| Item | Phase | Note |
|---|---|---|
| Mixer placement (west-face VHF LO) | 3 | Routing / floor after RX mixer topology |
| RX / TX chains | 3–4 | Topology memos first |
| Chip top / pads / POR | 5 | SX1255 map |
| Chip art on die | 5 | Standalone cell may exist; place later |
| SVaricap M1.b foundry/PDK waiver | 5 | PCell geometry; extracts/LVS OK |
| LibreLane dig GDS already abut | — | **Done** (real GDS; not open) |
| Full-chip PSS on synth_top flatten PEX | — | Not required; VCO PEX + model accepted |

## xschem SVG / PDF exports

Re-exported / audited for the gate:

| Tree | sch | svg+pdf | Summary |
|---|---:|---|---|
| LO (`analog/lo/sch`) | 37 | 37/37 | `out/summary_export_xsch_lo_p27gate.txt` (incl. `synth_top` / island) |
| PLL (`analog/pll/sch`) | 23 | 23/23 | `out/summary_export_xsch_pll_p27gate.txt` |
| VCO (`analog/vco/sch`) | 17 | 17/17 | `out/summary_export_xsch_vco_p27gate.txt` |

## Failures

None on the Phase 2 numeric gates with the accepted methods.

## Owner decision

**Accepted 2026-12-13.** Thin-margin list and open items carried into Phase 3.

## Next run

**P3.0** — `spec/rx-topology.md` (RX-chain topology memo; D25–D31 proposed).
