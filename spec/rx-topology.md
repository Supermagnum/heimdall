# RX-chain topology memo (P3.0 … / P3.8)

Status: **D25–D31 / P3.0d accepted.** **P3.3–P3.8 recorded.**
**P3.8n WIP:** LNA join 0.3464 mm², DRC/LVS/flood PASS; rf_in 4.69 ohm; post-layout NF/S11 miss. TIA/AAF DRC/LVS PASS; post-layout Id misses schematic. RX does not fit 0.90 mm². See `analog/rx/layout/p38/out/summary_p38n.txt`.
**P3.9 WIP:** baseband schematic re-plan. I+Q TIA/AAF MIM plate 0.1434 mm². AA pass. Chip NF miss. LNA board match on PEX; post-layout S11/NF miss. See `analog/rx/layout/p38/out/summary_p39.txt`.
**P3.9b WIP:** AAF R is the largest TIA/AAF noise share. Chip NF recheck miss. Post-layout LNA gain loss is drain to att_in and the attenuator. See `analog/rx/layout/p38/out/summary_p39b.txt`.
**P3.9c WIP:** passive RC fallback and low-gm TIA loads. VHF tt chip NF 3.91 passes. UHF chip NF and post-layout LNA gain still miss. See `analog/rx/layout/p38/out/summary_p39c.txt`.
**P3.9d WIP:** LNA rload and att_in paths are a few ohm. Post-layout tt/27 VHF Av 9.69, worst NF 3.03. Laid TIA I+Q is 6.5003 mm². CTSD SNDR is not finished. See `analog/rx/layout/p38/out/summary_p39d.txt`.
**P3.9e WIP:** TIA I+Q is 2.6810 mm² and one CTSD channel is 1.3409 mm². The +30% area target misses. Post-layout tt/27 VHF Av 9.74. N=8192 CTSD SNDR is at the FFT floor. See `analog/rx/layout/p38/out/summary_p39e.txt`.
**P3.9f WIP:** TIA I+Q is 1.5698 mm² and one CTSD channel is 0.8450 mm². Drawn MIM area already exceeds the core target. Post-layout tt/27 VHF Av 11.25. See `analog/rx/layout/p38/out/summary_p39f.txt`.
**P3.9g WIP:** TIA I+Q is 0.7206 mm² and one CTSD channel is 0.4972 mm². The area targets still miss. LNA PMOS load passes the NMOS headroom gate. Post-layout LNA gain is outside 1 dB of schematic. See `analog/rx/layout/p38/out/summary_p39g.txt`.
**P3.9h WIP:** LNA load, cascode and input headroom pass on the schematic. Post-layout LNA gain is outside 1 dB of schematic. TIA core post-layout current is 1.682 mA against schematic 1.795 mA. TIA I+Q is 0.7185 mm². See `analog/rx/layout/p38/out/summary_p39h.txt`.
**P3.9i WIP:** mixers are 0.2488 mm² together. TIA I+Q stays 0.7185 mm² and one CTSD channel stays 0.4972 mm². Post-layout tt/27 LNA Av is 15.55 dB VHF and 4.35 dB UHF. TIA parent post-layout current is 1.014 mA. CTSD clock-to-tap delay is 3.197 ns. See `analog/rx/layout/p38/out/summary_p39i.txt`.
**P3.9j WIP:** LNA drain servo holds the post-layout tt/27 drain at 0.831 V. Post-layout tt/27 LNA Av is 16.25 dB VHF and 4.67 dB UHF. TIA parent post-layout current is 1.424 mA. CTSD clock-to-tap delay is 1.151 ns. Post-layout 200 kHz SNDR is 65.9 dB against schematic 68.1 dB. TIA I+Q is 0.7057 mm² and one CTSD channel is 0.4288 mm². See `analog/rx/layout/p38/out/summary_p39j.txt`.
**P3.9k WIP:** no RX block fits its rectangle. TIA I+Q is 0.6932 mm² and one CTSD channel is 0.3783 mm². Die total is 7.9736 mm² against 7.84 mm². The new match gives post-layout tt/27 VHF S11 -9.18 dB and IIP3 -25.27 dBm. Schematic SNDR with k_eld 0.14 is 63.2 dB. See `analog/rx/layout/p38/out/summary_p39k.txt`.
**P3.10 WIP:** realistic RX min is 2.1477 mm². No die case meets the 5% margin floor. No VHF match passed IIP3 >= -20 dBm at all nine corners. Best nine-corner attempt 68/15/330/0.3 fails tt/85 -21.08 dBm and ss/85 -22.69 dBm. Post-layout CTSD clock-to-tap is 1.316 ns and 200 kHz SNDR is 63.5 dB. See `analog/rx/sch/out/summary_p310.txt`.
**P3.11 WIP:** k_eld is 0 and R_ELD is removed. rx_ctsd stays 0.3783 mm² and unique LVS passes. Phase 2 realistic minimum is 2.7557 mm². TX scaled from the RX layout-to-hand ratios is 2.0087 mm². With that TX estimate, no die case meets the 5% floor. See `analog/rx/sch/out/summary_p311.txt`.
**P3.12 WIP:** packed rx_ctsd is 0.5105 mm², 6.86 times drawn content. Unique LVS passes. Post-layout SNDR is 64.3 dB against 65.9 dB. See `analog/rx/sch/out/summary_p312.txt`.
**P3.12b WIP:** rebuilt rx_ctsd is 0.3345 mm². The OTA leaf is 23.83 times drawn content. Unique LVS passes. Post-layout SNDR is 71.7 dB against 65.9 dB. See `analog/rx/sch/out/summary_p312b.txt`.
**P3.8** CTSD loop debug + LNA leaf start — see `summary_p38_ctsd_lna.txt`.
**P3.7b** (`summary_p37b_uhf_cmp.txt`): UHF Rload/W sweep — η up with Rload
but Av_LNA down; g_mix stays ~6.4 dB; keep Rload=280 (NF ≤3.92 PASS).
StrongARM KA still MISS (ideal vcvs). TIA step/Id open. DR 101 [MODEL].
**P3.4 decisions (owner 2026-12-16):**
- **CT Σ-Δ:** CIFB 3rd order, 1-bit, **RZ DAC**, fs = 32/36 MHz
  (transistor leaf: `rx_ctsd`, R1/R2/R3 from a·fs·C).
