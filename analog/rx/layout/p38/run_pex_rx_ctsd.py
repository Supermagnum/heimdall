#!/usr/bin/env python3
"""P3.9d — Magic RC extract of rx_ctsd [PEX-RC]."""
from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import run_pex_rx_tia as P  # noqa: E402

P.CELLS = ("rx_ctsd",)


if __name__ == "__main__":
    raise SystemExit(P.main())
