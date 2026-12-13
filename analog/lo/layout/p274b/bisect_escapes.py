#!/usr/bin/env python3
"""Bisect island face escapes for gnd|vout|vref short [P2.7.8n]."""
from __future__ import annotations

import os
import subprocess
import sys

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
MOSCAP = os.path.abspath(os.path.join(
    os.path.dirname(__file__), "..", "..", "..", "vco", "layout", "p27_vr_lo",
    "lvs_moscap_metal_bulk.py"))


def get_ports(path: str) -> list[str]:
    text: list[str] = []
    started = False
    for ln in open(path):
        if ln.startswith(".SUBCKT"):
            started = True
            text.append(ln.split(None, 1)[1].strip())
            continue
        if started:
            if ln.startswith("+"):
                text.append(ln[1:].strip())
            else:
                break
    return " ".join(text).split()[1:]


def run_one(net: str) -> list[str]:
    env = os.environ.copy()
    env["STRAP_GROUPS"] = "none"
    env["ESCAPE_NETS"] = net
    env.pop("SKIP_ESCAPES", None)
    for script, log in (
            ("build_synth_top.py", f"build_log_esc_{net}.txt"),
            ("build_synth_top_lvs.py", f"build_log_esc_{net}_lvs.txt")):
        with open(os.path.join(OUT, log), "w") as fh:
            subprocess.check_call(
                [sys.executable, "-u", script], env=env,
                stdout=fh, stderr=subprocess.STDOUT)
    lvs_dir = os.path.join(OUT, f"lvs_esc_{net}")
    os.makedirs(lvs_dir, exist_ok=True)
    with open(os.path.join(OUT, f"lvs_klayout_esc_{net}.log"), "w") as fh:
        subprocess.check_call([
            sys.executable, MOSCAP,
            f"--layout={OUT}/synth_top_lvs.gds",
            f"--netlist={OUT}/synth_top.spice",
            "--topcell=synth_top", f"--run_dir={lvs_dir}",
            "--disable_tap_extraction", "--ignore_top_ports_mismatch",
            "--combine_devices", "--top_lvl_pins",
        ], stdout=fh, stderr=subprocess.STDOUT)
    ext = os.path.join(lvs_dir, "synth_top_lvs_extracted.cir")
    return [p for p in get_ports(ext) if "|" in p]


def main() -> int:
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    results = []
    for net in ("vdd", "hold", "nbias", "vref"):
        print(f"==== ESCAPE_NETS={net}", flush=True)
        pipes = run_one(net)
        print(f"  pipes={pipes}", flush=True)
        results.append((net, pipes))
    open(os.path.join(OUT, "summary_escape_bisect.txt"), "w").write(
        "\n".join(f"{n}: {p}" for n, p in results) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