- **PGA:** switched-Rf/Cf TIA (not divider); steps 0/−6/−12/−24 dB.
- **HR3 budget (signed-off):** worst corner **24.9 dB** (ss/−40)
  [SCH]. MC 200 next to it: min **30.1** / median **31.8** dB
  (`summary_p34_mixer_mc.txt`).
VHF mixer = shared-RF Weldon, no LO driver. Board carries ≥60 dB
total HR (D29 amended).
Numbers `[HAND]` unless marked. Inputs:
`spec/rf-frontend.md` §3–7, `spec/derived-limits.md` §7–8,
`spec/phase2-plan.md` §2.4, `spec/lo-divider-topology.md` §1 / §9,
`spec/p27-floorplan.md` §8, Phase 2 gate
`reports/phase2-review/p27-result-review.md`;
`analog/lo/sch/out/summary_p30c_fixed_currents.txt`,
`summary_p30d_*.txt`.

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
| RX current (whole chip) | **≤ 34 mA** typ | §6; P3.0d (was 25 `[PROP]`) |
| Supply | RX on **VR_ANA2** (D21); LO stays on VR_ANA1 / VR_LO | D21 |
| LO interfaces | UHF: 4× 25 % duty I/Q; VHF: 8× 45° phases (HR) as built | D4, D13; P2.7.4 |

---

## 2. Budgets left after Phase 2

### 2.1 Whole-chip RX-mode current tally (D26) — P3.0d accepted

Whole-chip RX limit **≤ 34 mA** typ (P3.0d; was 25 `[PROP]` in
`rf-frontend.md` §6). **D26:** RX analogue **≤ 13.5 mA**. **D7** is
LO + VCO + PLL **analogue only** (VR_ANA1 / VR_LO); `pll_dig_slow` sits
in the digital (VR_DIG) row. **No LO current may be borrowed.** Detail:
`summary_p30d_vcd_power.txt`, `summary_p30d_block_gating.txt`.

