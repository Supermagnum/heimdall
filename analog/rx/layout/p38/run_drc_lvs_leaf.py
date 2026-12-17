#!/usr/bin/env python3
"""P3.8d — DRC + unique LVS for one LNA leaf cell (bias/att/core)."""
from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import run_drc_lvs_rx_lna as R  # noqa: E402


def main() -> int:
    if len(sys.argv) < 2:
        print("usage: run_drc_lvs_leaf.py <cell>", flush=True)
        return 2
    R.CELL = sys.argv[1]
    return R.main()


if __name__ == "__main__":
    raise SystemExit(main())
