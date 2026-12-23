#!/usr/bin/env python3
"""Export SVG/PDF for TX .sch via xschem batch.

Run inside hpretl/iic-osic-tools:2026.10 from analog/tx/sch:
  python3 -u export_xschem.py
"""
from __future__ import annotations

import glob
import os
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
EXP = os.path.join(HERE, "exports")


def export_one(sch_path: str) -> dict:
    base = os.path.splitext(os.path.basename(sch_path))[0]
    os.makedirs(EXP, exist_ok=True)
    svg = os.path.join(EXP, f"{base}.svg")
    pdf = os.path.join(EXP, f"{base}.pdf")
    env = os.environ.copy()
    env.setdefault("PDK", "ihp-sg13g2")
    env.setdefault("PDK_ROOT", "/foss/pdks")
    tcl = (
        "xschem zoom_full; "
        f"xschem print svg {svg}; "
        f"xschem print pdf {pdf}; "
        "exit"
    )
    proc = subprocess.run(
        ["xschem", "--command", tcl, sch_path],
        cwd=HERE, env=env, capture_output=True, text=True,
    )
    return dict(
        cell=base,
        rc=proc.returncode,
        svg=os.path.exists(svg),
        pdf=os.path.exists(pdf),
        err=(proc.stderr or "")[-300:],
    )


def main() -> int:
    schs = sorted(glob.glob(os.path.join(HERE, "*.sch")))
    print("# P4.2 xschem SVG/PDF export")
    print("| sch | svg | pdf | rc |")
    print("|---|---|---|---|")
    bad = 0
    for path in schs:
        info = export_one(path)
        print("| %s.sch | %s | %s | %d |" % (
            info["cell"],
            "yes" if info["svg"] else "no",
            "yes" if info["pdf"] else "no",
            info["rc"],
        ))
        if not info["svg"] or not info["pdf"]:
            bad = 1
            if info["err"]:
                print(info["err"])
    return bad


if __name__ == "__main__":
    raise SystemExit(main())
