# RX-chain topology memo (P3.0 / P3.0b)

Status: **D25–D31 accepted / amended 2026-12-13** (`decisions.md`
“RX topology”). Memo only — no schematics. Numbers are hand estimates
`[HAND]` unless marked. Inputs: `spec/rf-frontend.md` §3–7,
`spec/derived-limits.md` §7–8, `spec/phase2-plan.md` §2.4,
`spec/lo-divider-topology.md` §1 / §9, `spec/p27-floorplan.md` §8,
Phase 2 gate `reports/phase2-review/p27-result-review.md`.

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

### 2.1 Whole-chip RX-mode current tally (D26)

Whole-chip RX limit **≤ 25 mA** typ (`rf-frontend.md` §6). **D26
(amended):** RX analogue (LNA, mixer + LO switch drivers, TIA/AAF, Σ-Δ
ADC, local bias) gets whatever remains after the fixed shares below —
**not** a pre-set 13.5 mA until this tally is closed with tagged numbers.
**No LO current may be borrowed** (D7 VHF spare 0.19 mA is not available).
Mixer switch drivers stay **outside** D7 (`lo-divider-topology.md` §3).

| Share (RX mode, typ) | VHF (mA) | UHF (mA) | Tag | Note |
|---|---:|---:|---|---|
| Whole-chip RX limit | **25.0** | **25.0** | `[PROP]` | §6 |
| LO + VCO + PLL (**D7**) | **11.31** | **10.41** | `[SCH]` | Phase 2; chain+VCO+PLL |
| Digital back end (`phase1l`) | **≈ 2.5** | **≈ 2.5** | `[HAND]` | 1.2 V / f_ref RX path; **no LibreLane power report yet** |
| AFE digital (Σ-Δ MASH, seq, cal) | **≈ 0.4** | **≈ 0.4** | `[HAND]` | f_ref CMOS; D3 block |
| LDO quiescents | **≈ 0.45** | **≈ 0.45** | `[HAND]`+`[SCH]` | See split below |
| Bandgap / refs / POR | **≈ 0.15** | **≈ 0.15** | `[HAND]` | Phase 5; not designed |
| I / O (SPI, I2S, clk_out, ESD bias) | **≈ 0.3** | **≈ 0.3** | `[HAND]` | RX pads active; TX idle |
| **Fixed sum (provisional)** | **≈ 15.1** | **≈ 14.2** | `[HAND]` | |
| **RX analogue remainder (provisional)** | **≈ 9.9** | **≈ 10.8** | `[HAND]` | **D26 envelope — not closed** |

LDO quiescent split (RX mode; TX PA rail lightly loaded):

| Rail | I_q (mA) | Tag |
|---|---:|---|
| VR_ANA1 (D21) | ≈ 0.10 | `[HAND]` (ib class as VR_LO) |
| VR_LO | ≈ 0.06–0.18 | `[SCH]`/`[HAND]` ib=60 µA; I_q ≈ 1–3×ib |
| VR_ANA2 (RX on) | ≈ 0.08 | `[HAND]` |
| VR_DIG | ≈ 0.08 | `[HAND]` |
| VR_PA (RX: off / idle) | ≈ 0.02 | `[HAND]` standby bias |
| **Sum** | **≈ 0.45** | |

**D26 restated:** close each non-`[SCH]` row (esp. `phase1l` power, AFE
digital, LDO Iq, bandgap/POR, I/O) before treating the remainder as a
hard RX-analogue ceiling. Until then, LNA/mixer/TIA/ADC sizing uses the
**provisional ≈ 9.9 mA VHF / ≈ 10.8 mA UHF** as a planning cap only, and
must not raise D7.

Illustrative RX-analogue split vs provisional remainder `[HAND]`:

| Block | Current | Comment |
|---|---:|---|
| LNA (+ bias) | 4–5 mA | D30 |
| Passive mixer + LO drivers | 2–3 mA | D25 / D28 |
| TIA + AAF (I and Q) | 1.5–2.5 mA | |
| Σ-Δ ADC (I and Q) | 2–3 mA | D31 |
| **Sum** | **≈ 9.5–13.5 mA** | High end **over** provisional VHF remainder → cut ADC/TIA/LNA, not LO |

### 2.2 Die area (D27)

