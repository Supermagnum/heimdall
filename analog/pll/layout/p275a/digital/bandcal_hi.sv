// Upper bits of the band-calibration measurement counter.
// The three low bits are the custom TSPC ripple (pll_bandcal_rip). This block
// is clocked by div8 = f1/8 (<= 275 MHz) and is the stdcell candidate timed
// with the MMD counters. Async clear is k2 (clr synced into the fast domain)
// so the count resets while div8 is stopped.
`timescale 1ns / 1ps

module bandcal_hi (
    input  wire        div8,
    input  wire        rst_n,
    input  wire        clr,
    output reg  [12:0] q
);
    wire rst_b = rst_n & ~clr;

    always @(posedge div8 or negedge rst_b) begin
        if (!rst_b)
            q <= 13'd0;
        else
            q <= q + 13'd1;
    end
endmodule
