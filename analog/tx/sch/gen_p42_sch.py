#!/usr/bin/env python3
"""Generate the P4.2 TX FIR DAC and filter schematics.

Cell size W/L 8 um / 8 um is the P4.2 mismatch choice.
Run from analog/tx/sch:
  python3 -u gen_p42_sch.py
"""
from __future__ import annotations

import os

HERE = os.path.dirname(os.path.abspath(__file__))

W_CELL = "8u"
L_CELL = "8u"
L_SW = "0.5u"
# Starting values. The simulation script trims R and C to the measured corner.
R_W = "2u"
R_L = "2.76u"
C_W = "230u"
C_L = "230.4u"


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
            'C {devices/title.sym} 0 40 0 0 {name=t1 author="HT13G-M P4.2"}'
        )
        self.lines.append(
            "C {devices/lab_pin.sym} 220 40 0 0 {name=ttitle lab=%s}" % title
        )

    def uid(self, prefix):
        self.n += 1
        return "%s%d" % (prefix, self.n)

    def wire(self, x1, y1, x2, y2, net):
        self.lines.append("N %d %d %d %d {lab=%s}" % (x1, y1, x2, y2, net))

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

    def inst(self, sym, x, y, name, params, pins):
        extra = "".join("%s=%s\n" % (k, v) for k, v in params)
        self.lines.append(
            "C {%s} %d %d 0 0 {name=%s\n%s}" % (sym, x, y, name, extra)
        )
        for dx, dy, net, rot in pins:
            self.lab(x + dx, y + dy, net, rot=rot)

    def write(self, path):
        open(path, "w").write("\n".join(self.lines) + "\n")


def write_sym(path, name, pins):
    """pins: list of (name, x, y) with the box from -80 to 80."""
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
    for pin, _side in pins:
        lines.append("B 5 -82.5 %d -77.5 %d {name=%s dir=inout}" % (y - 2, y + 2, pin))
        lines.append("T {%s} -74 %d 0 0 0.15 0.15 {}" % (pin, y))
        y += 16
    # The box height above used len, but pin y starts inside. Keep pins on the left edge.
    open(path, "w").write("\n".join(lines) + "\n")


def weights(lengths):
    h = [1]
    for length in lengths:
        nxt = [0] * (len(h) + length - 1)
        for i, a in enumerate(h):
            for k in range(length):
                nxt[i + k] += a
        h = nxt
    return h


def cell_pins():
    return ["vg", "vcas", "bit", "bitb", "out", "dump", "vss"]


def write_cell():
    sch = Sch("tx_fir_cell")
    pins = cell_pins()
    for i, pin in enumerate(pins):
        sch.iopin(-200, -40 * i, pin)
    # Matching source and cascode. Switches are short and scale with the tap weight.
    sch.nmos(0, 0, "msrc", "nsrc", "vg", "vss", "vss", W_CELL, L_CELL, m="1")
    sch.nmos(160, 0, "mcas", "sw", "vcas", "nsrc", "vss", W_CELL, L_CELL, m="1")
    sch.nmos(320, -80, "mout", "out", "bit", "sw", "vss", W_CELL, L_SW, m="1")
    sch.nmos(320, 80, "mdump", "dump", "bitb", "sw", "vss", W_CELL, L_SW, m="1")
    sch.write(os.path.join(HERE, "tx_fir_cell.sch"))
    # Parameterized symbol.
    lines = [
        "v {xschem version=3.4.7 file_version=1.2}",
        "G {}",
        "K {type=subcircuit",
        "schematic=tx_fir_cell.sch",
        'format="@name @pinlist @symname w=@w l=@l m=@m"',
        'template="name=x1 w=%s l=%s m=1"' % (W_CELL, L_CELL),
        "extra=w l m",
        "}",
        "V {}",
        "S {}",
        "E {}",
        "L 4 -70 -50 70 -50 {}",
        "L 4 -70 50 70 50 {}",
        "L 4 -70 -50 -70 50 {}",
        "L 4 70 -50 70 50 {}",
        "T {tx_fir_cell} -50 -8 0 0 0.2 0.2 {}",
        "T {@name} 10 -62 0 0 0.2 0.2 {}",
        "T {m=@m} -20 20 0 0 0.15 0.15 {}",
    ]
    coords = {
        "vg": (-70, -30),
        "vcas": (-70, -10),
        "bit": (-70, 10),
        "bitb": (-70, 30),
        "out": (70, -20),
        "dump": (70, 0),
        "vss": (70, 20),
    }
    for pin, (x, y) in coords.items():
        lines.append(
            "B 5 %d %d %d %d {name=%s dir=inout}" % (x - 2, y - 2, x + 2, y + 2, pin)
        )
        lines.append("T {%s} %d %d 0 0 0.15 0.15 {}" % (pin, x + (8 if x < 0 else -28), y))
    open(os.path.join(HERE, "tx_fir_cell.sym"), "w").write("\n".join(lines) + "\n")


