// AFE / LO enable sequencer — VCO bias start-up bypass, D15 divider enable, D22 cal_busy,
// D24 CP offset off during V_tune hold, VR_LO + stepped LO-divider current ramp
// (spec/analog-digital-interface.md §6; analog/pll/p26/wake_timing.py).
//
//   BYPASS_CYCLES = 36           → ≥ 0.4 µs all-resistor bias-bypass at wake (1.00 µs at 36 MHz)
//   REF_BYPASS_CYCLES = 36       → VR_LO ref-RC bypass across Rref (1.00 µs at 36 MHz)
//   LODIV_DELAY_CYCLES = 48      → start of stepped ramp after wake all-bypass would open (D15)
//   RAMP_STEPS = 16              → thermometer / code 0..15 for lo_bias DAC
//   RAMP_CYCLES = 864            → 24.0 µs at 36 MHz (≥ 20 µs at 32 MHz = 27.0 µs)
//   cal_busy                     → en_vco_tail_bp only (tail filter); bank/var stay open (D22 step 1c)
//   hold (bandcal)               → en_cp_offset low (D18 offset off so hold sits near mid-window)
//
// VR_LO: en_vr_lo follows pll_on. en_vr_lo_ref_bp shorts Rref at enable so Cref charges in ≪ 1 µs,
// then opens (filter active). Divider current is sequencer-stepped (not an RC ramp). Same ramp on
// UHF↔VHF via ramp_retrigger. D20 counts f_VCO/P from the first CML — band SAR waits on
// lodiv_ramp_done (bandcal.sv).
`timescale 1ns / 1ps

module afe_seq #(
    parameter int BYPASS_CYCLES      = 36,
    parameter int REF_BYPASS_CYCLES  = 36,
    parameter int LODIV_DELAY_CYCLES = 48,
    parameter int RAMP_STEPS         = 16,
    parameter int RAMP_CYCLES        = 864
) (
    input  wire clk,
    input  wire rst_n,
    input  wire pll_on,
    input  wire cal_busy,
    input  wire hold,             // bandcal V_tune hold (D24)
    input  wire ramp_retrigger,   // pulse: UHF↔VHF / band rewrite — re-run ramp
    output reg  en_vco,
    output reg  en_vco_bias_bp,   // wake: all bias resistors (tail+bank+var), 36 cycles only
    output reg  en_vco_tail_bp,   // wake OR search: tail-filter bypass only
    output reg  en_vr_lo,         // VR_LO enable (before LO chain)
    output reg  en_vr_lo_ref_bp,  // VR_LO ref-RC bypass (across Rref), wake only
    output reg  en_lodiv,         // full-bias / legacy enable when ramp complete
    output reg  [3:0] lodiv_ramp_code, // 0..15 → lo_bias current fraction
    output wire lodiv_ramp_done,
    output reg  en_cp_offset      // D18 offset current enable; low while hold
);
    localparam int CNT_W = 10; // enough for 864
    localparam int STEP_CYCLES = RAMP_CYCLES / RAMP_STEPS; // 54 @ defaults

    reg [CNT_W-1:0] cnt;
    reg [CNT_W-1:0] ramp_cnt;
    reg             ramp_active;
    reg             retrig_d;

    wire bypass_wake = (cnt < BYPASS_CYCLES);
    wire ref_bypass_wake = (cnt < REF_BYPASS_CYCLES);
    wire ramp_start_ok = (cnt >= LODIV_DELAY_CYCLES);
    assign lodiv_ramp_done = (lodiv_ramp_code == 4'(RAMP_STEPS - 1)) && !ramp_active;

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            en_vco           <= 1'b0;
            en_vco_bias_bp   <= 1'b0;
            en_vco_tail_bp   <= 1'b0;
            en_vr_lo         <= 1'b0;
            en_vr_lo_ref_bp  <= 1'b0;
            en_lodiv         <= 1'b0;
            lodiv_ramp_code  <= 4'd0;
            en_cp_offset     <= 1'b0;
            cnt              <= '0;
            ramp_cnt         <= '0;
            ramp_active      <= 1'b0;
            retrig_d         <= 1'b0;
        end else if (!pll_on) begin
            en_vco           <= 1'b0;
            en_vco_bias_bp   <= 1'b0;
            en_vco_tail_bp   <= 1'b0;
            en_vr_lo         <= 1'b0;
            en_vr_lo_ref_bp  <= 1'b0;
            en_lodiv         <= 1'b0;
            lodiv_ramp_code  <= 4'd0;
            en_cp_offset     <= 1'b0;
            cnt              <= '0;
            ramp_cnt         <= '0;
            ramp_active      <= 1'b0;
            retrig_d         <= 1'b0;
        end else begin
            en_vco          <= 1'b1;
            en_vr_lo        <= 1'b1;
            en_vr_lo_ref_bp <= ref_bypass_wake;
            en_vco_bias_bp  <= bypass_wake;
            en_vco_tail_bp  <= bypass_wake | cal_busy;
            en_cp_offset    <= ~hold;

            retrig_d <= ramp_retrigger;
            // Rising edge of ramp_retrigger, or first entry after LODIV_DELAY
            if ((ramp_retrigger && !retrig_d) ||
                (ramp_start_ok && !ramp_active && lodiv_ramp_code == 4'd0 && cnt == LODIV_DELAY_CYCLES)) begin
                ramp_active     <= 1'b1;
                ramp_cnt        <= '0;
                lodiv_ramp_code <= 4'd0;
                en_lodiv        <= 1'b0;
            end else if (ramp_active) begin
                if (ramp_cnt >= STEP_CYCLES - 1) begin
                    ramp_cnt <= '0;
                    if (lodiv_ramp_code >= 4'(RAMP_STEPS - 1)) begin
                        ramp_active     <= 1'b0;
                        lodiv_ramp_code <= 4'(RAMP_STEPS - 1);
                        en_lodiv        <= 1'b1;
                    end else begin
                        lodiv_ramp_code <= lodiv_ramp_code + 4'd1;
                    end
                end else begin
                    ramp_cnt <= ramp_cnt + 1'b1;
                end
            end else if (lodiv_ramp_code == 4'(RAMP_STEPS - 1)) begin
                // Stay at full bias once ramped (cal_busy no longer kills en_lodiv —
                // D20 needs f1; Johnson bias is set by lodiv_ramp_code via lo_bias).
                en_lodiv <= 1'b1;
            end

            if (cnt != {CNT_W{1'b1}})
                cnt <= cnt + 1'b1;
        end
    end
endmodule
