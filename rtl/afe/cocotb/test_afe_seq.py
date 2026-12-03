"""cocotb tests for afe_seq (bypass, VR_LO, stepped LO ramp, D22, D24)."""
import cocotb
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge, ClockCycles, ReadOnly


BYPASS_CYCLES = 36
REF_BYPASS_CYCLES = 36
LODIV_DELAY_CYCLES = 48
RAMP_STEPS = 16
RAMP_CYCLES = 864
STEP_CYCLES = RAMP_CYCLES // RAMP_STEPS


async def reset(dut):
    dut.rst_n.value = 0
    dut.pll_on.value = 0
    dut.cal_busy.value = 0
    dut.hold.value = 0
    dut.ramp_retrigger.value = 0
    await ClockCycles(dut.clk, 4)
    dut.rst_n.value = 1
    await ClockCycles(dut.clk, 2)


@cocotb.test()
async def wake_vr_lo_and_ramp(dut):
    """en_vr_lo with pll_on; stepped ramp to code 15 in RAMP_CYCLES; en_lodiv at end."""
    cocotb.start_soon(Clock(dut.clk, 27.778, unit="ns").start())
    await reset(dut)

    assert int(dut.en_vco.value) == 0
    assert int(dut.en_vr_lo.value) == 0
    assert int(dut.en_lodiv.value) == 0
    assert int(dut.lodiv_ramp_code.value) == 0

    await RisingEdge(dut.clk)
    dut.pll_on.value = 1
    await RisingEdge(dut.clk)
    await ReadOnly()
    assert int(dut.en_vco.value) == 1
    assert int(dut.en_vr_lo.value) == 1
    assert int(dut.en_vr_lo_ref_bp.value) == 1
    assert int(dut.en_vco_bias_bp.value) == 1
    assert int(dut.en_lodiv.value) == 0

    for _ in range(BYPASS_CYCLES - 1):
        await RisingEdge(dut.clk)
        await ReadOnly()
        assert int(dut.en_vco_bias_bp.value) == 1
        assert int(dut.en_vr_lo_ref_bp.value) == 1

    await RisingEdge(dut.clk)
    await ReadOnly()
    assert int(dut.en_vco_bias_bp.value) == 0
    assert int(dut.en_vr_lo_ref_bp.value) == 0

    # Wait until ramp starts (at LODIV_DELAY) and finishes
    while int(dut.lodiv_ramp_done.value) == 0:
        await RisingEdge(dut.clk)
        await ReadOnly()
        assert int(dut.en_vr_lo.value) == 1
        assert int(dut.en_vr_lo_ref_bp.value) == 0

    assert int(dut.lodiv_ramp_code.value) == RAMP_STEPS - 1
    assert int(dut.en_lodiv.value) == 1
    assert int(dut.lodiv_ramp_done.value) == 1

    await RisingEdge(dut.clk)
    dut.pll_on.value = 0
    await RisingEdge(dut.clk)
    await ReadOnly()
    assert int(dut.en_vr_lo.value) == 0
    assert int(dut.en_vr_lo_ref_bp.value) == 0
    assert int(dut.en_lodiv.value) == 0
    assert int(dut.lodiv_ramp_code.value) == 0

    dut._log.info(
        f"wake OK: ramp {RAMP_STEPS} steps / {RAMP_CYCLES} cycles, "
        f"en_vr_lo + ref_bp {REF_BYPASS_CYCLES} cyc"
    )


@cocotb.test()
async def ramp_retrigger_on_mode_change(dut):
    """ramp_retrigger restarts the stepped ramp (UHF↔VHF)."""
    cocotb.start_soon(Clock(dut.clk, 27.778, unit="ns").start())
    await reset(dut)
    await RisingEdge(dut.clk)
    dut.pll_on.value = 1
    while int(dut.lodiv_ramp_done.value) == 0:
        await RisingEdge(dut.clk)
    assert int(dut.lodiv_ramp_code.value) == RAMP_STEPS - 1

    await RisingEdge(dut.clk)
    dut.ramp_retrigger.value = 1
    await RisingEdge(dut.clk)
    dut.ramp_retrigger.value = 0
    await RisingEdge(dut.clk)
    await ReadOnly()
    assert int(dut.lodiv_ramp_code.value) == 0
    assert int(dut.en_lodiv.value) == 0
    assert int(dut.lodiv_ramp_done.value) == 0

    while int(dut.lodiv_ramp_done.value) == 0:
        await RisingEdge(dut.clk)
    assert int(dut.lodiv_ramp_code.value) == RAMP_STEPS - 1
    dut._log.info("ramp_retrigger OK")


@cocotb.test()
async def cal_busy_tail_only_bypass(dut):
    """D22: cal_busy asserts en_vco_tail_bp only; all-bypass stays open; ramp independent."""
    cocotb.start_soon(Clock(dut.clk, 27.778, unit="ns").start())
    await reset(dut)
    await RisingEdge(dut.clk)
    dut.pll_on.value = 1
    for _ in range(BYPASS_CYCLES + 2):
        await RisingEdge(dut.clk)
    await ReadOnly()
    assert int(dut.en_vco_bias_bp.value) == 0

    await RisingEdge(dut.clk)
    dut.cal_busy.value = 1
    for _ in range(20):
        await RisingEdge(dut.clk)
        await ReadOnly()
        assert int(dut.en_vco_bias_bp.value) == 0
        assert int(dut.en_vco_tail_bp.value) == 1
        assert int(dut.en_vr_lo.value) == 1
    await RisingEdge(dut.clk)
    dut.cal_busy.value = 0
    dut._log.info("cal_busy tail-only bypass OK")


@cocotb.test()
async def hold_kills_cp_offset(dut):
    """D24: en_cp_offset is low while hold is high."""
    cocotb.start_soon(Clock(dut.clk, 27.778, unit="ns").start())
    await reset(dut)
    await RisingEdge(dut.clk)
    dut.pll_on.value = 1
    await RisingEdge(dut.clk)
    await ReadOnly()
    assert int(dut.en_cp_offset.value) == 1
    await RisingEdge(dut.clk)
    dut.hold.value = 1
    await RisingEdge(dut.clk)
    await ReadOnly()
    assert int(dut.en_cp_offset.value) == 0
    await RisingEdge(dut.clk)
    dut.hold.value = 0
    await RisingEdge(dut.clk)
    await ReadOnly()
    assert int(dut.en_cp_offset.value) == 1
    dut._log.info("D24 en_cp_offset vs hold OK")
