#!/usr/bin/env python3
"""Generate the shared-bank TX FIR DAC, retimed taps, clock tree and filter.

One cell bank serves 32 MHz and 36 MHz. ref_36 selects the tap length.
Each tap is retimed by its own flip-flop. The clock tree inverts the
input clock, then a root buffer drives four branch buffers. Groups are
5, 5, 5 and 4 flops.
The analog filter is third order: one RC, a buffer, one RC, a buffer, one RC.
Each channel has a matching filter on the complementary summing node.
Cell size W/L 8 um / 8 um.
Run from analog/tx/sch:
  python3 -u gen_p44_sch.py
"""
from __future__ import annotations

import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))

W_CELL = "8u"
L_CELL = "8u"
L_SW = "0.5u"
R_W = "2u"
# 4 kohm class. The schematic corner run measures the drawn resistance.
R_L = "5.53u"
# 33.2 pF at 1.5 fF/um2.
C_W = "148.8u"
C_L = "148.8u"

LEN32 = (5, 13)
LEN36 = (6, 14)


def int_weights(lengths):
    h = np.array([1], dtype=np.int64)
    for length in lengths:
        h = np.convolve(h, np.ones(length, dtype=np.int64))
    return [int(v) for v in h]


W32 = int_weights(LEN32)
W36 = int_weights(LEN36)
SUM32 = sum(W32)
SUM36 = sum(W36)
N_FLOP = len(W36)
W32_PAD = W32 + [0] * (N_FLOP - len(W32))


def header():
    return [
        "v {xschem version=3.4.7 file_version=1.2}",
        "G {}",
        "K {}",
        "V {}",
        "S {}",
        "E {}",
    ]


