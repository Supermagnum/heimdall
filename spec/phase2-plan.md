# Phase 2 plan — LO and synthesizer

Status: **Phase 2 accepted 2026-12-13.** **D25–D31** / **P3.0d** /
**P3.3f** / **D29** / **P3.4–P3.8c** recorded. **P3.8c [MODEL+SCH+GDS+TOOL]:**
CTSD gap root cause = wrong R_fb2/R_fb3 (6.67×/2.5×) + continuous ideal cmp;
fixed `_r_of(A·C)` + DFF; mid-period bit KA PASS; LNA unique-X M2 route partial
(clusters remain), DRC M1.b/M2.b + LVS still open, area 0.1869 mm².
**P3.8n WIP (2026-12-19):** LNA join 0.3464 mm², DRC + unique LVS + flood PASS;
rf_in 4.69 ohm, vcas to cascode gate 10.90 ohm, gate mesh absent; post-layout
NF/S11 miss. TIA/AAF parents DRC + unique LVS PASS; post-layout Id 1.145 mA
tt/27 vs schematic 1.815 mA. I+Q MIM plates 2.892 mm²; RX does not fit 0.90 mm².
**P3.9 WIP (2026-12-19):** baseband schematic re-plan. Cf held, Rf0 10 kΩ,
AAF 2×16 kΩ / 1.0 MHz. I+Q TIA/AAF MIM plate 0.1434 mm². AA and the 24 dB
baseband share pass. Chip NF tt/27 4.16 VHF / 9.73 UHF, miss. LNA PEX includes
gate poly. Board match re-optimized on that Zin. Post-layout tt/27 VHF Av 4.11,
worst S11 −4.99, worst NF 5.14; UHF Av −3.22, worst S11 −9.76, worst NF 9.39.
IIP3 passes. Die total stays 6.2367 mm².
**P3.9b WIP (2026-12-19):** TIA/AAF noise at 100 kHz is AAF R 39.3 %,
input pair 27.0 %, NMOS load 21.5 %, Rf 11.9 % [SCH]. Legal AAF and
current trials do not close chip NF. Recheck chip NF tt/27 4.65 VHF /
9.50 UHF, miss. LNA loss is drain to att_in and the attenuator. Post-layout
tt/27 VHF Av 4.61, worst NF 4.92; UHF Av −2.87, worst NF 9.13 [PEX-RC].
Gain and NF are not within 1 dB of schematic. RX sum with plates 0.9463 mm².
Die total 6.2899 mm², margin 7.0 % [HAND].
**P3.9c WIP (2026-12-19):** two-pole AAF removed. Signed AA pole is one
passive RC, 24 kΩ / 16 pF differential, with TIA loads L 2.0 µm ng 16.
Chip NF tt/27 3.91 VHF / 8.27 UHF; ss/85 5.61 / 10.28 [SCH+HAND]. VHF tt
passes 4 dB. AA passes every PGA at tt/27 and ss/85. LNA join 0.3376 mm².
Drain hub to Cout plus 1.85 Ω; att_in to Cout minus 20.69 Ω [PEX-RC].
Post-layout tt/27 VHF Av 6.64, worst NF 3.88; UHF Av −0.44, worst NF 7.06.
Gain and NF are not within 1 dB of schematic. Die total 6.2433 mm², margin
7.6 % [HAND]. Detail: `analog/rx/layout/p38/out/summary_p39c.txt`.
**P3.9d WIP (2026-12-19):** rload path 3.85 Ω and att_in pin 4.18 Ω.
Cascode south Via1 20/20. Join 0.3411 mm². Post-layout tt/27 VHF Av 9.69,
worst NF 3.03; UHF Av 2.30, worst NF 5.19 [PEX-RC]. Gain and NF are not
within 1 dB of schematic. Laid TIA I+Q 6.5003 mm² and one CTSD channel
2.8027 mm². TIA post-layout Id tt/27 1.197 mA. CTSD SNDR not finished.
Detail: `analog/rx/layout/p38/out/summary_p39d.txt`.
**P3.9e WIP (2026-12-19):** TIA I+Q 2.6810 mm² and one CTSD channel
1.3409 mm². DRC and unique LVS PASS. The +30% area target misses.
Laid RX with both CTSD channels 6.0448 mm². Die margin -79.8% [HAND].
TIA post-layout Id tt/27 1.344 mA. CTSD N=8192 SNDR is at the FFT floor.
Input gate contacts are connected. Gate-to-cascode gain is 2.19 dB short.
Post-layout tt/27 VHF Av 9.74, worst NF 3.02; UHF Av 2.34, worst NF 5.15
[PEX-RC]. Gain is not within 1 dB of schematic.
Detail: `analog/rx/layout/p38/out/summary_p39e.txt`.
**P3.9f WIP (2026-12-20):** TIA I+Q 1.5698 mm² and one CTSD channel
0.8450 mm². Drawn MIM area already exceeds the core target. Die margin
-44.0% with both CTSD channels [HAND]. Gate mesh 12.64 ohm. Cascode mesh
4.12 ohm. Post-layout tt/27 VHF Av 11.25, worst NF 2.73; UHF Av 3.48,
worst NF 4.52 [PEX-RC]. Gain is not within 1 dB of schematic. CTSD
schematic SNDR over 200 kHz at N=8192 is 70.9 dB [SCH]. PEX SNDR was not
finished. Detail: `analog/rx/layout/p38/out/summary_p39f.txt`.
**P3.9g WIP (2026-12-20):** TIA I+Q 0.7206 mm² and one CTSD channel
0.4972 mm². The area targets still miss. Die margin -18.36% with both
CTSD channels [HAND]. TIA post-layout Id tt/27 0.924 mA [PEX-RC]. LNA
PMOS load passes the NMOS headroom gate. Schematic tt/27 VHF Av 9.24,
UHF Av 1.18 [SCH]. Post-layout tt/27 VHF Av 13.64, UHF Av 4.37 [PEX-RC].
Gain is not within 1 dB of schematic. CTSD PEX SNDR was not finished.
Detail: `analog/rx/layout/p38/out/summary_p39g.txt`.
**P3.9h WIP (2026-12-20):** LNA PMOS load headroom passes on the schematic.
Schematic tt/27 VHF Av 19.67, UHF Av 10.29 [SCH]. Post-layout tt/27 VHF Av
15.29, UHF Av 3.65 [PEX-RC]. Gain is not within 1 dB of schematic. TIA
core post-layout Id tt/27 1.682 mA against schematic 1.795 mA. TIA I+Q
0.7185 mm². Die margin -18.76% with both CTSD channels [HAND]. CTSD PEX
SNDR over 200 kHz is 58.5 dB against schematic 70.9 dB. Detail:
`analog/rx/layout/p38/out/summary_p39h.txt`.
**P3.9i WIP (2026-12-20):** mixers 0.2488 mm² together. TIA I+Q
0.7185 mm² and one CTSD channel 0.4972 mm² were not rebuilt. Die margin
-17.79% with both CTSD channels [HAND]. Post-layout tt/27 LNA Av 15.55 VHF
and 4.35 UHF [PEX-RC]. Gain is not within 1 dB of schematic. TIA parent
post-layout Id tt/27 1.014 mA [PEX-RC]. CTSD clock-to-tap delay is 3.197 ns
against schematic 0.297 ns. Current-layout SNDR was not measured. Detail:
`analog/rx/layout/p38/out/summary_p39i.txt`.
**P3.9j WIP (2026-12-20):** LNA drain servo holds the post-layout tt/27
drain at 0.831 V. Post-layout tt/27 Av is 16.25 dB VHF and 4.67 dB UHF
[PEX-RC]. Gain is not within 1 dB of schematic. TIA parent post-layout
Id tt/27 is 1.424 mA [PEX-RC]. CTSD clock-to-tap delay is 1.151 ns
against the 0.5 ns target. TIA I+Q is 0.7057 mm² and one CTSD channel
is 0.4288 mm². Die margin -19.88% with both CTSD channels [HAND].
Schematic SNDR with the output buffers is 68.1 dB [SCH].
Post-layout SNDR is 65.9 dB [PEX-RC]. Detail:
`analog/rx/layout/p38/out/summary_p39j.txt`.
**P3.9k WIP (2026-12-21):** no RX block fits its fit-to-box rectangle.
TIA I+Q is 0.6932 mm² and one CTSD channel is 0.3783 mm² [GDS].
Die total is 7.9736 mm² against 7.84 mm² [HAND]. The new board match
gives post-layout tt/27 VHF S11 -9.18 dB and IIP3 -25.27 dBm [PEX-RC].
Schematic 200 kHz SNDR with k_eld 0.14 is 63.2 dB [SCH]. Detail:
`analog/rx/layout/p38/out/summary_p39k.txt`.
**P3.10 WIP (2026-12-22):** realistic RX min is 2.1477 mm². No die case
meets the 5% margin floor [HAND from GDS]. No VHF match passed IIP3
>= -20 dBm at all nine corners. Best nine-corner attempt 68/15/330/0.3
fails tt/85 -21.08 dBm and ss/85 -22.69 dBm [PEX-RC]. Post-layout CTSD
clock-to-tap is 1.316 ns and 200 kHz SNDR is 63.5 dB [PEX-RC]. Detail:
`analog/rx/sch/out/summary_p310.txt`.
**P3.11 WIP (2026-12-22):** k_eld is 0 and R_ELD is removed. rx_ctsd DRC and unique LVS pass. The box stays 0.3783 mm2 [GDS/TOOL]. Phase 2 as laid is 2.8680 mm2. The realistic minimum is 2.7557 mm2 [HAND from GDS]. TX scaled by the matching RX layout-to-hand ratios is 2.0087 mm2, range 0.898 to 3.084 mm2 [HAND]. With that TX estimate, no die case meets the 5 percent floor. Detail: `analog/rx/sch/out/summary_p311.txt`.
**P3.12 WIP (2026-12-22):** packed rx_ctsd is 0.5105 mm2, 6.86 times drawn content, against the 0.22 mm2 target. DRC and unique LVS pass. Post-layout SNDR is 64.3 dB against 65.9 dB [GDS/TOOL/PEX-RC]. lo_vhf_top empty area sits in the johnson parent and outside the top instances. Detail: `analog/rx/sch/out/summary_p312.txt`.
**P3.12b WIP (2026-12-22):** rebuilt rx_ctsd is 0.3345 mm2 against the 0.22 mm2 target. The OTA leaf is 23.83 times drawn content. DRC and unique LVS pass. Supply source and drain resistance is 36.71 ohm on vdd and 49.19 ohm on vss. Post-layout SNDR is 71.7 dB against 65.9 dB [GDS/TOOL/PEX-RC]. Detail: `analog/rx/sch/out/summary_p312b.txt`.
**P3.13 WIP (2026-12-23):** rx_ctsd parent is 0.3046 mm2 against the 0.22 mm2 target. Supply resistance is 36.70 ohm on vdd and 49.18 ohm on vss. Post-layout SNDR is 65.9 dB. lo_vhf_top is 0.97734 mm2. VHF 8-phase MC mean+3 sigma is 1.296 degree. Dual-band die with TX at 0.65 mm2 is 7.628 mm2 and misses the 5 percent floor at 2.6 mm and at 2.8 mm. Detail: `analog/rx/sch/out/summary_p313.txt`.
**P3.14 WIP (2026-12-23):** signed lo_vhf_top is restored at 1.145110 mm2 and the P3.12b rx_ctsd is restored at 0.334532 mm2. DRC and unique LVS pass. Magic still reports the rfcmim missing vss substrate connections. UHF-only die with TX at 0.65 mm2 is 6.406878 mm2 and meets the 5 percent floor at 2.6 mm. TX at 1.00 mm2 misses that floor at 2.6 mm. Detail: `analog/rx/sch/out/summary_p314.txt`.
**P4.0 WIP (2026-12-23):** P3.12b rx_ctsd PEX DC drop at the device sources is 11.87 mV worst, inside 20 mV. The TX topology memo is `spec/tx-topology.md`. No TX schematic. The 0.66 mm2 cap holds only if the reconstruction capacitors stay small. Detail: `analog/rx/sch/out/summary_p40.txt`.
**P4.1 WIP (2026-12-23):** FIR DAC 16+16 at 32 MHz and 18+18 at 36 MHz, first-order 1.0 MHz filter. Baseband -150.71 dBc/Hz and total -142.91 dBc/Hz at 2 MHz when the noise falls with TX_ATT [MODEL/HAND]. A fixed driver floor misses the total from 10 dB attenuation. Detail: `analog/tx/model/out/summary_p41.txt`.
**P4.2 WIP (2026-12-23):** FIR cell 8 um / 8 um. Mismatch model total at 2 MHz is -147.42 dBm/Hz [SCH/MODEL]. Schematic filter corner is 1.000 MHz at tt / 27 C. Schematic 2 MHz totals with thermal noise and the LO are -144.23 dBm/Hz at 32 MHz and -147.11 dBm/Hz at 36 MHz [SCH]. Both miss -147 dBm/Hz. Detail: `analog/tx/sch/out/summary_p42_sch.txt`.
**P4.3 WIP (2026-12-24):** weighted FIR, 63 taps at 32 MHz and 71 taps at 36 MHz. Model droop meets 0.2 dB. Mismatch alone meets -147 dBm/Hz. Mismatch with the mapped switch-delay spread misses: -146.22 dBm/Hz at 32 MHz and -146.59 dBm/Hz at 36 MHz [MODEL]. Laid TX sum is 15.109 mm2 against the 0.66 mm2 cap [HAND]. Drawn boxcar 2 MHz total is -147.36 dBm/Hz. Weighted schematic 2 MHz totals are -139.24 dBm/Hz at 32 MHz and -142.38 dBm/Hz at 36 MHz [SCH]. The 5 kHz tone is 0.054 V rms at 32 MHz against the 0.28 V rms plan [SCH]. Detail: `analog/tx/sch/out/summary_p43_sch.txt`.

