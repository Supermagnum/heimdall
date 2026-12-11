// Slow PLL digital island. Fast cones are outside this netlist:
//   pll_mmd23 (fin and f1 of the prescaler, up to 2.2 GHz)
//   pll_bandcal_rip (bandcal f1 measure front-end)
// mmd_cnt passed static timing at 550 MHz after sizing, so it stays here.
// The 14-bit bandcal incrementer did not, so cnt arrives as a port.
`timescale 1ns / 1ps

module pll_dig_slow (
    input  wire        f2,
    input  wire        rst_n,
    input  wire        run,
    input  wire        div_clk,
    input  wire        load,
    input  wire [7:0]  n_int,
    input  wire [23:0] n_frac,
    input  wire        p3,
    input  wire        en_mash,
    input  wire        en_dither,
    input  wire        clk_su,
    input  wire        clk_sd,
    input  wire        en_lock,
    input  wire        up,
    input  wire        dn,
    input  wire        clk_cal,
    input  wire        start,
    input  wire [15:0] cnt,
    input  wire        amp_high,
    input  wire        amp_manual,
    input  wire        lodiv_ramp_done,
    output wire        div_out,
    output wire        mc,
    output wire        sdm_busy,
    output wire        lock,
    output wire [7:0]  band,
    output wire [4:0]  vco_bias,
    output wire        target_nr,
    output wire        cal_busy,
    output wire        done,
    output wire        hold,
    output wire        fail,
    output wire        gate,
    output wire        clr
);
    wire [6:0]  div_n;
    wire [30:0] m_full;

    mmd_cnt u_cnt (
        .f2(f2),
        .rst_n(rst_n),
        .run(run),
        .n(div_n),
        .div_out(div_out),
        .mc(mc),
        .pc(),
        .sc()
    );

    sdm u_sdm (
        .clk(div_clk),
        .rst_n(rst_n),
        .load(load),
        .n_int(n_int),
        .n_frac(n_frac),
        .p3(p3),
        .en_mash(en_mash),
        .en_dither(en_dither),
        .div_n(div_n),
        .m_full(m_full),
        .busy(sdm_busy)
    );

    lockdet u_lock (
        .clk_su(clk_su),
        .clk_sd(clk_sd),
        .rst_n(rst_n),
        .en(en_lock),
        .up(up),
        .dn(dn),
        .lock(lock)
    );

    bandcal_sar u_sar (
        .clk(clk_cal),
        .rst_n(rst_n),
        .start(start),
        .cnt(cnt),
        .m_full(m_full),
        .amp_high(amp_high),
        .amp_manual(amp_manual),
        .lodiv_ramp_done(lodiv_ramp_done),
        .band(band),
        .vco_bias(vco_bias),
        .target_nr(target_nr),
        .busy(cal_busy),
        .done(done),
        .hold(hold),
        .fail(fail),
        .gate(gate),
        .clr(clr)
    );
endmodule
