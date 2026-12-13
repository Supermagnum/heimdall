#!/usr/bin/env python3
"""Run IHP KLayout LVS with moscap bulk named through Cont tap geometry.

Stock cap_connections.lvs soft-connects moscap bulk through TEXT-63 NW*/SUB*
labels and also soft-connects bulk_port↔diff without Cont. The label path hid
missing straps when paired with an NW→vdd equate; the bare bulk_port↔diff
path lets a shared M1 strap borrow Cont from a neighbour. Layout cells with
moscaps use real Cont + Metal1 on the PCell tap bars and Metal1 pin text
(vdd/gnd) — no TEXT-63 aliases [decisions 2026-12-13 moscap bulk LVS deck].

Acceptance conditions (do not weaken):
  - Connect through real geometry only: well ∩ tap diffusion ∩ Cont → M1.
    Never through a label or bare bulk_port↔metal1 / bulk_port↔diff soft-connect.
  - Negative test: remove one tap Cont → LVS must fail.

This copies the PDK LVS deck into a work directory, rewrites the moscap bulk
connects in cap_connections.lvs to Cont-gated rules, and runs that copy. The
installed PDK tree is not modified.

run_lvs.py resolves versions.txt via Path(__file__).parents[5], so the
work tree mirrors /foss/pdks/ihp-sg13g2/libs.tech/klayout/tech/lvs.

Phase 5 foundry sign-off runs against the stock PDK deck (no overlay).
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
import tempfile


PDK_LVS_DIR = "/foss/pdks/ihp-sg13g2/libs.tech/klayout/tech/lvs"
PDK_VERSIONS = "/foss/pdks/versions.txt"

# Drop stock bulk soft-connects (label + bare bulk↔diff). Keep gate/poly
# connects. Append Cont-gated bulk path only.
_STOCK_BULK_DROP = re.compile(
    r"^\s*connect\(\s*(?:n|p)moscap_bulk_port\s*,\s*(?:n|p)moscap_diff_port\s*\)\s*$"
    r"|^\s*connect\(\s*(?:n|p)moscap_diff_port\s*,\s*(?:n|p)moscap_(?:sub|nw)_text\s*\)\s*$",
    re.M,
)

PATCH = """
# Heimdall: moscap bulk ↔ Metal1 only through Cont on real taps
# (well ∩ tap diffusion ∩ Cont → M1). No label soft-connect; no bare
# bulk_port↔diff. [decisions 2026-12-13 moscap bulk LVS deck]
# pmoscap_diff_port is already nactiv∩nwell; nmoscap_diff_port is pactiv tap.
pmoscap_bulk_cont = cont_drw.and(pmoscap_diff_port)
nmoscap_bulk_cont = cont_drw.and(nmoscap_diff_port)
connect(pmoscap_diff_port, pmoscap_bulk_cont)
connect(pmoscap_bulk_port, pmoscap_bulk_cont)
connect(pmoscap_bulk_cont, metal1_con)
connect(nmoscap_diff_port, nmoscap_bulk_cont)
connect(nmoscap_bulk_port, nmoscap_bulk_cont)
connect(nmoscap_bulk_cont, metal1_con)
"""


def prepare_deck(work: str) -> str:
    # Mirror PDK depth so run_lvs.py parents[5] → <work>/pdks/versions.txt.
    dst = os.path.join(
        work, "pdks", "ihp-sg13g2", "libs.tech", "klayout", "tech", "lvs")
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copytree(PDK_LVS_DIR, dst)
    shutil.copy2(PDK_VERSIONS, os.path.join(work, "pdks", "versions.txt"))
    cap = os.path.join(dst, "rule_decks", "cap_connections.lvs")
    text = open(cap).read()
    text = _STOCK_BULK_DROP.sub(
        "# Heimdall: stock bulk soft-connect removed (see patch below)", text)
    with open(cap, "w") as fh:
        fh.write(text)
        fh.write(PATCH)
    return os.path.join(dst, "run_lvs.py")


def main() -> int:
    fwd = sys.argv[1:]
    if not fwd:
        print("usage: lvs_moscap_metal_bulk.py [run_lvs.py args...]",
              file=sys.stderr)
        return 2
    with tempfile.TemporaryDirectory(prefix="heimdall_lvs_") as work:
        runner = prepare_deck(work)
        cmd = ["python3", runner, *fwd]
        print("+", " ".join(cmd), flush=True)
        return subprocess.call(cmd)


if __name__ == "__main__":
    raise SystemExit(main())
