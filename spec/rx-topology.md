# RX-chain topology memo (P3.0)

Status: **memo for owner review — no schematics.** Phase 2 accepted
2026-12-13 (`decisions.md`). Numbers are hand estimates `[HAND]` unless
marked. Inputs: `spec/rf-frontend.md` §3–7, `spec/derived-limits.md` §7–8,
`spec/phase2-plan.md` §2.4, `spec/lo-divider-topology.md` §1 / §9,
`spec/p27-floorplan.md` §8, Phase 2 gate
`reports/phase2-review/p27-result-review.md`.

---

## 1. Requirements

SX1255-compatible single-chain RX on both bands; digital back end already
takes 1-bit Σ-Δ I/Q at the reference clock (`spec/analog-digital-interface.md`).

| Item | Value | Source |
|---|---|---|
| Bands | 130–175 MHz and 400–480 MHz, one at a time (`band_sel`) | `rf-frontend.md` §1 |
| RF port | Single-ended 50 Ω `RF_IN` (pin 27), external match | §2 |
| Chip NF (max gain) | **≤ 4 dB** `[PROP]` | §3; baseline system ≈ 8 dB with 2× PE4312 |
| Gain control | **≥ 48 dB** total on chip `[PROP]` | §3; PE4312s add external |
| IIP3 (max gain) | **≥ −20 dBm** `[PROP]` | §3; own-TX leakage −43/−36 dBm |
| VHF 3 × LO | Mixer share of **≥ 60 dB** HR + board preselection | §3; `[DER]` §7.3; D4 8-phase LO |
| Image | Same order as TX (≥ 40 dB after host I/Q cal) | §4 |
| ADC | 1-bit CT Σ-Δ @ 32/36 MS/s; DR ≥ **101 dB** in 12.5 kHz (25 W baseline) / ≥ 94 dB (5 W); AA ≥ 40 dB @ ±8/9 MHz, ≥ 70 dB @ ±32/36 MHz | `[DER]` R7, §7.6 |
| Own-TX blocker | Survive R1 (−43 / −36 dBm) without ADC overload (R6) | `[DER]` |
| RX current (whole chip) | **≤ 25 mA** typ | §6 |
| Supply | RX on **VR_ANA2** (D21); LO stays on VR_ANA1 / VR_LO | D21 |
| LO interfaces | UHF: 4× 25 % duty I/Q; VHF: 8× 45° phases (HR) as built | D4, D13; P2.7.4 |

---

## 2. Budgets left after Phase 2

### 2.1 Current (outside D7)

| Share | Typ (VHF) | Typ (UHF) | Tag |
|---|---:|---:|---|
| Whole-chip RX limit | 25.0 mA | 25.0 mA | `[PROP]` |
| LO+VCO+PLL (D7) | **11.31** | **10.41** | `[SCH]` Phase 2 |
| **Left for RX analogue + mixer LO drivers + pad/misc** | **≤ 13.69** | **≤ 14.59** | `[HAND]` |

D7 VHF spare is only **0.19 mA**. Mixer switch drivers were **not** in the
D7 tally (`lo-divider-topology.md` §3); they must come from this RX remainder
(or the owner re-budgets D7). **No LO current may be borrowed for LNA / TIA /
ADC.** Proposal split `[HAND]`:

| Block | Current | Comment |
|---|---:|---|
| LNA (+ bias) | 4–6 mA | cascode / inductive; gain steps |
| Passive mixer + LO drivers | 2–4 mA | C·V²·f drivers dominate; switches ≈ 0 |
| TIA + AAF (I and Q) | 2–3 mA | |
| Σ-Δ ADC (I and Q) | 2–4 mA | CT loop filter + comparator |
| **Sum** | **10–17 mA** | Tight at the high end vs 13.7 mA VHF |

### 2.2 Die area (compaction rule)

| Item | Value | Tag |
|---|---|---|
| Die target | 2.6 × 2.6 mm = 6.76 mm² | decisions |
| Present margin | **≈ 9.7 %** | Phase 2 accepted |
| Compaction trigger | margin **< 9.5 %** **or** RX/TX placement | decisions |
| First-cut RX area | **0.90 mm²** | `rf-frontend.md` §7 / floorplan `[HAND]` |

Placing even a packed RX (~0.7–0.9 mm²) will trip the compaction rule
immediately. Phase 3 layout must open with a die re-total and a
compaction / reshape pass of the synthesizer apron, not “drop RX beside
synth_top”. Target for this memo: keep the RX **proposal ≤ 0.75 mm²**
`[HAND]` so the post-compaction die still fits pads + TX later.

