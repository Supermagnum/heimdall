#!/usr/bin/env python3
"""Generate the P4.3 weighted TX FIR DAC, reference bias and filter.

Cell size W/L 8 um / 8 um. Both tap banks are drawn and selected by ref_36.
Negative taps steer the complementary bit.
Run from analog/tx/sch:
  python3 -u gen_p43_sch.py
"""
from __future__ import annotations

import os

HERE = os.path.dirname(os.path.abspath(__file__))

W_CELL = "8u"
L_CELL = "8u"
L_SW = "0.5u"
R_W = "2u"
R_L = "2.76u"
C_W = "230u"
C_L = "230.4u"

W32 = [
    -1, -1, -2, -3, -4, -5, -7, -7, -8, -8, -7, -5, -2, 4, 10, 19, 30, 43,
    58, 75, 94, 113, 134, 154, 175, 194, 211, 227, 239, 248, 254, 256, 254,
    248, 239, 227, 211, 194, 175, 154, 134, 113, 94, 75, 58, 43, 30, 19, 10,
    4, -2, -5, -7, -8, -8, -7, -7, -5, -4, -3, -2, -1, -1,
]
W36 = [
    -3, -2, -3, -3, -4, -5, -5, -5, -5, -4, -3, 0, 3, 7, 13, 19, 28, 37,
    48, 60, 74, 88, 104, 120, 136, 153, 169, 185, 200, 214, 226, 236, 245,
    251, 255, 256, 255, 251, 245, 236, 226, 214, 200, 185, 169, 153, 136,
    120, 104, 88, 74, 60, 48, 37, 28, 19, 13, 7, 3, 0, -3, -4, -5, -5, -5,
    -5, -4, -3, -3, -2, -3,
]
SUM32 = sum(W32)
SUM36 = sum(W36)
N_FLOP = max(len(W32), len(W36))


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
            'C {devices/title.sym} 0 40 0 0 {name=t1 author="HT13G-M P4.3"}'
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
    # Replica of the filter resistor. The servo holds vsense at vref, so the
    # reference current is vref / R. The bandgap that will drive vref is Phase 5.
    sch.res(-40, 40, "rrep", "vsense", "vss", R_W, R_L)
    sch.pmos(80, 40, "mps", "vsense", "vgp", "vdd", "vdd", "20u", "1u", m="8", ng="2")
    # Divide vsense and vref by two so the NMOS pair stays in range at ss / 1.08 V.
    # Long resistors keep the divider load well below the replica current.
    sch.res(-160, 80, "rdiva", "vsense", "vdiv", "2u", "80u")
    sch.res(-160, 160, "rdivb", "vdiv", "vss", "2u", "80u")
    sch.res(-160, 240, "rrefa", "vref", "vrd", "2u", "80u")
    sch.res(-160, 320, "rrefb", "vrd", "vss", "2u", "80u")
    # Full-scale diodes. ref_36 selects the live diode.
    sch.nmos(240, 80, "md32", "vg32", "vg32", "vss", "vss", W_CELL, L_CELL, m=str(SUM32), ng="1")
    sch.nmos(240, 200, "md36", "vg36", "vg36", "vss", "vss", W_CELL, L_CELL, m=str(SUM36), ng="1")
    sch.pmos(240, -40, "mpc32", "vg32", "vgp32", "vdd", "vdd", "20u", "1u", m="8", ng="2")
    sch.pmos(400, -40, "mpc36", "vg36", "vgp36", "vdd", "vdd", "20u", "1u", m="8", ng="2")
    sch.inv(40, 280, "xrefi", "ref_36", "ref_32")
    # Live PMOS gate follows vgp. The idle gate is pulled to vdd so the unused
    # full-scale stack does not fight the hold-down transistor.
    sch.nmos(40, 360, "mg32", "vgp32", "ref_32", "vgp", "vss", "2u", "0.5u")
    sch.pmos(40, 440, "mg32b", "vgp32", "ref_32", "vdd", "vdd", "2u", "0.5u")
    sch.nmos(40, 520, "mg36", "vgp36", "ref_36", "vgp", "vss", "2u", "0.5u")
    sch.pmos(40, 600, "mg36b", "vgp36", "ref_36", "vdd", "vdd", "2u", "0.5u")
    sch.nmos(160, 320, "ms32", "vg", "ref_32", "vg32", "vss", "8u", "0.5u")
    sch.nmos(160, 400, "ms36", "vg", "ref_36", "vg36", "vss", "8u", "0.5u")
    sch.nmos(280, 320, "mh32", "vg32", "ref_36", "vss", "vss", "4u", "0.5u")
    sch.nmos(280, 400, "mh36", "vg36", "ref_32", "vss", "vss", "4u", "0.5u")
    # Servo amplifier. vsense above vref raises vgp and reduces the PMOS current.
    sch.nmos(560, 200, "mtail", "nt", "vb", "vss", "vss", "4u", "2u", m="2")
    sch.nmos(560, 280, "mbias", "vb", "vb", "vss", "vss", "4u", "2u")
    sch.res(560, 360, "rbias", "vdd", "vb", "2u", "8u")
    sch.nmos(700, 160, "minp", "na", "vdiv", "nt", "vss", "8u", "1u", m="4")
    sch.nmos(700, 240, "minn", "vgp", "vrd", "nt", "vss", "8u", "1u", m="4")
    sch.pmos(700, 40, "mpl", "na", "na", "vdd", "vdd", "8u", "1u", m="2")
    sch.pmos(840, 40, "mpr", "vgp", "na", "vdd", "vdd", "8u", "1u", m="2")
    sch.mim(840, 160, "cc", "vgp", "na", "20u", "33u")
    # Cascode reference follows the live full-scale current.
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


