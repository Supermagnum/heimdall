#!/usr/bin/env python3
"""P2.7.4 vr_lo_cout leaf — 100 pF thin-ox MOS array [decisions 2026-12-10].

10 × moscap_n 30/30. Gate (vout) on the north face; diffusion/body (gnd face)
via the PCell SUB bar Cont+M1 strapped to the gnd face pin. No TEXT-63 SUB
net-naming label [decisions 2026-12-13 moscap taps].
Per-row M2 east/west spines — never a vertical M2 through an upper-row device.
"""
from __future__ import annotations

import gzip
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)

sys.path[:0] = [
    "/foss/pdks/ihp-sg13g2/libs.tech/klayout/python",
    "/foss/pdks/ihp-sg13g2/libs.tech/klayout/python/pycell4klayout-api/source/python",
]
import pya  # noqa: E402
import sg13g2_pycell_lib  # noqa: E402

DBU = 0.001
N_COUT = 10
MOS_CAP_WL = "30.0u"
COX_FF_UM2 = 8.0  # [HAND]; PDK C at V_LO measured separately


def um(x: float) -> int:
    return int(round(float(x) / DBU))


class B:
    def __init__(self):
        self.ly = pya.Layout()
        self.ly.dbu = DBU
        self.ly.technology_name = "sg13g2"
        self.lib = pya.Library.library_by_name("SG13_dev", "sg13g2")
        self.lib_ly = self.lib.layout()
        self.m1 = self.ly.layer(8, 0)
        self.m1pin = self.ly.layer(8, 2)
        self.m1txt = self.ly.layer(8, 25)
        self.m2 = self.ly.layer(10, 0)
        self.m2pin = self.ly.layer(10, 2)
        self.m2txt = self.ly.layer(10, 25)
        self.text63 = self.ly.layer(63, 0)
        self.log = []
        self.area = None
        self.c_pf = None
        self.faces = {}

    def say(self, s=""):
        print(s, flush=True)
        self.log.append(s)

    def pcell(self, name, params):
        return self.ly.add_pcell_variant(
            self.lib, self.lib_ly.pcell_declaration(name).id(), params)

    def place(self, parent, cid, x, y):
        t = pya.Trans(pya.Trans.R0, um(x), um(y))
        parent.insert(pya.CellInstArray(cid, t))
        return self.ly.cell(cid).bbox().transformed(t).to_dtype(self.ly.dbu), t

    def pin_m1(self, cell, x, y, name):
        cell.shapes(self.m1).insert(pya.DBox(x - 0.25, y - 0.25, x + 0.25, y + 0.25))
        cell.shapes(self.m1pin).insert(pya.DBox(x - 0.2, y - 0.2, x + 0.2, y + 0.2))
        cell.shapes(self.m1txt).insert(pya.DText(name, pya.DTrans(x, y)))

    def pin_m2(self, cell, x, y, name, label=True):
        """Signal/gnd face pin on M2 [join rule]."""
        cell.shapes(self.m2).insert(pya.DBox(x - 0.30, y - 0.30, x + 0.30, y + 0.30))
        if label:
            cell.shapes(self.m2pin).insert(pya.DBox(x - 0.25, y - 0.25, x + 0.25, y + 0.25))
            cell.shapes(self.m2txt).insert(pya.DText(name, pya.DTrans(x, y)))

    def box_m1(self, cell, x0, y0, x1, y1):
        cell.shapes(self.m1).insert(pya.DBox(
            min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)))

    def box_m2(self, cell, x0, y0, x1, y1):
        cell.shapes(self.m2).insert(pya.DBox(
            min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)))

    def _via12(self, c, vs12, x, y):
        e = 0.34
        self.box_m1(c, x - e, y - e, x + e, y + e)
        self.box_m2(c, x - e, y - e, x + e, y + e)
        self.place(c, vs12, x, y)

    def _m1_horiz(self, cid, trans):
        out = []
        for s in self.ly.cell(cid).shapes(self.m1).each():
            if s.is_box():
                b = s.bbox().transformed(trans).to_dtype(self.ly.dbu)
                if b.width() > 2.0 * max(b.height(), 1e-9):
                    out.append(b)
        return out

    def build_vr_lo_cout(self):
        c = self.ly.create_cell("vr_lo_cout")
        vs12 = self.pcell("via_stack", {
            "b_layer": "Metal1", "t_layer": "Metal2",
            "vn_columns": 1, "vn_rows": 1,
        })
        mos = self.pcell("moscap_n", {
            "w": MOS_CAP_WL, "l": MOS_CAP_WL, "m": 1,
        })
        mloc = self.ly.cell(mos).bbox().to_dtype(self.ly.dbu)
        pitch_x = mloc.width() + 4.0
        pitch_y = mloc.height() + 4.0
        caps = []
        for i in range(N_COUT):
            row, col = divmod(i, 5)
            cx = col * pitch_x
            cy = row * pitch_y
            bb, tm = self.place(c, mos, cx - mloc.left, cy - mloc.bottom)
            horiz = self._m1_horiz(mos, tm)
            # Top horiz = G pin; bottom-most horiz = SUB pin [PDK moscap_n].
            gate = max(horiz, key=lambda b: b.top)
            sub = min(horiz, key=lambda b: b.bottom)
            caps.append({"bb": bb, "gate": gate, "sub": sub, "row": row})
            # Name bulk via Metal1 pin text on the tap bar (not TEXT-63 SUB).
            sx = 0.5 * (sub.left + sub.right)
            sy = 0.5 * (sub.bottom + sub.top)
            c.shapes(self.m1txt).insert(pya.DText("gnd", pya.DTrans(sx, sy)))

        array_l = min(t["bb"].left for t in caps)
        array_r = max(t["bb"].right for t in caps)
        array_b = min(t["bb"].bottom for t in caps)
        array_t = max(t["bb"].top for t in caps)

        # East spine for gates (vout) — outside all PCells.
        x_vout_sp = array_r + 3.0
        y_vout = array_t + 3.0
        gate_ys = []
        for t in caps:
            gx = 0.5 * (t["gate"].left + t["gate"].right)
            gy = 0.5 * (t["gate"].bottom + t["gate"].top)
            gate_ys.append(gy)
            self._via12(c, vs12, gx, gy)
            self.box_m2(c, gx - 0.10, gy - 0.30, x_vout_sp + 0.30, gy + 0.30)
        self.box_m2(c, x_vout_sp - 0.30, min(gate_ys) - 0.30,
                    x_vout_sp + 0.30, y_vout + 0.40)
        self.box_m2(c, x_vout_sp - 0.40, y_vout,
                    x_vout_sp + 1.20, y_vout + 0.60)
        # M2 face pin north of spine [join rule]; Via12 already on gates inside
        fy_vout = y_vout + 1.20
        self.box_m2(c, x_vout_sp + 0.10, y_vout,
                    x_vout_sp + 0.70, fy_vout + 0.40)
        self.pin_m2(c, x_vout_sp + 0.40, fy_vout, "vout")
        self.faces["vout"] = (x_vout_sp + 0.40, fy_vout)

        # West spine for SUB bars → south face pin labeled gnd [join face].
        # Via12 must NOT sit on the SUB bar: the pad closes to within <0.18 µm
        # of the bottom gate M1 (M1.b) [DRC]. Strap M1 west, via at the spine.
        x_gnd_sp = array_l - 3.0
        y_gnd = array_b - 3.0
        sub_ys = []
        for t in caps:
            sx = 0.5 * (t["sub"].left + t["sub"].right)
            sy = 0.5 * (t["sub"].bottom + t["sub"].top)
            sub_ys.append(sy)
            # M1 strap from SUB bar to west spine (no via on the bar).
            self.box_m1(c, t["sub"].left, t["sub"].bottom,
                        t["sub"].right, t["sub"].top)
            self.box_m1(c, x_gnd_sp - 0.30, sy - 0.13, t["sub"].left + 0.10,
                        sy + 0.13)
            self._via12(c, vs12, x_gnd_sp, sy)
            self.box_m2(c, x_gnd_sp - 0.30, sy - 0.30, x_gnd_sp + 0.30, sy + 0.30)
        self.box_m2(c, x_gnd_sp - 0.30, y_gnd - 0.10,
                    x_gnd_sp + 0.30, max(sub_ys) + 0.30)
        self.box_m2(c, x_gnd_sp - 0.40, y_gnd - 0.40,
                    x_gnd_sp + 0.40, y_gnd + 0.40)
        # M2 face pin south of spine [join rule]; Via12 already on west spine
        fy_gnd = y_gnd - 1.20
        self.box_m2(c, x_gnd_sp - 0.40, fy_gnd - 0.10,
                    x_gnd_sp + 0.40, y_gnd + 0.40)
        self.pin_m2(c, x_gnd_sp, fy_gnd, "gnd")
        self.faces["gnd"] = (x_gnd_sp, fy_gnd)

        w_u = float(MOS_CAP_WL.rstrip("u"))
        self.c_pf = N_COUT * w_u * w_u * COX_FF_UM2 * 1e-3
        bb = c.bbox().to_dtype(self.ly.dbu)
        self.area = bb.width() * bb.height() * 1e-6
        self.say(
            f"vr_lo_cout n={N_COUT} w=l={MOS_CAP_WL} "
            f"C≈{self.c_pf:.1f} pF @Cox={COX_FF_UM2} fF/µm² [HAND]; "
            f"bbox {bb} area={self.area:.4f} mm2")
        self.say(
            f"faces: vout=({self.faces['vout'][0]:.1f},"
            f"{self.faces['vout'][1]:.1f}) "
            f"gnd=({self.faces['gnd'][0]:.1f},"
            f"{self.faces['gnd'][1]:.1f})")
        self.say("LVS body net named gnd via M1 tap text; face pin gnd [GDS]")
        return c.cell_index()

    def write_cell(self, name, cid):
        tmp = pya.Layout()
        tmp.dbu = self.ly.dbu
        tc = tmp.create_cell(name)
        tc.copy_tree(self.ly.cell(cid))
        gds = os.path.join(OUT, f"{name}.gds")
        tmp.write(gds)
        with open(gds, "rb") as fi, gzip.open(gds + ".gz", "wb") as fo:
            shutil.copyfileobj(fi, fo)
        bb = self.ly.cell(cid).bbox().to_dtype(self.ly.dbu)
        area = bb.width() * bb.height() * 1e-6
        self.say(f"wrote {gds} bbox={bb} area={area:.4f} mm2")
        return gds, area, bb

    def write_spice(self):
        # KLayout custom_reader expects C-element moscap (not X) [PDK].
        caps = "".join(
            f"Cxout{i} vout gnd sg13_moscap_n w={MOS_CAP_WL} l={MOS_CAP_WL} m=1\n"
            for i in range(N_COUT))
        text = f"""* P2.7.4 vr_lo_cout leaf [SCH 10x moscap_n 30/30]
.subckt vr_lo_cout vout gnd
{caps}.ends
"""
        open(os.path.join(OUT, "vr_lo_cout.spice"), "w").write(text)
        self.say("wrote vr_lo_cout.spice (C-element moscap)")


