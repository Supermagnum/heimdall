#!/usr/bin/env python3
"""Run IHP KLayout LVS with moscap bulk soft-connected to Metal1.

Stock cap_connections.lvs only soft-connects moscap bulk through TEXT-63
NW*/SUB* labels. That hid missing Cont straps when paired with an NW→vdd
equate. With real n+/p+ Cont under the PCell tap bars strapped to vdd/gnd
Metal1, the bulk_port derived layer must share connectivity with
metal1_con so Metal1 pin text can name the net [decisions 2026-12-13].

This copies the PDK LVS deck into a work directory, appends:

    connect(pmoscap_bulk_port, metal1_con)
    connect(nmoscap_bulk_port, metal1_con)

and runs that copy. The installed PDK tree is not modified.

run_lvs.py resolves versions.txt via Path(__file__).parents[5], so the
work tree mirrors /foss/pdks/ihp-sg13g2/libs.tech/klayout/tech/lvs.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile


PDK_LVS_DIR = "/foss/pdks/ihp-sg13g2/libs.tech/klayout/tech/lvs"
PDK_VERSIONS = "/foss/pdks/versions.txt"
PATCH = """
# Heimdall: moscap bulk shares Metal1 when Cont tap bars are strapped
# [decisions 2026-12-13 moscap_p well taps; island face pins].
connect(pmoscap_bulk_port, metal1_con)
connect(nmoscap_bulk_port, metal1_con)
"""


def prepare_deck(work: str) -> str:
    # Mirror PDK depth so run_lvs.py parents[5] → <work>/pdks/versions.txt.
    dst = os.path.join(
        work, "pdks", "ihp-sg13g2", "libs.tech", "klayout", "tech", "lvs")
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copytree(PDK_LVS_DIR, dst)
    shutil.copy2(PDK_VERSIONS, os.path.join(work, "pdks", "versions.txt"))
    cap = os.path.join(dst, "rule_decks", "cap_connections.lvs")
    with open(cap, "a") as fh:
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