**P4.4 WIP (2026-12-25):** differential boxcar FIR, 5+13 at 32 MHz and 6+14 at 36 MHz, third-order filter on both summing nodes. Model long-record band scan is -150.19 dBc/Hz at 32 MHz [MODEL]. Schematic differential tone is 0.244 V rms at 32 MHz and 0.231 V rms at 36 MHz [SCH]. The 4096-bit pin totals are -143.02 dBm/Hz and -144.93 dBm/Hz and miss -147 dBm/Hz [SCH]. ss / -40 C filter droop is -0.203 dB. Laid area estimate is 0.667 mm2 against 0.66 mm2 [HAND]. Detail: `analog/tx/sch/out/summary_p44_sch.txt`.
**P4.5 WIP (2026-12-25):** whole TX estimate 0.7272 mm2 misses 0.66 mm2. Die margin at that TX is 3.91 percent at 2.6 mm [HAND]. Clock-tree branch skew is 2.0 ps at 32 MHz [SCH]. The long-record model with the drawn tap delays meets -147 dBm/Hz [MODEL]. tt / 27 C 32 MHz tone is 0.2162 V rms and the 100 kHz to 5 kHz ratio is +0.847 dB [SCH]. tt / 27 C 36 MHz tone is 0.2031 V rms and the ratio is +0.692 dB [SCH]. ss / 27 C and ff / 27 C 32 MHz ratios are +0.736 dB and +0.916 dB [SCH]. Several droop records abort. The remaining schematic corners are open. Detail: `analog/tx/sch/out/summary_p45_sch.txt`.
**P4.6 WIP (2026-12-26):** one dual-band chip at 2.8 mm. Both-band TX estimate 0.8717 mm2. The 15 percent die tally is 8.1449 mm2 and misses the package figure [HAND from GDS]. A hand placement of the current boxes fits 2800 um and leaves 0.7575 mm2 after the other-block allowance. Counted area recovery is 0.2139 mm2. VHF TX residuals at 0.6-2 MHz are about -105 to -119 dBc/Hz [MODEL]. The VHF duplex offset is not set. Detail: `spec/chip-floorplan.md`.
**P4.7 WIP (2026-12-26):** synth blocks re-placed inside 2.8 mm. D28 gap 20.00 um. CP to L2n0 264.68 um. Drawn route metal 0.4501 mm2, over the 0.3655 mm2 budget. The 180 um pad ring leaves a 5.9536 mm2 core, and the placed rectangles are 6.5273 mm2. Re-placed synth_top unique LVS fails. Detail: `spec/chip-floorplan.md`.
**P4.8 WIP (2026-12-26):** pin-site pads only. D28 and the UHF mixer south face are met. CP to L2n0 1417.39 um. Counted channel 0.2953 mm2. Occupied arithmetic 6.8069 mm2, margin 13.18 percent, but the placement is not pad-clear. Wide blocks sum to 6.2524 mm2 against a 5.9536 mm2 inset. Re-placed synth_top unique LVS is open. Detail: `spec/chip-floorplan.md`.
**P4.9 WIP (2026-12-26):** digital and supply pads clustered. RF pads stay on the north package sites. Worst bond angle 44.96 deg. The drawn core is pad-clear and partial. `rx_lna` and the small blocks are unplaced. CP to L2n0 597.17 um. Counted channel on the partial route 0.2314 mm2. Re-placed synth_top unique LVS is open. Detail: `spec/chip-floorplan.md`.
**P4.10 WIP (2026-12-26):** `rx_lna` sits under RF_IN, pin distance 91.99 um. The PA driver HAND square sits at RF_OP. The drawn core is pad-clear and partial. `vco_top`, `pll_analog_top` and `pll_bandcal_rip` have no seat. Counted channel on the partial route 0.3989 mm2. Re-placed synth_top unique LVS is open. Detail: `spec/chip-floorplan.md`.
**P4.11 WIP (2026-12-26):** the synthesizer group is seated. CP to L2n0 is 813.52 um. The drawn core is pad-clear and partial. `rx_tia_aaf_iq`, `tx_uhf_path` and `phase1l` have no seat. Counted channel on the partial route 0.3675 mm2. Re-placed synth_top unique LVS is open. Detail: `spec/chip-floorplan.md`.
**P4.12 WIP (2026-12-26):** `rx_tia_aaf_iq` and `phase1l` are seated. HAND regions take free shape. `rx_ctsd_q` has no seat and misses by 342.75 um. CP to L2n0 is 378.18 um. Counted channel on the partial route 0.2485 mm2. Re-placed synth_top unique LVS is open. Detail: `spec/chip-floorplan.md`.
**P4.14 WIP (2026-12-27):** top-down floorplan. Fixed-shape blocks are seated. CP to L2n0 is 314.58 um. Target outlines are drawn for `rx_tia_aaf_iq`, `tx_dac_filter` and the HAND regions. `rx_ctsd_i`, `rx_ctsd_q` and `phase1l` have no legal outline. The largest free rectangle is 226 x 894 um. The route channel was not rebuilt. Re-placed synth_top unique LVS is open. Detail: `spec/chip-floorplan.md`.
**P4.15 WIP (2026-12-27):** fixed-shape blocks sit on the die edges. CP to L2n0 is 527.20 um. `rx_tia_aaf_iq` is cut from the central rectangle. `tx_dac_filter`, `rx_ctsd_i`, `rx_ctsd_q` and `phase1l` have no legal outline. The 2.9 mm comparison still misses the DAC rectangle by 8436 um2. The route channel was not rebuilt. Re-placed synth_top unique LVS is open. Detail: `spec/chip-floorplan.md`.
**P4.16 WIP (2026-12-27):** MIM-over-active stacked estimates use a 10 percent margin. `phase1l` and `tx_dac_filter` are seated. `rx_tia_aaf_iq` misses the largest remaining rectangle by 85869 um2. Each `rx_ctsd` copy misses the east rectangle by 33834 um2. The route channel was not rebuilt. Re-placed synth_top unique LVS is open. Detail: `spec/chip-floorplan.md`.
**P4.17 WIP (2026-12-27):** seat-based outlines. `rx_tia_aaf_iq` is 652 x 412 um. One `rx_ctsd` outline is 224 x 648 um. `rx_ctsd_q` has no seat. The counted channel is 0.3171 mm2. Occupied with the missing outline is 6.4634 mm2. The floorplan is not accepted. Re-placed synth_top unique LVS is open. Detail: `spec/chip-floorplan.md`.
**Next:** owner decision on the P4.17 `rx_ctsd_q` miss. Re-layout, the re-placed synth_top unique LVS and the spur check stay parked. TX_ATT and the UHF modulator stay later. Magic substrate warnings stay open.
D1–D31 in `decisions.md`.