def check_cout_count():
    gds = os.path.join(OUT, "vr_lo_cout.gds")
    ly = pya.Layout()
    ly.read(gds)
    n = 0

    def walk(cell):
        nonlocal n
        for inst in cell.each_inst():
            ch = ly.cell(inst.cell_index)
            if "moscap" in ch.name.lower():
                n += 1
            walk(ch)

    walk(ly.top_cell())
    ok = n == N_COUT
    open(os.path.join(OUT, "summary_finger_check_vr_lo_cout.txt"), "w").write(
        f"# vr_lo_cout device equality [TOOL]\n"
        f"moscap_n_count={n} expect={N_COUT}\n"
        f"All match: {'yes' if ok else 'NO'}\n"
    )
    print(f"moscap count {n} expect {N_COUT} {'PASS' if ok else 'FAIL'}")
    return ok


def measure_c_pdk():
    """C at V_LO via vacask AC [PDK]; fall back to HAND if vacask missing."""
    try:
        from vacask.rawfile import rawread  # noqa: F401
    except Exception as e:
        open(os.path.join(OUT, "summary_vr_lo_cout_C.txt"), "w").write(
            f"C_at_V_LO=n/a vacask_import_fail={e!r} [TOOL]\n"
            f"C_HAND_pF={N_COUT * 30.0 * 30.0 * COX_FF_UM2 * 1e-3:.2f}\n"
        )
        return None
    script = os.path.join(
        os.path.dirname(HERE), "..", "ldo", "run_vr_lo_cout_build.py")
    # Inline minimal measure matching ldo helper.
    sim = f"""parameters title="vr_lo_cout_C"
include "sg13g2_vacask_common.lib"
include "cornerMOSCAP.lib" section=moscap_tt
load "resistor.osdi"
load "capacitor.osdi"
model resistor resistor
model capacitor capacitor
model vsource vsource
vb (vout 0) vsource dc=1.2 mag=1
"""
    for i in range(N_COUT):
        sim += (
            f"Xmc{i} (vout 0) sg13_moscap_n "
            f"w=30u l=30u m=1\n"
        )
    sim += """
control
  abort always
  options temp=27 reltol=1e-6 rawfile="binary" strictsave=1
  save di(vb)
  analysis ac1 ac values=[1e6]
endc
"""
    open(os.path.join(OUT, "vr_lo_cout_C.sim"), "w").write(sim)
    log = os.path.join(OUT, "vr_lo_cout_C.log")
    r = subprocess.run(
        ["vacask", "vr_lo_cout_C.sim"], cwd=OUT,
        stdout=open(log, "w"), stderr=subprocess.STDOUT)
    if r.returncode != 0:
        open(os.path.join(OUT, "summary_vr_lo_cout_C.txt"), "w").write(
            f"C_at_V_LO=n/a vacask_exit={r.returncode} [TOOL]\n"
            f"log={log}\n"
        )
        return None
    import math
    import numpy as np
    from vacask.rawfile import rawread
    d = rawread(os.path.join(OUT, "ac1.raw")).get()
    freq = float(np.real(np.asarray(d["frequency"]).ravel()[0]))
    i = None
    for k in d.names:
        if k != "frequency":
            i = complex(np.asarray(d[k]).ravel()[0])
            break
    c_f = abs(i.imag) / (2 * math.pi * freq)
    c_pf = c_f * 1e12
    open(os.path.join(OUT, "summary_vr_lo_cout_C.txt"), "w").write(
        f"C_at_V_LO_pF={c_pf:.2f} f={freq:.0f}Hz Vdc=1.2 temp=27 [PDK]\n"
        f"n={N_COUT} w=l=30u\n"
    )
    print(f"C at V_LO ≈ {c_pf:.2f} pF [PDK]")
    return c_pf


