# heimdall — HT13G-M open RFIC

**heimdall** is the repository for **HT13G-M**, an open RFIC on **IHP SG13G2** (130 nm SiGe BiCMOS). The chip targets 130–175 MHz and 400–480 MHz, pin-compatible with the Semtech SX1255 for repeater modules and the LinHT handheld (LinHT is read-only context; this repo never clones or pushes LinHT).

Chip art cell text remains **HEIMDALL X1** for this migration (repo name is heimdall).

**Glossary:** [`docs/glossary.md`](docs/glossary.md) defines abbreviations and technical terms used in the specs, decisions, and summaries (design flow, layout, devices, circuits, performance, tools, D-numbers / P2 steps, and source tags on numbers).

## Why HT13G-M

There is no comparable commodity transceiver IC with a clean IQ interface at 144 MHz (VHF) in the same class: the SX1255 family does not operate below roughly 400 MHz. That gap affects LinHT as well as the multiband repeater concept in [SDR-repeater](https://github.com/Supermagnum/SDR-repeater). Both need true VHF coverage, not a UHF chip with an external upconverter or a compromised narrowband sub-GHz part.

HT13G-M closes that gap from the other side: it keeps the SX1255 pin-out and SPI frame so it drops into LinHT, and adds 130–175 MHz on the same single chain (`spec/rf-frontend.md`). The repeater uses one module PCB per band (or per role), each with a purpose-narrow RFIC; the commodity-silicon problem is the same — no single off-the-shelf part spans VHF, UHF, and 23 cm with the IQ interface and noise figure this architecture expects.

### Commodity parts considered

| Chip | 144 MHz | 432 MHz | 1240 MHz | IQ BW | Disqualifier |
|---|---|---|---|---|---|
| SX1255 | no | yes | no | 500 kHz | 400 MHz lower limit; no VHF (LinHT UHF path only) |
| CC1200 | yes | yes | no | ~200 kHz | Bandwidth too narrow; no 23 cm |
| AT86RF215 | no | yes | no | 4 MHz | 400 MHz lower limit; no VHF or 23 cm |
| LMS7002M | yes | yes | yes | wide | 2×2 MIMO LTE/5G platform; cost and complexity |
| AD9361 | yes | yes | yes | 56 MHz | 2×2 MIMO; power, size, cost |
| Si4463/Si4468 | yes | yes | no | ~1 MHz | Obsolete architecture; no clean IQ stream; no 23 cm |
| RFFC5072 | yes | yes | partial | wide | Mixer-only; needs external LNA/VCO/ADC |
| MAX2769 | no | no | yes | narrow | GNSS receiver only; not a transceiver |

**LMS7002M** (Lime) and **AD9361** (Analog Devices) cover the bands, but they are 2×2 MIMO research-class parts. LinHT and each repeater module need one TX and one RX chain; unused MIMO and converter capacity add cost (LMS roughly $100 in low quantities), power (AD9361 on the order of 3.3 W — hard on a handheld), silicon area, and software stack. No surveyed commodity part covers 130 MHz–1300 MHz with ≥ 500 kHz IQ bandwidth, sub-5 dB noise figure, full-duplex per band, and a Linux-compatible I2S baseband interface without paying for unused wideband MIMO features.

A custom RFIC is the clean path. One design for 2 m and 70 cm (**HT13G-M**, this repo) and a separate one for 23 cm (**HT13G-S**) avoid the power and complexity of one wideband transceiver for all three bands. A module uses HT13G-M for one band, or for both with a band-path switch (SDR-repeater).

### Fabrication: IHP SG13G2

IHP Microelectronics (Frankfurt Oder) provides the only open-source PDK for a production-grade SiGe BiCMOS process. All three module RFICs target this process.

| Parameter | Value |
|---|---|
| Node | 130 nm BiCMOS |
| HBT | SiGe:C npn; fT up to 300–350 GHz; fmax up to 450–500 GHz |
| CMOS | 130 nm (1.2 V core), 3.3 V I/O available |
| Metal stack | 5 thin + 2 thick Al; MIM capacitors |
| PDK | Apache 2.0 — [IHP-Open-PDK](https://github.com/IHP-GmbH/IHP-Open-PDK) |
| EDA | KLayout, xschem, openEMS, ngspice (pinned container below) |

At 144 / 432 / 1240 MHz the SiGe HBTs sit well below fT, which leaves margin for noise figure and phase noise without exotic techniques. IHP OpenMPW community slots are 2 mm²; the signed-off HT13G-M digital back end is about 0.34 mm². **This repository stops before fabrication** (`docs/HANDOFF.md`).

**Alternatives (documented, not the primary path):** GlobalFoundries 8XP for production-volume SiGe; IHP SG13CMOS5L (CMOS-only open PDK) for digital/SPI stubs and early non-RF tapeouts. SG13CMOS5L cannot meet the full HT13G-M RF targets without SiGe HBTs.

## Chip art

Standalone TopMetal2 cell (not placed on the die until Phase 5). Art text on the die is **HEIMDALL X1** (repo name: heimdall).

| Art raster (from outlines) | GDS TopMetal2 render |
|---|---|
| ![HEIMDALL X1 art raster](analog/chipart/out/art_raster.png) | ![chip_art GDS render](analog/chipart/out/chip_art.png) |

Source: [`graphic/graphic.svg`](graphic/graphic.svg), outlines [`graphic/graphic_outlines.svg`](graphic/graphic_outlines.svg). Build: `analog/chipart/build_art.py`. Spec: `spec/chip-art.md`.

## Status

Phase 0–1 digital back end signed off. Phase 2 LO/VCO/PLL in progress: P2.0–P2.6 accepted; **P2.7.2c** tank PEX + fixed-C trim accepted (cfix 157.7 fF, margins 102/93 MHz [SCH]).

**LO divider schematic (both bands) accepted 2026-12-01:** keepers off; VHF self-correcting Johnson + ÷3 I_latch 0.35 mA (MC 100/100, mean+3σ φ 0.819°); UHF I/Q mean+3σ 1.352° with NAND/retimer W×2 (host IQ cal required). **D7 ≤ 11.5 mA.** Next: layout updates for resized TSPC, buffers, Johnsons, ÷3 and band tops, then re-run **P2.7.4d**. Live decision log: `decisions.md`. Handoff and reproduce steps: `docs/HANDOFF.md`.

Nothing in this repository has been submitted for fabrication.

## System / repeater context

The multiband repeater system, PCB, and module work live in **[SDR-repeater](https://github.com/Supermagnum/SDR-repeater)**. Shared specs:

| File | Master | Snapshot |
|---|---|---|
| `spec/derived-limits.md` | this repo | SDR-repeater |
| `spec/baseline-decisions.md` | this repo | SDR-repeater |
| `spec/rf-frontend.md` | SDR-repeater | this repo (read-only) |

## Reproduce (pinned tools)

Container `hpretl/iic-osic-tools:2026.10`, PDK commit `a49358cc`.

```bash
cd heimdall
docker run -it --rm -v "$PWD":/foss/designs \
  hpretl/iic-osic-tools:2026.10 --skip bash
# inside:
iic-pdk ihp-sg13g2
```

See `docs/HANDOFF.md` for LibreLane, cocotb, DRC/LVS, and sign-off commands.

## License

GPL-3.0 — see `LICENSE`.