| Share (RX mode, typ) | VHF (mA) | UHF (mA) | Tag | Note |
|---|---:|---:|---|---|
| Whole-chip RX limit | **34.0** | **34.0** | `[PROP]` | P3.0d |
| LO + VCO + PLL analogue (**D7**) | **≈ 11.2** | **≈ 10.3** | `[SCH]` | P3.0d basis; was 11.31 / 10.41 with dig HAND |
| Digital back end (`phase1l`) | **6.196** | **6.196** | `[TOOL]` | RX VCD; SRAM **0.094** |
| AFE digital (`pll_dig_slow`) | **1.564** | **1.564** | `[TOOL]` | locked VCD; **VR_DIG** |
| LDO quiescents (5 rails) | **0.23** | **0.23** | `[SCH]`+`[HAND]` | §2.1.1 |
| Bandgap / refs / POR | **0.15** | **0.15** | `[HAND]` | Phase 5 |
| I / O | **0.30** | **0.30** | `[HAND]` | pads TBD |
| **Fixed sum** | **≈ 19.6** | **≈ 18.7** | | ≈ **19.7** headline |
| **RX analogue (D26)** | **≤ 13.5** | **≤ 13.5** | `[HAND]` | chain estimate |
| Reserve | **≈ 0.8** | | | 34 − 19.7 − 13.5 |

PLL analogue ≈ **0.9 mA** ≤ 1.8 mA [SCH]; D7 VHF ≈ 11.2 ≤ 11.5. Chip NF
≤ 4 dB unchanged. Board: LinHT supply to the chip footprint must deliver
34 mA RX (SDR-repeater).

#### 2.1.1 LDO Iq [SCH]

| Rail | I_q (µA) | Tag |
|---|---:|---|
| VR_ANA1 | **41.2** | `[SCH]` light-load OP, D21 core |
| VR_LO | **61.9** | `[SCH]` accepted params |
| VR_ANA2 / VR_DIG / VR_PA (each) | ≈ **41** | `[HAND]` same class |
| **Sum** | **≈ 227 µA** | |

#### 2.1.2 D26 closed (P3.0d)

Proposed chain ≈ **13.5 mA** fits under **≤ 34 mA** with the measured
fixed share. Digital gating (≈ 0.2–0.5 mA) is **deferred** to the next
digital revision.

#### 2.1.3 Per-block + gating (P3.0d) — deferred

See `summary_p30d_block_gating.txt`. Headline [TOOL]:

| Group | Block | I (mA) | Note |
|---|---|---:|---|
| dig_slow VCD-aligned | mmd_cnt | 0.375 | must run |
| dig_slow | sdm | 0.407 | must run |
| dig_slow | bandcal_sar | 0.139 | idle in RX — gate later |
| dig_slow | lockdet | 0.028 | small |
| dig_slow | clock tree | 0.617 | 39 % of dig_slow |
| phase1l | SRAM | 0.094 | liberty + VCD |
| phase1l | clock tree | 1.60 | 26 % of phase1l |
| phase1l leaf | tx_chain | 1.016 | gated in RX VCD via BLOCK_PD[4] |
| phase1l leaf | decim_iq | 0.162 | active |

Deferred gates: idle bandcal / `clk_cal`, lockdet after lock, SPI in
steady RX (≈ 0.2–0.5 mA [HAND]).

### 2.2 Die area (D27)

| Item | Value | Tag |
|---|---|---|
| Die target | 2.6 × 2.6 mm = 6.76 mm² | decisions |
| Phase 2 margin (pre P3.0b rows) | **≈ 9.7 %** | Phase 2 accepted |
| Compaction / die change | **mandatory if** margin **< 5 %** after a re-total | RX budgets P3.0b (replaces 9.5 %) |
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

**P3.4b / P3.4c [SCH/HAND/MODEL]:** 68 nH on-chip peaking **rejected**
(die margin ≈ −0.5 %). LNA stays **R=280 Ω** resistive; VHF board match
retuned ≥ 9 % PASS (`summary_p34c_peak_ind.txt`).

**P3.4d [SCH+HAND+MODEL]** (`summary_p34d_nf_aa.txt`): no peaking coil.
LNA UHF Av **9.89** / NF **1.99**; TIA W=80u/40u ng=8, Rf0=**4 kΩ**,
Cf fp≈**1.5 MHz**; AAF shrunk to **2×2 kΩ/99.5 pF**; AA+STF **67/138** dB
PASS; NF_rest_core **7.70** dB; Friis VHF **1.55** / UHF **3.19** tt PASS;
worst UHF **4.52** (ss/85) MISS by 0.52 dB. Series R–L ≤25 nH adds only
≈0.6 dB UHF Av — not enough for that corner. R1 headroom PASS; RX
analogue ≈ **10.5** mA ≤ 13.5; die margin ≈ **7.7 %** (no coil).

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

