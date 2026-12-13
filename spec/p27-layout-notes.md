# P2.7 layout notes

Status: **P2.7.3a–c** VCO post-layout **complete** **[PEX-RC lumped / MODEL]**
(peak sch-style N=20 PASS 1.249+3σ). **P2.7.4a3 sizing accepted**.
**Local-ckbuf loads + tops PASS** (2026-12-02). Die §8 margin **≈ 16 %**.
**VR_LO STOP (2026-12-02):** C-only design PM ≥ 60° PASS; hard LO-enable step
collapses — needs ≥ 10 µs I_div soft ramp or other topology.
Sign-off flattened `vco_top.sch` + `lvs_setup.tcl`. VCO full-cell bbox 0.4624 mm²
[GDS]. Chip art PASS.

---

## Inventory — blocks P2.7 must lay out

Device counts are from representative VACASK decks (MOS / MIM / svaricap / resistor instance tags) `[SCH]`; multifinger `ng` still counts as one instance. Exact LVS device counts come after xschem capture.

### Analogue (layout in P2.7)

| Block | Source (deck / script) | Devices (approx.) | Decisions |
|---|---|---|---|
| VCO core (NMOS XC) + tail + RC filter + tail C | `analog/vco/step2/run_step2.py`, `step3/run_step3.py` | Mid-band pick sim: ~14 MOS + 20 MIM + 2 svaricap + ~25 R (bank+var+bias); full with bypasses higher | D1 NMOS, D9 tail, D12 ≤ 4 mA |
| 8-bit bank + trim + switch + plate bias R + bank bypass | same; sizes in `step2/out/range.json` | 8× (2 MIM + 1 switch + 2 R + bypasses) | D8→D20 8-bit |
| AC-coupled varactor + bias R + var bypass | same (`sg13_hv_svaricap_fx`) | 2 svaricap + 2 coupling MIM + 2 R | D11 |
| Start-up bypasses `vbp` / `vbp_tail` | `run_step2.py` `bias_bypass_switches` | LV NMOS across rbf / rba* / rbb* / rvp/rvn | P2.6 op.2; D22 |
| Tapped L2n0 | EM GDS `sim/em/sg13-octagon-l2n0/tapped/`; lumped `analog/vco/models/l2n0_lumped.inc` | Custom TM inductor + CT | P2.0 / tapped EM |
| D22 amp-cal: V_DS-matched OTA DAC, peak det, SE cmp | `analog/vco/ampcal/` (`run_dac.py`, `run_detector.py`, `run_search.py`, `amp_common.py`) | Ampcal top sim ~61 MOS + 20 MIM + 2 var + ~34 R | D22, D12 |
| LO buffer | `analog/lo/step2/`, `step3/run_step3.py` | Part of LO chain | D12–D15 |
| CML ÷2 (UHF) / ÷3 (VHF) + enable | same | LO UHF sim ~120 MOS + ~50 R (full chain) | D13–D15 |
| CML→CMOS converter + TSPC counters / Johnson + retiming | same | included above | D14 |
| PFD + CP (replica, dummy, offset) | `analog/pll/step2/run_step2.py` | Linearity deck ~137 MOS | D16, D18 |
| Bias generator + I_cp DAC | `analog/pll/step4/run_step4.py` | Bias sim ~108 MOS | D18, step 4 |
| Window delay cells | `analog/pll/step4/` | in step-4 decks | lockdet window |
| V_tune hold switch + 2×1 kΩ divider | `analog/pll/step4/` | NMOS/PMOS TG | D20 hold |
| V_tune monitor comparators | `analog/pll/vtune_mon/` | ~18 MOS + ~10 R | D20 |
| Loop filter D19 | values in `spec/pll-topology.md` §13; device checks step 1 | C1 30.8 pF, C2 465 pF MOS; C3 3.1 pF MIM; R1 22.9 kΩ; R3 108 kΩ → ≈ **0.062 mm²** MOS | D17, D19 |
| VR_ANA1 LDO + 10 Ω + Cg 100 pF | `analog/vco/ldo/run_d21_vrana1.py` | LDO sim ~7 MOS + 1 MIM + ~8 R; Cg ≈ **0.0125 mm²** MOS | D10→D21 |

### Digital — stay in signed-off / AFE blocks (not re-laid as analogue)

| Block | Where it lives | Interface into P2.7 analogue |
|---|---|---|
| SPI / I2S / chip digital | `rtl/digital/`, layout **phase1l** (339 617 µm²) | Already signed off |
| MMD (pulse-swallow) | RTL `rtl/afe/mmd.sv` → **AFE/LO control** (D3), not phase1l | `div_clk` from CML first stage (D16); `run` / hold |
| Σ-Δ MASH 1-1-1 | `rtl/afe/sdm.sv` → AFE/LO | N to MMD |
| Band cal + amp SAR | `rtl/afe/bandcal.sv` → AFE/LO | `VCO_BAND`, `VCO_BIAS`, hold, cal_busy |
| Lock detector | `rtl/afe/lockdet.sv` → AFE/LO | UP/DN sample; window delay analogue |
| Sequencer | `rtl/afe/afe_seq.sv` → AFE/LO | `en_vco`, `en_lodiv`, `en_vco_bias_bp`, `en_vco_tail_bp`, … |
| V_tune flag sync | `rtl/afe/vtune_sync.sv` | From analogue monitors → `PLL_STATUS`[4:5] |

Crossing signals (see `spec/analog-digital-interface.md` §5–6): `VCO_BAND[7:0]`, `VCO_BIAS[7:0]`, `PLL_CTRL`, `en_*`, `hold`, `band_sel`, `div_clk` / LO CMOS clocks, `pll_lock`, V_tune monitor bits, I_cp code, MMD modulus controls.

---

## Before the first layout sub-step (carried forward)

VACASK SCH re-run done 2026-10-31 (`reports/sch-rerun-2026-10-31.md`): VCO range pass; LO UHF tt pass; PLL 2 µs smoke pass; UHF LO floor −150.1 dBc/Hz (full ÷2+Johnson) pass.

**VCO pnoise:** off-state **bank** bypass MOS break VACASK PSS (`summary_pss_bypass_parts.txt`; tail/var OK). Bank-omitted PN accepted to start layout: tt 3.65 −122.7 / ss85 4.20 −119.4 dBc/Hz @ 1 MHz (`summary_pn_nobank.txt`). Off-switch noise bound **closed 2026-11-01** (`summary_bound_bank_switch.txt`): tt +0.59 dB (margin +6.1 dB); ss85 Δ +0.006 dB. Detector PN bound `[HAND]` ≈ 0 dB powered down (D22); CML load `[HAND]` ≤ +0.3 dB on top of buffer +0.14 dB (`summary_real_load.txt`).

**Post-layout VCO phase noise:** P2.7.3b PASS — bank-omitted PSS with PEX lumped C/R + the three `[HAND]`/`[SCH]` bounds (bank switch, detector, CML); Magic 2-term svaricap not used.

P2.3 closed 2026-11-11 (real LO load; D1 keep NMOS).

---

## Open IHP LVS issues — workarounds

