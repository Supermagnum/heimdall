#!/usr/bin/env python3
"""Odd-mode C, and the open-stub R/L, from the tank-feed Palace 2-port.

Port 1 is the tank end of tp, port 2 the tank end of tn. Both far ends
are open. Odd mode (Vn = -Vp): C_side = Im(Y11 - Y12) / ω.
That is Cg + 2 Cm, the capacitance each tank node sees when driven
differentially.
"""
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import extract_line_rlc as E

Z0 = 50.0


def main():
    path = sys.argv[1]
    rows = []
    for f, s11, s21, s12, s22 in E.load_palace(path):
        s = np.array([[s11, s12], [s21, s22]], dtype=complex)
        y = (1.0 / Z0) * (np.eye(2) - s) @ np.linalg.inv(np.eye(2) + s)
        w = 2 * math.pi * f
        # Port 2 open: input C of tp with tn floating.
        y_open_1 = y[0, 0] - y[0, 1] * y[1, 0] / y[1, 1]
        y_open_2 = y[1, 1] - y[1, 0] * y[0, 1] / y[0, 0]
        c_odd_1 = (y[0, 0] - y[0, 1]).imag / w
        c_odd_2 = (y[1, 1] - y[1, 0]).imag / w
        rows.append({
            "f_GHz": f / 1e9,
            "Ceq_tp_open_fF": y_open_1.imag / w * 1e15,
            "Ceq_tn_open_fF": y_open_2.imag / w * 1e15,
            "Codd_tp_fF": c_odd_1 * 1e15,
            "Codd_tn_fF": c_odd_2 * 1e15,
            "Rodd_tp_ohm": (1.0 / (y[0, 0] - y[0, 1])).real,
            "Rodd_tn_ohm": (1.0 / (y[1, 1] - y[1, 0])).real,
            "S21_dB": 20 * math.log10(abs(s21) + 1e-30),
        })
    json.dump(rows, sys.stdout, indent=2)
    sys.stdout.write("\n")


if __name__ == "__main__":
    main()
