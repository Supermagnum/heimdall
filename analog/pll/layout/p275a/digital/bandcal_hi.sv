// Upper bits of the band-calibration measurement counter.
// The two low bits are the custom TSPC ripple (pll_bandcal_rip). This block
// is clocked by div4 = f1/4 (<= 550 MHz) and is the stdcell candidate timed
// with the MMD counters. Async clear is k2 (clr synced into the fast domain)
// so the count resets while div4 is stopped.
`timescale 1ns / 1ps

module bandcal_hi (
    input  wire        div4,
    input  wire        rst_n,
    input  wire        clr,
    output reg  [13:0] q
);
    wire rst_b = rst_n & ~clr;

    always @(posedge div4 or negedge rst_b) begin
        if (!rst_b)
            q <= 14'd0;
        else
            q <= q + 14'd1;
    end
endmodule