### 2.3 LO / floorplan interfaces as built

```
                    synth_island / lo_vhf_top
         west face ◄── 8-phase CMOS LO (VHF)     [GDS: west-face HR mixer abut]
         east / south ── UHF I/Q 25 %             [GDS: lo_uhf_top]
RF pads (S / SW) ──► LNA ──► mixer ──► TIA/AAF ──► Σ-Δ ──► adc_bit_* (to dig)
                              ▲
                         VR_ANA2
```

- **VHF mixer** abuts the **west face** of the VHF divider LO (Phase 2
  open item; short LO runs, no 3934 µm wrap).
- **UHF mixer** takes the existing UHF 25 % I/Q from `lo_uhf_top` (east/south
  corridor already reserved in the floorplan).
- Keep LO CMOS away from LNA input and from VR_ANA1 inductor; RX ground
  returns separate from `gnd` / `gnd_dig` metal (substrate equate only as in
  synth LVS).

---

## 3. Candidate topologies

### 3.1 LNA

| Option | Idea | NF / gain / IIP3 `[HAND]` | I (mA) | Area (mm²) | Note |
|---|---|---|---:|---:|---|
| **A (proposed)** | Inductively degenerated cascode NMOS, dual-band match off-chip; gain steps by cascode / load bypass 0/−6/−12/−24 dB | NF 2.0–2.5 dB; G ≈ 18–22 dB; IIP3 ≈ −12…−8 dBm at max G | 4–5 | 0.12–0.18 | Meets chip NF ≤ 4 dB with mixer/TIA; SX1255-like |
| B | Common-gate / shunt-feedback wideband | NF 2.5–3.5 dB; flatter S11 | 3–4 | 0.08–0.12 | Easier dual-band on-chip match; worse NF |
| C | SiGe HBT cascode | NF ≈ 1.5 dB | 5–7 | 0.15–0.20 | Eats current headroom; not needed for ≤ 4 dB |

**Proposal: A.** Off-chip match already required per band on the module/LinHT.

### 3.2 Mixers

| Option | Idea | Linearity / HR3 `[HAND]` | I (mA) | Area (mm²) | Note |
|---|---|---|---:|---:|---|
| **A (proposed)** | Passive quadrature switching; **VHF 8-phase harmonic-reject** (two 4-phase quads weighted); UHF 4-phase 25 % | IIP3 set by LNA+switches ≥ −20 dBm chip; HR3 ≈ 40 dB untrimmed + board → ≥ 60 dB system | 2–3 drivers | 0.15–0.22 | Uses D4 / D13 LO as built |
| B | Active Gilbert (current-mode) | Higher gain, worse NF and 1/f | 4–6 | 0.12–0.18 | Burns RX current; LO feedthrough |
| C | VHF double-balanced only (no HR) + board trap | Relies on board for 3×LO | 1–2 | 0.10 | Fails chip-level HR share if board is thin |

**Proposal: A.** Passive + VHF HR is already assumed in `rf-frontend.md` §7 and D4.
Phase 3 still sets the mixer’s own HR3 vs board split (open item in
`derived-limits.md` §7.3).

### 3.3 TIA / anti-alias

| Option | Idea | AA / noise `[HAND]` | I (mA) | Area (mm²) | Note |
|---|---|---|---:|---:|---|
| **A (proposed)** | Inverter or OTA-RC TIA + 2nd/3rd-order AAF; IQ pair; PGA steps (≥ 24 dB of the ≥ 48 dB total with LNA) | AA ≥ 40 dB @ 8/9 MHz with ADC STF | 2–3 | 0.12–0.18 | Complex BB filter area is the risk |
| B | Passive RC only into CT Σ-Δ | Smaller; ADC must do more AA | 0.5–1 | 0.05 | Needs stronger ADC STF |

**Proposal: A** as baseline; trim order in the first schematic study if area
blows the 0.75 mm² RX target.

### 3.4 ADC front end

| Option | Idea | DR `[HAND]` | I (mA) | Area (mm²) | Note |
|---|---|---|---:|---:|---|
| **A (proposed)** | Continuous-time 1-bit Σ-Δ, 3rd-order loop, fs = f_ref (32/36 MHz); I and Q | ≥ 101 dB in 12.5 kHz with proper OSR / NTF | 2–4 | 0.25–0.35 | Matches existing digital decimator; inherent AA |
| B | Discrete-time SC Σ-Δ | Similar DR | 3–5 | 0.30–0.40 | Clocking / kick-back onto TIA |
| C | Multi-bit mid-rise | Easier DR | 4–6 | 0.35+ | Back-end expects 1-bit; out of scope without RTL change |