def write_bias():
    sch = Sch("tx_fir_bias")
    for i, pin in enumerate(("vg", "vcas", "vss")):
        sch.iopin(-200, -40 * i, pin)
    # Diode reference sets vg. Cascode reference sets vcas.
    sch.nmos(0, 0, "mref", "vg", "vg", "vss", "vss", W_CELL, L_CELL)
    sch.nmos(180, 40, "mcref_s", "ncref", "vg", "vss", "vss", W_CELL, L_CELL)
    sch.nmos(180, -40, "mcref_c", "vcas", "vcas", "ncref", "vss", W_CELL, L_CELL)
    sch.write(os.path.join(HERE, "tx_fir_bias.sch"))
    write_sym(
        os.path.join(HERE, "tx_fir_bias.sym"),
        "tx_fir_bias",
        [(p, "l") for p in ("vg", "vcas", "vss")],
    )


def write_channel():
    sch = Sch("tx_fir_ch")
    pins = (
        "din",
        "clk",
        "ref_36",
        "reset_b",
        "vg",
        "vcas",
        "out",
        "dump",
        "vdd",
        "vss",
    )
    for i, pin in enumerate(pins):
        sch.iopin(-260, -40 * i, pin)
    # Falling edge. One inv_1 cannot drive the delay-line clock pins.
    sch.inv(0, -200, "xclki", "clk", "clk_b", drive="8")
    for i, net in enumerate(("clka", "clkb", "clkc", "clkd")):
        sch.buf(160, -200 - 80 * i, "xclk%d" % i, "clk_b", net, drive="8")
    sch.inv(0, -80, "xrefi", "ref_36", "ref_32")
    # Unused bank sources are held off. ref_36 selects the live bank.
    sch.nmos(-40, 40, "mp32", "vg32", "ref_32", "vg", "vss", "8u", "0.5u")
    sch.nmos(-40, 140, "mn32", "vg32", "ref_36", "vss", "vss", "4u", "0.5u")
    sch.nmos(-40, 240, "mp36", "vg36", "ref_36", "vg", "vss", "8u", "0.5u")
    sch.nmos(-40, 340, "mn36", "vg36", "ref_32", "vss", "vss", "4u", "0.5u")

    def clk_of(index):
        return ("clka", "clkb", "clkc", "clkd")[min(index // 10, 3)]

    def drive_of(weight):
        if weight <= 2:
            return "2"
        if weight <= 6:
            return "4"
        if weight <= 12:
            return "8"
        return "16"

    # Falling-edge retimer. The delay line uses the same edge.
    sch.flop(520, -200, "xrt", clk_of(0), "din", "b0", "b0n", "reset_b")
    for k in range(1, 35):
        sch.flop(520 + 220 * k, -200, "xd%d" % k, clk_of(k), "b%d" % (k - 1), "b%d" % k, "b%dn" % k, "reset_b")

    w32 = weights((16, 16))
    w36 = weights((18, 18))
    # 32 MHz bank, enabled by ref_32.
    for k, wt in enumerate(w32):
        y = 80 + 240 * k
        sch.and2(200, y, "xa32_%d" % k, "b%d" % k, "ref_32", "s32_%d" % k)
        sch.inv(400, y, "xi32_%d" % k, "s32_%d" % k, "s32_%dn" % k, drive=drive_of(wt))
        sch.nmos(620, y, "ms32_%d" % k, "n32_%d" % k, "vg32", "vss", "vss", W_CELL, L_CELL, m=str(wt))
        sch.nmos(780, y, "mc32_%d" % k, "w32_%d" % k, "vcas", "n32_%d" % k, "vss", W_CELL, L_CELL, m=str(wt))
        sch.nmos(940, y - 40, "mo32_%d" % k, "out", "s32_%d" % k, "w32_%d" % k, "vss", W_CELL, L_SW, m=str(wt))
        sch.nmos(940, y + 40, "md32_%d" % k, "dump", "s32_%dn" % k, "w32_%d" % k, "vss", W_CELL, L_SW, m=str(wt))
    # 36 MHz bank, enabled by ref_36.
    for k, wt in enumerate(w36):
        y = 80 + 240 * k
        sch.and2(1180, y, "xa36_%d" % k, "b%d" % k, "ref_36", "s36_%d" % k)
        sch.inv(1380, y, "xi36_%d" % k, "s36_%d" % k, "s36_%dn" % k, drive=drive_of(wt))
        sch.nmos(1600, y, "ms36_%d" % k, "n36_%d" % k, "vg36", "vss", "vss", W_CELL, L_CELL, m=str(wt))
        sch.nmos(1760, y, "mc36_%d" % k, "w36_%d" % k, "vcas", "n36_%d" % k, "vss", W_CELL, L_CELL, m=str(wt))
        sch.nmos(1920, y - 40, "mo36_%d" % k, "out", "s36_%d" % k, "w36_%d" % k, "vss", W_CELL, L_SW, m=str(wt))
        sch.nmos(1920, y + 40, "md36_%d" % k, "dump", "s36_%dn" % k, "w36_%d" % k, "vss", W_CELL, L_SW, m=str(wt))
    sch.write(os.path.join(HERE, "tx_fir_ch.sch"))
    write_sym(os.path.join(HERE, "tx_fir_ch.sym"), "tx_fir_ch", [(p, "l") for p in pins])


def write_filt():
    sch = Sch("tx_fir_filt")
    for i, pin in enumerate(("out", "vdd", "vss")):
        sch.iopin(-200, -40 * i, pin)
    sch.res(0, 0, "r1", "vdd", "out", R_W, R_L)
    sch.mim(180, 0, "c1", "out", "vss", C_W, C_L)
    sch.write(os.path.join(HERE, "tx_fir_filt.sch"))
    write_sym(
        os.path.join(HERE, "tx_fir_filt.sym"),
        "tx_fir_filt",
        [(p, "l") for p in ("out", "vdd", "vss")],
    )


def write_top():
    sch = Sch("tx_fir_dac")
    pins = (
        "dac_i",
        "dac_q",
        "clk",
        "ref_36",
        "reset_b",
        "vg",
        "vcas",
        "out_i",
        "out_q",
        "vdd",
        "vss",
    )
    for i, pin in enumerate(pins):
        sch.iopin(-240, -40 * i, pin)
    sch.inst(
        "tx_fir_bias.sym",
        0,
        0,
        "xbias",
        (),
        left_pins_named(
            ("vg", "vcas", "vss"),
            {"vg": "vg", "vcas": "vcas", "vss": "vss"},
        ),
    )
    # Bias symbol pins were placed by write_sym on the left edge. Match that order.
    # Channel and filter instances use the generated symbols, pins on the left.
    def left_pins(names):
        y0 = -8 * len(names) + 8
        return tuple((-80, y0 + 16 * i, name, 0) for i, name in enumerate(names))

    ch_pins = ("din", "clk", "ref_36", "reset_b", "vg", "vcas", "out", "dump", "vdd", "vss")
    sch.inst("tx_fir_ch.sym", 280, -200, "xchi", (), left_pins_named(ch_pins, {
        "din": "dac_i", "clk": "clk", "ref_36": "ref_36", "reset_b": "reset_b",
        "vg": "vg", "vcas": "vcas", "out": "out_i", "dump": "vdd", "vdd": "vdd", "vss": "vss",
    }))
    sch.inst("tx_fir_ch.sym", 280, 200, "xchq", (), left_pins_named(ch_pins, {
        "din": "dac_q", "clk": "clk", "ref_36": "ref_36", "reset_b": "reset_b",
        "vg": "vg", "vcas": "vcas", "out": "out_q", "dump": "vdd", "vdd": "vdd", "vss": "vss",
    }))
    filt_pins = ("out", "vdd", "vss")
    sch.inst("tx_fir_filt.sym", 620, -200, "xfi", (), left_pins_named(filt_pins, {
        "out": "out_i", "vdd": "vdd", "vss": "vss",
    }))
    sch.inst("tx_fir_filt.sym", 620, 200, "xfq", (), left_pins_named(filt_pins, {
        "out": "out_q", "vdd": "vdd", "vss": "vss",
    }))
    sch.write(os.path.join(HERE, "tx_fir_dac.sch"))
    write_sym(os.path.join(HERE, "tx_fir_dac.sym"), "tx_fir_dac", [(p, "l") for p in pins])


def left_pins_named(order, mapping):
    y0 = -8 * len(order) + 8
    pins = []
    for i, name in enumerate(order):
        pins.append((-80, y0 + 16 * i, mapping[name], 0))
    return tuple(pins)


def main():
    write_cell()
    write_bias()
    write_channel()
    write_filt()
    write_top()
    print("wrote schematics in", HERE)


if __name__ == "__main__":
    main()