**P3.4d / P3.6b path [SCH+MODEL]**: pseudo-diff **3-stage Miller inverter
TIA** (P3.6b; was single inverter) W=80/40 ng=8, Rf banks 4k/2k/1k/380, Cf
for fp≈1.5 MHz; A0≈1e4 / Zin≈0.3 Ω @ 200 kHz [SCH]. + **2-pole** passive AAF
at **2 kΩ / 99.5 pF**. DC-couple mixer→TIA (mixer RF @ Vcm; LNA cout AC).
10 nF TIA AC-couple rejected (P3.6). Main AA in TIA Cf; STF [MODEL] fills AA.
PGA ±1.5 PASS. FD-cascode VG set aside.

| Option | Idea | AA / noise `[HAND]` | I (mA) | Area (mm²) | Note |
|---|---|---|---:|---:|---|
| **A (proposed)** | Inverter or OTA-RC TIA + 2nd/3rd-order AAF; IQ pair; PGA steps (≥ 24 dB of the ≥ 48 dB total with LNA) | AA ≥ 40 dB @ 8/9 MHz with ADC STF | 2–3 | 0.12–0.18 | Complex BB filter area is the risk |
| B | Passive RC only into CT Σ-Δ | Smaller; ADC must do more AA | 0.5–1 | 0.05 | Needs stronger ADC STF |

**Proposal: A** as baseline; trim order in the first schematic study if area
threatens the D27 ≤ 0.90 mm² RX cap.

### 3.4 ADC front end

**P3.4 accepted [MODEL+owner]:** **A** — CIFB-3, 1-bit, RZ DAC,
fs=f_ref (32/36 MHz). Behavioral: `summary_p34_ctsd_arch.txt`.
**P3.5 / P3.7 leaf [SCH+MODEL]:** `rx_ctsd.sch` / `netlists/rx_ctsd.inc` —
fs=36 MHz, **Ci≈14.5 pF**, R1/R2/R3=**48/12.8/4.8 kΩ** (thermal DR ≥101);
FD-cascode OTAs; RZ DAC; **ideal vcvs** comparator (`CTSD_CMP=mos` StrongARM
tried P3.7 — stuck; code kept). Noise KA PASS [MODEL]. Integrator MIM
≈0.12 mm² I+Q; RX ≈0.93 mm² (D27 accepted). Long transistor SNDR / jitter /
corners = Found, not done.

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

Chain current ≈ **13.5 mA** `[HAND]` is the **D26** envelope under the
P3.0d ≤ 34 mA whole-chip limit. Area **≈ 0.83 ≤ 0.90** (D27).

---

## 4. Decisions (D25–D31) — accepted / amended 2026-12-13

| # | Decision | Status | Text |
|---|---|---|---|
| **D25** | RX architecture | **Accepted** | LNA → passive IQ mixer (VHF 8-phase HR / UHF 4-phase 25 %) → TIA/AAF → 1-bit CT Σ-Δ @ f_ref |
| **D26** | RX current envelope | **Accepted (P3.0d)** | RX analogue **≤ 13.5 mA**; whole-chip RX **≤ 34 mA** typ |
| **D27** | RX area / die | **Amended** | RX ≤ **0.90 mm²**. Bandgap / POR / other LDOs as die rows. Working margin ≈ 7.7 %; re-total as estimates become real; compact / die change **mandatory below 5 %** |
| **D28** | VHF mixer placement | **Accepted** | West face of `lo_vhf_top` |
| **D29** | VHF HR3 split | **Amended (P3.4)** | On-chip HR3 **budget = 24.9 dB** (worst SCH corner ss/−40); MC200 min 30.1 / med 31.8 beside it. Board carries ≥ 60 dB system HR |
| **D30** | LNA style | **Accepted** | Inductively degenerated cascode NMOS; off-chip per-band match; 0/−6/−12/−24 dB |
| **D31** | ADC | **Accepted** | CT 1-bit Σ-Δ IQ at the reference rate |

**P3.2 note (owner):** report HR3 with the **as-built** VHF LO phase error
(including Monte Carlo), not an ideal-phase assumption.

---

## 5. Risks

1. **LinHT / board supply** must deliver ≤ 34 mA RX at the chip footprint
   (P3.0d board check; SDR-repeater).
2. **HR3 vs phase error** — P3.2 uses as-built VHF LO φ (incl. MC).
3. **Own-TX blocker into CT Σ-Δ** — R1 / R6 / R7.
4. **Die working margin ≈ 7.7 %** — hard floor **5 %** (P3.0b).

---

## 6. Next steps

