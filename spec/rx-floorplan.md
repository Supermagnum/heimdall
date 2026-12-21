# RX fit-to-box floorplan

P3.9k. Fixed rectangles. A block is generated inside its rectangle. The rectangle is not grown. A miss is reported for an owner decision.

Coordinates are RX-local micrometres. The VHF mixer sits on the `lo_vhf_top` west face (D28). The recorded `lo_vhf_top` placement is origin (1568.410, 1571.120), rotation 180, bbox (848.68, 1366.19)–(2341.38, 2133.33) [GDS, P2.7.6c]. The west face is x = 848.68 um on that chip floorplan.

| Block | Rectangle um | Area mm2 | Place |
|---|---|---:|---|
| rx_lna | 1000 x 300 | 0.300 | RF input side of the RX |
| rx_mixer_vhf | 300 x 250 | 0.075 | West of the `lo_vhf_top` west face, LO pins facing east |
| rx_mixer_uhf | 300 x 250 | 0.075 | Beside the UHF divider, south of the VHF mixer |
| rx_tia_aaf_iq | 500 x 540 | 0.270 | East of the mixers. I and Q share the rectangle |
| rx_ctsd I | 500 x 300 | 0.150 | East of the TIA I output |
| rx_ctsd Q | 500 x 300 | 0.150 | East of the TIA Q output |
| RX | | 1.020 | Sum of the six rectangles. Inter-block routing is outside this sum |

Supply and ground use the TopMetal1 / TopMetal2 grid and are strapped into every leaf. Signal tracks use M4 / M5 over the cell. M4 over a MIM plate is allowed only where the plate row already keeps that rule. Neighbouring leaves share rings. Small leaves are merged where the parent placer can do that without a new short.

The package limit used for the die re-total is 7.84 mm2, about a 2.8 mm die [HAND]. The earlier 6.76 mm2 tally is the 2.6 mm case.
