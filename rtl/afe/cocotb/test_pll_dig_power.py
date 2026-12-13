"""P3.0d — steady locked-PLL stimulus for pll_dig_slow gate/RTL power VCD."""
import os

import cocotb
from cocotb.triggers import RisingEdge, Timer

# f2 = 550 MHz (1.818 ns), div_clk / lock / cal = 36 MHz (27.778 ns).
# Timers on 1 ps grid (Icarus default with `timescale 1ns/1ps).
F2_HALF = 0.909
REF_HALF = 13.889
CYCLES_REF = 2048
SETTLE = 128
_run = True


async def clocks(dut):
    """div_clk, clk_su, clk_sd, clk_cal in lock-step; f2 free-running."""
    global _run
    # start f2
    async def f2_clk():
        while _run:
            dut.f2.value = 0
            await Timer(F2_HALF, unit="ns", round_mode="round")
            if not _run:
                break
            dut.f2.value = 1
            await Timer(F2_HALF, unit="ns", round_mode="round")

    cocotb.start_soon(f2_clk())
    while _run:
        for p in ("div_clk", "clk_su", "clk_sd", "clk_cal"):
            getattr(dut, p).value = 0
        await Timer(REF_HALF, unit="ns", round_mode="round")
        if not _run:
            break
        for p in ("div_clk", "clk_su", "clk_sd", "clk_cal"):
            getattr(dut, p).value = 1
        await Timer(REF_HALF, unit="ns", round_mode="round")


@cocotb.test()
async def locked_rx(dut):
    """Steady RX: MMD+SDM running, lockdet enabled, bandcal idle."""
    global _run
    _run = True
    mode = os.environ.get("PWR_MODE", "locked")
    cocotb.start_soon(clocks(dut))

    dut.rst_n.value = 0
    dut.run.value = 0
    dut.load.value = 0
    dut.n_int.value = 50
    dut.n_frac.value = 0x800000
    dut.p3.value = 0
    dut.en_mash.value = 1
    dut.en_dither.value = 1
    dut.en_lock.value = 1
    dut.up.value = 0
    dut.dn.value = 0
    dut.start.value = 0
    dut.cnt.value = 0
    dut.amp_high.value = 0
    dut.amp_manual.value = 0
    dut.lodiv_ramp_done.value = 1
    await Timer(50, unit="ns")
    dut.rst_n.value = 1
    await RisingEdge(dut.div_clk)
    dut.load.value = 1
    await RisingEdge(dut.div_clk)
    dut.load.value = 0
    dut.run.value = 1

    if mode == "locked":
        # Mild UP/DN chatter around lock (not a full unlock).
        for i in range(SETTLE):
            await RisingEdge(dut.div_clk)
            dut.up.value = 1 if (i % 17) == 0 else 0
            dut.dn.value = 1 if (i % 19) == 0 else 0
        for i in range(CYCLES_REF):
            await RisingEdge(dut.div_clk)
            dut.up.value = 1 if (i % 31) == 0 else 0
            dut.dn.value = 1 if (i % 37) == 0 else 0
    else:
        raise AssertionError(mode)

    _run = False
    await Timer(5, unit="ns")
