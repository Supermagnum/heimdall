#!/usr/bin/env python3
import os
import re
import pya

OUT = "out"
for cell, gds in (
    ("cml_latch_uhf", "cml_latch_uhf.gds"),
    ("cml_latch_vhf_tl", "cml_latch_vhf_tl.gds"),
    ("cml_nor_vhf", "cml_nor_vhf.gds"),
):
    ly = pya.Layout()
    ly.read(os.path.join(OUT, gds))
    top = ly.top_cell()
    bb = top.bbox().to_dtype(ly.dbu)
    m1txt = ly.layer(8, 25)
    pins = {}
    for s in top.shapes(m1txt).each():
        if not s.is_text():
            continue
        raw = s.text
        name = raw[0] if isinstance(raw, tuple) else str(raw)
        m = re.match(r"\('([^']+)'", name)
        if m:
            name = m.group(1)
        pins[name] = (round(s.text_dtrans.disp.x, 3),
                      round(s.text_dtrans.disp.y, 3))
    area = (bb.right - bb.left) * (bb.top - bb.bottom) / 1e6
    print(cell, "bbox",
          (round(bb.left, 2), round(bb.bottom, 2),
           round(bb.right, 2), round(bb.top, 2)),
          "area", round(area, 5))
    for k in sorted(pins):
        print(f"  {k}: {pins[k]}")