| Issue | Problem | Workaround until the pin moves | Re-check |
|---|---|---|---|
| [#861](https://github.com/IHP-GmbH/IHP-Open-PDK/issues/861) | Missing ThickGateOx (44/0) → SVaricap not extracted in KLayout LVS | Do not treat a clean VCO LVS as proof that the varactor is present. Keep a device-level checklist: count of `sg13_hv_svaricap` in schematic vs drawn PCells; optional textual LVS waiver with the open-issue ID until ThickGateOx is in the deck | First VCO LVS on the new pin |
| [#753](https://github.com/IHP-GmbH/IHP-Open-PDK/issues/753) | KLayout LVS does not check `Nx` on SVaricap | Draw the intended finger count; record `nx` in the schematic and in the layout notes. LVS cannot prove finger count — rely on PCell parameters and visual / scripted GDS property check | First multi-finger SVaricap LVS |
| [#512](https://github.com/IHP-GmbH/IHP-Open-PDK/issues/512) | `rfcmim` LVS: multi-port warnings; crash on series/parallel combination | Prefer single `cap_rfcmim` devices or a combination style already proven on this deck; avoid untested series/parallel banks in one LVS cell until fixed. Cap bank and AC-coupling MIMs: one device per schematic instance where practical | First bank / coupling MIM LVS |

Related: maximal DRC for SVaricap at `w=3.74u` (#639 fixed upstream — confirm on this pin during P2.7). See also `reports/pdk-tool-issues-2026-10-30.md`.

### Moscap bulk LVS overlay (project rule, 2026-12-13)

Stock PDK `cap_connections.lvs` names `moscap_p` / `moscap_n` bulk only through
TEXT-63 `NW*` / `SUB*` soft-connect, and also soft-connects `bulk_port↔diff`
without Cont. Labels hid missing straps when paired with an NW→vdd equate;
bare `bulk_port↔diff` lets a shared M1 strap borrow Cont from a neighbour.
Layout cells with moscaps now use real Cont + Metal1 on the PCell tap bars and
Metal1 pin text (`vdd` / `gnd`) — no TEXT-63 aliases.

**Project deck:** `analog/vco/layout/p27_vr_lo/lvs_moscap_metal_bulk.py`.
Copies the PDK LVS tree into a work dir, removes the stock moscap bulk
soft-connects (label + bare `bulk_port↔diff`), and installs Cont-gated rules:

- `pmoscap_bulk_cont = cont_drw.and(pmoscap_diff_port)` (nactiv∩nwell∩Cont);
  same for n-moscap with `nmoscap_diff_port` (pactiv tap∩Cont).
- `connect(diff_port, cont)`, `connect(bulk_port, cont)`, `connect(cont, metal1_con)`.
- Connects through **well ∩ tap diffusion ∩ Cont → M1** only.

Wired from `run_prove_leaf.py` / `run_drc_lvs.py` for moscap cells (`pll_lf`,
`vr_lo_cout`, `pll_analog_top`, `synth_island` / `synth_top`, …).

**Negative test:** `analog/pll/layout/p275a/run_moscap_bulk_neg_test.py`.
Duplicates one `moscap_p`, strips Cont∩nactiv on that instance, and severs bulk
M1 so a neighbour Cont on the shared strap cannot name the net. Expect:
positive `pll_lf` LVS PASS; one-tap-removed LVS FAIL. Summary:
`out/neg_moscap_tap/summary_moscap_bulk_neg_test.txt`.

**Phase 5 sign-off:** run against the **foundry / stock PDK deck** (no project
overlay). The overlay is a development check that Cont taps are present; it is
not a substitute for the foundry LVS deck at tape-out. Density DRC remains
deferred to Phase 5 as elsewhere.

---

## VR_ANA1 / LO supply (D21, 2026-11-01)

Pin 3 is the filtered VCO+LO+CP rail (LDO → 10 Ω → pad → 100 nF). Board C filters LDO noise at duplex offsets; **bond inductance isolates the board cap at divider frequencies** (175 MHz–2 GHz |Z_pad| ≈ 1–90 Ω).

**Local on-chip decoupling (required in layout):**
- Place MIM / MOS bypass at the **VCO centre-tap** and at each **CML / TSPC divider supply** tap so GHz switching currents close on-chip, not through the bond.
- Target: discrete supply-push spurs at divider frequencies **≤ −80 dBc** at the VCO (1 mA into |Z|~few Ω is already near that; keep local C so |Z| stays low).
- Do not rely on the VR_ANA1 100 nF for GHz bounce.

**P2.7.4d step 0 supply check (2026-12-02) [SCH+HAND] — STOP:**
All divider domains (vbuf / vdv / vcv / vdg / vdd) are after the 10 Ω, on
the same pad star as the VCO CT and CP [D21]. At VHF I_max 12.05 mA:
V_pad_min ≈ **1.087 V** (±5 % LDO / ±20 % R) [HAND]; domain ≈ **1.081 V**
after R_route — vs prior TB **V_min 1.181 V** (−100 mV). Divider chain
≈ 7 mA through the filtered node; LO-enable ΔV ≈ 70 mV → Δf ≈ 2.1–3.5 MHz
(K_push −30…−50 MHz/V) [HAND]. Detail:
`analog/lo/sch/out/summary_p274d_supply_check.txt`.

**D21 amended pre-R attempt (2026-12-02) [SCH] — STOP:**
Owner chose dividers from LDO output before 10 Ω + C_div; VCO+CP after R.
Retarget V_LDO **1.2509 V** for pad ≈ 1.20 V at I_vco=5.09 mA. Proposed
C_div = **100 pF MOS** (0.0125 mm²). Baseline Cg/Rz/ib: ss/125 PM **55.4°**,
tt noC **58.2°**, tt light **57.9°** (MISS vs ≥ 60°). Comp sweep cannot hit
ss RLC and noC together. LO-enable step ΔV_vout ≈ **−67…−73 mV**, ΔV_pad ≈
**−24…−49 mV** [SCH]. Pad S_v @ 1 MHz ≈ **3.3 nV/√Hz PASS**; @ 100 kHz ≈ 92
nV/√Hz (no 100 kHz limit in D21). Would-be divider V_min ≈ **1.243 V** ss
[SCH]. Second LDO: I_q ≈ 40–80 µA, area ≈ 0.015–0.025 mm² [HAND].
`summary_d21_preR_div.txt`, `summary_d21_preR_comp_tune.txt`.

LDO compensation closed 2026-11-01: Rz=500 Ω + **Cg=100 pF** to gnd. Transient HOLD; PM ≥ 60°; S_v(pad)≈3.0 nV/√Hz @ 10 mA. `analog/vco/ldo/out/summary_ldo_verify.txt`.

**Cg area budget (layout):** 100 pF → **≈ 0.0125 mm²** as thin-oxide MOS (≈ 8 fF/µm²) or **≈ 0.067 mm²** as MIM (1.5 fF/µm²). Prefer MOS. On-chip LDO Cout remains a small MIM (~100 fF class); the board 100 nF is off-chip.

---

## Tapped L2n0 EM ✅ (2026-11-01) [EM]

CT via at outer-turn bottom midpoint. Palace 3-port: L 1.685 / 1.690 / 1.703 nH, Q 14.13 / 15.15 / 16.66 at 3.1 / 3.5 / 4.2 GHz; \|V_CT/V_diff\| ≤ 0.0036; within 2 % of untapped. **[HAND]** 1.4 % lower Q at 4.2 GHz → ≈ 0.1 dB PN. Details: `spec/provisional-tank-q.md`, `sim/em/sg13-octagon-l2n0/tapped/review/em_summary.md`.

---

## Plan — numbered sub-steps (one prompt-06 run each)

Dependency order. Every analogue block: **xschem `.sch` + SVG/PDF**, then layout **`.gds.gz`**, KLayout DRC, netgen LVS (with #861/#753/#512 workarounds), PEX where listed, KLayout PNG/SVG, `out/summary_*.txt`. Netlist equivalence: generated VACASK deck from xschem must match the simulated deck (device types, connectivity, key parameters) before layout.

### P2.7.0 — Plan + floorplan ✅
**Inputs:** closed P2.3–P2.6; notes above.  
**Outputs:** this file; `spec/p27-floorplan.md`; `phase2-plan.md` §3 update.  
**Pass:** D23 Option A recorded 2026-11-11. **No layout.**

### P2.7.1 — xschem capture: VCO + amp-cal + LDO ✅
**Outputs:** `analog/vco/sch/`; SVG/PDF; `out/summary_xsch_vco.txt`. Whole-die tally in `p27-floorplan.md` §8.  
**Pass:** capture accepted (`decisions.md` P2.7.1 results). Range miss deferred to 1b.

### P2.7.1b — Range shift cause + re-baseline (done 2026-11-11, finding)
**Outputs:** `sch/out/summary_p271b.txt`, `summary_range_shift.txt`; `step2/out/range.json` + `range_2026-10-25.json`; `summary_range.txt`, `summary_steps.txt`; `step3/out/summary_8bit_range.txt`; D22 `ampcal/out/summary_search_rebaseline.txt`; landing `sch/out/summary_land_rebaseline.txt`.  
**Pass / finding:**
- Cause: off-state **bank** (+ var) bypass C (−18 MHz at code 0 vs nobp). PDK pinned.
- Re-baseline done. 15-corner **3.12–4.20 covered**; oxide ≤ 1.46 V; worst top margin **39 MHz**.
- Band steps **FAIL** (1.06 V at 127→128). Held for 1c.

### P2.7.1c — Binary bank bypass + re-trim (done 2026-11-11; accepted in `decisions.md`)
**Outputs:** `sch/out/summary_p271c.txt`; `step2/run_step2.py` + `run_wake_bank_bypass.py`; `sch/vco_bank.sch` + exports; `range.json`; `summary_steps.txt`; `step3/out/summary_8bit_range.txt`, `summary_spot_steps.txt`; D22 `ampcal/out/summary_search_p271c.txt`; landing `summary_land_p271c.txt`.  
**Pass / finding:**
- Bank bypass W = max(0.15 µm, 5 µm × 2^(k−7)); wake ≥ 3800 τ in 1 µs — PASS.
- tt carries 0.97–1.02×; steps ≤ 0.296 V — **accepted** (inside D20 0.23–0.30 V).
- 15-corner PASS (top margin 140 MHz, bottom 77 MHz); D22 PASS.
- ss85 127→128 ratio 1.52 held for the P2.7.2 D20 landing gate.

### P2.7.2 — Layout: VCO (inductor + core + bank + var + bypasses + amp-cal)
**Status: FINDING (placement d4284fc). Split a/b/c. P2.7.2a recorded; P2.7.2a2 stop (bank_unit + Q).**

#### P2.7.2 layout (2026-11-12) — placement FINDING
**Outputs:** `analog/vco/layout/` — `build_vco_layout.py`, `out/vco_top.gds.gz`,
`summary_layout_build.txt`, `summary_drc_lvs.txt`, `summary_drc_waivers.txt`,
PNG/SVG (top/core/bank/inductor), KLayout LVS extract + logs.
- Outline **0.4457 mm²** [SCH layout]. Placement-only — **not** accepted for PEX
  (`decisions.md`). Density fill waived at block level; TV2.a **not** waived
  (fix via arrays in 2a). Cnt.b / M1.b / M5.b → routed respin.

#### P2.7.2a (2026-11-12) — LVS flow, hierarchy, inductor vias, area
**Outputs:** `analog/vco/sch/` hierarchical `vco_top.sch` + `out/summary_hier_equiv.txt`;
`analog/vco/layout/p272a/` proof cells + `out/summary_lvs_proof.txt`,
`out/summary_area_plan.txt`; tapped inductor via-array GDS + net/R check.
- **Hierarchy:** `vco_top.sch` instantiates l2n0, vco_core, vco_bank, vco_var,
  vco_tail_dac, ampcal_det. Equivalence vs flat: bank/core/var/L match; explained
  diffs = D22 tail vs step2 stand-in, ampcal present, no CML buffer [SCH].
- **LVS flow (a):** PDK netgen + KLayout. **dac_unit** MOS flow accepted; **bank_unit**
  FAIL. Inductor TV2.a arrays DRC-clean; EM ΔL PASS / ΔQ −3.3…−3.8 % (one run).
- **Area:** compact **0.22–0.28 mm²** [HAND] vs old D23 0.15–0.20 → **D23 amended**
  to VCO island **≤ 0.30 mm²** (`decisions.md` 2026-11-12 — P2.7.2a result). Tank not
  redesigned. Die tally §8 updated; still fits ≈ 2.5 × 2.5 mm with pad ring.

#### P2.7.2a2 (2026-11-12) — proof cells clean, Q confirm, area tally
**Outputs:** `analog/vco/layout/p272a/build_lvs_proof_cells.py`, `run_lvs_proof.py`,
`out/summary_lvs_proof.txt`; `spec/p27-floorplan.md` §8; this note; `phase2-plan` §3.
- **dac_unit PASS:** DRC clean (density waived); KLayout LVS PASS; netgen “Circuits
  match uniquely.” Extract: 2× PMOS W/L match, bulk=vdd. Gate Cont on upward poly pad
  above real Activ top; xraw exits sideways below pad band [SCH layout].
- **bank_unit FAIL (a2):** DRC non-density M1.b / M2.a / TM1.*; extract merged `bb|g`.
  Causes recorded for a3 (Cont-on-L=0.13, M1 across S/D, finger W clamp).
- **Inductor Q:** mesh1 not finished in a2; ΔQ −3.3…−3.8 % unconfirmed then.
- **Area:** §8 re-totalled; die ≈ 3.6–3.7 mm² fits 2.5 × 2.5 mm + pad ring.

#### P2.7.2a3 (2026-11-12) — bank_unit clean + inductor Q gate
**Outputs:** `build_lvs_proof_cells.py` (a3 rewrite), `out/summary_lvs_proof.txt`,
`out/q_gate/summary_q_gate.txt`, `sim/em/.../em_summary_p272a2_mesh1.md`; this note;
`phase2-plan` §3; `decisions.md` a3 result.
- **bank_unit PASS:** DRC non-density none (density waived); KLayout LVS PASS; netgen
  “Circuits match uniquely.” Extract: NMOS W=10.32 (ng=2), 2×0.15 bypass, 2×rhigh,
  2×cmim; pins bb/g/gnd/tn/tp/vbp separate [SCH layout]. Fixes: ng=2 + poly gate strap;
  Cont off Activ; M2 side-spur outer join; 1×1 via_stack; rhigh/MIM on outboard M2;
  TM1 ≥ 1.70 µm (TM1.a).
- **Inductor Q gate:** mesh1 finished [EM]: L≈1.69 nH; Q 13.70/14.74/16.31 at
  3.1/3.5/4.2 GHz; ΔQ −3.54/−3.63/−3.49 % vs tapped (worst −3.63 % ≥ 2 %). No wider-via
  EM this run. Swing ff/cap_wcs/85 °C I_tail=4 mA: **0.6435 V** ≥ 0.54 → PASS [SCH].
  Worst-corner VACASK PSS/pnoise **did not converge** (several settings) [SCH tool].
  Leeson ΔL from ΔQ ≈ 0.32 dB [HAND]; prior ss85 4.20 margin +3.6 dB → est. **+3.28 dB**
  [HAND]. Formal SCH PN gate left for owner decision.
- **P2.7.2a finished**; Q gate accepted in `decisions.md` (2026-11-12 — P2.7.2a3 result,
  inductor Q gate). Next was **P2.7.2b**.

#### P2.7.2b (2026-11-12) — first routed sub-block (core + tank) **PASS** (re-spin 2)
**Outputs:** `analog/vco/layout/p272b/` — first-attempt `build_core_tank.py` /
`run_drc_lvs.py`; re-spin `build_pair.py`, `build_assemble.py`, runners;
`compare_fab_lvs_gds.py`; `out/vco_xc_pair.gds.gz`, `out/vco_core_tank{,_b,_c,_d}.gds.gz`,
PNG/SVG, DRC/LVS/netgen logs, `summary_assemble_*_PASS.txt`, `summary_rc_tank.txt`,
`summary_fab_lvs_gds_diff.txt`.
- **First attempt:** DRC/LVS FAIL; `tn|tp` merge; W=64. Causes: PCell psub GR; MIM∩CT;
  gnd×drain; gate jog×drain; S/D column polarity wrong (even=D not S).
- **Re-spin (bottom-up):**
  - **Pair cell `vco_xc_pair`:** DRC PASS (density none); KLayout LVS PASS; netgen PASS.
    even M1 cols = drain, odd = source [LVS]; M2 join for S/D (no M1 across array);
    end dummies W=4×2 → W=8 combined; gates poly-strapped (bank_unit). Two W=32 devices;
    tn, tp, tail, gnd separate.
  - **Stage a (L2n0 + CT):** DRC PASS; KLayout LVS PASS; netgen PASS. Area 0.093 mm².
    Inductor: fab GDS keeps `l2n0_em` spiral; LVS uses pin-only `l2n0` (spiral vias on
    133/134 DC-short LA–CT–LB in the LVS stack).
  - **Stage b (fixed MIM + rfx) — re-spin 1 FAIL:** MINUS|TIE|gnd; root cause found in
    re-spin 2: `rfcmim` PCell has a **solid M1 shield** over the full bbox (= TIE/gnd via
    Cont/Activ). Any M5→M1 via on MINUS shorts fx to TIE [PDK geometry].
  - **Re-spin 2 (2026-11-12):** keep schematic `rfcmim` (not cmim). Route MINUS→fx on
    **M2** (via_stack M5→M2), drop M2→M1 only south of the shield; TIE outboard to gnd;
    rhigh top=fx, bottom=gnd + ptap. PLUS Y = origin+8 (pin centre). Stages **b, c, d:**
    DRC PASS (density none); KLayout LVS PASS; netgen “Circuits match uniquely”
    (property noise: extract A/P/ps vs sch; `ct` disconnected — same as stage a) [TOOL].
    Netgen rewrite: `rfcmim`→`cap_rfcmim`, C/R→X for 3-terminal devices [PDK].
  - **Assembled area (stage d):** **0.1102 mm² ≈ 36.7 %** of ≤ 0.30 mm² [GDS].
- **Inductor LVS:** PDK deck recognises inductor2/3 with IND markers; L2n0 EM has none →
  pin-only LVS GDS. `compare_fab_lvs_gds.py` PASS: fab vs LVS differ only by `l2n0_em` [TOOL].
- **ng:** not in extract; layout `ng=8`, W=32 matches sch; finger count checked in
  `build_pair.py` [LAYOUT] (decision accepted).
- **EM dens [HAND]:** `SG13G2_os_process_spec.pdf` strings — no mA/µm table [DS miss].
  HAND limits M1–M5 ≈ 1.0 mA/µm, TM1 ≈ 5; tank 4 µm → J=1.0; CT 8 µm → 0.50 at 4 mA.
- **RC report (routing changed) [HAND]:** C_add/side ≈ 15–30 fF; Rs pair→L ≈ 0.2–0.4 Ω;
  no spare-bank flag. See `out/summary_rc_tank.txt`.
- **Next:** was D24 bank (done below).

#### P2.7.2b D24 bank (2026-11-12) — **PASS** (stages a–d)
**Outputs:** `analog/vco/layout/p272b_bank/` — `build_cells.py`, `run_drc_lvs.py`,
`cell_sizes.json`; `out/bank_cell_b{0..4}.gds.gz`, `bank_cell_u*.gds.gz`,
`vco_bank.gds.gz`, PNG/SVG, DRC/LVS/netgen per stage, `summary_rc_bank.txt`.
- **Architecture [SCH]:** 5 binary + 7 thermo (32 LSB); bypass
  W=max(0.15, 5·2^(k−7)) µm; 3→7 decoder in AFE RTL → bank pins g0–g11 / bb*.
- **Centroid order:** thermo [0,1,2,D,3,4,5,6] in 2×4; binary row south.
- **Stage a–d (first pass):** DRC/LVS/netgen PASS; area 0.1509 mm²; ng_req=123
  clamped to ng_lay=100 [TOOL].
- **Bank fix (2026-11-12) — PASS:**
  - Area forecast [HAND/TOOL]: remaining blocks ≈ 0.028 mm² vs 0.038 free →
    **fits** (no D23). See `out/summary_area_forecast.txt`.
  - Finger: sch + step2 + layout **ng=100** at W=308.58 (not split); poly-count
    script PASS (`out/summary_finger_check.txt`).
  - Band range [SCH]: least-margin corners still cover (top +130 MHz, bottom
    +76 MHz) — `step3/out/summary_bank_ng100_range.txt`.
  - Dummy in slot D: unit cell, all pins → gnd on M3 east corridor (vias outside
    cell); sch `xbdum*` / `msdum` in `vco_bank.sch`. DRC + KLayout LVS + netgen
    PASS on `bank_cell_dummy` and `vco_bank` (density waived; property noise).
  - Denser pack: gap_x=2, gap_y=5.5, corridor=4; pitch 134.5×90.8 µm; area
    **0.1514 mm²**; with core 0.1102 → **0.2616 mm²** [GDS].
- **RC [SCH/HAND]:** boundary step 8.58 fF ≈ 0.69 LSB (P2.7.3 flag); wiring
  ~20–40 fF/side. See `out/summary_rc_bank.txt`.
- **Next:** was tail / DAC / OTA — blocked on D9 (below).

#### P2.7.2b D9 / tail gate (2026-11-12) — **FINDING** (no layout)
- Area: ideal `cbf` 50 pF as MIM → island ≈ 0.316 mm² > 0.30 [PDK/TOOL]. Thin-ox
  `moscap_n` 5×30/30 µm fits (~0.279) but VCO ΔL **+0.516 dB @ 100 kHz** vs ideal
  (pass < 0.2 dB) [SCH]. Schematic unchanged; no tail GDS.
- Outputs: `analog/vco/layout/p272b_tail/out/summary_area_d9.txt`,
  `summary_d9_mos_vs_mim.txt`, `summary_d9_finding.txt`; `decisions.md` finding;
  floorplan §8 optional raise to 0.34 mm².
- **Next:** owner decision on D9 options A–D; then resume tail / DAC / OTA.

#### P2.7.2b DAC array — routing plan (2026-11-13) [PDK / HAND]

Recorded before redraw (`decisions.md` “P2.7.2b DAC array”). Compact 0.0064 mm² kept as
area target class; LVS shorts fixed by opening pitch within ≤ 0.015 mm² and one direction
per metal.

**PDK channel (SG13G2 tech defaults) [PDK]:**
| Rule | Value |
|---|---|
| M1 width / space | 0.16 / 0.18 µm |
| Mn (M2/M3) width / space | 0.20 / 0.21 µm |
| Via1 width / space | 0.19 / 0.22 µm |
| Track used | width 0.40 µm, pitch 0.90 µm (0.40 + 0.50 margin) |

**Layer directions (strict):**
| Layer | Direction | Nets |
|---|---|---|
| M1 | local only | unit straps, pins, NW tap |
| M2 | horizontal only | vdd spine; xraw spine; pbias track; one track per code (`base`, b0..b4, `D`) above the array |
| M3 | vertical only | drops from each pin’s **lane X** up/down to its M2 track |

**Why lane X:** unit `code` pins share the same X in a column. A raw M3 riser at pin X
merges every bit in that column. Each cell jogs on M2 inside a right-hand **lane
channel** to a per-bit lane X (lanes stay inside the cell pitch so neighbours do not
overlap), then M3 rises only on that lane.

**Pitch / area forecast [HAND] → measured [GDS]:**
- Unit bbox 5.20 × 6.17 µm (no per-cell GR) [GDS].
- Lane channel = 7 × 0.90 = 6.30 µm.
- `pitch_x` = 12.50 µm; `pitch_y` = 8.17 µm [GDS].
- Full array (all codes) bbox area **0.0068 mm²** ≤ 0.015 [GDS].

**Build order (LVS after each) — DONE 2026-11-13 [TOOL]:**
(a) vdd + pbias + xraw, all codes on `code_gnd` — DRC/LVS/netgen PASS;
(b) b0 → b4 → D one bit at a time — each step PASS;
(c) full `all` — DRC clean (density waived), KLayout LVS PASS, netgen PASS;
    55 nets match schematic (51× xd + vdd/pbias/xraw/code_*).

**Fixes recorded during prove:**
- Via centre = via_stack origin (not −0.2 offset) so bus vias land on M2 tracks.
- xraw M2 spine below outer GR (abb.bottom−4); pin M1 on GR shorted xraw→vdd [LVS].
- NW fill under array so PMOS bulks merge to GR→vdd (else 51 floating bulks) [LVS].
- Array unit instances: no m1pin/m1txt (unit pin texts became top ports) [LVS].
- No second Via1 on unit xraw pin (V1.b vs unit via) [DRC].
Centroid order and edge dummy kept.

#### P2.7.2b OTA / d9_rc / cbf (2026-11-13) — cells PASS; join STOP
**Outputs:** `analog/vco/layout/p272b_tail/` — `ota_vds`, `d9_rc`, `cbf`, `tail_block`
GDS.gz / PNG / SVG / DRC / KLayout LVS / netgen; `check_fingers.py`; this note;
`decisions.md` “d9_rc / cbf done; join + island gate”.

**KLayout LVS vs netgen disagreement (d9_rc WIP, cause recorded) [TOOL]:**
- Prove script uses `--ignore_top_ports_mismatch`. When the bypass gate Cont missed the
  poly strap (0.10 µm gap) and gnd pin M1 did not touch the ptap, extract had ports
  `nb,nbf` only, gate `$8`, bulk on `nb`. KLayout still reported PASS (ignored missing
  ports). Netgen compared full circuits (4 nets vs 3) and failed pin matching.
- Rule kept: cell fails until both pass and the cause is recorded. After the Cont/gnd
  fixes both PASS. Same flags remain on the prove script for consistency with bank/core.

**Netgen audit (accepted cells) [TOOL]:**
| cell | netgen |
|---|---|
| dac_unit, dac_array, tail_mt, ota_vds, d9_rc, cbf | Circuits match uniquely |

**d9_rc PASS:** 0.0039 mm²; ports nb, nbf, en_vco_bias_bp, gnd; mbp ng=4 [GDS/TOOL].
**cbf (rfcmim 16×) rejected for area** (`decisions.md` 2026-11-14): 0.0574 mm²;
breakdown MIM 0.0333 + ring/shield 0.0185 + empty 0.0056 ≈ +72 % over MIM [GDS].

#### P2.7.2b compact cmim cbf + join (2026-11-14)
**cmim PN/swing gate PASS [SCH]:** 7× side 69.007 µm (Cmax 8 pF → side_max 73.03 µm
[PDK]); ΔL −0.011 / 0.000 dB @ 100 kHz / 1 MHz; swing +0.02 % vs ideal
(`out/summary_cmim_vs_ideal.txt`). Parallel 7× tiles (PSS on single size not required).
**cbf layout PASS [TOOL/GDS]:** 7× cmim, pitch 70.14 µm (M5 abut, same-net gnd), one
ptap GR; PLUS=nbf (TM1), MINUS=gnd (M5); area **0.0431 mm²**; DRC clean (density
waived); KLayout LVS PASS; netgen PASS (`w=l=68.94u m=7` extract-rounded). Sch /
vacask re-netlisted to 7× `cap_cmim` [SCH].
**tail_block join PASS [TOOL] (2026-11-14):** see join section below. Join bbox
**0.2352 mm²** [GDS].
**Island sum [GDS]:** 0.1102+0.1514+0.0073+0.0058+0.0017+0.0039+0.0431 = **0.3234 mm²**
(laid-out cells only). Forecast varactor+D22+top ≈ **0.017 mm²** [HAND] → **≈ 0.340 mm²**,
at the ≤ 0.34 limit (not 0.0166 headroom). ≤ 0.36 not opened yet.

#### P2.7.2b join layer-usage map + routing plan (2026-11-14) [GDS]
Source: `analog/vco/layout/p272b_tail/out/summary_join_layer_map.json`.

| Cell | Metals/vias present (area order) | Free over cell bbox |
|---|---|---|
| dac_array | M1, M2, M3 (heavy); Via3/Via4 | M4, M5, TM1 (go around or jump on M4+) |
| tail_mt | M1 full; M2 south strip only; Via4 | M3+ over device body; avoid south M2 band |
| ota_vds | M1, M2; Via4 | M3+ |
| d9_rc | M1, M2 (tall); Via4 | M3+ |
| cbf | M1 (GR); M5 + TM1 plates; tiny M2–M4 in via stacks | **No** signal over plates — route **around** bbox |

**Rule:** never run inter-cell straps on a layer a child already uses inside that
child’s bbox. Pin escape: short M1 to via → up to the free layer → corridor → down.

**Channels [HAND]:** west (x < all cells), east (x > all cells), south (y < all),
sky north of cbf / along d9 top. Power stays on **M2 in corridors only** (power-only
already kept gnd≠vdd). Signals on **M3 in corridors**; any hop **over dac** uses
**M4** (dac owns M3). cbf nbf stays TM1 at the pin, via down to M3/M4 only at the
east/south edge outside the plate array.

**Prove order:** power → tail → filter(nbf) → nb → xraw → bypass → codes; DRC+LVS
after each; stop at first port merge.

#### P2.7.2b tail_block join PASS (2026-11-14) [GDS/TOOL]
Incremental join with layer-map corridors (`build_cells.py` `--nets`).
**Causes fixed [LVS/DRC]:**
- `gnd|tail`: M1 ox=−2 and M2 south through `tail_mt` hit drain finger / drain M2
  bar → via at pin, M2 west in rail gap then corridor.
- `gnd|nb|vdd` / M1.b: M1 jogs through ota/d9 → via at pins / M2–M3 on real metal only.
- `nb|xraw`: M3 at out_via Y crossed xref pad → nb south corridor first.
- Floating xraw / +1 net: vias placed on empty metal → vias on real M1/M2 strips.
- `d1≡vdd` (even at power+tail): M2 vdd strap through ota hit d1 ring at y≈23.3 →
  ota vdd on **M3 over cell** to east corridor.
- Codes: pbias north jog crossed code bus; stub–pin M1 gap → M1.b.
**Pass [TOOL]:** DRC clean (density waived); KLayout LVS PASS; netgen “Circuits match
uniquely” (69 nets); ports 17 top-level only (no child pin texts); property noise =
missing as/ad/ps/pd/area/b (same class as child proves). Tail port present.
**Area:** join bbox **0.2352 mm²** [GDS]; island cells **0.3234** + forecast **0.017**
→ **≈ 0.340 / 0.34** [GDS/HAND] under **cell-sum** accounting (superseded for the
island gate by the footprint method below).
Artifacts: `analog/vco/layout/p272b_tail/out/tail_block.gds.gz`,
`summary_join_step_full.txt`, `summary_join_layer_map.*`.

#### P2.7.2b island footprint reconciliation + D23 finding (2026-11-14) [GDS/HAND]
**Method:** island = sum of placed block footprints + forecast (not cell area sums).
Prior join bbox **0.2352** → owner chose reshape (not raise to 0.52).

#### P2.7.2b reshape + island stop (2026-11-14) [GDS/TOOL]
**Cells PASS:** `d9_rc` serpentine b=16 (R 962880→998699 [PDK]); `tail_mt` 2×2 of
120u/4u ng=24; `cbf` 3×3 cmim; DRC/LVS/netgen (+ fingers) each [TOOL].
**Floorplan [HAND]:** dac|ota|d9 south; mt; cbf. Place-only join **0.0805 mm²** [GDS].

| Block | Footprint (mm²) | Source |
|---|---|---|
| core + tank | **0.1102** | [GDS] |
| bank | **0.1514** | [GDS] |
| tail place-only | **0.0805** | [GDS] |
| forecast var+D22+top | **≈ 0.017** | [HAND] |
| **Island sum** | **≈ 0.359** | at ≤ 0.36 |
| with power corridors | join ≈ 0.091 → island ≈ **0.370** | **> 0.36** |

**Join:** power+tail intermediate ports clean; filter merges `nbf|gnd|vdd` — full join
not finished. **Stop for owner** (`out/summary_reshape_stop.txt`). Varactor not started.

#### P2.7.2b filter merge fix + full join + island outline (2026-11-14) [GDS/TOOL]
**Filter-node merge cause [PDK/LVS]:** cmim stack is M5 bottom plate (gnd) / TopVia1 /
TopMetal1 top plate (nbf). Prior join routed nbf on M2/via over the cbf block and its
ring, shorting nbf|gnd; ota vdd M2 at y≈21 crossed d9 nbf; dac vdd via landed in M2
rails → pbias|vdd. Fix: nbf escapes on TM1 north / M3 east only (no filter metal on
M5 or below over cbf); ota vdd via alley on M2; dac vdd on M1 north of M2 rails then
via. Recorded in join build (`build_cells.py`) and prove logs.

**Full join PASS [TOOL]:** DRC clean (density waived); KLayout LVS PASS; netgen
“Circuits match uniquely” (69 nets); 17 top ports; no child pin texts. Spice rhigh
must carry extract props `l=21.285u ps=0.18u b=16 m=1` [TOOL] (PCell Calculate=l;
omitting `ps`/`b` fails KLayout LVS while netgen still matches). Footprint
**0.0950 mm²** [GDS] (`out/tail_block.gds.gz`, `summary_prove_join_full_lfix.txt`).

**Island outline GDS [GDS]:** `vco_island_outline` places core+tank, bank, tail_block
(blocks only; no inter-block routing) with reserved pocket for varactor / D22 / top
corridors. Compact pack: bank south; core|tail north (gap=0).

| Item | Area (mm²) | Source |
|---|---|---|
| core + tank | **0.1102** | [GDS] |
| bank | **0.1514** | [GDS] |
| tail_block join | **0.0950** | [GDS] |
| reserved pocket | **0.0187** (target 0.017) | [HAND/GDS] |
| cell-sum + forecast | **0.3737** | ≤ 0.38 |
| **island outline bbox** | **0.3906** | **> 0.38** [GDS] |

**Stop:** outline overrun **+0.0106 mm²** vs D23 final ≤ 0.38. Per decisions: finding
with numbers, not a further raise. Die-level gate at P2.7.2c (`decisions.md`
2026-11-14 island outline finding).
Artifacts: `out/vco_island_outline.gds.gz`, `summary_island_outline.txt`.

#### P2.7.2b varactor + bias (2026-11-14 / join 2026-11-16) [GDS/TOOL/SCH]
**d9_rc geometry [SCH/TOOL]:** xschem / netlists carry rhigh `w=0.5u l=21.285u b=16`
(extract). R check: prior reshape **998.7 kΩ** [PDK] stands (GDS unchanged);
extract-L CbResCalc 1.030 MΩ is a different path. Filter pole ≈ 3.19 kHz at prior R
[SCH/PDK]. KLayout LVS + netgen uniquely; no l/b delta. Summary:
`p272b_tail/out/summary_d9_r_resim.txt`.

**SVaricap LVS [TOOL]:** this PDK pin extracts `sg13_hv_svaricap` (ThickGateOx present);
netgen lists the device. #861 workaround not needed for recognition; #753 Nx still
unchecked by LVS — scripted Nx=10+10. M1.b on bare SVaricap PCell waived for
sv_pair / vco_var (density + this rule).

**Sub-cells** (`analog/vco/layout/p272b_var/`):

| cell | DRC (dens. + SVaricap M1.b waived) | KLayout | netgen | note |
|---|---|---|---|---|
| sv_pair | M1.b (PCell) | PASS | PASS | ports G1/G2/W |
| mim_couple | PASS | PASS | PASS | stacked for strip width |
| bias_r | PASS | PASS | PASS | 2M folded; l=42.095u |
| bypass_pair | PASS | PASS | PASS | ng=2 |
| vco_var join | M1.b (PCell) | PASS | PASS | M3/M4 spines; M1 gnd bus |

**Join routing [TOOL]:** M4 horizontals at per-net Y slots + M3 spines; gnd on M1
east bus. LVS spice exports G1/G2 (SVaricap-named nets) so netgen pin-matches.

**W = vt mapping [TOOL]:** extract/netgen port **W** is the SVaricap **well** pin
(schematic **vt** / V_tune). It is a net name, not the device width property.
Netgen property compare on `sg13_hv_svaricap` is incomplete (#753-class). Real
**w / l / Nx** are compared by script `p272b_var/check_svaricap_dims.py` →
`summary_svaricap_dims.txt` (intent `w=3.74u l=0.3u Nx=10` [SCH]).

**SVaricap M1.b — Phase 5 open item:** bare SVaricap PCell violates **M1.b** on
this PDK pin (`a49358cc`); waived at block level for sv_pair / vco_var only.
**Before any tape-out:** clear by a PDK fix or a documented foundry waiver.
No dedicated IHP issue for M1.b today; related closed [#639](https://github.com/IHP-GmbH/IHP-Open-PDK/issues/639)
was NW.e (not M1.b). Do not file upstream unasked. Track with #753 / #861 class
workarounds in `reports/pdk-tool-issues-2026-10-30.md`.

**Footprint [GDS]:** hierarchical join **0.0066 mm²**, width **41.3 µm** — strip
area over by **0.0004 mm²** vs 0.0062 (accepted 2026-11-16); width YES; under full
pocket **0.0187 mm²**.
**C per side [PDK]:** rfcmim ≈ **684 fF**; SVaricap C(V) not PEX’d.
Artifacts: `p272b_var/out/*.gds.gz`, `summary_cap_footprint.txt`, `summary_build.txt`,
`summary_p272b_var_stop.txt`, `summary_svaricap_dims.txt`.

#### P2.7.2b D22 detector (2026-11-16) — **not done** [GDS/SCH]

**Update (same day, M1.b + join attempt):** bias_pd west Cont — DRC/LVS/netgen/fingers
PASS; rhigh extract 78 µm [GDS]. ampcal_det: edge gap=6 µm; hold TM1↔M1 via;
place+hold+bias DRC clean; power vias → M1.b/M2.b/V1.b; ports extract `gnd|hold|rep`
short; bbox **0.0151 mm²** > pocket **0.0121** [GDS]. Stop:
`summary_p272b_det_m1b_join_stop.txt`.

**Update (join resume, same day):** TM1 long-haul + local via1t; SF gnd is a full M1
ring — escape M2-H at pin Y then M1-V west of bbox [LVS]. hold spine below rep
(no TM1 H/V cross). SF+cmp fanouts can show separate `hold`/`rep` ports [LVS];
**bias hold+rep both on M2 still merge `hold|rep`** [LVS HOLD_FAN=4]. Power not
re-routed. Latest bbox ~**0.0166 mm²** > **0.0121** [GDS]. Stop:
`summary_p272b_det_join_stop.txt`. cbf lesson: via stacks only outside MIM M5.

#### P2.7.2b ampcal_det routing plan (2026-11-17) [HAND/GDS] — before join

Written per `decisions.md` “D22 join method”. Join must follow this plan; amend the
plan in this section if a merge forces a change.

**Layer rules (join metal only)**

| Layer | Direction | Allowed use |
|---|---|---|
| M1 | — | Pin landings and **intra-cell only**. No inter-cell M1 straps. |
| M2 | **horizontal only** | Power and signal tracks between cells; pin escapes. |
| M3 | **vertical only** | Drops from M2 tracks to pin vias; corridor risers. |
| M5 | — | MIM bottom plates / gnd only. No signal via stacks over M5 plates [cbf]. |
| TM1 | — | **Only** hold / rep MIM top plates + short escape to a via **outside** the M5 plate. |

Via rule: `via_stack` 1×1. M1↔M2 at pin / track. M1↔TM1 only south/east of hold_caps
M5 plates (and clear of ptap GR). No M2 verticals; no M3 horizontals.

**Floor place (unchanged intent)** — hold_caps SW; det_sf_pair north of hold; cmp_se
east of hold/SF; bias_pd east of cmp; cl_cmp north of cmp, clear of bias. Gap ≥ 4 µm
[GDS], widen only for DRC.

**Fixed tracks (join coordinates relative to ampcal_det origin = hold_caps)**

| Net | Track | Layer | Notes |
|---|---|---|---|
| vdd | y_vdd = max(cell tops) + 3 µm | M2 H | M3 drops in **corridors** outside child bboxes (not pin X — clears SF ct M3 / cmp co M3) [amend DRC M3.b]. Attach M2 at cell via-rail Y. |
| gnd | y_gnd = min(cell bottoms) − 3 µm | M2 H | Same; no via over hold_caps M5. hold_caps/bias_pd gnd M1-only → via12. |
| nbias | y_nbias = y_vdd − 2.5 µm | M2 H | bias_pd only until top assembly. |
| hold | y_hold = y_rep_jog − 4 µm (jog = bottom − 1.5) | TM1 then M3 | TM1 spine ±0.9; centre gap to jog ≥ 3.6 [TM1.b amend]. |
| rep | y_rep = y_hold − 5 µm | TM1 then M3 | Parallel to hold; V-drop east of hold spine end (no TM1 cross at y_hold) [amend hold\|rep]. |
| tn / tp / ct | at SF pin Y (north) | M2 H short | Tank stubs west/north; no cross of hold/rep. |
| cmp out | y_cmp = max(cmp,cl tops)+2 | M2 H + M3 | **Own east column** x_cmp_m3 = bias.right+5 [amend comparator isolation]. |
| en | y_en = bias en pin Y | M2 H + M3 | **Own east column** x_en_m3 = bias.right+8; clear of hold/gnd [amend]. |
| ttail / ss2 | x_cb = cmp.right+1.0 (not mid-gap) | M3 V | **Amend 2026-11-17:** bias M2 is dense (nbias straps / hold·rep drops / en straps). bias side: via12+via23 at pin → **M3 V** through nbias band → M2 H **above** nbias bus → x_cb. cmp side: M2 at pin_y+1.20 → x_cb. nbias column = bias.left−1.5 (≠ x_cb). |

Landing X (M3 columns / via1t): x_w_hold = SF.left − 4.5 µm; **SF rep** = SF.right + 3.5 µm;
x_hc = hold.right + 0.8 µm (**not** mid-gap — mid-gap ≈ cmp gnd lane → `gnd|hold` [TOOL]);
x_bh = max(cmp.right+3, bias.left−3.5); x_br = bias.right+3.5;
**x_cb = cmp.right+1.0** (was mid-gap → sat on nbias / vdd [TOOL]); x_nbias = bias.left−1.5;
x_e = bias.right + 3 µm. Power M3 lanes: SF±1.5 / **cmp vdd at pin X** (not cell.right+1.5 —
that M2 H crossed n1 diode strap → `n1|vdd` [TOOL]) / bias.right+1.5 /
hold.left−1.5 — hold landings stay ≥1.0 µm clear [amend 2026-11-17 LVS].

**Comparator / en isolation (2026-11-17) [HAND/TOOL] — option A**

Prior full join merged `cmp|en|gnd|hold|rep` [TOOL extract]. Fix: dedicated east
M3 columns — MINUS→gnd on `x_cmp_gnd` (bias.right+2.5, between gnd lane +1.5 and
rep tap +3.5); PLUS/cmp on `x_cmp_m3` (bias.right+5.5); en on `x_en_m3`
(bias.right+8.5). Sharing one column for MINUS+PLUS merged `cmp|gnd` [TOOL].
cl_cmp M5 bridge must cover vs5 (else MINUS floats). Bias gnd power tap on east
ptap-GR above en gate straps (pin-Y M2 H crossed en straps → `en|gnd` [TOOL]).
rep SF M3 `x_e_sf` = SF.right+2.8 (clear of hold_caps cmim via M3; +3.5 → M3.b).
cl_cmp stays in ampcal_det. Join order: power → nbias → hold → rep → taps → cmp → en;
DRC + both LVS after each; a group passes only when both LVS tools match (incl. internals).

**Cell ports — side and pin layer** (change = move before join)

| Cell | Port | Side | Pin layer | Join escape |
|---|---|---|---|---|
| hold_caps | hold | S | TM1 | TM1 south → y_hold → via1t |
| hold_caps | rep | S | TM1 | TM1 south → y_rep → via1t (jog east above y_hold) |
| hold_caps | gnd | S | M1 | via12 → M2 to y_gnd |
| det_sf_pair | hold | **W** | M1 | via12 → M2 west → M3 at x_w_hold → y_hold |
| det_sf_pair | rep | **E** | M1 | via12 → M2 east → M3 drop to y_rep (not west) |
| det_sf_pair | tp / tn / ct / vdd / gnd | N/W/E as now | M1 | M2 stubs; gnd/vdd to spines |
| cmp_se | hold | W | M1 | via12 → M2 → M3 at x_hc → y_hold |
| cmp_se | vthn | E | M1 | M2 east stub (top pin) |
| cmp_se | cmp | N/E | M1 | M2 east; away from tank |
| cmp_se | ttail / ss2 | S/C | M1 | M2 → M3 at x_cb |
| cmp_se | vdd / gnd | N / W | M1 | spines |
| bias_pd | **hold** | **W** (was S) | M1@W after M2 | via12 at drain → **M2 west** → pin west |
| bias_pd | **rep** | **E** (was S) | M1@E after M2 | via12 at drain → **M2 east** → pin east |
| bias_pd | ttail / ss2 | S/E | M1 | via12+via23 → M3 V → M2 above nbias → x_cb |
| bias_pd | en | E | M1 | M2 east only |
| bias_pd | vdd / gnd / nbias | N / W / W | M1 | spines / nbias track |

**Power vias:** M3 in corridors (above); no via12 on SF/cmp pins that already have Via1
(pin text is 0.20 µm off the cell via → V1.b). Never over hold_caps M5 plates or GR.

**Join order:** power → nbias → hold → rep → detector taps → comparator → en/control.
DRC + KLayout LVS + netgen after each. Net-trace on merge; fix within plan or amend here.

`analog/vco/layout/p272b_det/`. Bottom-up:

| cell | DRC (dens. waived) | KLayout | netgen | note |
|---|---|---|---|---|
| hold_caps | PASS | PASS | PASS | 2× cmim 400 fF; w=16.27 µm [extract]; **0.0012 mm²** |
| det_sf_pair | PASS | PASS | PASS | 4× 0.5/0.13 ABBA + dummies; ct on M3; **0.0007 mm²** |
| cmp_se | PASS | PASS | PASS | M2.b fixed; rhigh l=6.96 µm; **0.0023 mm²** |
| bias_pd | PASS | PASS | PASS | hold W / rep E ports; rhigh 78 µm; **0.0041 mm²** |
| ampcal_det join | PASS dens. | PASS | PASS uniquely | n1\|vdd + ttail\|nbias fixed; spice ps=0 / cl_cmp w←extract 5.71; **0.0186 > 0.0121** |

**Fab sch [SCH]:** `ampcal_det.sch` uses cmim / rhigh / MOS sinks+en / vthn. Quick
re-sim tt/27 top: code 20, Amp **1.377 V** vs ideal code 14 / 1.250 V — FAIL window
1.25±0.10 (hard ≤1.40/1.50 PASS). Cause: I_hold ≈12.5 µA vs 4 µA. Bias retune next.
**Tank load [HAND/PDK]:** one 0.5/0.13 gate per side → Cgg ≈ 0.5–1 fF ≪ 10 fF; no PEX.
Remaining pocket after vco_var: **0.0121 mm²** [GDS]. Artifacts: `p272b_det/out/`,
`summary_p272b_det_stop.txt`, `ampcal/out/summary_search_fab_quick.txt`.

#### P2.7.2 lin (2026-11-12) — gate **accepted** (`decisions.md`)
ss 0.897 V VHF spur **−102.9 dBc** [MODEL] accepted (7.9 dB inside −95); margin
target −105 retired. Post-layout re-check target ≤ −100 dBc at that point.

#### Prior gates (reference)
- P2.7.2c PASS (VR_ANA1 pads). P2.7.2b D24 landing failed before pad re-run.
- Binary-bank P2.7.2 gate (2026-11-11) superseded by D24 + 2c.

#### P2.7.2c VCO top assembly — routing plan (2026-11-17) [HAND/GDS] — before join

Written per D22 join method (`decisions.md`). First pack (57a9232, outline
0.5029 mm² [GDS]) not accepted — see `decisions.md` "P2.7.2c first assembly".
**Re-pack** below is the join plan. Cell: `vco_top`. Dir: `analog/vco/layout/p272c/`.
Sch: `analog/vco/sch/vco_top.sch` (ports `tp tn ct vt vdd gnd vbp vbp_tail cmp tail hold
rep en vthn g0..g11 code0..code4`). Layout name map: `vco_core_tank` ← l2n0+core;
`tail_block` ← vco_tail_dac; var pin **`W`** ↔ sch **`vt`**.

**Layer rules (inter-block only)**

| Layer | Direction | Allowed use |
|---|---|---|
| M1 | — | Pin landings / intra-cell only. **No** inter-block M1 straps. |
| M2 | **horizontal only** | Power spines, control buses, V_tune shield returns, escapes. |
| M3 | **vertical only** | Drops / risers between M2 tracks and pins; power columns. |
| M4 | **horizontal only** | Optional second H tier if M2 is full (controls only; not tn/tp). |
| M5 | — | Not for island straps (MIM plates inside blocks). |
| TM1 | **tank + ct** | tn / tp / ct spines (core+bank stubs are already TM1) [GDS]. **w = 2.0 µm** (TM1.a ≥ 1.7 [DS]). |
| TM2 | — | **Not** on the island (chip-art keep-out: no TM2 straps / RF under art) [decisions 2026-11-17]. |

Via rule: PDK `via_stack` 1×1 only. No hand via arrays. Via TM1↔M1 only at var/det
drops. Power pin drops: via12 + via23 at the pin (M1→M2→M3) and via23 at the M2 rail.

**Re-pack plan [HAND] — written before placing (tank routing target)**

Goal: bank, varactor and detector around the tank ports; tn / tp short and symmetric;
tail on the ct / tail side; controls on the far side from tn / tp. Target added routing
C ≤ 30 fF / side [HAND].

| Block | Place rule | Why |
|---|---|---|
| `vco_bank` | South of core; **X-align** `bank.tp.x` to `core.tp.x` | Bank tn/tp sit on the north edge — face the tank. |
| `vco_core_tank` | `(0, bank.top + 8)` | 8 µm corridor [HAND]. |
| `vco_var` | East of core; **Y-align** `var.tn.y` to `core.tn.y` | West-edge tn/tp face the tank; H ≈ 118 µm [HAND]. |
| `ampcal_det` | East of var; **Y-align** `det.tn.y` to `core.tn.y` | Same tank Y; H ≈ 195 µm [HAND]. |
| `tail_block` | East of core, north of var (ct / tail side) | Clear of tn/tp spines. |
| Controls | Bank south / east escapes only | Far from tn / tp and V_tune. |

Structural floor: core tank pins are ≈ 99 µm above the core south edge [GDS]; bank ports
are at the bank north edge. Abutted bank→core therefore needs ≈ 108 µm of vertical
stub (99 + gap) that cannot be removed without invading cells [GDS/HAND].

| Pack | tn route L [HAND] | w TM1 | C′ [HAND] | Added C / side [HAND] | Series R / side [HAND] |
|---|---|---|---|---|---|
| First (57a9232) | ≈ 758 µm | 4.0 µm | 0.20 fF/µm | ≈ 90–152 fF | ≈ 1.9 Ω (R□≈0.01 Ω/sq) |
| Re-pack (this) | ≈ 320–350 µm | 2.0 µm | 0.10 fF/µm | ≈ 32–35 fF | ≈ 1.6–1.7 Ω |

Target ≤ 30 fF / side is **not met** at the structural minimum (bank V + var H alone ≈
226 µm → ≈ 23 fF; with det ≈ 32–35 fF). Continue with this best plan. tn−tp length
mismatch ≈ 29 µm [HAND] (var.tp sits ≈ 36 µm below var.tn inside the cell [GDS]).

**Floor place (island; verify LL in build log)**

| Block | LL (µm) [HAND] | Notes |
|---|---|---|
| `vco_bank` | ≈ (−150.2, 0) | X-aligned to core.tp |
| `vco_core_tank` | (0, ≈ 282.8) | bank.top + 8 |
| `vco_var` | (≈ 258.0, ≈ 328.6) | east; tn Y-aligned |
| `ampcal_det` | (≈ 303.3, ≈ 324.8) | east of var |
| `tail_block` | (≈ 258.0, ≈ 493.0) | east of core, north of var |

Expected outline ≈ 0.57 mm² [HAND] (die slack still ≫ 0; art TM2 keep-out is a chip-
floorplan item, not in this island — `spec/p27-floorplan.md` §8).

Strip child pin **texts** on non-exported nets after place. Keep top-level pin texts
for sch ports.

**Approximate island pin targets after re-pack** [HAND]

| Net | Core (TM1) | Bank (TM1) | Var (M1) | Det (M1) | Tail (M1) |
|---|---|---|---|---|---|
| tp | ≈ (112.6, 382.2) | ≈ (112.6, 273.8) | ≈ (259, 345.6) | ≈ (316.9, 382.2) | — |
| tn | ≈ (141.4, 382.2) | ≈ (132.6, 273.8) | ≈ (259, 382.2) | ≈ (336.6, 382.2) | — |
| ct | ≈ (127, 387.2) | — | — | det.ct Y-align | — |
| tail | south of tank in core | — | — | — | NE of core |
| vt (W) | — | — | SW pin | — | — |

**Fixed tracks (island µm; refine ±1 µm to clear DRC — log amendments)**

| Net / group | Track | Layer | Notes |
|---|---|---|---|
| **vdd** (VR_ANA1) | y_vdd = max(block tops) + 4 | M2 H | M3 drops; via12+via23 at pin, via23 at rail; w ≥ 4 µm [HAND] |
| **gnd** | y_gnd = min(block bottoms) − 4 | M2 H | Same via rule; w ≥ 4 µm |
| **ct** | y_ct = core_ct.y; TM1 east + stub to det.ct | **TM1** | **Labelled LVS-checked top port** (not a pin-only drop). Sch exports `ct`; do not hard-tie to vdd in the island. |
| **tail** | x_tail = mid core–tail gap | M3 V + M2 H | Core.tail ↔ tail_block.tail; clear of tn/tp |
| **tn** | y_tn = tank_y + 2.0 | **TM1 w=2** | H spine + V stubs to core/bank/var/det; pitch 4 µm vs tp (TM1.b ≥ 1.64 [DS]) |
| **tp** | y_tp = tank_y − 2.0 | **TM1 w=2** | Mirror track; report L and C mismatch |
| **tn/tp → var/det** | stub to pin + via_stack TM1→M1 | TM1→M1 | At pin; cover via for V1.b |
| **vt** (V_tune) | y_vt south of bank, west escape | M2 H, **shielded** | Parallel gnd M2 at y_vt±2.5; **no cross tn/tp**; exit west |
| **vbp** | south/east of tank band | M2 H + M3 | Bank ↔ var; away from tn/tp |
| **g0..g11 / code0..4 / en..rep** | south of bank / east of det | M2/M3 | **Away from tn/tp and V_tune**; AFE buses at synthesizer top |

**Join order** (after each group: DRC + no named-net `|` + **pin fan-out**
`check_pin_fanout.py` [decisions 2026-11-18]; unique KLayout+netgen only at
full join):

1. `place` — instances + outline; no straps
2. `power` — vdd / gnd spines
3. `ct` — labelled `ct` port + det.ct stub
4. `tail` — core ↔ tail_block
5. `tn_tp` — tank differential (core ↔ bank ↔ var ↔ det)
6. `vt` — V_tune shielded
7. `controls` — vbp, exported gates/codes (buses at synth top)

**Pass:** DRC clean (density + SVaricap M1.b waived); both LVS uniquely match
flattened `vco_top.sch` (not leaf-assembled spice); inductor fab/LVS GDS diff
still PASS; var W/L/Nx script compare; `ct` port present; fingers by script.
Then die §8 re-total.

**KLayout LVS setup (2026-11-18) [TOOL/DS] — recorded:**
- Case: extract → `--layout_netlist` so both sides through spice reader.
- PDK grid tolerance **0.01 µm** on MIM w/l: `snap_mim_to_pdk_grid()` rebuilds
  A/P; netgen `tolerance {w 0.01} {l 0.01}` on cap_cmim/cap_rfcmim/rfcmim/rhigh
  in `lvs_setup.tcl`.
- Strip extract-only rhigh `ps=` (bent end-cap) before compare.
- Pass detect uses PDK Status PASS table (cumulative log reprints old ERROR).

**Artifacts:** `p272c/build_assemble.py`, `out/vco_top.gds.gz`, per-group
`summary_drc_lvs_*.txt`, `summary_p272c_klayout_diff_step2_pass.txt`.

#### P2.7.2c flattened sch LVS reference (2026-11-18) [TOOL/SCH]

**Decision:** sign-off netlist = xschem export of `vco_top.sch`, flattened
(`p272c/flatten_sch_spice.py` → `out/vco_top_sch_flat.spice`), vs flattened
extract. Shared setup: `p272c/lvs_setup.tcl` (sources PDK netgen setup).

| Mapping | Rule |
|---------|------|
| SVaricap | MODEL_MAP `sg13_hv_svaricap_fx`→`sg13_hv_svaricap`; G1/G2 local; W↔vt |
| l2n0 | Omitted in flat LVS sch (leaf core practice); pin-only LVS GDS |
| Bank b0..b2 | sch `cap_cmim` (layout kind); b3+ `cap_rfcmim` |
| Bias R | sch `rhigh` with leaf W/L (not ideal R) |
| Tail | sch matches dac_array unit cells (no ideal I/V in LVS sch) |

**Placement-only:** m-weighted counts PASS (`summary_place_compare.txt`).
**Unique LVS:** FAIL at power — after merge 239 vs 238 devices (1 NMOS), nets
829 vs 831 [TOOL]. Stop: `summary_p272c_flat_sch_lvs_stop.txt`.

#### P2.7.2c band-margin gate on routing C (2026-11-17) [SCH] — **FAIL**

`analog/vco/step3/run_p272c_route_c_range.py` → `summary_p272c_route_c_range.txt`.

Parasitics per side (high end): island 59.4 + bank wiring 40 + core-internal 30 =
**129.4 fF**, series R **3.4 Ω** [HAND]. Stub RC on tp/tn.

| case | none [SCH] | +parasitics [SCH] | Δ |
|---|---|---|---|
| top (ss/wcs/−40, code 0) | +130 MHz | **−29 MHz** | −159 MHz |
| bot (ss/bcs/−40, code 255) | +76 MHz | +134 MHz | +58 MHz |

Gate (≥ 40 MHz top margin): **FAIL**. Keep-pack path closed
(`decisions.md` 2026-11-17 re-pack result).

#### P2.7.2c next re-pack — direct bank–core pin access [HAND] — before place

**Why:** west corridor bank escape added ≈ 250 µm H + V to each tn/tp net and
dominated the 59 fF island C. Direct access = short vertical stub only from bank
north-edge pins to the tank spine (no west ring).

| Block | Place rule |
|---|---|
| `vco_bank` | South of core; **X-align** `bank.tp.x` = `core.tp.x` (unchanged) |
| `vco_core_tank` | `(0, bank.top + 8)` |
| `vco_var` / `ampcal_det` | East of core; **Y-align** tn to core.tn (unchanged) |
| `tail_block` | East of core, **north of var**, with **unique** M3 X clear of power/vt |
| tn/tp | Separate y tracks; bank joins by **V stub only** at pin X (through the
  8 µm corridor), not via a shared west column |

| Estimate | tn | tp | Tag |
|---|---|---|---|
| Route L | ≈ 315 µm | ≈ 369 µm | [HAND] |
| Island C @ w=2, C′=0.10 fF/µm | ≈ 32 fF | ≈ 37 fF | [HAND] |
| + bank wiring 40 + core 30 | ≈ 102 fF | ≈ 107 fF | [HAND] |
| Linearised top margin vs 129.4 fF case | ≈ +5 MHz | — | [HAND] from SCH Δ |

**Superseded 2026-11-17** by PEX + fixed-C trim (`decisions.md` Tank parasitics):
HAND bank/core replaced by extract; fixed MIM trimmed to 14.5 µm; with direct-pack
island 37 fF, margins ≥ 40 MHz both ends [SCH]. Proceed to place the direct pack.

#### P2.7.2c tank PEX + fixed-C trim (2026-11-17) [PEX-RC/SCH]

| Item | Result | Tag |
|---|---|---|
| Core added C (no spiral) | 20.6 / 23.7 fF tn/tp | [PEX-RC] |
| Bank wiring C | 28.1 / 36.9 fF tn/tp | [PEX-RC] |
| Island (direct) | 37 fF | [HAND] |
| Total / side | 97.5 fF | |
| Trim pick | 14.5 µm → cfix 157.7 fF | [SCH/PDK] |
| Margins +par | top 102 / bot 93 MHz | [SCH] |
| Overlap carries | PASS | [SCH] |
| D20 / pnoise | ff 0.955 inside 0.457–0.970; spur −118.2; PN HAND +4.5 dB | [MODEL/SCH/HAND] |
| Core DRC/LVS/netgen | PASS (stage d + TM1.b in cell) | [TOOL] |
| Direct pack join | DRC PASS; LVS FAIL tail mega-short | [TOOL] |
| Island C / outline | 27.9/28.9 fF; ΔL 9.8 µm; **0.5225 mm²** | [HAND/GDS] |
| Inductor fab/LVS diff | PASS (pin-only; only l2n0_em in fab) | [TOOL] |
| Soft-connect causes | ct\|tn fixed (H-strap vs core tn TM1); power cmp\|gnd\|vdd fixed (M2 stubs); **tail** M2/M3 through core/bank still merges gnd\|tail\|tn\|tp\|vdd | [TOOL] |

#### P2.7.2c tail block next to the core (2026-11-17) [HAND/PDK/GDS]

**Decision:** long ≈1171 µm / ≈117 fF M3 corridor rejected (IR @ 4 mA, J @125 °C,
tail-node C). Place `tail_block` next to the core east tail pin; move small
blocks if needed; low-current lines may stay long.

**PDK numbers** (`p272c/out/summary_pdk_tail_line.txt`): RSMET2–5 typ 88 mΩ/sq;
RSTM1 18; Via1–4 typ 9 Ω; JMAX M2–5 2.0 mA/µm @105 °C → ≈1.4 @125 °C [HAND 0.7×];
≥15 vias @4 mA / 125 °C. Rejected route recomputed: R125≈69.5 Ω, IR≈278 mV,
J=2.0 mA/µm, C≈117 fF — FAIL vs targets.

**`tail_block` west-face pin [TOOL]:** M3 escape from mt drain mid-bus
(`x_lift = ox_mt+40`), west face pin @ (−12, 73.81) w=4 µm; DRC clean (density
waived), KLayout LVS + netgen unique, fingers PASS (`53b069e`).

**Re-pack plan [HAND]:**

| Block | Place |
|---|---|
| `vco_bank` | South of core; X-align `bank.tp` = `core.tp` (unchanged) |
| `vco_core_tank` | `(0, bank.top + 8)` |
| `tail_block` | East of core (`east_gap=8`); west-face pin Y-aligned to `core.tail` |
| `vco_var` | North of core; X-align `var.tn` ≈ `core.tn` |
| `ampcal_det` | West of var (still north of core) |

**Tail line [HAND/PDK]:** M2 from core pin → lift at `core.right+3` → Via2 array
(≥15) → M3 w=4 µm H to west-face pin. Expected L≈70 µm, R125≈1.9 Ω, J=1.0
mA/µm, C≈7 fF — inside targets. Filtered gate node stays inside `tail_block`.

**tn/tp:** north spur to var/det; bank still V-stub only; keep island C ≤ 37 fF
per side [HAND]. Replay net groups: power → ct → tail → tn/tp → V_tune →
controls → detector; DRC + both LVS after each.

**Var bypass / vvb (2026-11-18) [TOOL]:** place+power extract keeps var bypass
gates on orphan `$589` (bank has named `vbp`) and hold mdtp/mdtn sources on
`$551`/`$564` (should be tp/tn). That drives the netgen 65 vs 64 NMOS gap.
controls vbp path must stay **west of the bank** (H through y≈80 shorted
vbp|gnd); var.vbp pads ≤ 0.3 µm (fat pads shorted vvb). Detail:
`summary_p272c_varactor_bypass_stop.txt`.

**STOP (same day) [TOOL/HAND]:** short corridor alone is electrically OK.
Full join stops when placing var/det with the east tail: east tn-aligned pack
blocks the short tail Y; north pack needs parent TM1 that either exceeds the
37 fF island budget or shorts through `ampcal_det` / `vco_var`. Owner decision
on reshape vs C-budget vs face pins — `summary_p272c_tail_next_stop.txt`.

#### P2.7.2c varactor / detector placement plan (2026-11-17) [HAND]

**Decision:** var next to the tank (short, wide tn/tp); detector further with
thin taps; island C ≤ 50 fF/side if needed; short east tail kept; `gnd|vbp`
root-caused first.

```
y↑
        +--------+  ampcal_det (north of var; thin tn/tp taps)
        |  DET   |
        +---+----+
            | thin taps (w≈0.5 µm)
        +---+----+  vco_var (X-align tn to core; short wide V)
        |  VAR   |
        +---+----+
            | wide V (w=2 µm)     ct jogs in core↔var alley
 +------+---+---+--------+
 | BANK |CORE|  | TAIL   |   tail west-face ← short M3 (L≈91 µm)
 +------+---+  |        |   east_gap=8; above bank
               +--------+
 x→
```

| Block | Place (LL / rule) | Route notes |
|---|---|---|
| `vco_bank` | South; X-align `tp` to core | V stub only into tank spine |
| `vco_core_tank` | `(0, bank.top+8)` | East tail pin kept |
| `tail_block` | `core.right+8`, above bank; pin near `core.tail` Y | Accepted short M3 w=4 |
| `vco_var` | North of core; `var.tn.x ≈ core.tn.x` | Wide tn/tp; west-face pins |
| `ampcal_det` | North of var; west of tail column | Thin taps; cmp/en away from tn/tp |

**Length / C estimate [HAND]** (updated from join build log; C′=0.10 fF/µm
@ w=2 TM1 tank path; C′=0.05 @ w=0.5 M2/M1 det taps):

| Path | L (µm) | C (fF) |
|---|---|---|
| bank↔core↔var tn (wide, +jog) | ≈ 280 | ≈ 28.0 |
| bank↔core↔var tp (wide+underpass) | ≈ 230 | ≈ 23.0 |
| det tap tn (M2) | ≈ 284 | ≈ 14.2 |
| det tap tp (M1) | ≈ 233 | ≈ 11.7 |
| **Island total tn / tp** | | **≈ 38.9 / 34.0** [HAND] |

**> 37 fF** on tn → cfix re-trim required once LVS is clean (≤ 50 OK). Tail:
L=91 µm, R125=2.70 Ω, J=1.0, C≈9.1 fF [PDK/HAND] (raised bus above bank).

**Join status (2026-11-17) [TOOL]:** place/power/ct/tail DRC-clean. **ct** on
TM2 west of l2n0 spiral (TM1 alley crossed tn/tp; M3 crossed power cols).
**tn_tp** DRC-clean but LVS `gnd|tn|tp|vdd` after M1 det tap near power pads.
Stop: `out/summary_p272c_var_det_stop.txt`. Unique LVS not reached.

**Join order:** power → ct → tail → tn/tp → V_tune → controls → detector;
DRC + both LVS after each. Parent metal must not cross child interiors
(ct west of spiral/det; tn jogs east of var.tp; det taps outside tank).

### P2.7.3 — PEX + post-layout VCO range / steps / PN bounds
Split (decisions 2026-11-18): **(a)** extraction + frequency, **(b)** phase noise,
**(c)** swing / D22 / transient peak on extracted netlist.

#### P2.7.3a — extraction + frequency (2026-11-18) — accepted
**Inputs:** sign-off `vco_top` e0b5e5a (LVS GDS pin-only L for Magic).  
**Flow:** Magic full-RC (`run_pex_vco_top.py`: extresist threshold 100 mOhm,
minres 50 mOhm, cthresh 0.01, coupling on) on `vco_top_lvs.gds`; fab spiral
omitted (would short tn/tp) [TOOL]. L2n0 EM lumped (via-fixed, mesh1) stitched
on tn/tp/ct [EM]. Var/MIM as PDK devices in extract; Magic svaricap is
2-terminal [TOOL].  
**Outputs:** `out/vco_top.pex.spice`, `vco_top_pex_with_l2n0.spice`,
`summary_pex_vco_extract.txt`, `summary_pex_vco_tank.txt`,
`summary_pex_vco_range.txt`, `summary_pex_vco_die.txt`, `pex_lumped.json`.  
**Tank:** wiring add (bank method) **62.5 / 68.2 fF** tn/tp; headline
**68.22 fF**/side; series R metal stub **0.24 Ω**; hand side was 96.2 fF
(−28 fF) [PEX-RC/HAND].  
**Frequency [PEX-RC lumped]:** not a full 17.5k-element post-layout sim.
Schematic PDK devices + extracted wiring C/R lumped per tank net. 15-corner
margins ≥ 40 MHz (worst top **143 MHz**, bot **78 MHz**); overlap PASS;
boundary ≤½ LSB PASS; D20 proxy PASS.  
**Die:** full-cell bbox **0.4624 mm²** [GDS] → floorplan §8.  
**Next:** P2.7.3b (done below).

#### P2.7.3b — phase noise (2026-11-18) — PASS [PEX-RC lumped]
**Inputs:** P2.7.3a PEX / `pex_pn_lumped.json`.  
**Parasitics** (`summary_pex_vco_pn_parasitics.txt`): C_tail_pn **9.55 fF**
(separated from cbf/filter anon 21.84 fF); pad residual **0**; couplings ≥1 fF
listed [PEX-RC].  
**Netlist:** sch PDK + L2n0 EM + lumped C/R/tail/couplings; bank bypass omitted;
PDK 4-terminal svaricap (Magic 2-term not used) [TOOL].  
**Outputs:** `summary_pex_vco_pn.txt`, `summary_pex_duplex_pn.txt`,
`pex_pn_l1m.json`.  
**Pass:**
- PSS/pnoise all five points; with bank +0.59 [SCH] + det 0 + CML +0.5 [HAND]:
  worst **+2.2 dB** (ss85 4.20, −118.2 vs −116) [PEX-RC lumped].
- Duplex worst **+1.8 dB** at VHF 175 (−137.8 vs −136) [MODEL] (was +2.8 SCH).
**Hand bounds** not re-sim'd in PEX netlist (bank omitted); kept [SCH]/[HAND].  
**Next:** P2.7.3c (below).

#### P2.7.3c — swing / D22 / peak / wake (2026-11-18 / 19) [PEX-RC lumped / MODEL]
**Inputs:** `pex_pn_lumped.json`; scripts `run_p273c_*.py`, `pex_lumped_extra.py`.  
**OP aids [TOOL]:** fold vbp→gnd when ideal; omit Cctl for SAR (fold→C_tail);
Rtail=10 Ω; `Rtb_op`=1 MΩ on det tb (85 °C OP).  
**Outputs:** `summary_pex_vco_swing.txt`, `summary_pex_vco_d22_search.txt`,
`summary_pex_vco_peak_mc.txt`, `summary_pex_vco_wake.txt`.  
**Accepted (`decisions.md` 2026-11-19):**
- Swing: bottom ff/wcs/85 ≥0.54 V (0.658); all ≤1.40 V; det C ≈4.6 fF/side.
- D22 SAR 30/30; bottoms code 31+tnr; tops in window or tnr.
- Wake max 130 ≤ 150 µs [MODEL].
**Peak closed (2026-11-19):** sch-style re-run with Cctl on; Rtb_op on det `tb`
only; peak+3σ **1.249 ≤ 1.50** (`summary_pex_vco_peak_mc_schstyle.txt`).
**P2.7.3 VCO complete.**

### P2.7.4 — xschem + layout: LO buffer, CML ÷2/÷3, converter, TSPC/Johnson
**Inputs:** `analog/lo/step3/`; floorplan.  
**Outputs:** sch + gds.gz + DRC/LVS + renders; `out/summary_xsch_lo.txt`.  
**Pass:** equivalence to LO decks; DRC/LVS clean; D15 enable pins present.  
**Re-run after PEX (same or next run if short):** corner divide (tt/ss/ff, −40/27/85); phase error ≤ 0.46° (P2.4); LO current with VCO inside D7 ≤ 10 mA typ.

#### P2.7.4a — plan / inventory / UHF floor with layout C (2026-11-19)
**Hierarchy [TOOL]:** no xschem `.sch` yet — sims from Python flat decks
(`analog/lo/step1|2|3`). Ideal except TB: CML `isource` tails; step3 ideal tank
sine; TSPC 1 GΩ holds; supplies. D15 enable present in decks.
**Device inventory:** see `spec/lo-divider-topology.md` §10.
**UHF floor + C_ck:** compact clock wire ≈12–15 fF/side [HAND]; scale from
−150.1 [SCH] → **≈ −147.8 FAIL** vs −150 (`summary_p274a_uhf_floor_layout_c.txt`).
Full noisy re-sim **not run** (tool time). **Stop before divider GDS** — owner
picks current/sizing fix.
**Floorplan / routing (plan only):** § below and `p27-floorplan.md` §8; no cell
GDS this run.

#### P2.7.4a2 — xschem + equiv + floor fix (2026-11-19)
**Capture:** `analog/lo/sch/` — `lo_bias`, `lo_uhf_top`, `lo_vhf_top`; SVG/PDF;
vacask netlists from xschem. MOSFET CML tails; TSPC Q-only keepers + 100 Meg a/b.
**Equiv [SCH]:** tt UHF/VHF PASS; ss UHF PASS (I_latch=0.75 mA + RL sync);
VHF ss FAIL with MOSFET tails (ideal isource PASS — CML ÷3 headroom);
MC/f_max not completed.
**Noise [SCH]:** per-stage ZOH + p26 HAND scale (3–10 MHz), C_ck=15 fF,
I_latch=0.75 mA → UHF **−154.7 PASS** vs ≤ −151; VHF **−158.6**; dominant UHF **logic**.
**D7 [HAND]:** UHF LO ≈ 8.44 mA OK; VHF ≈ 10.69 mA over — owner decision.
**Peak MC N=20 [PEX-RC lumped]:** PASS — peak+3σ = 1.249 V ≤ 1.50
(`analog/vco/step3/out/summary_pex_vco_peak_mc_schstyle.txt`).
**No divider GDS** this run. Next: P2.7.4b first divider cell layout (after
owner D7 / VHF ss call).

#### P2.7.4a routing method (plan — apply VCO flow)
Same as VCO: pcells / scripted fingers; named net groups; pin fan-out check;
KLayout + netgen unique vs flattened xschem (once captured); density DRC waived.
**Layers [HAND]:** M1 local SD/gate exit; M2 E–W clocks; M3 N–S power / long
clock; TM1 shield over matched `ckp`/`ckn` where over substrate. Matched-length
diff pairs (±1 µm). Shield grounded M1/M2 beside clocks. Power: VR_ANA1 star
from pad side; local MIM at each CML/TSPC tap (GHz return). Away from tank and
V_tune.

#### P2.7.4b — divider layout plan + first cells (2026-11-19)

**Pre-checks [SCH]** (`summary_vhf_a3_ff_precheck.txt`,
`summary_vhf_a3_mc_phase_req.txt`):
- VHF ff/−40 and ff/125 at V_min 1.181 V and V_max 1.208 V, 3.12–4.20 GHz:
  all **divide**; LO tot ≤ **9.79 mA**; max|φ| ≤ 0.08°.
- MC max 0.51° is **VHF 8-phase** (not UHF I/Q). Against §3 ~1° LO input to
  HR3 (60 dB needs board too): **PASS**. UHF I/Q ≤ 0.33° ≤ 0.46°.
- **Layout gate:** every cell reports extracted C on clock nets vs **≤ 15 fF/side**
  floor assumption (`decisions.md` 2026-11-19 sizing accepted).

##### Cell list (bottom-up)

| Cell | Role | Repeat | I / style |
|---|---|---|---|
| `cml_latch_uhf` | UHF ÷2 latch | 4× (2 DFF × master/slave) | 0.75 mA, **tailed** |
| `cml_latch_vhf_tl` | VHF ÷3 latch | 4× in ÷3 | 0.30 mA, **tail-less** |
| `cml_nor_vhf` | ÷3 NOR | 1× | MOSFET tail |
| `lo_bias` | en_lodiv TG + nb_lo | 1× shared | already xschem |
| `lo_buffer` | VCO buffer B2=4 | 1× | AC-coupled inv |
| `cml_conv` | CML→CMOS | 1×/band | AC self-bias |
| `tspc_dff` | Johnson / retime | many | size 2 |
| `lo_uhf_top` / `lo_vhf_top` | band assembly | 1× each | place S of VCO |

##### Placement / layers (Option A floorplan)

- LO island **south of VCO** tank/buffer face (`p27-floorplan.md` §3).
- Matched `ckp`/`ckn`: M2 E–W equal length (±1 µm); M3 N–S feeds; grounded
  M1/M2 shields; TM1 over long runs.
- Power: VR_ANA1 star; local MIM at each CML/TSPC tap.
- Away from L2n0 and V_tune.

##### Method (same as VCO)

- PDK **pcells**; fingers by script (`check_fingers.py`); `guardRingType=none`
  + hand ptap (avoid GR M1 shorts).
- Named net groups; pin fan-out check; flattened xschem spice reference.
- **Both LVS tools:** KLayout unique PASS + netgen “Circuits match uniquely”.
- Density DRC waived; all other DRC clean.
- Clock-net C reported per cell vs 15 fF/side budget share.

##### First cell `cml_latch_uhf` (2026-11-19) — DRC/LVS FAIL [TOOL]

Scripts: `analog/lo/layout/p274b/`. Fingers PASS (6×ng=5, 1×ng=10). Clock C
estimate **2.48 fF/side** of 15 fF [HAND/GDS]. Area ≈ 0.00087 mm² [GDS].

**FAIL:** DRC `M1.b`; KLayout + netgen LVS — extract still merges gate/drain
nets (`ckn|ckp|dn|dp|qn`).

**Rule broken** (from `vco_xc_pair` lessons in this file): *Never M1-strap
across the finger array at a Y that hits another terminal's drop; join
same-net columns via side spurs + M2.* The first latch fill drew M1 through
Activ height (shorting D–S) and crossed multi-row buses on M1.

##### `cml_diff_pair` re-build (2026-11-19) — PASS [TOOL]

Bottom-up step 3a: open-gate NMOS pair W=7.5 ng=5 + end dummies, VCO method.
DRC clean (density waived); KLayout LVS PASS; netgen unique PASS; fingers
PASS (2×5 + 2×1); C ≈ **2.29 fF/side** of 15 fF [HAND/GDS]; PNG render.
`out/cml_diff_pair.gds.gz`. Next: loads → tail → regen XC, then full latch.

##### `cml_pair_loads` (2026-11-19) — PASS [TOOL]

Step 3b1: pair + two rppd 666.7 Ω. DRC / KLayout LVS / netgen all **PASS**
(`ps=0u` on spice to match extract). Next: MOSFET tail on `s`, then regen
XC pair (W=11.25), then assemble `cml_latch_uhf`.

##### Hierarchy tops (2026-11-19) — PASS [SCH]

Leaf cells: `lo_converter`, `lo_tspc`, `lo_nand2`, `lo_inv_*`, `cml_dff_uhf`,
`cml_div3_vhf`, `lo_johnson_uhf`, `lo_johnson_vhf` (+ prior latch/buffer/bias).
`lo_*_top` instance leaves only. Device/size fingerprint vs accepted flat:
**PASS** (UHF 185 / VHF 293). Flat marked superseded
(`netlists/lo_*_flat.SUPERSEDED.txt`). Sanity VHF tt/ss 4.20: divides, |φ|
0.09° / 0.11° [SCH] (matches a3).

##### `cml_tail` (2026-11-19) — PASS [TOOL]

Standalone MOSFET W=15 µm ng=5. DRC / KLayout LVS / netgen **PASS**. Lessons:
route D south (not into gate Cont zone); gate exit in device–dummy gap (not
through dummy — that shorted nb_lo≡gnd).

##### `cml_pair_loads_tail` join (2026-11-19) — FAIL [TOOL]

Instantiating proven pair_loads + cml_tail: first joins shorted d2|gnd|s
(M2/M1 through child bboxes; M1 east from `s` crossed d2 vertical strap).
Latest: nets separated but `s` not tied to `drain`; DRC M1.b/M2.b/V1.b on
escape. Need gap-only corridor with face pins.

##### Pin moves + `cml_pair_loads_tail` join (2026-11-20) — PASS [TOOL]

Sub-cells re-pinned to plan and re-proven (DRC / KLayout LVS / netgen /
fingers): `cml_diff_pair`, `cml_pair_loads` (`s`=S X≈0, `d1`/`d2`=E,
`gnd`=W), `cml_tail` (`drain`=N X≈0, `gnd`=W, `nb_lo`=E). Join: 3 µm gap,
straight M1 stub `s`↔`drain`, west gnd rail outside bboxes. Extract: `s` =
tail drain; d1/d2/gnd/nb_lo distinct. DRC (density waived) / KLayout LVS /
netgen unique **PASS**.

##### `cml_regen_xc` (2026-11-20) — PASS [TOOL]

W=11.25 ng=5, XC g1≡d2 / g2≡d1 on separate M2 tracks to east lanes.
DRC (density waived) / KLayout LVS / netgen unique **PASS**. Pins: `s`=S,
`d1`/`d2`=E, `gnd`=W. Fingers 2×5+2×1. Cell kept as-is (no W re-face).

##### `cml_latch_uhf` pin plan (2026-11-20, revised) [HAND]

Owner rule: each shared net on one face + layer of each sub-cell; joins by
abutment or straight stubs in the gaps; **no metal through a child cell**.

**Placement (revised — keep regen E pins):**

| Cell | Role | Placement |
|---|---|---|
| `cml_pair_loads` | data + rppd (d1/d2 = qp/qn) | Origin; d1/d2 on **E** |
| `cml_regen_xc` | regen XC W=11.25 | **East** of pair_loads, **M90** so cell E-face
  d1/d2 face pair_loads E; short stubs (ΔL≲3.5 µm from lane offset) [GDS] |
| `cml_clk_pair` | clock pair W=7.5 | South of both; wide so N-face d1/d2 X-align
  under pair.`s` and regen.`s` |
| `cml_tail` | MOSFET tail W=15 | South of clock; drain N under clk.`s` |

**Check before drawing joins [HAND]:** d1/d2 stubs short + same Y (symmetric);
clk/tail stubs X-aligned in gaps only; qp/qn exit on the abutting E corridor
(toward next stage east). If any check fails → re-face regen to W instead.

**Shared-net pin plan** (layer M1 pin + M1 stub unless noted):

| Net | Cell A | Face | Cell B | Face | Join |
|---|---|---|---|---|---|
| `s1` | `cml_pair_loads`.`s` | **S** | `cml_clk_pair`.`d1` | **N** | gap stub, X-align |
| `s2` | `cml_regen_xc`.`s` (after M90) | **S** | `cml_clk_pair`.`d2` | **N** | gap stub, X-align |
| `ta` | `cml_clk_pair`.`s` | **S** | `cml_tail`.`drain` | **N** | gap stub, X-align |
| `qp` | `cml_pair_loads`.`d1` | **E** | `cml_regen_xc`.`d1` (M90→faces W) | cell **E** | abut / short stub |
| `qn` | `cml_pair_loads`.`d2` | **E** | `cml_regen_xc`.`d2` (M90→faces W) | cell **E** | abut / short stub |
| `gnd` | pair/clk/tail | **W** | regen (M90→instance E) | outer rail | rail outside bboxes |
| `vdd` | `cml_pair_loads` | **N** | top | — | |
| `nb_lo` | `cml_tail` | **E** | top | — | |
| `dp`/`dn` | `cml_pair_loads` `g1`/`g2` | **N** | top | — | |
| `ckp`/`ckn` | `cml_clk_pair` `g1`/`g2` | **E** | top | — | |
| `qp`/`qn` out | abut corridor | **E** | next stage | — | re-export |

`cml_clk_pair` faces: d1/d2 **N**, s **S**, g1/g2 **E**, gnd **W**.

##### Pin-on-face rule (2026-11-20) [HAND]

Join pins sit on the cell bounding-box face from the pin plan (own layer;
nothing of that pin pad past the face). Parents join with gap stubs only —
no metal into a child, no parent face-extend. Two nets on the same face use
H-only stubs to a common face X (no shared vertical through the other net's
Y). Longer qn/qp stubs (≈6–9 µm) OK if C stays in the 15 fF budget [SCH].

##### `cml_clk_pair` (2026-11-20) — PASS [TOOL]

W=7.5 ng=5, wide gap so N drains X-align under pair.`s` / regen.`s`. Gate
east exits inside device–dummy corridor; d2 north lane east of gates (no
cross). DRC (density waived) / KLayout LVS / netgen unique **PASS**. Fingers
2×5+2×1 [TOOL]. PNG `out/cml_clk_pair.png`. Re-proven after N/S/W/E face
flush (g1/g2 on bbox E; drain escape no longer past gates on the pin face).

##### Leaf re-prove, pins on face (2026-11-20) — PASS [TOOL]

`cml_pair_loads`, `cml_regen_xc` (E kept), `cml_clk_pair`, `cml_tail`: DRC
(density waived) / KLayout LVS / netgen unique / fingers **PASS** [TOOL].

##### `cml_latch_uhf` assemble (2026-11-20) — PASS DRC/LVS/netgen [TOOL]

Gap stubs only after leaf face pins: qn/qp stub 1.5 µm, s2 dX ≈12 µm [GDS].
DRC (density waived) / KLayout LVS / netgen unique **PASS**. Fingers: seven
ng=5 + dummies [TOOL]. Render `out/cml_latch_uhf.png`. Connectivity accepted
(`decisions.md` 2026-11-20).

##### `cml_latch_uhf` / `cml_latch_vhf_tl` wiring C (2026-11-20) — PASS [PEX-RC]

**Method (corrected):** Magic flatten + `.ext`; **wiring C** = substrate/node C +
coupling (wire-to-substrate + coupling). Device gate/junction C stays in PDK
MOSFET models. No MIM — substrate term kept (unlike VCO bank). `extresist` not
run [TOOL]. `decisions.md` 2026-11-20 Divider latches accepted.

| cell | ckp | ckn | qp | qn | ta | clock+asm | tag |
|---|---:|---:|---:|---:|---:|---:|---|
| `cml_latch_uhf` | 8.38 | 3.54 | 19.49 | 23.33 | 17.53 | **9.25** | [PEX-RC]+[HAND] |
| `cml_latch_vhf_tl` | 8.28 | 3.44 | 18.42 | 22.24 | — | **9.15** | [PEX-RC]+[HAND] |

Both ≤ 15 fF/side with assembly HAND 0.87 fF. Legacy coupling-only headline
(≈0.7 fF) superseded.

##### `cml_latch_vhf_tl` layout (2026-11-20) — PASS [TOOL]

Pin plan first (tailless: clk.s → gnd; no `cml_tail` / `nb_lo`). Face-pin leaves
W_data=3.0 / W_regen=4.5 / W_clk=3.0 / RL=1666.7 [SCH]; prove after each join.
DRC (density waived) / KLayout LVS / netgen unique / fingers **PASS** [TOOL].
qn/qp stub 1.5 µm [GDS]. Render `out/cml_latch_vhf_tl.png`. Area ≈ 0.001 mm²
class [GDS].

##### `cml_nor_vhf` (2026-11-20) — PASS [TOOL / PEX-RC]

Pre-draw checklist vs layout-notes rules: `out/summary_checklist_cml_nor_vhf.txt`.
Bottom-up: `cml_nor_core_vhf` (3× NMOS) + `cml_tail_nor_vhf` (W=6) proven; rppd in
parent (pair_loads method). E-face orp/orn use **M2** H so they do not cross the
other net’s M1 lane. DRC (density waived) / KLayout LVS / netgen unique / fingers
**PASS** [TOOL]. Area **0.00669 mm²** [GDS]. Render `out/cml_nor_vhf.png`.

| net | sub | coup | **wiring C** | tag |
|---|---:|---:|---:|---|
| orp | 9.44 | 2.91 | **12.34** | [PEX-RC] |
| orn | 7.72 | 3.38 | **11.10** | [PEX-RC] |
| q1p / q2p / vref | — | — | **3.5–4.0** | [PEX-RC] |
| nb_lo | 7.52 | 0.22 | **7.74** | [PEX-RC] |
| tg | — | — | **0.00** (unnamed in .ext) | [PEX-RC] |

##### Floors with extracted latch C (2026-11-20) — PASS [SCH+PEX-RC]

Prior accepted floors used C_ck=15 fF on **clock nets only** (no qp/qn/ta)
→ UHF −154.7 / VHF −158.6 [SCH]. Re-run with latch PEX C on ck (+0.87 fF asm),
qp/qn, ta: UHF **−155.6**, VHF **−159.7** dBc/Hz vs ≤ −151 → **PASS**
(`summary_floor_pex_c.txt`). Latch outputs need not be tightened before more cells.

##### `cml_conv` inv leaves (2026-11-21) — PASS leaves; assemble STOP [TOOL]

Pre-draw checklist: `out/summary_checklist_cml_conv.txt`. CMOS inv leaves
(`lo_inv_05_1` … `lo_inv_3_6`, `lo_inv_45_9`, `lo_inv_9_18`=2×45_9): DRC
(density waived) / KLayout LVS / netgen unique **PASS** [TOOL]. Face pins
a=W y=E vcv=N gnd=S; ntap in NWell; via landings off finger pitch.
`lo_inv_9_18` = 2× `lo_inv_45_9` in sch+layout (m=2) [SCH].

**Assembler guard:** `assembly_guard.py` — parent shapes / parent PCells must
not penetrate a child inv bbox beyond face-pin allowance; build fails closed.
Also fails on parent M1 longer than `M1_STUB_MAX` (2.5 µm) — no parent M1
straps [VCO island rule]. Pin plan: `summary_pin_plan_cml_conv.txt`.

**`cml_conv` parent routing plan [HAND] — VCO island join rules**

| Layer | Direction | Use |
|---|---|---|
| M1 | — | Face stubs / via landings only (≤ 2.5 µm). **No** parent M1 straps. |
| M2 | **horizontal only** | Signal H (gap stubs, feeds). |
| M3 | **vertical only** | Signal V jogs. |
| M4 | **horizontal only** | **Supplies:** vcv north rail, gnd south rail (own layer). |
| M5 / TM1 | cmim | Series plates; TM1 w=2.0 µm, space ≥ 1.64 µm [DS]. |

Power drops: face M1 stub → M2 → local M3 riser (per-child `x_side`, clear of
signal M3) → M2 at `y_over`/`y_under` → M3 spine (x≤8) → M4 rail. Signal gap
stubs: M1 pad + via12 → M2 H / M3 V (one direction per layer). AC pocket: cmim
TM1 plate → rhigh → inv.a/y with M2/M3 jogs; M3 columns must miss supply risers
(GAP=8 µm between inv and XC columns). Rebuild stages:
`power` → `ac_p` → `ac_n` → `xc` → `taper`/`full`; LVS after each.

##### `cml_conv` staged parent rebuild (2026-11-21) [TOOL]

| Stage | Port merges | Notes |
|---|---|---|
| power | none; gnd≠vcv | M4 rails + west spines; guard PASS |
| ac_p | none | AC-p pocket |
| ac_n | none | after clearing supply M2 track / AC corridor Y; AC M3 off supply `x_side` |
| xc | intentional `a_xca\|y_p\|y_xcb`, `a_xcb\|y_n\|y_xca` only | GAP=8; cross X clear of risers |
| taper | none | full cell; y pin east of t9 |

**Prove:** KLayout LVS **PASS**; netgen unique **PASS** (rhigh bulk dropped for
netgen; cmim plate order matches extract) [TOOL]. DRC density waived; non-density
**PASS** after parent stub/via cleanup (face M1 overlap; no parent via12 on face
pins; 1×1 vias; TM1 pad-on-bus) [TOOL]. Fingers **PASS**; render
`out/cml_conv.png` [TOOL]. Area **0.01591 mm²** [GDS]. Wiring C:
`out/summary_pex_wiring_cml_conv.txt` — gnd bound as Magic substrate ref,
wiring C **55.1 fF** recovered from other nets' substrate terms; dp/dn ≈ 3.5 fF,
y ≈ 10.2 fF, vcv ≈ 52.1 fF; cmim plate **50 fF** ×3 stated separately [PEX-RC].
##### `cml_conv` accepted (2026-11-21) [TOOL]

Connectivity + non-density DRC + LVS/netgen + fingers + render + wiring C with
bound gnd. Running divider cell-sum **0.04565 mm²** [GDS].

##### `tspc_dff` (2026-11-21) — PASS [TOOL]

Pre-draw: `out/summary_checklist_tspc_dff.txt`, pin plan
`out/summary_pin_plan_tspc_dff.txt`. Flat leaf from `lo_tspc` size-2 + Q
keepers; 100 Meg a/b omitted from LVS spice [SCH/HAND]. Method: PCell
`guardRingType=none`; per-PMOS NWell + north ntap (M2 H to vdg spine before
M3); ptap→gnd; M1 stubs off Activ; M3 verticals / M2 tracks (ck/d without
east spine spur). Face pins: d=W, q=E, ck=S, vdg=N, gnd=S.

**Prove:** DRC density waived, non-density **PASS**; KLayout LVS **PASS**;
netgen unique **PASS**; fingers **13×ng1** equality **PASS**; render
`out/tspc_dff.png` [TOOL]. Area **0.00600 mm²** [GDS]. Wiring C
`out/summary_pex_wiring_tspc_dff.txt`: ck **12.38 fF** (≤ 15), d **13.17**,
q **22.37**, vdg **41.20**, gnd **55.71** (substrate_ref) fF [PEX-RC].
Running divider cell-sum **0.05165 mm²** [GDS].

##### `lo_nand2` / `tspc_dff_r` (2026-11-21) — PASS [TOOL]

`lo_nand2` **0.00105 mm²**, y **7.56 fF**; `tspc_dff_r` Wp=4, ck **12.39 fF**,
**0.00630 mm²** [GDS/PEX-RC]. Accepted for Johnson leaves.

##### `lo_johnson_uhf` / `lo_johnson_vhf` (2026-11-21 / 23) — per-band Cy PASS [TOOL]

y-load gate first: estimated Cy **94.3 / 183.6 fF** → floors **−154.0 /
−158.9**, I/Q **0.21°**, 8-ph **0.08°** PASS [SCH+PEX-RC×HAND]. Netgen inv
NMOS W=0.5 loss: **D=G** from shared NAND drop X (not S=D); one drop X per
phase net, floorplan kept. **P2.7.4c per-band budgets** (`decisions.md`
2026-11-23): UHF CKDRV=1 budget **250 fF**; VHF extend 450–600 both CKDRV
PASS → budget **500 fF** [SCH×HAND]. UHF south-spine + tight TSPC: area
**0.12315 mm²**, x_clk **183.68 fF** [GDS/PEX-RC]; need 223.68 ≤ 250 **PASS**.
VHF M3 trunk + tight TSPC: area **0.23002 mm²**, x_clk **319.93 fF**; need
359.93 ≤ 500 **PASS**. CKDRV=2 not kept (does not raise VHF; lowers UHF).
Local buffers not required. `cml_div3_vhf` GAP=3: **0.07432 mm²** PASS.
`cml_conv` reverted CKDRV=1: **0.01591 mm²** PASS. Next: band tops.

##### `lo_uhf_top` (2026-11-28) — unique LVS + y/LO PEX PASS [TOOL]

Area **0.37106 mm²** [GDS]; DRC (density waived) / KLayout LVS / netgen unique /
fingers (155×ng1+14×ng5) / render **PASS**. Pre-fix 170 vs 168 devices /
92 vs 91 nets: **ckp\|ckn** short in buffer–dff gap (shared-Y M2 H); device
gap was merge artefact (m×W matched). Fix: `BUF_DFF_GAP` 6 µm + private ck
Y-tracks. Assembled y/x_clk **219.17 fF** ≤ 240; LO phases **24.03–24.14 fF**,
\|ΔC\| **0.113 fF**, Δφ **0.020°** ≤ 0.46° [PEX-RC/HAND]. Next: `lo_vhf_top`.

##### `lo_vhf_top` (2026-11-28) — unique LVS + y/LO PEX PASS [TOOL]

Johnson **R0** (R270 1.52 mm² not accepted). Connectivity accepted
(`decisions.md`). Equal-L M2 east stubs past the supply column + *b M2
load plates (83×10 µm; dens. calibrated [PEX-RC]). Area **0.76004 mm²**
[GDS]. DRC (density waived) / KLayout LVS / netgen unique (262 / 141) /
fingers (239×ng1+28×ng5) / render **PASS**. Cy **330.49 fF** ≤ 500; LO
**48.21–57.23 fF**, \|ΔC\|/C **16.72 %** (few-% open — leaf true-phase
spread); Δφ **0.263°**; linear+MC **0.773°**; RSS **0.574°** vs ≈ 1°
[PEX-RC/HAND]. Die re-total margin **21 %** on 2.5×2.5 [GDS/HAND]. Place
south of VCO, outs east.

##### P2.7.4d post-layout (2026-11-28) — FAIL [SCH + PEX-RC lumped]

Lumped Magic RC: UHF Cy **219.24** / VHF **330.60** fF; phase C as 4c;
first-hop R ~37–183 Ω; C_ij ≥ 1 fF. Corners: **16 FAIL** (ss + some high-T /
high-f). VHF tt 4.20 simulated φ **1.071°** (Cy-only 0.072°) → leaf Johnson
matching triggered. UHF ss 3.84 Cy-only divide FAIL. Floors **−152.6 /
−160.0** PASS; D7 **8.77 / 9.15** mA PASS. Buffer swing probe aborted
[TOOL]; VCO CML load 16.1 vs 15 fF HAND. **Stop for owner** — P2.7.4 not
complete. Follow-up 2026-11-29: π-RC; ss Cy UHF ≤100 fF / VHF divide ≈150 fF;
VCO PN @ 16.1 fF PASS. Recommend shorter ck tree + VHF Johnson match; re-run
4d after implement; then P2.7.5.

##### Prompt 06 layout sync (2026-12-02) — PASS [GDS/LVS] (4d not re-run)

Schematic final → resized leaves (TSPC sz=3 nokeep / retimer sz=6 pq=2 as
2×W=6; NAND W=2; VHF CML I_latch 0.35 + Mdum spice fix; UHF `lo_ckbuf`
3/6→6/12) → Johnsons → band tops. UHF top **0.34956** / VHF **1.25230** mm²
[GDS]; both unique LVS. Johnson trunk C: UHF **21.62** / VHF **66.33** fF
[PEX-RC] (band Cy gates still ≤240 / ≤500 until tops re-extract). Die §8
divider row **1.60186**; 2.5×2.5 fill ~87 % (**TIGHT**). Detail:
`analog/lo/layout/p274b/out/summary_step4_bandtops.txt`,
`summary_stop_prompt06.txt`. **Next run = P2.7.4d re-run.**

##### Local-ckbuf loads + tops (2026-12-02 later) — PASS [GDS/SCH/PEX-RC]

UHF johnson local buffers: trunk **61.2**, x_ck_f* **22.6**, x_ck_r **103.3** fF
accepted after SCH gate [PEX-RC+SCH]. VHF: 12 branches **≈ 17.1** fF; trunk
**178.2** fF accepted (division+MC; D7 = typical) [PEX-RC+SCH]. Johnsons
**0.11874 / 0.46232** mm² [GDS]. Band tops rebuilt: UHF **0.33464** / VHF
**1.07900** mm² [GDS]; DRC / KLayout / netgen unique **PASS**. Divider both tops
**1.41364** mm². Die §8 fill ≈ **84 %**, margin **≈ 16 %** ≥ 15 % [GDS+HAND].
Detail: `summary_lo_current_d7_basis.txt`, `summary_stop_prompt06_tops_die.txt`.

##### P2.7.4d step 0 — supply first (2026-12-02) — STOP [SCH+HAND]

Gate failed before PEX: dividers share VCO filtered pad; V_min mismatch
(1.087 / 1.081 vs TB 1.181). No extracted netlists / corners this run.
`summary_p274d_supply_check.txt`.

##### D21 amended pre-R (2026-12-02 later) — STOP [SCH]

Owner: dividers pre-R. LDO PM MISS with divider+C_div on vout (ss 55.4°,
noC 58.2°, light 57.9°); comp tune no joint fix. Second divider LDO proposed
(I_q 40–80 µA, ≈ 0.015–0.025 mm²) [HAND]. VCO re-confirm / tops / 4d **not
run**. `summary_d21_preR_div.txt`. **Next: owner second-LDO (or soften PM).**


##### `lo_buffer` (2026-11-21) — PASS [TOOL]

Area **0.01783 mm²** [GDS]; DRC density waived / KLayout / netgen unique /
fingers **PASS**. ckp/ckn wiring **16.1 / 15.9 fF** [PEX-RC]; swing re-run
@ 16.1 fF **0.579 V/side** ≥ 0.50 PASS [SCH×PEX-RC]. **Conditional waiver** of
the 15 fF/side leaf budget: gate is swing ≥ 0.50 V at assembled PEX; P2.7.4c
reports C where swing hits 0.50 V and re-checks after band-top wire
(`decisions.md`). Pin names follow sch AC-cross (tp with ckn, tn with ckp).
Proved-leaf inventory **0.06948 mm²** includes `tspc_dff` 0.006 already inside
Johnson bboxes. **Non-overlapping one-die pack ≈ 0.42 mm²** = Johnsons +
outside CML latches + NOR + conv + buffer (**0.06348**; latches are not Johnson
children). Buffer alone **0.01783**; Johnsons+buffer ≈ **0.38**.

**Measured y-load note:** Johnson PEX port `x_clk` (UHF 187.66 / VHF 450.71 fF)
is the converter `y` load at attach. HAND was only N×leaf ck + spine; PEX also
has trunk/vias. Before P2.7.4c band-top sizing: split PEX into the same parts as
the estimate, then scale leaf/spine **or** add a missing-wiring term (not a
blind overall factor). **P2.7.4c packs one-die both bands** unless the owner
picks a split.

##### Divider supply star + P2.7.4d @ 1.231 V (2026-12-10) [GDS/SCH/TOOL]

Parent `lo_div_supply_star`: Y-separate tops (overlap had caused 458/453 and
M3.b); apron M4 stub; u_*/v_* pins; SUB→gnd. Unique LVS **PASS**; DRC
non-density **PASS**; area **3.59393 mm²** [GDS]; IR Vmin **1.2316 V** PASS.

**P2.7.4d closed:** VHF Johnson true-phase C match (leaf **1.00 %** / top
**0.89 %**; area leaf **0.54747** / top **1.14511** mm²); seed 1596387604
÷3 wrong-mode → `vhf_i_latch` **0.35 mA**; VHF MC **100/100**, mean+3σ
**0.983°**; floors UHF **−151.1** / VHF **−157.4**; swing **0.611 V**/side;
D7 typ **10.83 mA**; VR_LO chain **5.67 mA** vs ≈7; UHF random **16/16**.
**P2.7.4 complete.** Detail: `summary_johnson_vhf_phase_match.txt`,
`summary_vhf_mc_i035.txt`, `summary_p274d_remaining.txt`,
`summary_p274d_i035_reprove.txt`.

### P2.7.5 — xschem + layout: PFD, CP, bias, hold, window delay, V_tune monitors, loop filter
**Inputs:** `analog/pll/step2|step4`, `vtune_mon/`; D19 values.  
**Outputs:** sch + gds.gz + DRC/LVS; LF MOS area ≈ 0.062 mm².  
**Pass:** equivalence; DRC/LVS; monitors thresholds ≈ 0.30 / 0.90 V per D20 design.  
**Re-run (PEX):** CP match / leakage vs step-2/3 limits; hold τ and leakage; monitor offset MC summary vs existing.

#### P2.7.5a — plan + first cell (charge pump) (2026-12-11) [GDS/HAND/SCH]

**Die re-total:** matched VHF top **1.14511** → divider row **1.47976**;
whole-die total ≈ **5.41 mm²**, margin **≈ 13.5 %** vs 2.5×2.5 **TIGHT**
(`summary_p275a_die_retotal.txt`; `p27-floorplan.md` §8).

**Inventory:** `summary_p275a_pll_inventory.txt`. Analog: PFD ~68 MOS; CP+offset
69 MOS (or 29 + OTA ports); bias ~108; hold TG; window delay; V_tune mon ~18;
LF C2 **465 pF complementary thin MOS** (with C1 ≈ **0.062 mm²**). Digital MMD /
Σ-Δ / lockdet / bandcal: **LibreLane Classic** (Yosys + OpenROAD) in
`hpretl/iic-osic-tools:2026.10` (`docs/HANDOFF.md`).

**Plan:** place PLL/LF/monitors NE of VCO (Option A); CP on **VR_ANA1** (D21);
order CP → OTA/PFD → bias → hold/window → monitor → LF → assemble.

**decisions.md** "2026-12-11 — P2.7.5a plan; die size deferred": die growth held;
compaction first if margin < ≈10 % after PLL; leaf method for analog; LibreLane
for digital; CP rebuilt from leaves.

**xschem leaves** (`analog/pll/sch/`): `pll_cp_mir`, `pll_cp_ref`, `pll_cp_sw`,
`pll_cp_drv`, `pll_rr_ota` + SVG/PDF exports. Layout leaves (M2 face pins, p+
ring, Via12 inside): all **PASS** DRC / both LVS / fingers —

| leaf | area mm² | notes |
|---|---|---|
| `pll_cp_mir` | 0.0191 | mirrors + offset |
| `pll_cp_ref` | 0.0217 | replica branch |
| `pll_cp_sw` | 0.0025 | switch core (pz ≠ vdd) |
| `pll_cp_drv` | 0.0318 | UP/DN drivers (separate) |
| `pll_rr_ota` | 0.0303 | RR OTA leaf (separate) |

**Assemble core `pll_cp` (mir+sw+ref):** LEAF_GAP **10 µm**, parent M2/M3 only
(parent Via12 = 0). Area **0.0945 mm²** [GDS]. Accepted
(`decisions.md` "pll_cp core accepted").

**Full charge pump:** core + drv + 2× OTA (replica + dummy). Compacted
**0.2577 → 0.1309 mm²** [GDS] (LEAF_GAP **2.0 µm**, shared p+ rings,
ring=False leaves). Miller caps in LVS: `Cccm` 5 pF (`cap_cmim` 57.67 µm,
pg–vr in `pll_rr_ota_ra`); `Ccdm` 10 pF (`cap_cmim` 81.65 µm, vdm–gnd in
`pll_rr_ota_db`). Top ports `up dn vt vdd gnd ibn_ra ibp_ra ibn_db ibp_db`.
DRC / both LVS / fingers PASS.

**PFD `pll_pfd`:** compacted **0.1794 → 0.0098 mm²** [GDS], 68 MOS,
LEAF_GAP **2.0 µm**, shared rings, parent Via12 = 0. Ports
`ref0 div0 porb up dn vdd gnd`. DRC / both LVS / fingers PASS.

**Remaining blocks (compact):** hold **0.0067**, bias **0.0785**, window
**0.0289**, V_tune mon **0.0326**; LF then packed **0.1196 → 0.0909**
(device caps 0.0620) [GDS]. All DRC / both LVS / fingers PASS. Dummy OTA
layout matched step-2 **b=3**.

**pll_analog_top:** repacked **0.9672 → 0.5303 mm²** [GDS] (leaf sum
**0.3783**, 1.40×). `pll_lf` placed R270 on the bias row; PFD / hold /
monitor / window in one column; CP to the east. LEAF_GAP 2 µm, shared
rings, parent M2/M3. DRC non-density / KLayout LVS (moscap SUB alias) /
netgen unique / fingers PASS. Die row is this bbox.

**Digital (superseded below):** LibreLane Classic through CTS — core **0.0568 mm²**,
DEF **0.0674 mm²** [TOOL], every clock at 36 MHz.

**P2.7.6 fast cells (2026-12-12) [GDS/TOOL/SCH]:** `mmd_cnt` passes 550 MHz
at ss after sizing (setup **+0.187 ns**). Slow island `pll_dig_slow` through
CTS: core **0.0532 mm²**, DEF **0.0633 mm²**. Custom TSPC: `pll_mmd23`
**0.01832 mm²** × 2 (÷3 still correct at 2.9 GHz ss, 1.32×) and
`pll_bandcal_rip` **0.11307 mm²** (÷8 prefix; first bit sz=6 pq=2). Both
DRC / KLayout LVS / netgen / fingers PASS. `bandcal_hi` 13-bit on div8
passes 275 MHz (setup **+1.173 ns**). Ripple count exact at tt/ss/ff up to
2.2 GHz; MC 100/100 at ss / 2.2 GHz. D20 landing with ±1-count quantization
PASS. Digital die row = slow core + custom GDS = **0.20291 mm²**.

**Die re-total:** fixed **4.55996** + PLL bbox **0.5303** + digital **0.20291**
= **5.29317**, plus ~15 % routing → **6.0871**. Margin ≈ **10.0 %** vs 2.6×2.6
(the recorded target, still provisional). Package cavity is not sized in-repo.
Detail: `summary_p275a_die_retotal.txt`, `summary_p275a_mmd_sta.txt`,
`summary_d20_land_count_quant.txt`, `summary_stop_p275a.txt`.
SX1255 exposed pad D1/E1 = 3.00–3.20 mm [DS] — 2.6 mm die fits.

### P2.7.6 — EM: LO routing (VCO–buffer–divider)
**Inputs:** placed metals from P2.7.2–4.  
**Outputs:** openEMS or Palace S-params (same stack pin as tapped L2n0); `out/summary_lo_route_em.txt`.  
**Pass:** insertion / imbalance do not break CML ≥ 0.5 V/side at ss; document Δ vs schematic C load.  
**Re-run:** LO corner smoke with EM-fitted parasitics if Δ material.

**Results (2026-12-12) [EM/GDS/HAND]:** no synth parent. Placed
buffer→CML runs are 5–15 µm; VHF phase stubs 135.96 µm, already in the
PEX the 0.611 V / 0.983° / −151.1 dBc/Hz results used. Parent add on
`ckp`/`ckn` ≤ 0.83 fF vs schematic 16.1 fF — not material, smoke not
re-run. CML swing gate **PASS**.

The unplaced tank feed (one TM1 pair, w = 2 µm, branched to both tops)
is **3318 / 3401 µm**. Palace on a 200/400 µm TM1 sample, two-length
de-embed, stack sha `5d452943`: **0.100 fF/µm**, 0.621 nH/mm, R' within
6% of RSTM1 18 mΩ/sq [DS]. Open-stub Ceq at 4.20 GHz is **398 / 412 fF**
per side. Scaled with the cfix sweep (2.78 MHz per differential fF [SCH])
that is **≈ 550 MHz** at the top versus a **102 MHz** margin [HAND].
UHF-around-VHF is about half the length. Die row unchanged.
Detail: `sim/em/lo_routes/out/summary_lo_route_em.txt`,
`summary_stop_p276_lo_route.txt`.

**P2.7.6b short feed (2026-12-12) [GDS/PEX-RC/EM/SCH]:** the long feed is
rejected in `decisions.md`. `synth_island` keeps `vco_top` at LL (200, 1100),
puts `lo_vhf_top` R180 on the east side and `lo_uhf_top` unrotated under it,
so both buffer `tn`/`tp` faces are next to the tank exit. Drawn TM1
(w = 2 µm, pitch 4 µm; a short TM2 bridge where `tp` crosses the `tn`
strap). Unique length **676.61 µm** both sides, under the ≈ 700 µm ceiling.
Magic odd-mode C **72.3 / 73.0 fF**; Palace open-port Ceq **72.0 / 73.4 fF**
at 3.12 GHz and **72.2 / 73.6 fF** at 4.20 GHz. Series R 6.09 Ω (25 °C) [DS],
L 0.421 nH [EM]. At cfix 157.7 fF the feed cuts this deck's top margin from
106.6 MHz to 16.2 MHz (recorded prior was 102 MHz). Re-trim **13.0 µm /
cfix 126.8 fF**: top **100.9 MHz**, bot **98.8 MHz**. PN ss/85, code 21
(f = 4.169 GHz): **−118.2 dBc/Hz** at 1 MHz with the bank-switch bound,
margin +2.2 dB vs ≤ −116. Parent bbox 3.757 mm² vs the old placement union
3.826 mm². Die row stays **6.0871**, margin **10.0 %**. Schematic MIM is
still 157.7 fF. Detail: `summary_tank_feed_short.txt`,
`summary_stop_p276b_tank_feed.txt`.
**Next:** P2.7.6c floorplan clean-up (supply star, VHF pin facing, vr_lo).

**P2.7.6c floorplan clean-up (2026-12-12) [GDS/TOOL/HAND]:** `vr_lo` at
**(200.000, 713.100)** south of VCO, west of UHF, 20 µm gap; no overlap.
`lo_div_supply_star` uses the 6b LO origins (VHF R180, UHF R0). UHF
apron from the west; VHF apron from the east. IR Vmin **1.2191 V**
(vhf/vdv) ≥ 1.181 PASS (was 1.2316). DRC non-density PASS; KLayout LVS
(SUB alias) PASS; netgen uniquely PASS (458 / 252). VHF 8-phase parent
pins wrap equal-L **3934 µm** to a south row east of UHF (mixer edge);
HAND C ≈ 590 fF/phase. Die row unchanged **6.0871**, margin **10.0 %**.
P2.7.6b PSS used clock **16.1 fF**/side (`summary_p276b_tank_feed.txt`).
Detail: `analog/lo/layout/p274b/out/summary_stop_p276c_floorplan.txt`.
**Next:** P2.7.6d short VHF LO path (3934 µm wrap rejected).

**P2.7.6d short VHF LO (2026-12-12) [GDS/PEX-RC/TOOL/HAND/SCH]:** the 3934 µm
wrap is rejected in `decisions.md`. Keep VHF **R180** and the 676.61 µm tank
feed. Mixer-edge next to the divider: 8× **2.00 µm** M1 west stubs, Magic
C **0.251 fF**/phase. Phase mean+3σ **0.983°** PASS; D7 **10.83 mA** PASS.
Star DRC/LVS/netgen/IR PASS; star area **4.269 mm²** (was 4.602). VCO core
rebuilt at cfix **13.0 µm** (MINUS tap to PCell 17.6, 6.5); extract
`rfcmim w=13u`; core unique LVS PASS. `vco_top` DRC M1.b waived; unique LVS
still FAIL (pre-existing pin-match class). Die row **6.0871**, margin
**10.0 %**. SVaricap M1.b / TM1.a Found-not-done unchanged.
Detail: `analog/lo/layout/p274b/out/summary_stop_p276d_vhf_lo.txt`.
**Next:** was P2.7.6e (below).

**P2.7.6e LO clean-up (2026-12-12) [GDS/PEX-RC/TOOL/SCH]:** VHF mixer-edge
stubs redrawn on **M2** (no parent M1; leaf Via12 already in `lo_vhf_top`).
Equal-L **2.00 µm**, Magic C **0.209 fF**/phase [PEX-RC]. Star GATE=PASS
(KLayout `Congratulations! Netlists match.`; netgen `Circuits match uniquely`
458 / 252). `vco_top` unique LVS **PASS**: core-gnd M3 moved west of bank
(`x_det_gnd_col` −216.3) after the 13.0 µm pack shorted bank_a2|gnd at x=−10
(144 vs 143, pin match gnd/bank_b2). KLayout unique + netgen unique
**144=144**, 239 devices. `analog/vco/sch/out/range.json` cfix **126.8** fF
(13.0 µm trim). SVaricap M1.b / TM1.a Found-not-done unchanged.
Detail: `analog/lo/layout/p274b/out/summary_stop_p276e_lo_cleanup.txt`.
**Next:** P2.7.7 integer-boundary coupling.

### P2.7.7 — Integer-boundary coupling check — **PASS** (2026-12-12)
**Inputs:** synth_island GDS + provisional NE place of `pll_analog_top` (+25 µm north of VCO so CP–L2n0 ≥ 250 µm).  
**Outputs:** `analog/pll/layout/p275a/out/summary_ib_coupling.txt`, `ib_coupling.json`, `run_ib_coupling.py`.  
**Method:** Magic east-gap strip (M1↔M1, 400 µm / 20 µm) — no coupling line at cthresh 0 → Cc upper bound ≤ 0.01 fF [PEX-RC-bound], scaled to the 480 µm tank-feed trunk; substrate/HAND for CP→V_tune and dig→tank; voltage-injection AM for tank (not resonator ΔC); D19 loop att + `pll_behav` Σ-Δ fractional (INL 3.9 ps) on the hit channels.  
**Pass:** raw ≤ **−35 dBc** (VHF) / **−15 dBc** (UHF) at VCO before the loop (`pll-topology` §13 step 4).

| check | result |
|---|---|
| Worst raw S0 | **−83.2 dBc** (AFE dig→tank [HAND]) — VHF margin +48 dB, UHF +68 dB |
| LO east-face → tank feed | ≤ **−100.5 dBc** [PEX-RC-bound]; SCH kick-back −107 dBc [SCH] |
| CP → L2n0 | **250.1 µm** ≥ 250 PASS [GDS] |
| Σ-Δ fractional at RF | **−123.0 / −126.0 dBc** ≤ −95 [MODEL] |
| Couple after loop at RF | **−143 / −163 dBc** ≤ −95 [MODEL] |

**PLL origin for P2.7.8:** (200.000, 1860.460) µm provisional; assembled origin **(200.000, 1862.460)** after the 13.0 µm cfix pack (+2 µm north so CP–L2n0 ≥ 250).

### P2.7.8 — Top assembly (partial) — committed `a9eee13` (2026-12-12)
**Outputs:** `synth_top.gds.gz`, `summary_stop_p278_synth_top.txt`. PLL was at (200, 1862.46); dig DEF abstract. Density deferred (not waived).

### P2.7.8b — Flat DRC / dig GDS / sch / PEX — **STOP** (2026-12-12)
**Flat DRC:** hierarchical-only johnson/bias hits were **real** PLL↔VHF metal overlap. PLL origin **(200.000, 2156.330)** north of VHF. After move + dig GDS: non-density **M1.b ×2** (SVaricap only). Density deferred to Phase 5.  
**Dig GDS:** LibreLane classic `p275a_pll_dig_slow_gds` → `pll_dig_slow.gds.gz` (STA ss setup still open after streamout).  
**Sch:** `analog/lo/sch/synth_top.sch` + inlined LVS spice.  
**PEX:** full Magic flatten `out/pex_synth_top/synth_top.pex.spice` [PEX-RC].  
**LVS:** unique **FAIL**. CP–L2n0 **538.64 µm**. Die margin **9.8 %**. IB re-check PASS (−84.1 raw).  

Detail: `analog/lo/layout/p274b/out/summary_stop_p278b_synth_top.txt`.  
**Next:** P2.7.8c unique LVS (P2.7.9 held).

### P2.7.8c — Dig STA; dig↔PLL routes; intent island sch; unique LVS — **STOP** (2026-12-12)
**Dig STA:** ss setup **PASS** (WNS 0, WS +0.154 ns); GDS re-streamed `p275a_pll_dig_slow_sta`.  
**PLL:** up/dn kept as top ports + east escapes for dig; hold east escape north of CP. M2.b fixed (`cp.top+1.37`); prove DRC/LVS/fingers **PASS** [P2.7.8d].

**Island LVS (8d):** star TM2 joined; leaf spices flattened to devices. Unique LVS still **FAIL** — extract shows tank net `ct|tn|tp` (parent short). Next 8e.  
**Parent routes:** hold / up / dn / div_out→div0 on `synth_top`; pin promotion (top 118 texts; island 43).  
**Sch:** `synth_island.sch` from design intent (vco+vhf+uhf+vr_lo; tp/tn shared; domain rails open until star); `synth_top.sch` joins island+pll+dig+customs.  
**Unique LVS:** island and top both **FAIL** (sch hierarchical vs flat extract; dig ~21k MOS). netgen/PEX not re-run. Die margin **9.7 %**.  
Detail: `analog/lo/layout/p274b/out/summary_stop_p278c_synth_top_lvs.txt`.  
**Next:** P2.7.8d unique LVS close-out (P2.7.9 held).

### P2.7.8h — Dig flatten; Via1 fix; top unique LVS; PEX — **STOP** (2026-12-12)
**8g** committed (`d8ea42c`). Dig ref flattened via IHP stdcell spice; flat extract.  
**Via1:** parent Via2 layer 29, width 0.19 µm — V1.a gone.  
**Place:** PLL/dig north of island top (no bbox overlap). Dig LibreLane LVS unique **PASS**.  
**DRC:** M1.b ×3 (SVaricap) only. **PEX:** `out/pex_synth_top/synth_top.pex.spice` (~15 MB) [PEX-RC].  
**Unique LVS:** still **FAIL** — extract port `VGND|div0|div_out|dn|gnd|up|vdd` from dig↔PLL parent routes.  
Detail: `analog/lo/layout/p274b/out/summary_stop_p278h_synth_top_lvs.txt`.  
**Next:** P2.7.8i clear route short → unique LVS (P2.7.9 held).

### P2.7.9 — Post-layout system checks (2026-12-13) — STOP for Phase 2 gate
**Done:** CML leaf re-prove under lvsdb arbiter (`cml_nor_core_vhf`,
`cml_pair_loads_vhf` PASS after combined-Mdum spice fix); remaining runners
(`p272*`, `p27_vr_lo`, moscap neg) on lvsdb. System gates vs
`spec/pll-topology.md` §1 / D7 using synth_top PEX validity + block
PEX/model (full-chip PSS on 14 MB flatten PEX not re-run).
**Outputs:** `analog/lo/layout/p274b/out/summary_p279_system_checks.txt`,
`summary_p279_cml_leaf_reprove.txt`,
`analog/vco/layout/p27_vr_lo/out/summary_p279_lvsdb_runners.txt`,
`analog/pll/p26/step4/out/summary.txt` (spurs re-run).
**Pass:** duplex PN worst **−137.8 dBc/Hz (+1.8 dB)** [PEX-RC lumped+MODEL];
ref/frac/IB spurs PASS; wake **128–149 µs ≤ 150** [MODEL]; D7 VHF **11.31 /
UHF 10.41 mA** typ PASS; PLL ≈ **1.0 mA ≤ 1.8**.
**Next:** Phase 2 gate (`P2.7.10` / owner review package).

### P2.7.10 — Phase 2 review gate package (2026-12-13) — STOP for owner
**Outputs:** `reports/phase2-review/p27-result-review.md`; xschem SVG/PDF
re-export LO 37/37, PLL 23/23, VCO 17/17 (`summary_export_xsch_*_p27gate.txt`).
**Cleared:** `pll_dig_slow` is **real GDS** (`p275a_pll_dig_slow_sta`), not abstract.
**Pass:** owner accepts Phase 2; unlocks Phases 3–5 topology memos.
**Thin margins / open items:** see the review package.

---

## Layout scope (from `spec/phase2-plan.md`)

VCO, dividers and PLL in KLayout (Magic optional); DRC/LVS; PEX; tapped L2n0 EM **done**; LO routing EM; integer-boundary coupling target; top synth assembly; Phase 2 gate. Every schematic: xschem `.sch` with SVG/PDF; layouts `.gds.gz` with reports and rendered pictures.