| Item | Value | Tag |
|---|---|---|
| Die target | 2.6 × 2.6 mm = 6.76 mm² | decisions |
| Phase 2 margin (pre P3.0b rows) | **≈ 9.7 %** | Phase 2 accepted |
| Compaction | **only if** margin **< 9.5 %** after a die re-total | D27 amended |
| **RX area target (D27)** | **≤ 0.90 mm²** | already in `p27-floorplan.md` §8 `[HAND]` |

**D27 restated:** keep RX ≤ **0.90 mm²** as in the floorplan tally.
Bandgap, POR, and the LDOs other than VR_LO now have §8 rows (P3.0b).
At **RX placement:** re-total the die; **compact only if** the margin is
**< 9.5 %** (not automatic compaction solely because RX is placed).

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
threatens the D27 ≤ 0.90 mm² RX cap.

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

Chain current ≈ 13.5 mA `[HAND]` sits **above** the provisional D26 VHF
remainder (≈ 9.9 mA) — P3.1+ must cut LNA / ADC / TIA, not LO. Area
**≈ 0.83 ≤ 0.90** (D27) with slack for routing inside the RX row.

---

## 4. Decisions (D25–D31) — accepted / amended 2026-12-13

| # | Decision | Status | Text |
|---|---|---|---|
| **D25** | RX architecture | **Accepted** | LNA → passive IQ mixer (VHF 8-phase HR / UHF 4-phase 25 %) → TIA/AAF → 1-bit CT Σ-Δ @ f_ref |
| **D26** | RX current envelope | **Amended** | Whole-chip RX-mode tally vs ≤ 25 mA typ; RX analogue = remainder. **Not** 13.5 mA until the tally is closed (§2.1) |
| **D27** | RX area / die | **Amended** | RX ≤ **0.90 mm²** (floorplan §8). Bandgap / POR / other LDOs as die rows. At RX place: re-total; compact **only if** margin < 9.5 % |
| **D28** | VHF mixer placement | **Accepted** | West face of `lo_vhf_top` |
| **D29** | VHF HR3 split | **Accepted** | On-chip ≥ 40 dB untrimmed; board preselection ≥ 20 dB at 390–525 MHz → ≥ 60 dB system |
| **D30** | LNA style | **Accepted** | Inductively degenerated cascode NMOS; off-chip per-band match; 0/−6/−12/−24 dB |
| **D31** | ADC | **Accepted** | CT 1-bit Σ-Δ IQ at the reference rate |

**P3.2 note (owner):** report HR3 with the **as-built** VHF LO phase error
(including Monte Carlo), not an ideal-phase assumption.

---

## 5. Risks

1. **Provisional D26 remainder ≈ 9.9 mA VHF** — chain estimate 13.5 mA does
   not fit; close `phase1l` / AFE / LDO / I/O currents before freezing the
   envelope. Do not touch D7.
2. **ADC + TIA area** — still the largest RX share inside the 0.90 mm² cap.
3. **HR3 vs phase error** — VHF LO mean+3σ φ is thin; P3.2 uses as-built φ
   (D29 + owner note).
4. **Own-TX blocker into CT Σ-Δ** — R1 stability is a first simulation gate
   (R6/R7).
5. **Die margin after P3.0b rows** — adding bandgap / POR / other LDOs can
   push margin under 9.5 % (`p27-floorplan.md` §8); compaction then follows
   D27 at the next re-total / RX place.

---

## 6. Next steps

1. ~~Owner accepts or amends D25–D31~~ — done 2026-12-13.
2. **P3.1:** LNA schematic (D30) + NF/IIP3/corners (xschem).
3. **P3.2:** mixer + LO drivers; HR3 with as-built VHF LO φ (incl. MC).
4. P3.3: TIA/AAF + CT Σ-Δ vs R1/R7.
5. Close D26 tally rows (`phase1l` power, LDO Iq, bandgap/POR, I/O) as
   those blocks get real numbers.
6. Die re-total at first RX place (D27).

---

## 7. Found, not done (outside this memo)

- TX-chain topology (Phase 4).
- Chip-top / pad / POR / bandgap schematics (Phase 5) — area rows only here.
- `phase1l` / AFE gate-level or annotated power for D26 close-out.
- `rx_on` / `tx_on` back-end expose (prompt 06 interface item; propose only).
- Board VHF preselector / match (SDR-repeater / LinHT; not this repo).
