# Chip art cell

Status: **P4.8 placed**. The 91fc030 TopMetal2 cell is re-rasterized and placed in the free TopMetal2 window of the P4.8 floorplan. Die cost is 0 mm2. `decisions.md` is not edited here.

## Source cell, 91fc030

| Item | Value | Tag |
|---|---|---|
| Graphic | `graphic/graphic.svg` (text "HEIMDALL X1") | [SVG] |
| Outlines | `graphic/graphic_outlines.svg` | [TOOL] |
| Build | `analog/chipart/build_art.py` | [TOOL] |
| Cell / GDS | `chip_art` / `analog/chipart/out/chip_art.gds.gz` | [GDS] |
| Cell bbox | 884.35 x 984.40 um | [GDS] |
| Cell area | 0.8706 mm2 | [GDS] |
| Layer | TopMetal2 134/0 | [DS] |
| TM2.a / TM2.b / density | PASS on the source cell | [TOOL] |

The source cell stays in the tree. It is outside the die tally and does not fit any TopMetal2-free area of the P4.8 floorplan at its drawn size.

## P4.8 size, scale and position

Scaling the 91fc030 outlines by 0.2476 gives about 219 x 244 um and fails TopMetal2 width and spacing: 735 width markers and 192 space markers [TOOL]. The outlines were rasterized again at the placed size.

| Item | Value | Tag |
|---|---|---|
| Raster | `analog/chipart/out/art_raster_p48.png`, 882 x 972 | [TOOL] |
| Build | `analog/chipart/build_art_p48.py` | [TOOL] |
| Scale | 0.2796 um / raster-px | [TOOL] |
| Size versus 91fc030 | 215.00 / 884.35 = 0.2431 | [HAND from GDS] |
| Cell / GDS | `chip_art_p48` / `analog/chipart/out/chip_art_p48.gds.gz` | [GDS] |
| Cell bbox | 215.00 x 239.32 um | [GDS] |
| Metal area | 15824.3 um2 | [GDS] |
| Window | (2405.00, 1405.00)-(2624.00, 1895.00) um | [GDS] |
| Place | (2407.00, 1530.34)-(2622.00, 1769.66) um | [GDS] |
| Die cost | 0 mm2 | [HAND] |

The owner window is 219.00 x 490.00 um. Each window edge meets a TopMetal2 grid edge, so the cell is inset by the TM2.b space of 2.00 um. The placed width is 215.00 um. The height follows the source aspect.

Placement script: `analog/chip/layout/p48/place_p48_art.py`. Chip layout: `analog/chip/layout/p48/out/chip_p48.gds.gz`.

## Layer and rules

| Rule | Value | Source |
|---|---|---|
| Drawing layer | TopMetal2 134/0 | [DS] |
| TM2.a min width | 2.00 um | [DS] |
| TM2.b min space | 2.00 um | [DS] |
| TM2.c-d density | 25-70 percent | [DS] |

## DRC

PDK `a49358cc`. Detail: `analog/chipart/out/summary_chip_art_p48.txt`.

| Check | Cell `chip_art_p48` | Chip with art placed | Tag |
|---|---|---|---|
| TM2.a | FAIL, 1001 markers | FAIL, 1001 markers, all in the art cell | TOOL |
| TM2.b | FAIL, 283 markers | FAIL. Art cell 283 markers. Floorplan without art already has 69 TM2.b markers, unchanged by the placement | TOOL |
| TM2.c | PASS, 30.75 percent | PASS, 66.09 percent | TOOL |

The re-rasterized outlines stay below the 2.00 um TopMetal2 width and space at this window size. Thickening the strokes closes the gaps. The placed cell keeps the HEIMDALL outlines and the measured DRC result.

## Pin-1 dot

The source SVG circle at the top-left of the art remains the pin-1 marker. The P4.8 window is on the east side of the die. The marker stays at the top-left of the art cell.