def write_channel():
    sch = Sch("tx_fir_ch")
    pins = (
        "din", "clk", "ref_36", "reset_b", "vg", "vcas", "out", "dump", "vdd", "vss",
    )
    for i, pin in enumerate(pins):
        sch.iopin(-260, -40 * i, pin)
    sch.inv(0, -200, "xclki", "clk", "clk_b", drive="8")
    clk_nets = ("clka", "clkb", "clkc", "clkd", "clke", "clkf", "clkg", "clkh")
    for i, net in enumerate(clk_nets):
        sch.buf(160, -200 - 80 * i, "xclk%d" % i, "clk_b", net, drive="8")
    sch.inv(0, -80, "xrefi", "ref_36", "ref_32")
    sch.nmos(-40, 40, "mp32", "vg32", "ref_32", "vg", "vss", "8u", "0.5u")
    sch.nmos(-40, 140, "mn32", "vg32", "ref_36", "vss", "vss", "4u", "0.5u")
    sch.nmos(-40, 240, "mp36", "vg36", "ref_36", "vg", "vss", "8u", "0.5u")
    sch.nmos(-40, 340, "mn36", "vg36", "ref_32", "vss", "vss", "4u", "0.5u")

    def clk_of(index):
        return clk_nets[min(index // 9, len(clk_nets) - 1)]

    sch.flop(520, -200, "xrt", clk_of(0), "din", "b0", "b0n", "reset_b")
    for k in range(1, N_FLOP):
        sch.flop(
            520 + 220 * k, -200, "xd%d" % k, clk_of(k),
            "b%d" % (k - 1), "b%d" % k, "b%dn" % k, "reset_b",
        )

    def place_bank(weights, tag, x0, vg_net, enable):
        for k, wt in enumerate(weights):
            if wt == 0:
                continue
            mag = abs(int(wt))
            y = 80 + 240 * k
            bit = "b%d" % k if wt > 0 else "b%dn" % k
            bitb = "b%dn" % k if wt > 0 else "b%d" % k
            sch.and2(x0, y, "xa%s_%d" % (tag, k), bit, enable, "s%s_%d" % (tag, k))
            # Same buf_16 on every tap, so the switch delay does not follow the weight.
            sch.buf(x0 + 200, y, "xb%s_%d" % (tag, k), "s%s_%d" % (tag, k), "g%s_%d" % (tag, k), drive="16")
            sch.inv(x0 + 360, y, "xi%s_%d" % (tag, k), "g%s_%d" % (tag, k), "g%s_%dn" % (tag, k), drive="16")
            sch.nmos(x0 + 560, y, "ms%s_%d" % (tag, k), "n%s_%d" % (tag, k), vg_net, "vss", "vss", W_CELL, L_CELL, m=str(mag))
            sch.nmos(x0 + 720, y, "mc%s_%d" % (tag, k), "w%s_%d" % (tag, k), "vcas", "n%s_%d" % (tag, k), "vss", W_CELL, L_CELL, m=str(mag))
            sch.nmos(x0 + 880, y - 40, "mo%s_%d" % (tag, k), "out", "g%s_%d" % (tag, k), "w%s_%d" % (tag, k), "vss", W_CELL, L_SW, m=str(mag))
            sch.nmos(x0 + 880, y + 40, "md%s_%d" % (tag, k), "dump", "g%s_%dn" % (tag, k), "w%s_%d" % (tag, k), "vss", W_CELL, L_SW, m=str(mag))

    place_bank(W32, "32", 200, "vg32", "ref_32")
    place_bank(W36, "36", 1400, "vg36", "ref_36")
    sch.write(os.path.join(HERE, "tx_fir_ch.sch"))
    write_sym(os.path.join(HERE, "tx_fir_ch.sym"), "tx_fir_ch", list(pins))


def write_filt():
    sch = Sch("tx_fir_filt")
    for i, pin in enumerate(("out", "vdd", "vss")):
        sch.iopin(-200, -40 * i, pin)
    sch.res(0, 0, "r1", "vdd", "out", R_W, R_L)
    sch.mim(180, 0, "c1", "out", "vss", C_W, C_L)
    sch.write(os.path.join(HERE, "tx_fir_filt.sch"))
    write_sym(os.path.join(HERE, "tx_fir_filt.sym"), "tx_fir_filt", ["out", "vdd", "vss"])


def write_top():
    sch = Sch("tx_fir_dac")
    pins = (
        "dac_i", "dac_q", "clk", "ref_36", "reset_b", "vref",
        "vg", "vcas", "out_i", "out_q", "vdd", "vss",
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
        "vg": "vg", "vcas": "vcas", "out": "out_i", "dump": "vdd", "vdd": "vdd", "vss": "vss",
    }))
    sch.inst("tx_fir_ch.sym", 280, 200, "xchq", left_pins_named(ch_pins, {
        "din": "dac_q", "clk": "clk", "ref_36": "ref_36", "reset_b": "reset_b",
        "vg": "vg", "vcas": "vcas", "out": "out_q", "dump": "vdd", "vdd": "vdd", "vss": "vss",
    }))
    filt_pins = ("out", "vdd", "vss")
    sch.inst("tx_fir_filt.sym", 620, -200, "xfi", left_pins_named(filt_pins, {
        "out": "out_i", "vdd": "vdd", "vss": "vss",
    }))
    sch.inst("tx_fir_filt.sym", 620, 200, "xfq", left_pins_named(filt_pins, {
        "out": "out_q", "vdd": "vdd", "vss": "vss",
    }))
    sch.write(os.path.join(HERE, "tx_fir_dac.sch"))
    write_sym(os.path.join(HERE, "tx_fir_dac.sym"), "tx_fir_dac", list(pins))


def main():
    if SUM32 != 4700 or SUM36 != 5914:
        raise SystemExit("tap sums changed: %d %d" % (SUM32, SUM36))
    write_cell()
    write_bias()
    write_channel()
    write_filt()
    write_top()
    print("wrote schematics in", HERE)
    print("sum32", SUM32, "sum36", SUM36, "flops", N_FLOP)


if __name__ == "__main__":
    main()