1. ~~D25–D31 / P3.0–P3.2 / coverage rule~~.
2. ~~P3.2b BB-R HR for 50 % LO~~ — `summary_p32b_hr3.txt`.
3. ~~P3.2c … P3.4d NF/AA split~~ (`summary_p34d_nf_aa.txt`): AAF shrunk,
   TIA Cf+STF AA PASS, UHF tt NF PASS, worst corner **4.52** open pending
   chain NF.
4. ~~P3.5–P3.7b~~ recorded. **P3.7c** (`summary_p37c_cmp_tia.txt`):
   TIA step/Id bench fixed (vsup:flow(br), AAF-loaded DUT); Id worst
   7.14 mA MISS vs ≤3 mA. Comparator = PMOS preamp + `sg13g2_dfrbp_1`
   KA PASS all corners; loop toggles PASS; DR 101 [MODEL]; transistor
   SNDR proxy still weak.
5. ~~P3.7d TIA starved bias~~ Id ≤1.35 mA PASS; OS≲10% only at some
   corners (ss/cold MISS). CTSD DR ≈101 [MODEL+NI]. Next: clear TIA OS
   at ss/−40 (or accept); long SCH DR; R1 blocker + DAC jitter; UHF NF.

6. MISO pad OE = !NSS — Phase 5 chip top (`analog-digital-interface.md` §7).
7. Digital gating deferred to the next digital revision.

---

## 7. Found, not done (outside this memo)

- Digital gates (bandcal / SPI / lockdet) — next digital revision.
- TX-chain topology (Phase 4); chip-top / POR / bandgap (Phase 5).
- `rx_on` / `tx_on` back-end expose (prompt 06; propose only).
- Board VHF preselector + 34 mA RX supply check (SDR-repeater / LinHT).

### P3.7c comparator (2026-12-16)
- Leaf: PMOS-input preamp + `sg13g2_dfrbp_1` stdcell DFF latch (CTSD_CMP=dff). Integrator CM ≈ 0.44 V.
- StrongARM (P3.7/P3.7b) abandoned after standalone KA toggles=0.
- Ideal vcvs remains fallback until dff KA+loop gates pass.

### P3.7d TIA bias (2026-12-16)
- `TIA_TOPO=starved`: replica-biased current-starved 3-stage Miller (Ibias=200 µA, Cm=8 pF, fp=0.6 MHz).
- Id ≤1.35 mA corners vs ≤3 mA; OS ≈6 % tt; A0≳1.6×10³, Zin≲3 Ω.
- CTSD DR via behavioral model + extracted OTA/cmp NI; short SCH validates loop activity only.

### P3.7e — two-stage TIA attempt; CTSD OTA/DAC noise
- Literal 2 starved inverters + crossed Rf: CM latch [SCH]; interim starved3 ng=6/1/1 (stage-1 noise current).
- CTSD behavioral DR with OTA+DAC noise; Vfs_peak≈1.000 V → DR≈102.9 dB [MODEL].

### P3.7f — FD Miller TIA; CTSD INT1 OTA noise
- FD 2-stage Miller PMOS-in + telescopic S1 + PMOS-CS2 crossed (direct Rf NFB); CMFB both stages; Vin CM≈0.44 V; OS/Id PASS all PGA×corners; ss/hot A0/Zin PASS* [SCH].
- CTSD OTA ng=8/16/4 Win=60u Rbias=8k: vn≈14.6 nV/√Hz; Vfs≈0.79 V (TIA swing) → model DR≈102.2 dB (INT1×1.5); I+Q≈2.75 mA [SCH+MODEL].

### P3.7g — CTSD validation; HR3 with FD Miller TIA
- INT1 noise mult≈4.95 (SCH: (n_R1+OTA − n_R1)/ (vn² BW) = 4.95 @ 100 kHz).
- Model DR≈100.5 dB @ Vfs=0.79 V; long SCH floor/SNDR recorded [SCH+MODEL].
- On-chip VHF HR3 budget with FD Miller TIA≈nan dB [SCH] (was 24.9 dB with VCVS).

### P3.8 — CTSD loop debug; LNA leaf layout start
- Bench KA (ideal DT → same FFT): PASS [MODEL]. Use N≥32768 for k_bw≥6.
- Complementary RZ DAC gates locked in `build_ctsd.py` (bit=0 path). Not sole
  root cause: short SNDR ideal-cmp N=32768 — NRZ 40.6 / RZ 27.3 / gated 25.5 dB
  vs model ~100 dB [SCH]. Long record held.
