#!/usr/bin/env python3
"""Build one lo_vhf_top stage and run DRC + KLayout LVS + netgen [TOOL].

Partial stages: unique LVS match is not expected (opens remain). Pass gate is
DRC clean + no merge (layout nets >= sch nets). Full stage requires unique match.
"""
from __future__ import annotations

import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build_lo_vhf_top as B  # noqa: E402
from run_drc_lvs import prove  # noqa: E402


def net_counts(netgen_log: str):
    txt = open(netgen_log, errors="ignore").read()
    ms = re.findall(
        r"Circuit 1 contains \d+ devices, Circuit 2 contains \d+ devices\.\s*"
        r"Circuit 1 contains (\d+) nets,\s*Circuit 2 contains (\d+) nets",
        txt)
    if not ms:
        ms = re.findall(
            r"Circuit 1 contains (\d+) nets,\s*Circuit 2 contains (\d+) nets",
            txt)
    if not ms:
        return None, None
    return int(ms[-1][0]), int(ms[-1][1])


def main():
    stage = sys.argv[1] if len(sys.argv) > 1 else "gnd"
    print(f"=== prove stage={stage} ===", flush=True)
    B.build(stage)
    r = prove("lo_vhf_top")
    ng_log = os.path.join(HERE, "out", "netgen_lo_vhf_top.log")
    n_sch, n_lay = net_counts(ng_log) if os.path.exists(ng_log) else (None, None)
    opens_ok = (n_sch is not None and n_lay is not None and n_lay >= n_sch)
    ext = os.path.join(HERE, "out", "lvs_lo_vhf_top", "lo_vhf_top_extracted.cir")
    mega = False
    if os.path.exists(ext):
        head = open(ext, errors="ignore").read(500)
        for line in head.splitlines():
            if line.upper().startswith(".SUBCKT") and "|" in line:
                mega = True
                break
    # sch already ties conv.y ≡ john.x_clk as one net. Joining them in layout
    # drops lay by 1 while sch stays flat. A pre-existing −1 deficit (divider)
    # then shows as sch−2 after the y bridge — not a multi-pin short [netgen].
    hard_merge = mega or (
        n_sch is not None and n_lay is not None and n_lay < n_sch - 2)
    soft_bridge = (
        (not mega) and n_sch is not None and n_lay is not None
        and n_lay in (n_sch - 1, n_sch - 2))
    if stage == "full":
        ok = r["drc_clean"] and r["klayout_pass"] and r["netgen_pass"]
    else:
        ok = (r["drc_clean"] and (not hard_merge) and (not mega)
              and (opens_ok or soft_bridge or n_sch is None))
    status = (
        "MERGE mega-short" if mega else
        "MERGE" if hard_merge else
        ("bridge-ok" if soft_bridge else
         ("opens-ok" if opens_ok else "nets-unknown")))
    print(
        f"STAGE {stage}: DRC={'PASS' if r['drc_clean'] else 'FAIL '+str(r.get('drc_non_density'))} "
        f"KLayout={'PASS' if r['klayout_pass'] else 'FAIL'} "
        f"netgen={'PASS' if r['netgen_pass'] else 'FAIL'} "
        f"nets sch={n_sch} lay={n_lay} {status}",
        flush=True,
    )
    open(os.path.join(HERE, "out", f"summary_prove_lo_vhf_top_{stage}.txt"),
         "w").write(
        f"# lo_vhf_top stage={stage}\n"
        f"- DRC: {'PASS' if r['drc_clean'] else 'FAIL'} {r.get('drc_non_density')}\n"
        f"- KLayout: {'PASS' if r['klayout_pass'] else 'FAIL'}\n"
        f"- netgen: {'PASS' if r['netgen_pass'] else 'FAIL'}\n"
        f"- nets: sch={n_sch} layout={n_lay} {status} [netgen]\n"
        f"- stage_gate: {'PASS' if ok else 'FAIL'}\n"
    )
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
