// Program / swallow counters of rtl/afe/mmd.sv, clocked by f2 (prescaler out, <= 550 MHz).
// Split out of mmd so static timing does not include the 2/3 cells (those are custom TSPC).
// Behavior matches the f2 always-block in rtl/afe/mmd.sv.
`timescale 1ns / 1ps

module mmd_cnt (
    input  wire       f2,
    input  wire       rst_n,
    input  wire       run,
    input  wire [6:0] n,
    output reg        div_out,
    output reg        mc,       // divide-by-5 control into the first 2/3 cell
    output reg [4:0]  pc,
    output reg [1:0]  sc
);
    reg        mc;
    reg  [4:0] pc;
    reg  [1:0] sc;
    reg        r1, r2;

    always @(posedge f2 or negedge rst_n) begin
        if (!rst_n) begin
            pc <= 5'd1; sc <= 2'd0; mc <= 1'b0; div_out <= 1'b0; r1 <= 1'b0; r2 <= 1'b0;
        end else if (!r2) begin
            r1 <= run; r2 <= r1;
            pc <= n[6:2]; sc <= n[1:0]; mc <= (n[1:0] != 2'd0); div_out <= 1'b0;
        end else if (pc == 5'd1) begin
            r1 <= run; r2 <= r1;
            pc <= n[6:2]; sc <= n[1:0]; mc <= (n[1:0] != 2'd0); div_out <= 1'b1;
        end else begin
            r1 <= run; r2 <= r1;
            pc <= pc - 5'd1; div_out <= 1'b0;
            if (sc != 2'd0) sc <= sc - 2'd1;
            mc <= (sc > 2'd1);
        end
    end
endmodule