**Proposal: A.** Architecture study (coefficients, STF/NTF vs R1 blocker) is
the first Phase 3 schematic/sim item after this memo.

### 3.5 Chain estimate (proposed set)

| | NF / DR | I (mA) | Area (mm²) |
|---|---|---:|---:|
| LNA A | 2.2 dB | 4.5 | 0.15 |
| Mixer A + drivers | — | 3.0 | 0.18 |
| TIA/AAF A | — | 2.5 | 0.15 |
| ADC A (IQ) | DR ≥ 101 dB | 3.0 | 0.30 |
| Bias / routing slack | — | 0.5 | 0.05 |
| **RX total** | **chip NF ≈ 3.5–4.0 dB** `[HAND]` | **≈ 13.5** | **≈ 0.83** |

Current fits UHF remainder; **VHF is at the 13.7 mA ceiling** — any overshoot
needs LNA or ADC cut, not LO. Area **0.83 > 0.75** target → first compaction
lever is ADC/TIA share, then synthesizer apron.

---

## 4. Proposals (numbered decisions for the owner)

| # | Decision | Proposal | Reason |
|---|---|---|---|
| **D25** | RX architecture | Single-ended LNA → **passive IQ mixer** (VHF **8-phase HR**, UHF **4-phase 25 %**) → TIA/AAF → **1-bit CT Σ-Δ** @ f_ref | Matches §7 first-cut, D4/D13 LO, existing digital |
| **D26** | RX current envelope | RX analogue + mixer drivers ≤ **13.5 mA** typ (VHF); **must not** increase D7 LO | 25 − 11.31 = 13.69 mA; D7 spare 0.19 mA is not available |
| **D27** | RX area / die | First layout target **≤ 0.75 mm²** RX; open die compaction at RX placement (rule already set) | 0.90 HAND first-cut + 9.7 % margin cannot both stand |
| **D28** | VHF mixer placement | Abut **west face** of `lo_vhf_top` LO ports; short CMOS LO; RF from south/west pads | Closes Phase 2 “west-face mixer” open item; avoids wrap |
| **D29** | VHF HR3 split | On-chip HR mixer ≥ **40 dB** untrimmed; board preselection supplies the rest to ≥ 60 dB system | Same split as divider memo §3; host/board still required |
| **D30** | LNA style | Inductively degenerated cascode NMOS, **off-chip** per-band match, gain steps 0/−6/−12/−24 dB | Meets NF ≤ 4 dB without HBT current |
| **D31** | ADC | Continuous-time **1-bit** Σ-Δ IQ, fs = reference; no multi-bit without back-end change | Interface already signed off |

**Not proposed:** active mixer as baseline; on-chip dual-band LNA match as the
only match; borrowing LO current for RX; placing RX without a compaction pass.

---

## 5. Risks

1. **VHF current ceiling** — 13.5 vs 13.7 mA; corner/process may need a
   D26 trim or a D7 re-budget (owner only).
2. **ADC + TIA area** — dominant in the 0.83 mm² estimate; may force order
   reduction or shared bias before D27 holds.
3. **HR3 vs phase error** — VHF LO mean+3σ φ is already thin (0.017° class to
   ≈ 1°); mixer weighting and board traps carry the 60 dB system goal.
4. **Own-TX blocker into CT Σ-Δ** — R1 stability is a first simulation gate
   (R6/R7), not a topology choice.
5. **Die compaction** — RX placement is defined as a compaction trigger;
   synthesizer reshape may move LO faces; D28 must be re-checked after that.

---

## 6. Next steps after acceptance

1. Owner accepts or amends **D25–D31**.
2. P3.1: LNA schematic + NF/IIP3/corners (xschem).
3. P3.2: mixer + LO drivers on the real divider loads; HR3 / IIP3.
4. P3.3: TIA/AAF + CT Σ-Δ architecture study vs R1/R7.
5. Die re-total + compaction plan when the first RX block is placed.

---

## 7. Found, not done (outside this memo)

- TX-chain topology (Phase 4).
- Chip-top / pad / POR memo (Phase 5).
- `rx_on` / `tx_on` back-end expose (prompt 06 interface item; propose only).
- Board VHF preselector / match (SDR-repeater / LinHT; not this repo).