class Sch:
    def __init__(self, title):
        self.lines = header()
        self.n = 0
        self.lines.append(
            'C {devices/title.sym} 0 40 0 0 {name=t1 author="HT13G-M P4.4"}'
        )
        self.lines.append(
            "C {devices/lab_pin.sym} 220 40 0 0 {name=ttitle lab=%s}" % title
        )

    def uid(self, prefix):
        self.n += 1
        return "%s%d" % (prefix, self.n)

    def lab(self, x, y, net, rot=0):
        name = self.uid("p")
        self.lines.append("N %d %d %d %d {lab=%s}" % (x, y, x, y, net))
        self.lines.append(
            "C {devices/lab_pin.sym} %d %d %d 0 {name=%s sig_type=std_logic lab=%s}"
            % (x, y, rot, name, net)
        )

    def iopin(self, x, y, net):
        name = self.uid("io")
        self.lines.append(
            "C {devices/iopin.sym} %d %d 0 0 {name=%s lab=%s}" % (x, y, name, net)
        )
        self.lab(x, y, net)

    def nmos(self, x, y, name, drain, gate, source, bulk, w, l, m="1", ng="1"):
        self.lines.append(
            "C {sg13g2_pr/sg13_lv_nmos.sym} %d %d 0 0 {name=%s\nw=%s\nl=%s\nng=%s\nm=%s\nmodel=sg13_lv_nmos\nspiceprefix=X\nmm_ok=0\n}"
            % (x, y, name, w, l, ng, m)
        )
        self.lab(x + 20, y - 30, drain)
        self.lab(x - 20, y, gate, rot=1)
        self.lab(x + 20, y + 30, source)
        self.lab(x + 20, y, bulk)

    def pmos(self, x, y, name, drain, gate, source, bulk, w, l, m="1", ng="1"):
        self.lines.append(
            "C {sg13g2_pr/sg13_lv_pmos.sym} %d %d 0 0 {name=%s\nw=%s\nl=%s\nng=%s\nm=%s\nmodel=sg13_lv_pmos\nspiceprefix=X\nmm_ok=0\n}"
            % (x, y, name, w, l, ng, m)
        )
        self.lab(x + 20, y + 30, drain)
        self.lab(x - 20, y, gate, rot=1)
        self.lab(x + 20, y - 30, source)
        self.lab(x + 20, y, bulk)

    def res(self, x, y, name, p, m, w, l):
        self.lines.append(
            "C {sg13g2_pr/rhigh.sym} %d %d 0 0 {name=%s\nw=%s\nl=%s\nm=1\nb=0\nmodel=rhigh\nspiceprefix=X\nmm_ok=0\nbody=vss\n}"
            % (x, y, name, w, l)
        )
        self.lab(x, y - 30, p)
        self.lab(x, y + 30, m)

    def mim(self, x, y, name, top, bot, w, l):
        self.lines.append(
            "C {sg13g2_pr/cap_rfcmim.sym} %d %d 0 0 {name=%s\nw=%s\nl=%s\nwfeed=2u\nm=1\nmodel=cap_rfcmim\nspiceprefix=X\nmm_ok=0\n}"
            % (x, y, name, w, l)
        )
        self.lab(x, y - 30, top)
        self.lab(x, y + 30, bot)
        self.lab(x - 30, y, "vss", rot=1)

    def std(self, sym, x, y, name, pins):
        self.lines.append(
            "C {%s} %d %d 0 0 {name=%s VDD=vdd VSS=vss prefix=sg13g2_}"
            % (sym, x, y, name)
        )
        for dx, dy, net, rot in pins:
            self.lab(x + dx, y + dy, net, rot=rot)

    def flop(self, x, y, name, clk, d, q, qn, reset_b):
        self.std(
            "sg13g2_dfrbp_1.sym",
            x,
            y,
            name,
            (
                (-90, -20, clk, 0),
                (-90, 0, d, 0),
                (-90, 20, reset_b, 0),
                (90, -20, q, 0),
                (90, 0, qn, 0),
            ),
        )

    def inv(self, x, y, name, a, ynet, drive="1"):
        self.std(
            "sg13g2_inv_%s.sym" % drive,
            x,
            y,
            name,
            ((-40, 0, a, 0), (40, 0, ynet, 0)),
        )

    def buf(self, x, y, name, a, ynet, drive="8"):
        self.std(
            "sg13g2_buf_%s.sym" % drive,
            x,
            y,
            name,
            ((-40, 0, a, 0), (40, 0, ynet, 0)),
        )

    def and2(self, x, y, name, a, b, xnet):
        self.std(
            "sg13g2_and2_1.sym",
            x,
            y,
            name,
            ((-60, -20, a, 0), (-60, 20, b, 0), (60, 0, xnet, 0)),
        )

    def inst(self, sym, x, y, name, pins):
        self.lines.append("C {%s} %d %d 0 0 {name=%s\n}" % (sym, x, y, name))
        for dx, dy, net, rot in pins:
            self.lab(x + dx, y + dy, net, rot=rot)

    def write(self, path):
        open(path, "w").write("\n".join(self.lines) + "\n")


def write_sym(path, name, pins):
    lines = [
        "v {xschem version=3.4.7 file_version=1.2}",
        "G {}",
        "K {type=subcircuit",
        "schematic=%s.sch" % name,
        'format="@name @pinlist @symname"',
        'template="name=x1"',
        "}",
        "V {}",
        "S {}",
        "E {}",
        "L 4 -80 -%d 80 -%d {}" % (8 * len(pins), 8 * len(pins)),
        "L 4 -80 %d 80 %d {}" % (8 * len(pins), 8 * len(pins)),
        "L 4 -80 -%d -80 %d {}" % (8 * len(pins), 8 * len(pins)),
        "L 4 80 -%d 80 %d {}" % (8 * len(pins), 8 * len(pins)),
        "T {%s} -60 -8 0 0 0.25 0.25 {}" % name,
        "T {@name} 20 -%d 0 0 0.2 0.2 {}" % (8 * len(pins) - 4),
    ]
    y = -8 * len(pins) + 8
    for pin in pins:
        lines.append("B 5 -82.5 %d -77.5 %d {name=%s dir=inout}" % (y - 2, y + 2, pin))
        lines.append("T {%s} -74 %d 0 0 0.15 0.15 {}" % (pin, y))
        y += 16
    open(path, "w").write("\n".join(lines) + "\n")


def left_pins_named(order, mapping):
    y0 = -8 * len(order) + 8
    pins = []
    for i, name in enumerate(order):
        pins.append((-80, y0 + 16 * i, mapping[name], 0))
    return tuple(pins)


