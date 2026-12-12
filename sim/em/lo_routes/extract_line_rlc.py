#!/usr/bin/env python3
"""Series R/L and shunt C of a 2-port line from a Palace port-S.csv.

Y = (1/Z0) (I - S) (I + S)^{-1}, Z0 = 50 ohm.
T-model: Z_series = -1/Y21, Y_shunt (each end) = Y11 + Y21.
No port de-embedding. Length is the drawn TopMetal1 length.
"""
import json
import math
import sys

import numpy as np

Z0 = 50.0


def load_palace(path):
    rows = []
    with open(path) as handle:
        for raw in handle:
            line = raw.strip()
            if not line or line.startswith("f"):
                continue
            parts = [float(x) for x in line.split(",")]
            f = parts[0] * 1e9
            def cx(i_mag, i_ang):
                mag = 10 ** (parts[i_mag] / 20.0)
                ang = math.radians(parts[i_ang])
                return mag * complex(math.cos(ang), math.sin(ang))
            # columns: f, |S11|, arg11, |S21|, arg21, |S12|, arg12, |S22|, arg22
            s11 = cx(1, 2)
            s21 = cx(3, 4)
            s12 = cx(5, 6)
            s22 = cx(7, 8)
            rows.append((f, s11, s21, s12, s22))
    return rows


def rlc(f, s11, s21, s12, s22, length_m):
    s = np.array([[s11, s12], [s21, s22]], dtype=complex)
    eye = np.eye(2)
    y = (1.0 / Z0) * (eye - s) @ np.linalg.inv(eye + s)
    z_series = -1.0 / y[1, 0]
    y_shunt = y[0, 0] + y[1, 0]
    omega = 2 * math.pi * f
    r = float(z_series.real)
    l = float(z_series.imag / omega)
    c = float(y_shunt.imag / omega)
    g = float(y_shunt.real)
    return {
        "f_Hz": f,
        "R_ohm": r,
        "L_nH": l * 1e9,
        "C_fF": c * 1e15,
        "G_uS": g * 1e6,
        "R_per_um": r / (length_m * 1e6),
        "L_nH_per_mm": (l * 1e9) / (length_m * 1e3),
        "C_fF_per_um": (c * 1e15) / (length_m * 1e6),
    }


def main():
    path = sys.argv[1]
    length_um = float(sys.argv[2]) if len(sys.argv) > 2 else 400.0
    out = []
    for row in load_palace(path):
        out.append(rlc(*row, length_um * 1e-6))
    json.dump(out, sys.stdout, indent=2)
    sys.stdout.write("\n")


if __name__ == "__main__":
    main()
