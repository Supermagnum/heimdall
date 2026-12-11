// Area top for the digital PLL island: MMD, Sigma-Delta, lock detector, band calibration.
// div_n and m_full stay inside the island. Clocks are separate ports so each domain is visible
// to the floorplan. This is an area run, not a 2.2 GHz timing closure (see config.yaml).
`timescale 1ns / 1ps

module pll_dig (
    input  wire        fin,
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
    input  wire        f1,
    input  wire        amp_high,
    input  wire        amp_manual,
    input  wire        lodiv_ramp_done,
    output wire        div_out,
    output wire        sdm_busy,
    output wire        lock,
    output wire [7:0]  band,
    output wire [4:0]  vco_bias,
    output wire        target_nr,
    output wire        cal_busy,
    output wire        done,
    output wire        hold,
    output wire        fail
);
    wire [6:0]  div_n;
    wire [30:0] m_full;

    mmd u_mmd (
        .fin(fin),
        .rst_n(rst_n),
        .run(run),
        .n(div_n),
        .div_out(div_out)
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

    bandcal u_band (
        .clk(clk_cal),
        .rst_n(rst_n),
        .start(start),
        .f1(f1),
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
        .fail(fail)
    );
endmodule