def write_cell():
    sch = Sch("tx_fir_cell")
    pins = ["vg", "vcas", "bit", "bitb", "out", "dump", "vss"]
    for i, pin in enumerate(pins):
        sch.iopin(-200, -40 * i, pin)
    sch.nmos(0, 0, "msrc", "nsrc", "vg", "vss", "vss", W_CELL, L_CELL, m="1")
    sch.nmos(160, 0, "mcas", "sw", "vcas", "nsrc", "vss", W_CELL, L_CELL, m="1")
    sch.nmos(320, -80, "mout", "out", "bit", "sw", "vss", W_CELL, L_SW, m="1")
    sch.nmos(320, 80, "mdump", "dump", "bitb", "sw", "vss", W_CELL, L_SW, m="1")
    sch.write(os.path.join(HERE, "tx_fir_cell.sch"))
    write_sym(os.path.join(HERE, "tx_fir_cell.sym"), "tx_fir_cell", pins)


def write_bias():
    sch = Sch("tx_fir_bias")
    pins = ("vref", "ref_36", "vg", "vcas", "vdd", "vss")
    for i, pin in enumerate(pins):
        sch.iopin(-240, -40 * i, pin)
    # Replica of the first filter resistor. The servo holds vsense at vref.
    # The bandgap that will drive vref is Phase 5.
    sch.res(-40, 40, "rrep", "vsense", "vss", R_W, R_L)
    sch.pmos(80, 40, "mps", "vsense", "vgp", "vdd", "vdd", "20u", "1u", m="8", ng="2")
    sch.res(-160, 80, "rdiva", "vsense", "vdiv", "2u", "80u")
    sch.res(-160, 160, "rdivb", "vdiv", "vss", "2u", "80u")
    sch.res(-160, 240, "rrefa", "vref", "vrd", "2u", "80u")
    sch.res(-160, 320, "rrefb", "vrd", "vss", "2u", "80u")
    sch.nmos(240, 80, "md32", "vg32", "vg32", "vss", "vss", W_CELL, L_CELL, m=str(SUM32), ng="1")
    sch.nmos(240, 200, "md36", "vg36", "vg36", "vss", "vss", W_CELL, L_CELL, m=str(SUM36), ng="1")
    sch.pmos(240, -40, "mpc32", "vg32", "vgp32", "vdd", "vdd", "20u", "1u", m="8", ng="2")
    sch.pmos(400, -40, "mpc36", "vg36", "vgp36", "vdd", "vdd", "20u", "1u", m="8", ng="2")
    sch.inv(40, 280, "xrefi", "ref_36", "ref_32")
    sch.nmos(40, 360, "mg32", "vgp32", "ref_32", "vgp", "vss", "2u", "0.5u")
    sch.pmos(40, 440, "mg32b", "vgp32", "ref_32", "vdd", "vdd", "2u", "0.5u")
    sch.nmos(40, 520, "mg36", "vgp36", "ref_36", "vgp", "vss", "2u", "0.5u")
    sch.pmos(40, 600, "mg36b", "vgp36", "ref_36", "vdd", "vdd", "2u", "0.5u")
    sch.nmos(160, 320, "ms32", "vg", "ref_32", "vg32", "vss", "8u", "0.5u")
    sch.nmos(160, 400, "ms36", "vg", "ref_36", "vg36", "vss", "8u", "0.5u")
    sch.nmos(280, 320, "mh32", "vg32", "ref_36", "vss", "vss", "4u", "0.5u")
    sch.nmos(280, 400, "mh36", "vg36", "ref_32", "vss", "vss", "4u", "0.5u")
    sch.nmos(560, 200, "mtail", "nt", "vb", "vss", "vss", "4u", "2u", m="2")
    sch.nmos(560, 280, "mbias", "vb", "vb", "vss", "vss", "4u", "2u")
    sch.res(560, 360, "rbias", "vdd", "vb", "2u", "8u")
    sch.nmos(700, 160, "minp", "na", "vdiv", "nt", "vss", "8u", "1u", m="4")
    sch.nmos(700, 240, "minn", "vgp", "vrd", "nt", "vss", "8u", "1u", m="4")
    sch.pmos(700, 40, "mpl", "na", "na", "vdd", "vdd", "8u", "1u", m="2")
    sch.pmos(840, 40, "mpr", "vgp", "na", "vdd", "vdd", "8u", "1u", m="2")
    sch.mim(840, 160, "cc", "vgp", "na", "20u", "33u")
    sch.nmos(1000, 80, "mcs32", "ncs32", "vg32", "vss", "vss", W_CELL, L_CELL, m=str(SUM32), ng="1")
    sch.nmos(1000, 200, "mcc32", "vcas32", "vcas32", "ncs32", "vss", W_CELL, L_CELL, m=str(SUM32), ng="1")
    sch.pmos(1000, -40, "mpc_c32", "vcas32", "vgp32", "vdd", "vdd", "20u", "1u", m="8", ng="2")
    sch.nmos(1160, 80, "mcs36", "ncs36", "vg36", "vss", "vss", W_CELL, L_CELL, m=str(SUM36), ng="1")
    sch.nmos(1160, 200, "mcc36", "vcas36", "vcas36", "ncs36", "vss", W_CELL, L_CELL, m=str(SUM36), ng="1")
    sch.pmos(1160, -40, "mpc_c36", "vcas36", "vgp36", "vdd", "vdd", "20u", "1u", m="8", ng="2")
    sch.nmos(1320, 80, "mc32", "vcas", "ref_32", "vcas32", "vss", "8u", "0.5u")
    sch.nmos(1320, 160, "mc36", "vcas", "ref_36", "vcas36", "vss", "8u", "0.5u")
    sch.write(os.path.join(HERE, "tx_fir_bias.sch"))
    write_sym(os.path.join(HERE, "tx_fir_bias.sym"), "tx_fir_bias", list(pins))