- LNA leaf GDS 0.1477 mm² [GDS]; DRC M1.b/M2.b FAIL; LVS FAIL (routing);
  PEX/post-layout RF not run. Detail: `summary_p38_ctsd_lna.txt`.

### P3.8m — LNA supply / input-loop R; mixer layout start
- Joined LNA 0.2874 mm² [GDS]. DRC non-density, Cont..TM2 flood, KLayout LVS, and netgen unique PASS [TOOL].
- vr_ana2 pin to rload 5.96 ohm, drop 18 mV; Cex plate to source mesh 3.02 ohm; rf_in pin to MIM 66.0 ohm; vcas pin to cascode gate 92.5 ohm; gate net not meshed, 22/31 nets [PEX-RC/TOOL].
- Post-layout tt/27 [PEX-RC]: VHF Av −0.25, worst S11 −3.17, worst NF 8.38, IIP3 −9.0; UHF Av −6.61, worst S11 −14.84, worst NF 12.43, IIP3 −7.9. NF and VHF S11 miss.
- Switch leaf and VHF/UHF mixers DRC non-density and unique LVS PASS [TOOL]. VHF 0.2295 mm², UHF 0.1110 mm² [GDS]. TIA omitted.
- VHF post-layout HR3 26.9 dB, HR5 31.0 dB, conversion gain 7.1 dB [PEX-RC]. Mixers not placed. Die stays 6.2367 mm². Detail: `summary_p38m.txt`.

### P3.8n — LNA input loop; TIA / AAF layout
- Joined LNA 0.3464 mm² [GDS]. DRC non-density, Cont..TM2 flood, KLayout LVS, and netgen unique PASS [TOOL].
- rf_in pin to MIM 4.69 ohm; vcas pin to cascode gate 10.90 ohm; gate .ext node 0.281 ohm, mesh not written, 22/32 nets [PEX-RC/TOOL]. Both route gates miss 2 ohm.
- Post-layout [PEX-RC]: tt/27 VHF Av 0.26, worst S11 −1.60, worst NF 7.87; UHF Av −4.33, worst S11 −4.80, worst NF 10.41. ss/85 NF worse. NF and S11 miss.
- TIA/AAF capacitor total I+Q 4338.2 pF; MIM plate 2.892 mm²; drawn cap leaves 3.350 mm² [HAND/GDS]. MOS AAF HD3 −80.0 dB vs ideal −86.9 dB [SCH]. Layout stays MIM.
- Laid RX before TIA 0.6869 mm² [GDS]. RX row 0.90 mm². RX does not fit.
- rx_tia_core 5.1138, rx_aaf 0.6305, rx_tia_aaf 6.3870, rx_tia_aaf_iq 22.1314 mm² [GDS]. DRC non-density and unique LVS PASS [TOOL].
- Post-layout TIA Id 1.145 mA tt/27 and 0.795 mA ss/85 vs schematic 1.815 and 1.121 [PEX-RC/SCH]. Zt at 10 kHz stays near 4.2 kohm. Detail: `summary_p38n.txt`.

### P3.9 — baseband re-plan; LNA board match on PEX
- Cf held at the Rf0 value. Rf 10 / 5 / 2.5 / 0.631 kΩ. AAF two poles, 16 kΩ, 1.0 MHz. Gain share stays in the baseband [SCH].
- I+Q TIA/AAF capacitors 215.14 pF; MIM plate 0.1434 mm² vs 0.15 mm² PASS [HAND]. AA PASS at every PGA. Baseband steps 0 / −6.01 / −12.03 / −24.11 dB [SCH].
- One-channel Id tt/27 1.814 mA, ff/27 2.803 mA [SCH]. Chip NF tt/27 4.16 dB VHF / 9.73 dB UHF, miss vs ≤ 4 dB [SCH+HAND]. R1 headroom 5.0 / 6.0 dB PASS [HAND+SCH].
- Gate poly in the R extract. rf_in to MIM 4.69 Ω; input-gate fingers 140.83 Ω; cascode-gate fingers 145.52 Ω [PEX-RC].
- Board match on the PEX Zin, Q 35 / 40. tt/27 VHF Av 4.11, worst S11 −4.99, worst NF 5.14, IIP3 −7.2; UHF Av −3.22, worst S11 −9.76, worst NF 9.39, IIP3 −8.7 [PEX-RC]. S11 and NF miss.
- LNA area stays 0.3464 mm². Die total stays 6.2367 mm². Detail: `summary_p39.txt`.

