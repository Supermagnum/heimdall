"""Gate-level RX/locked power VCD for pll_dig_slow (P3.0d)."""
import os
from pathlib import Path

from cocotb_tools.runner import get_runner


def main():
    repo = Path(__file__).resolve().parents[3]
    dig = repo / "analog/pll/layout/p275a/digital"
    run = dig / "runs/p275a_pll_dig_slow_sta"
    nl = run / "final/nl/pll_dig_slow.nl.v"
    assert nl.exists(), nl
    pdk = Path("/foss/pdks/ihp-sg13g2/libs.ref")
    cells = pdk / "sg13g2_stdcell/verilog"
    ts = dig / "out_gds/timescale_pwr.v"
    ts.parent.mkdir(parents=True, exist_ok=True)
    # 1 ps precision so 13.889 ns timers round cleanly.
    ts.write_text("`timescale 1ns/1ps\n")
    # Force Icarus to 1 ps via plusarg in build if needed; timers use 0.001 ns steps.
    sources = [
        ts,
        cells / "sg13g2_udp.v",
        cells / "sg13g2_stdcell.v",
        nl,
    ]
    os.environ.setdefault("PWR_MODE", "locked")
    os.environ["COCOTB_TEST_FILTER"] = "locked_rx"
    runner = get_runner("icarus")
    build = Path(__file__).resolve().parent / "sim_build" / "pll_dig_power"
    runner.build(
        sources=sources,
        hdl_toplevel="pll_dig_slow",
        build_dir=build,
        always=True,
        waves=True,
        build_args=["-g2012", "-Pcocotb.timescale=1ns/1ps"],
    )
    runner.test(
        hdl_toplevel="pll_dig_slow",
        test_module="test_pll_dig_power",
        build_dir=build,
        waves=True,
    )


if __name__ == "__main__":
    os.environ.setdefault("COCOTB_REDUCED_LOG_FMT", "1")
    main()