def write_buf():
    sch = Sch("tx_fir_buf")
    pins = ("inp", "out", "vdd", "vss")
    for i, pin in enumerate(pins):
        sch.iopin(-240, -40 * i, pin)
    sch.res(-40, 40, "rb", "vdd", "vb", "2u", "20u")
    sch.nmos(80, 40, "mnb", "vb", "vb", "vss", "vss", "8u", "1u")
    sch.nmos(200, 80, "mtail", "nt", "vb", "vss", "vss", "8u", "1u", m="8")
    sch.nmos(320, 40, "minp", "n1", "inp", "nt", "vss", "20u", "0.5u", m="8")
    sch.nmos(320, 140, "minn", "n2", "out", "nt", "vss", "20u", "0.5u", m="8")
    # Wider diode loads lift the first-stage drains so the NMOS pair
    # stays out of triode through the summing-node tone swing.
    sch.pmos(460, 40, "mpl", "n1", "n1", "vdd", "vdd", "16u", "0.5u", m="24")
    sch.pmos(460, 140, "mpr", "n2", "n1", "vdd", "vdd", "16u", "0.5u", m="24")
    sch.nmos(620, 140, "mns", "out", "vb", "vss", "vss", "8u", "1u", m="3")
    sch.pmos(620, 40, "mps", "out", "n1", "vdd", "vdd", "20u", "0.35u", m="20")
    sch.mim(760, 80, "cc", "n1", "out", "20u", "67u")
    sch.write(os.path.join(HERE, "tx_fir_buf.sch"))
    write_sym(os.path.join(HERE, "tx_fir_buf.sym"), "tx_fir_buf", list(pins))


def place_cells(sch, x, y, prefix, mag, bit, bitb, dump="dump"):
    sch.nmos(x, y, "ms%s" % prefix, "n%s" % prefix, "vg", "vss", "vss", W_CELL, L_CELL, m=str(mag))
    sch.nmos(x + 160, y, "mc%s" % prefix, "w%s" % prefix, "vcas", "n%s" % prefix, "vss", W_CELL, L_CELL, m=str(mag))
    sch.nmos(x + 320, y - 40, "mo%s" % prefix, "out", "g%s" % prefix, "w%s" % prefix, "vss", W_CELL, L_SW, m=str(mag))
    sch.nmos(x + 320, y + 40, "md%s" % prefix, dump, "g%sn" % prefix, "w%s" % prefix, "vss", W_CELL, L_SW, m=str(mag))
    sch.buf(x - 280, y, "xb%s" % prefix, bit, "g%s" % prefix, drive="4")
    sch.inv(x - 140, y, "xi%s" % prefix, "g%s" % prefix, "g%sn" % prefix, drive="4")
    # bitb is the complementary flop output. The dump gate is the inverse of
    # the buffered output gate, so bitb is not wired a second time.
    del bitb