---

## 1. What Phase 2 delivers

The local oscillator for the single HT13G-M chain:

- VCO, **3.12–4.20 GHz** (one range for both bands).
- Dividers: **÷8** for 400–480 MHz, **÷24** for 130–175 MHz, with quadrature outputs, and 8 phases on VHF if the harmonic-reject mixer is confirmed (§4).
- Fractional-N PLL: phase-frequency detector and charge pump, loop filter, multi-modulus feedback divider, Σ-Δ modulator, coarse band calibration.
- Reference input from XTB at 32 or 36 MHz.

Output of the phase: reviewed schematics, post-layout simulations with EM-extracted inductors, and a system model that ties them to the limits. **No fabrication** (`docs/HANDOFF.md`).

---

## 2. Budgets

### 2.1 Phase noise

RF requirement (25 W, attenuator baseline): ≤ −136 dBc/Hz at the duplex offset; 5 W: ≤ −129 dBc/Hz. Division lowers phase noise by 20·log10(N) and does not change the offset frequency.

| | VHF (÷24) | UHF (÷8) |
|---|---|---|
| Duplex offset | 600 kHz | 2 MHz |
| Division credit | 27.6 dB | 18.1 dB |
| Allowed at the VCO, at the offset | −108.4 dBc/Hz | −117.9 dBc/Hz |
| Same, referred to 1 MHz (−20 dB/decade) | −112.8 dBc/Hz | −111.9 dBc/Hz |
| **VCO target at 1 MHz** (3 dB for the PLL's own contributions) | **≤ −116 dBc/Hz** | **≤ −115 dBc/Hz** |

Feasibility: the validated SG13G2 test oscillator (ideal 1 nH inductor, tank Q 15.8, noiseless tail, about 2.4 mW) gave **−124 dBc/Hz at 1 MHz** at 3.69 GHz (`analog/pn-validation/`). The EM tank Q (P2.0) is 15.3 at 3.5 GHz and 14.2 at the 3.12 GHz band edge (`spec/provisional-tank-q.md`), 0.3–0.9 dB worse than the test case. A real VCO adds tail noise, varactor and capacitor-bank loss and wide-range penalties; 8 dB of margin over the target is a reasonable starting point but not a result. In figure-of-merit terms the target needs FoM ≥ 177 dB at 10 mW or ≥ 180 dB at 5 mW, which ordinary LC VCOs reach.

Not yet covered: the **flicker region** below about 100 kHz (not validated in VACASK) — it sets in-channel noise, not the duplex limit.

### 2.2 Loop

| Item | Proposal | Reason |
|---|---|---|
| PFD frequency | = reference, 32 or 36 MHz | No reference divider; lowest in-band noise |
| Feedback divider N | ≈ 87–131 (3.12–4.20 GHz / 32–36 MHz) | |
| Loop bandwidth | **150 kHz** (P2.2: 100 kHz locks in 187 µs, 125 kHz in 150 µs, 150 kHz in 125 µs) | Settles in tens of µs (≤ 150 µs wake, ≤ 0.5 ms TX/RX turnaround); well below the 600 kHz / 2 MHz offsets, so the loop filter attenuates Σ-Δ noise and spurs there |
| Σ-Δ modulator | MASH 1-1-1 with dither, ≥ 24-bit | Resolution ≈ fPFD / 2²⁴ / div ≤ 0.24 Hz at RF (requirement ≤ 10 Hz, < 1 Hz preferred) |
| In-band noise | PFD/CP figure of merit ≈ −218 dBc/Hz (conservative) → ≈ −102 dBc/Hz at the VCO, ≈ −130 (VHF) / −120 (UHF) dBc/Hz at RF | Inside the loop only; not at the duplex offsets |
| Loop filter | 3rd or 4th order passive | Attenuation of MASH noise and fractional spurs at 600 kHz / 2 MHz; set by the model in step P2.2 |

### 2.3 Spurs (`spec/derived-limits.md` §9)

- Duplex offset: ≤ −95 dBc (25 W), RX and TX.
- **Integer-boundary channels:** on some 12.5 kHz channels the fractional spur offset equals the duplex offset (VHF: carrier 25 kHz from a boundary; UHF: 250 kHz). With the host's 32/36 MHz choice, 2 channels on 2 m and 5 on 70 cm remain (list in §9). There the spur must be ≤ −95 dBc after the 20·log10(N) division credit and the loop-filter attenuation at the offset. The model in P2.2 decides whether that holds or whether those channels need host-side avoidance.
- Reference spur at ±32 / ±36 MHz: TX ≤ −67 dBc design target; the loop filter gives far more than needed, charge-pump leakage is the risk.

### 2.4 Power

RX ≤ 25 mA and TX ≤ 60 mA for the whole chip (§6 of `spec/rf-frontend.md`). LO share (**D7**, amended 2026-11-30 / clarified 2026-12-02): **≤ 11.5 mA** per mode at **typical** conditions (tt, 27 °C, nominal supply), like the whole-chip RX/TX limits. VCO / PLL shares unchanged. Worst-corner LO currents are recorded and checked against the **VR_ANA1** LDO load capability and pad/route rating (V_pad_min ≥ 1.08 V; LDO OP proven to 15 mA [SCH]). Measured-load typical: UHF **10.41** / VHF **11.31** mA; maxima UHF **10.70** / VHF **12.05** mA [SCH]. Whole-chip RX/TX limits re-checked in Phase 3.

---

## 3. Steps and review gates

| Step | Work | Output | Gate |
|---|---|---|---|
| **P2.0** (EM stages 1–2 done: `reports/phase2-review/p20-stage1.md`, `p20-stage2.md`; Q 15.3 at 3.5 GHz accepted 2026-10-20; flicker check done: `reports/phase2-review/p20-flicker.md`) | Prerequisites: matched-mesh, de-embedded inductor study (Phase 0 follow-up); pnoise check of the flicker region | Tank Q to replace the provisional 14.9; flicker method | Owner accepts the EM result |
| **P2.1** | Owner decisions D1–D7 (§5) | Entries in `decisions.md` | — |
| **P2.2** ✅ first run | System model in Python: linear PLL phase-noise model (VCO, PFD/CP, Σ-Δ, loop filter), spur map including the boundary channels, lock-time transient | `analog/pll-model/` with a check script like `vhf_lpf_check.py`; loop parameters (Icp, filter values, KVCO per band, number of bands) | Human review of the budget |
| **P2.3** ✅ schematic (2026-10-20). D22 / real LO load / **HBT (D1) closed 2026-11-11** (`spec/vco-topology.md` §9): keep NMOS — HBT Amp ≈ 0.99 V on D21 1.2 V; fair Leeson wash; top 4.10 GHz < 4.20 GHz; VACASK HBT PSS L untrusted (~35 dB vs Leeson). P2.3 open items done. | VCO + amp cal | Schematic, pnoise | Next: P2.7 layout |
| **P2.4** ✅ (topology accepted 2026-10-20; step 1 done: TSPC confirmed, CML ÷2 / ÷3 need ≥ 0.5 V-per-side clock at the slow corner; `spec/lo-divider-topology.md` §7; step 2 done, all 8 cases divide with D15, phase errors ≤ 0.46°, §8; step 3 done 2026-10-21: four fixes, all corners and 100/100 Monte Carlo samples divide, noise floor ≈ −157 / −161 dBc/Hz by hand estimate (simulation in P2.6), §9; accepted by the owner 2026-10-21) | Dividers and phase generation (÷2/÷3 prescaler stages, quadrature, 8-phase for VHF) | Transient across corners: maximum frequency, duty cycle, I/Q phase error (→ image rejection), 8-phase error (→ harmonic rejection) | Human review |
| **P2.5** (topology accepted 2026-10-21, D16–D18, `spec/pll-topology.md`; step 1 done 2026-10-21: long-channel charge pump, complementary MOS loop-filter caps, TSPC 2/3 cell, tuning window 0.25–0.95 V; step 2a done 2026-10-25: PFD and charge pump at transistor level, no dead zone, INL ≤ 3.6 ps on the locked side; step 2b done 2026-10-25: pulse-swallow MMD (4/5 prescaler + counters) as RTL, every ratio 16–127 and a new ratio every cycle correct; step 2c done: Σ-Δ bit-exact, lock detector, band calibration 29 µs; step 3 done 2026-10-25: Monte Carlo INL ≤ 3.9 ps, lock point ±0.09 ns, boundary spur ≤ −117 dBc at RF (limit −95), PLL ≈ 1.0 mA; P2.5 accepted 2026-10-25; step 4 done 2026-10-25: bias generator (I_cp within 2 % over corners, start-up), window delay 5.5–10 ns, two-sided lock detector, V_tune hold switch (τ 0.4 µs, leakage ≤ 8 nA); pump unchanged with the real bias; P2.5 complete) | PFD, charge pump, loop filter, multi-modulus divider, Σ-Δ modulator (digital, in the AFE/LO control block: `spec/analog-digital-interface.md` §5) | Schematics; CP mismatch and leakage → spur estimate fed back to P2.2 | Human review |
| **P2.6** ✅ accepted 2026-10-31 (`decisions.md`; summary `reports/phase2-review/p26-result-review.md`). Steps 1–4 done (`spec/pll-topology.md` §13): D19/D20, circuit noise, transistor-level lock, spurs. Open points (2) bypass, (1) V_tune monitor, (3) UHF LO floor done 2026-10-31; (4) idle unless in-band need | PLL closed loop: behavioural top with transistor-level VCO and divider | Lock time, frequency error, phase noise vs offset, spurs on boundary channels | Owner accepted; points 1–3 closed before layout |
| **P2.7** ✅ through **P2.7.9**; **Phase 2 accepted 2026-12-13**. Duplex PN −137.8 (+1.8 dB); D7 VHF 11.31 / UHF 10.41; wake 128–149 µs; real `pll_dig_slow` GDS; unique LVS both tools. Thin margins carried to Phase 3. | sch / gds.gz / DRC/LVS / PEX / summaries | **Accepted.** Next: **P3.0** `spec/rx-topology.md`. |

Tools: VACASK (`pss`/`pnoise`, settings in `analog/pn-validation/README.md`), ngspice for cross-checks, openEMS for the inductor, KLayout/Magic/netgen for layout, Python for the system model. All in `hpretl/iic-osic-tools:2026.10`; no new tools needed for P2.2–P2.6.

---

## 4. Architecture proposals (for the decisions in §5)

- **VCO core.** Three candidates: NMOS cross-coupled (the validated test case), complementary CMOS (lower current for the same swing), SiGe HBT cross-coupled or Colpitts (lower flicker noise, larger swing). Proposal: start with the NMOS core because the simulation method is proven on it, and keep an HBT variant as the comparison in P2.3.
- **Tuning range.** 29.6 % in one VCO needs a switched-capacitor bank (about 5–6 bits) plus a small varactor; KVCO stays low per band, which helps noise and spurs. The alternative is two VCO cores, which doubles the inductor area.
- **Dividers and phases.**
  - UHF: ÷8 as ÷2 → ÷2 → ÷2, quadrature from the last stage.
  - VHF: ÷3 (with 50 % duty) → 8-phase Johnson counter (÷8) = ÷24, giving the 8 phases a harmonic-reject mixer needs for ≥ 60 dB 3 × LO rejection (`spec/rf-frontend.md` §3).
  - The first stages run at up to 4.2 GHz: current-mode logic is likely needed there; CMOS after the first ÷2.
- **Σ-Δ modulator location.** The digital back end is full (`phase1l`: 339 617 of 340 000 µm²). A MASH 1-1-1 with 24-bit accumulators is several thousand µm². It needs its own small digital block next to the PLL, or a higher area target for the back end.
- **Band calibration.** A coarse capacitor-bank search at each band change, counted against the reference, inside the 150 µs wake budget.

---

## 5. Owner decisions (D1–D7 accepted as proposed 2026-10-19; D8–D15 2026-10-20; D16–D18 2026-10-21)

| # | Decision | Decided |
|---|---|---|
| D1 | VCO core type | NMOS cross-coupled first, HBT as comparison |
| D2 | One wide-range VCO or two cores | One VCO with a 5–6-bit capacitor bank (bank size changed to 7 bits by D8) |
| D3 | Where the Σ-Δ modulator lives | Separate small digital PLL block; the back end stays at 0.34 mm² |
| D4 | VHF LO phases | 8-phase (÷3 then 8-phase ÷8) for the harmonic-reject mixer |
| D5 | Loop bandwidth | 100–150 kHz; P2.2 picks **150 kHz** for lock time |
| D6 | Integer-boundary channels on the duplex offset | Meet the spur limit in the PLL; host avoidance only if P2.2 shows it cannot |
| D7 | LO current budget | ≤ **11.5 mA** per mode **typical** (tt/27 °C/nom; amended 2026-11-30; clarified 2026-12-02; was 10 mA) |
| D8 | Capacitor-bank size (2026-10-20) | **7 bits** (KVCO 14–47 MHz/V; keeps the ≈ 400 pF loop filter, `spec/vco-topology.md` §5) |
| D9 | VCO tail (2026-10-20) | NMOS tail, RC-filtered bias (pole ≤ 10 kHz), tail capacitor 5–10 pF; class-C as a P2.3 variant |
| D10 | VCO supply (2026-10-20) | Dedicated LDO, voltage set by the LV device limits (about 1.1 V after step 1) |
| D11 | Varactor bias (2026-10-20) | AC-coupled `sg13_hv_svaricap` (coupling MIMs about 5×, gates biased through ≥ 200 kΩ), so the charge pump and loop filter stay on 1.2 V devices |
| D12 | LO current (2026-10-20) | LO budget stays ≤ 10 mA (D7); the VCO tail current is capped at **4 mA** (`VCO_BIAS`), about 2 dB less phase-noise margin at the bottom of the band |
| D13 | UHF LO waveform (2026-10-20) | Four phases at **25 % duty** from a Johnson ÷4 after a CML ÷2 (`spec/lo-divider-topology.md`) |
| D14 | Divider flip-flops after the first stage (2026-10-20) | **CMOS true single-phase clock (TSPC)**; CML only if step 1 shows < 1.3× speed margin at slow corner / 1.08 V / 125 °C |
| D15 | Divider start-up (2026-10-20) | **Sequenced enable:** `en_lodiv` about 1 µs after `en_vco`, re-pulsed after a band change or a failed lock (a CML divider on during VCO start-up can stay free-running at the slow corner) |
| D16 | PLL feedback-divider clock (2026-10-21) | From the LO chain's first CML stage (÷2 UHF / ÷3 VHF); MMD in CMOS; own CML prescaler is the fallback |
| D17 | Loop-filter capacitors (2026-10-21) | MOS capacitors for C1 and C2, MIM for C3 (≈ 0.06 mm²) |
| D18 | Charge-pump linearisation (2026-10-21) | Offset current ≈ 5–10 % of I_cp plus replica-feedback up/down matching |
| D19 | Loop filter (2026-10-25) | Corrected design (P2.2 had a 2π sizing error): 60 kHz, 55° actual; C1 30.8 pF, C2 465 pF, R1 22.9 kΩ, R3 108 kΩ, C3 3.1 pF |
| D20 | Band calibration (2026-10-25) | 8-bit capacitor bank; calibration counter on f_VCO / P (two TSPC ripple stages); nearest-code rule (one extra trial, 38.8 µs); V_tune window monitor (status flags). Divider started in phase with the reference after the hold |
| D24 | Segmented VCO bank (2026-11-12) | 5 binary LSB + 7 thermometer units (32 LSB); 3→7 decoder in AFE; D18 offset off during V_tune hold; VCO_BAND / D20 unchanged |
| D21 | VR_ANA1 LO rail (2026-11-01) | Pin 3 = filtered VCO+LO+CP: LDO → 10 Ω → pad → 100 nF; pad ≈ 1.2 V at typ LO current (no Kelvin); RX on VR_ANA2; pins 12/14 stay n.c.; no option (1) |
| D22 | VCO amplitude control (2026-11-02) | Peak detector + comparator on the tank; digital search over `VCO_BIAS` with band cal (bypass closed during search); hold in operation; 1.25 V ± 0.10 V, hard 1.40 V; I_tail = 1.52 mA + code × 0.08 mA; “target not reached” at 4 mA is expected; interim A2 |

---

## 6. Risks

| Risk | Effect | Mitigation |
|---|---|---|
| Real tank Q below the EM value (15.3 at 3.5 GHz) | VCO noise up | EM study done (P2.0, conservative value); bigger margin from higher swing or the HBT core |
| Inductor L ±3 % (solver offset) | VCO band shifts ±1.5 % | Capacitor bank covers 3.12–4.20 GHz over 1.64–1.70 nH (P2.3) |
| 29.6 % tuning range | Q of the capacitor bank, band gaps | Simulated (P2.3): covered at all corners; after the review (+5 % bank) the least margin is 73 MHz at the bottom edge (MIM best case) |
| First divider at 4.2 GHz across corners | Lost lock at slow corner | Checked (P2.4 step 1): CML ÷2 / ÷3 divide over the whole window at slow 1.08 V 125 °C if the clock swing is ≥ 0.4 V per side; the VCO buffer is designed for ≥ 0.5 V. Step 2: a divider on during VCO start-up can stay free-running → sequenced enable (D15). Step 3: ÷3 ÷2-mode at ff/125 °C and with mismatch fixed by stronger latch regeneration; UHF converter duty fixed; all corners and Monte Carlo pass |
| Flicker and 2 f0 tail noise | Unfiltered tail mirror: flicker corner 615 kHz, about 3 dB at the 600 kHz duplex offset; tail noise near 2 f0 a second path (P2.0, `reports/phase2-review/p20-flicker.md`) | Tail and varactor-bias low-pass and a 2 f0 tail filter (or tail-less / HBT core) in the P2.3 topology memo; `pnoise` is validated for this region |
| Σ-Δ area | Back end full | D3 |
| Charge-pump leakage and mismatch | Reference and fractional spurs | P2.5 spur estimate, fed into P2.2 |