def main():
    b = B()
    cid = b.build_vr_lo_cout()
    b.write_spice()
    gds, area, bb = b.write_cell("vr_lo_cout", cid)
    open(os.path.join(OUT, "summary_build_vr_lo_cout.txt"), "w").write(
        f"gds={gds}\narea_mm2={area:.4f}\nbbox={bb}\n"
        f"C_pF_HAND={b.c_pf:.2f}\nCox_fF_um2={COX_FF_UM2}\n"
        f"n={N_COUT} w=l={MOS_CAP_WL}\n"
        f"face_vout={b.faces.get('vout')}\n"
        f"face_gnd={b.faces.get('gnd')}\n"
    )
    prove = subprocess.call(
        [sys.executable, os.path.join(HERE, "run_drc_lvs.py"),
         "--cell", "vr_lo_cout"])
    fing = check_cout_count()
    c_pdk = measure_c_pdk()
    prov = open(os.path.join(OUT, "summary_prove_vr_lo_cout.txt"),
                errors="ignore").read() \
        if os.path.exists(os.path.join(OUT, "summary_prove_vr_lo_cout.txt")) else ""
    drc_ok = "drc_clean=True" in prov
    kl_ok = "klayout=True" in prov
    ng_ok = "netgen=True" in prov
    render_ok = os.path.exists(os.path.join(OUT, "vr_lo_cout.png"))

    ext = os.path.join(OUT, "lvs_vr_lo_cout", "vr_lo_cout_extracted.cir")
    ports = []
    if os.path.exists(ext):
        for ln in open(ext, errors="ignore"):
            s = ln.strip()
            if s.upper().startswith(".SUBCKT VR_LO_COUT"):
                ports = s.split()[2:]
                break
    merged = [p for p in ports if "|" in p]
    # PDK names body SUB; face pin / schematic use gnd. Separate iff vout +
    # (gnd|SUB) present and no pipe short involving vout.
    body = "gnd" if "gnd" in ports else ("SUB" if "SUB" in ports else None)
    vout_ok = "vout" in ports
    separate = bool(vout_ok and body and not any(
        "vout" in p and ("gnd" in p or "SUB" in p) for p in merged))
    open(os.path.join(OUT, "summary_vr_lo_cout_layout.txt"), "w").write(
        f"vr_lo_cout leaf summary [GDS]\n"
        f"gds={gds}\narea_mm2={area:.4f}\n"
        f"C_pF_HAND={b.c_pf:.2f} (Cox={COX_FF_UM2} fF/µm²) [HAND]\n"
        f"C_pF_PDK={c_pdk if c_pdk is not None else 'n/a'} [PDK]\n"
        f"extracted_ports={' '.join(ports) if ports else 'n/a'}\n"
        f"merged={' ; '.join(merged) if merged else 'none'}\n"
        f"vout_gnd_separate="
        f"{'yes' if separate else 'NO'} (body_port={body})\n"
        f"DRC={'PASS' if drc_ok else 'FAIL'}\n"
        f"KLayout_LVS={'PASS' if kl_ok else 'FAIL'}\n"
        f"netgen={'PASS' if ng_ok else 'FAIL'}\n"
        f"fingers={'PASS' if fing else 'FAIL'}\n"
        f"render={'PASS' if render_ok else 'FAIL'}\n"
    )
    return 0 if prove == 0 and fing and separate else 1


if __name__ == "__main__":
    sys.exit(main())