def place_cells_dump(sch, x, y, prefix, mag, bit, bitb, dump):
    place_cells(sch, x, y, prefix, mag, bit, bitb, dump=dump)


def write_channel():
    sch = Sch("tx_fir_ch")
    pins = (
        "din", "clk", "ref_36", "reset_b", "vg", "vcas", "out", "dump", "vdd", "vss",
    )
    for i, pin in enumerate(pins):
        sch.iopin(-260, -40 * i, pin)
    # Clock tree: one root, then four branch buffers. Each tap flop
    # clocks from its branch. Groups are 5, 5, 5 and 4 flops.
    sch.inv(0, -280, "xclki", "clk", "clk_b", drive="8")
    sch.buf(160, -280, "xclkr", "clk_b", "clk_r", drive="16")
    for g in range(4):
        sch.buf(400 + 400 * g, -280, "xclkg%d" % g, "clk_r", "clk_g%d" % g, drive="8")
    sch.inv(320, -200, "xref", "ref_36", "ref_32", drive="1")
    sch.flop(400, -200, "xf0", "clk_g0", "din", "b0", "b0n", "reset_b")
    for k in range(1, N_FLOP):
        group = min(k // 5, 3)
        sch.flop(
            400 + 200 * k, -200, "xf%d" % k, "clk_g%d" % group,
            "b%d" % (k - 1), "b%d" % k, "b%dn" % k, "reset_b",
        )
    for k in range(N_FLOP):
        y = 120 + 220 * k
        common = min(W32_PAD[k], W36[k])
        extra = W36[k] - common
        bit = "b%d" % k
        bitb = "b%dn" % k
        if common > 0:
            place_cells(sch, 200, y, "c%d" % k, common, bit, bitb)
        if extra > 0:
            sch.and2(200, y + 100, "xa%d" % k, bit, "ref_36", "e%d" % k)
            # At 32 MHz the unused cells stay off the complementary sum.
            # Their dump current returns to vdd. At 36 MHz the dump joins outn.
            place_cells_dump(sch, 700, y + 100, "e%d" % k, extra, "e%d" % k, bitb, "dx%d" % k)
            sch.nmos(1180, y + 80, "mn%d" % k, "dump", "ref_36", "dx%d" % k, "vss", "8u", "0.5u")
            sch.pmos(1180, y + 140, "mp%d" % k, "dump", "ref_32", "dx%d" % k, "vdd", "8u", "0.5u")
            sch.nmos(1340, y + 80, "mni%d" % k, "vdd", "ref_32", "dx%d" % k, "vss", "8u", "0.5u")
            sch.pmos(1340, y + 140, "mpi%d" % k, "vdd", "ref_36", "dx%d" % k, "vdd", "8u", "0.5u")
    sch.write(os.path.join(HERE, "tx_fir_ch.sch"))
    write_sym(os.path.join(HERE, "tx_fir_ch.sym"), "tx_fir_ch", list(pins))


def write_filt():
    sch = Sch("tx_fir_filt")
    pins = ("inn", "out", "vdd", "vss")
    for i, pin in enumerate(pins):
        sch.iopin(-200, -40 * i, pin)
    sch.res(0, 0, "r1", "vdd", "inn", R_W, R_L)
    sch.mim(160, 0, "c1", "inn", "vss", C_W, C_L)
    buf_pins = ("inp", "out", "vdd", "vss")
    sch.inst("tx_fir_buf.sym", 360, 0, "xb1", left_pins_named(buf_pins, {
        "inp": "inn", "out": "nb1", "vdd": "vdd", "vss": "vss",
    }))
    sch.res(560, 0, "r2", "nb1", "n2", R_W, R_L)
    sch.mim(720, 0, "c2", "n2", "vss", C_W, C_L)
    sch.inst("tx_fir_buf.sym", 920, 0, "xb2", left_pins_named(buf_pins, {
        "inp": "n2", "out": "nb2", "vdd": "vdd", "vss": "vss",
    }))
    sch.res(1120, 0, "r3", "nb2", "out", R_W, R_L)
    sch.mim(1280, 0, "c3", "out", "vss", C_W, C_L)
    sch.write(os.path.join(HERE, "tx_fir_filt.sch"))
    write_sym(os.path.join(HERE, "tx_fir_filt.sym"), "tx_fir_filt", list(pins))


def write_top():
    sch = Sch("tx_fir_dac")
    pins = (
        "dac_i", "dac_q", "clk", "ref_36", "reset_b", "vref",
        "vg", "vcas", "out_i", "out_in", "out_q", "out_qn", "vdd", "vss",
    )
    for i, pin in enumerate(pins):
        sch.iopin(-240, -40 * i, pin)
    bias_pins = ("vref", "ref_36", "vg", "vcas", "vdd", "vss")
    sch.inst(
        "tx_fir_bias.sym", 0, 0, "xbias",
        left_pins_named(bias_pins, {p: p for p in bias_pins}),
    )
    ch_pins = ("din", "clk", "ref_36", "reset_b", "vg", "vcas", "out", "dump", "vdd", "vss")
    sch.inst("tx_fir_ch.sym", 280, -200, "xchi", left_pins_named(ch_pins, {
        "din": "dac_i", "clk": "clk", "ref_36": "ref_36", "reset_b": "reset_b",
        "vg": "vg", "vcas": "vcas", "out": "sum_i", "dump": "sumn_i", "vdd": "vdd", "vss": "vss",
    }))
    sch.inst("tx_fir_ch.sym", 280, 200, "xchq", left_pins_named(ch_pins, {
        "din": "dac_q", "clk": "clk", "ref_36": "ref_36", "reset_b": "reset_b",
        "vg": "vg", "vcas": "vcas", "out": "sum_q", "dump": "sumn_q", "vdd": "vdd", "vss": "vss",
    }))
    filt_pins = ("inn", "out", "vdd", "vss")
    sch.inst("tx_fir_filt.sym", 620, -280, "xfip", left_pins_named(filt_pins, {
        "inn": "sum_i", "out": "out_i", "vdd": "vdd", "vss": "vss",
    }))
    sch.inst("tx_fir_filt.sym", 620, -80, "xfin", left_pins_named(filt_pins, {
        "inn": "sumn_i", "out": "out_in", "vdd": "vdd", "vss": "vss",
    }))
    sch.inst("tx_fir_filt.sym", 620, 160, "xfqp", left_pins_named(filt_pins, {
        "inn": "sum_q", "out": "out_q", "vdd": "vdd", "vss": "vss",
    }))
    sch.inst("tx_fir_filt.sym", 620, 360, "xfqn", left_pins_named(filt_pins, {
        "inn": "sumn_q", "out": "out_qn", "vdd": "vdd", "vss": "vss",
    }))
    sch.write(os.path.join(HERE, "tx_fir_dac.sch"))
    write_sym(os.path.join(HERE, "tx_fir_dac.sym"), "tx_fir_dac", list(pins))


def main():
    if SUM32 != 65 or SUM36 != 84 or N_FLOP != 19:
        raise SystemExit("tap sums changed: %d %d %d" % (SUM32, SUM36, N_FLOP))
    if W32 != [1, 2, 3, 4, 5, 5, 5, 5, 5, 5, 5, 5, 5, 4, 3, 2, 1]:
        raise SystemExit("32 MHz weights changed")
    if W36 != [1, 2, 3, 4, 5, 6, 6, 6, 6, 6, 6, 6, 6, 6, 5, 4, 3, 2, 1]:
        raise SystemExit("36 MHz weights changed")
    write_cell()
    write_bias()
    write_buf()
    write_channel()
    write_filt()
    write_top()
    print("wrote schematics in", HERE)
    print("sum32", SUM32, "sum36", SUM36, "flops", N_FLOP)
    print("w32", W32)
    print("w36", W36)


if __name__ == "__main__":
    main()
