# SX1255-compatible package

The Heimdall chip uses the Semtech SX1255 package so it can drop into the same land pattern.

Source: Semtech SX1255 datasheet, Rev 3.1, DS.SX1255.W.APP, March 2018.
Downloaded from https://mouser.com/datasheet/2/761/DS_SX1255_V3.1-1620557.pdf.

- Pinout: Table 1-1 and Figure 1-2, pages 8 and 9.
- Package outline: Figure 7-1, page 46.
- Recommended land pattern: Figure 7-2, page 47.
- Package marking, pin 1 dot at the upper left: Figure 7-3, page 47.

Controlling dimensions are millimetres.

## Package outline, page 46

| Item | Min | Nom | Max |
|---|---:|---:|---:|
| Body size D x E | 4.90 x 4.90 | 5.00 x 5.00 | 5.10 x 5.10 |
| Pin count N | 32 | 32 | 32 |
| Pitch e | 0.50 BSC | 0.50 BSC | 0.50 BSC |
| Lead width b | 0.18 | 0.25 | 0.30 |
| Lead length L | 0.30 | 0.40 | 0.50 |
| Exposed pad D1 | 3.00 | 3.10 | 3.20 |
| Exposed pad E1 | 3.00 | 3.10 | 3.20 |
| Package height A | 0.70 | 0.75 | 0.80 |
| Standoff A1 | 0.00 | | 0.05 |
| A2 | | 0.20 | |

The exposed pad minimum is 3.00 mm. The project assumption of a 3.00 mm minimum exposed pad matches this datasheet.

## Recommended land pattern, page 47

| Dim | mm | Meaning on Figure 7-2 |
|---|---:|---|
| C | 4.90 | Reference spacing of opposite pad centres |
| G | 4.10 | Clearance between the inner edges of opposite pad rows |
| H | 3.30 | Exposed-pad land width |
| K | 3.30 | Exposed-pad land height |
| P | 0.50 | Pad pitch |
| X | 0.30 | Pad width |
| Y | 0.80 | Pad length |
| Z | 5.70 | Outer span of opposite pad rows |

Figure 7-2 draws one exposed-pad opening. It gives no paste-window grid. Note 3 requires thermal vias in the exposed pad to connect to system ground, and it gives no via size or pitch.

## Package drawing

[package/heimdall-package.pdf](heimdall-package.pdf)

The drawing shows the top, side, and bottom views, the page 46 min / nom / max table, the exposed pad, pin 1, the pin names, and the page 47 land pattern. The top view carries the chip art from `graphic/`. The bottom view marks the 2.8 x 2.8 mm die outline on the exposed pad as "die, approx., to be confirmed".

## Footprint

`package/kicad/heimdall.pretty/Heimdall_QFN-32-1EP_5x5mm_P0.5mm.kicad_mod`

The footprint uses the page 47 land: 0.50 mm pitch, 0.30 x 0.80 mm pads, pad centres on the 4.90 mm span, and a 3.30 x 3.30 mm exposed pad. The exposed pad is pin 0, Ground. Pins 1-32 use the SX1255 names from Table 1-1. Pin 1 is at the upper left, with a silk dot matching the page 47 marking. The exposed-pad copper and mask stay the 3.30 x 3.30 mm land. Paste is a 3 x 3 grid of 0.85 x 0.85 mm windows, with a 0.1875 mm gap and edge margin. The nine windows cover 6.5025 mm2 of the 10.89 mm2 land, 59.7 percent, about 60 percent. The courtyard is 0.25 mm outside the 5.70 mm land and is enlarged to cover the pin 1 mark. The datasheet does not dimension a courtyard. Thermal vias are omitted because page 47 gives no via geometry.
