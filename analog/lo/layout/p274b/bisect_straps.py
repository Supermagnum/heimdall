#!/usr/bin/env python3
"""Re-enable straps group-by-group after escape fix [P2.7.8n]."""
from __future__ import annotations

import os
import subprocess
import sys

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
MOSCAP = os.path.abspath(os.path.join(
    os.path.dirname(__file__), "..", "..", "..", "vco", "layout", "p27_vr_lo",
    "lvs_moscap_metal_bulk.py"))

GROUPS = (
    "none",
    "dig_rip",
    "dig_rip,vdd",
    "dig_rip,vdd,hold",
    "dig_rip,vdd,hold,nbias",
    "dig_rip,vdd,hold,nbias,vref",
)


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


def run_one(tag: str, strap_groups: str) -> tuple[list[str], int | None]:
    env = os.environ.copy()
    env["STRAP_GROUPS"] = strap_groups
    env.pop("ESCAPE_NETS", None)
    env.pop("SKIP_ESCAPES", None)
    for script, log in (
            ("build_synth_top.py", f"build_log_sg_{tag}.txt"),
            ("build_synth_top_lvs.py", f"build_log_sg_{tag}_lvs.txt")):
        with open(os.path.join(OUT, log), "w") as fh:
            subprocess.check_call(
                [sys.executable, "-u", script], env=env,
                stdout=fh, stderr=subprocess.STDOUT)
    lvs_dir = os.path.join(OUT, f"lvs_sg_{tag}")
    os.makedirs(lvs_dir, exist_ok=True)
    with open(os.path.join(OUT, f"lvs_klayout_sg_{tag}.log"), "w") as fh:
        subprocess.check_call([
            sys.executable, MOSCAP,
            f"--layout={OUT}/synth_top_lvs.gds",
            f"--netlist={OUT}/synth_top.spice",
            "--topcell=synth_top", f"--run_dir={lvs_dir}",
            "--disable_tap_extraction", "--ignore_top_ports_mismatch",
            "--combine_devices", "--top_lvl_pins",
        ], stdout=fh, stderr=subprocess.STDOUT)
    ext = os.path.join(lvs_dir, "synth_top_lvs_extracted.cir")
    pipes = [p for p in get_ports(ext) if "|" in p]
    # device count from log if present
    ndev = None
    logp = os.path.join(OUT, f"lvs_klayout_sg_{tag}.log")
    for ln in open(logp, errors="replace"):
        if "Number of devices" in ln or "devices:" in ln.lower():
            pass
    # extracted subckt device lines
    if os.path.isfile(ext):
        ndev = sum(
            1 for ln in open(ext)
            if ln.startswith(("X", "M", "D", "Q", "C", "R"))
            or ln.startswith("+") and False)
    return pipes, ndev


def main() -> int:
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    lines = []
    for sg in GROUPS:
        tag = "none" if sg == "none" else sg.replace(",", "_")
        print(f"==== STRAP_GROUPS={sg}", flush=True)
        pipes, ndev = run_one(tag, sg)
        print(f"  pipes={pipes} ndev~={ndev}", flush=True)
        lines.append(f"{sg}: pipes={pipes} ndev~={ndev}")
    open(os.path.join(OUT, "summary_strap_reenable.txt"), "w").write(
        "\n".join(lines) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
