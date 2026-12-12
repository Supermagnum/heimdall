#!/usr/bin/env python3
"""Two-length de-embed of the TopMetal1 line Palace runs.

Pi-model: Y11 + Y21 is one shunt (half the line C). Series Z = -1/Y21.
Per-length values are (result_400 - result_200) / 200 µm, which removes
the port contribution that does not scale with length.
"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import extract_line_rlc as E

Z0 = 50.0


def yz(path):
    out = []
    for f, s11, s21, s12, s22 in E.load_palace(path):
        s = np.array([[s11, s12], [s21, s22]], dtype=complex)
        eye = np.eye(2)
        y = (1.0 / Z0) * (eye - s) @ np.linalg.inv(eye + s)
        z_series = -1.0 / y[1, 0]
        y_half = y[0, 0] + y[1, 0]
        out.append((f, z_series, y_half))
    return out


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    a = yz(os.path.join(here, "line_400_portS.csv"))
    b = yz(os.path.join(here, "line_200_portS.csv"))
    d_l_m = 200e-6
    print("f_GHz  R_ohm_per_um  L_nH_per_mm  C_fF_per_um")
    for (f1, z1, yh1), (f2, z2, yh2) in zip(a, b):
        if abs(f1 - f2) / f1 > 1e-6:
            raise SystemExit(f"frequency mismatch {f1} {f2}")
        z_per = (z1 - z2) / d_l_m
        # total shunt Y scales; each stored value is Y/2
        y_per = 2.0 * (yh1 - yh2) / d_l_m
        w = 2 * math.pi * f1
        r_per_um = z_per.real / 1e6
        l_nH_per_mm = (z_per.imag / w) * 1e6
        c_fF_per_um = (y_per.imag / w) * 1e15 / 1e6
        print(f"{f1/1e9:.2f}  {r_per_um:.5f}  {l_nH_per_mm:.4f}  {c_fF_per_um:.4f}")


if __name__ == "__main__":
    main()