### P3.9b — noise breakdown; LNA post-layout gain
- TIA/AAF 100 kHz shares, tt/27: AAF R 39.3 %, input pair 27.0 %, NMOS load 21.5 %, Rf 11.9 % [SCH]. VHF mixer switches 7.2 %. UHF mixer pnoise did not convert.
- Legal AAF 14230 ohm / 0.1500 mm² leaves chip NF tt/27 4.54 / 9.34. Netlist unchanged. Recheck chip NF tt/27 4.65 / 9.50, ss/85 6.50 / 11.49, miss [SCH+HAND]. AA, steps, current, and plate area still pass.
- PEX drain hub to Cout plus 89.2 ohm; att_in to Cout minus 126.1 ohm; gate fingers 140.8 ohm [PEX-RC]. Stage probe: loss is drain to att_in and the attenuator.
- Post-layout tt/27 VHF Av 4.61, worst S11 −5.13, worst NF 4.92; UHF Av −2.87, worst S11 −10.24, worst NF 9.13 [PEX-RC]. Not within 1 dB of schematic. IIP3 passes.
- RX sum 0.9463 mm². Die total 6.2899 mm², margin 7.0 % [HAND]. Detail: `summary_p39b.txt`.

### P3.9c — TIA passive RC and LNA output path
- Two-pole AAF removed. Signed pole is one passive differential RC, 24 kΩ / 16 pF. TIA NMOS loads L 2.0 µm, ng 16. A second-order feedback netlist was not signed.
- AA PASS every PGA at tt/27 and ss/85. Steps 0 / −6.01 / −12.04 / −24.12 dB. Id tt/27 1.795 mA. I+Q MIM plate 0.1117 mm² [SCH+HAND].
- Noise at 100 kHz, tt/27: passive RC R 41.2 %, input pair 38.0 %, Rf 16.8 %, NMOS load 3.7 % [SCH]. Chip NF tt/27 3.91 / 8.27, ss/85 5.61 / 10.28 [SCH+HAND]. VHF tt passes 4 dB.
- Cout moved next to the drain side and the attenuator. Drain hub to Cout plus 1.847 Ω; att_in to Cout minus 20.691 Ω [PEX-RC]. Join 0.3376 mm². DRC, unique LVS, and flood PASS.
- Post-layout tt/27 VHF Av 6.64, worst S11 −5.13, worst NF 3.88; UHF Av −0.44, worst S11 −10.35, worst NF 7.06 [PEX-RC]. Not within 1 dB of schematic. IIP3 passes.
- RX sum 0.9058 mm². Die total 6.2433 mm², margin 7.6 % [HAND]. Detail: `summary_p39c.txt`.

### P3.9d — LNA losses and baseband / CT Sigma-Delta layout
- Drain hub to rload 3.852 Ω. att pin to core att_in 4.178 Ω. Cascode hooks 24.128 Ω. Cascode south Via1 20/20 [PEX-RC/GDS]. Join 0.3411 mm². DRC, unique LVS, and flood PASS.
- Post-layout tt/27 VHF Av 9.69, worst S11 −5.54, worst NF 3.03; UHF Av 2.30, worst S11 −11.80, worst NF 5.19 [PEX-RC]. Not within 1 dB of schematic. IIP3 passes.
- TIA/RC I+Q and one CTSD channel laid. DRC and unique LVS PASS. TIA I+Q 6.5003 mm². CTSD 2.8027 mm² [GDS]. TIA post-layout Id tt/27 1.197 mA against schematic 1.795 mA [PEX-RC/SCH]. CTSD SNDR not finished.
- Laid RX sum with one CTSD channel 9.9846 mm². Detail: `summary_p39d.txt`.

### P3.9e — layout area audit and LNA input stage
- P3.9d core leaf gaps were 56 um and row gaps 128.80 um. The generator now sizes gaps from the route columns. Core 0.8140 mm², TIA I+Q 2.6810 mm², one CTSD channel 1.3409 mm² [GDS]. DRC and unique LVS PASS. The +30% area target misses.
- TIA post-layout Zt at 100 kHz stays within 1 dB of the schematic. Id tt/27 1.344 mA against schematic 1.795 mA [PEX-RC/SCH]. CTSD N=8192 tt/27 current 1.322 mA. SNDR 354.6 dB is the short-record FFT floor [PEX-RC].
- Laid RX sum with both CTSD channels 6.0448 mm². Die total 12.1532 mm², margin -79.8% [HAND].
- Input gate contacts are connected. Gate mesh 16.12 ohm. VHF gate-to-cascode gain is 2.19 dB short of the schematic on the same match [PEX-RC/SCH]. Attenuator 0 dB metal 53.78 ohm with the switches shorted.
- Post-layout tt/27 VHF Av 9.74, worst S11 -5.55, worst NF 3.02; UHF Av 2.34, worst S11 -11.81, worst NF 5.15 [PEX-RC]. Not within 1 dB of schematic. IIP3 passes. Detail: `summary_p39e.txt`.

### P3.9f — baseband compaction and LNA device operating point
- Core 0.5361 mm², TIA I+Q 1.5698 mm², one CTSD channel 0.8450 mm² [GDS]. DRC and unique LVS PASS. Drawn content misses the TIA targets because the MIM plates are already larger. Die margin with both CTSD channels is -44.0% [HAND].
- TIA post-layout Id tt/27 1.237 mA against schematic 1.795 mA [PEX-RC/SCH]. Schematic CTSD SNDR over 200 kHz at N=8192 is 70.9 dB [SCH]. PEX SNDR was not finished.
- Cascode mesh 4.12 ohm. Gate mesh 12.64 ohm. Input fingers remain in triode, mean Vds 0.187 V against schematic 0.223 V [PEX-RC/SCH].
- Post-layout tt/27 VHF Av 11.25, worst S11 -6.13, worst NF 2.73; UHF Av 3.48, worst S11 -13.41, worst NF 4.52 [PEX-RC]. Not within 1 dB of schematic. IIP3 passes. Detail: `summary_p39f.txt`.

### P3.9g — over-the-cell compaction and LNA PMOS load
- Core 0.2107 mm², TIA I+Q 0.7206 mm², one CTSD channel 0.4972 mm² [GDS]. DRC and unique LVS PASS. Drawn content times 1.3 is 0.0695 / 0.1756 / 0.0946 mm². The prompt targets still miss. VHF mixer 0.1949 mm² after a 70 um row slide. Die margin with both CTSD channels is -18.36% [HAND].
- rref drawn leaf matches schematic 1.875 kOhm. TIA post-layout Id tt/27 0.924 mA against schematic 1.795 mA [PEX-RC/SCH]. Schematic CTSD SNDR over 200 kHz at N=8192 is 70.9 dB [SCH]. PEX SNDR was not finished.
- LNA PMOS load 400u / 40, replica 80u / 8, vcas 1.05. Input and cascode Vds margins pass at tt/ss/ff and -40/27/85 [SCH]. Core Id stays at or below 4.5 mA. The load stays in triode. Schematic tt/27 VHF Av 9.24, worst S11 -5.91; UHF Av 1.18. VHF S11 misses -10 dB.
- LNA core and join DRC, unique LVS and Cont-to-TM2 flood PASS. Join 0.4136 mm². Post-layout tt/27 VHF Av 13.64, worst NF 3.14; UHF Av 4.37, worst NF 6.59 [PEX-RC]. Not within 1 dB of schematic. Magic extract covered 24 of 36 nets. Detail: `summary_p39g.txt`.

### P3.9h — LNA load saturation, TIA bias, compaction
- Schematic load 1100u / 110, replica 112u / 11, vcas 1.00. Input, cascode and load Vds margins pass at tt/ss/ff and -40/27/85 [SCH]. Maximum supply current is ff/85 4.160 mA. Schematic tt/27 VHF Av 19.67, chip NF 2.60, IIP3 -18.66 dBm; UHF Av 10.29, chip NF 5.44. UHF chip NF misses 4 dB. VHF IIP3 passes -20 dBm at every corner.
- Join 0.4391 mm². The side-by-side floor at the core height is 0.273 mm² [HAND]. DRC, unique LVS and Cont-to-TM2 flood PASS. Post-layout tt/27 VHF Av 15.29, UHF Av 3.65 [PEX-RC]. Not within 1 dB of schematic.
- TIA current drop is supply resistance on the rref feed and ground bounce at the mirror sources. rref matches 1.875 kOhm. Core post-layout Id tt/27 1.682 mA, ss/85 1.081 mA [PEX-RC]. Parent Magic extract crashed, so parent gain was not measured.
- TIA I+Q 0.7185 mm², one CTSD channel 0.4972 mm², mixers 0.3059 mm² together [GDS]. Mixer, CTSD and LNA compaction were not applied. Die margin with both CTSD channels is -18.76% [HAND]. CTSD PEX SNDR over 200 kHz is 58.5 dB against schematic 70.9 dB. Detail: `summary_p39h.txt`.
