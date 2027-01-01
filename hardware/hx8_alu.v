`timescale 1ns/1ps
`default_nettype none

// HX8 add ALU: Y = (A + B) % 256, C = carry out, Z = (Y == 0).
module hx8_alu (
    input  wire [7:0] a,
    input  wire [7:0] b,
    output wire [7:0] y,
    output wire       c,
    output wire       z
);
    wire [8:0] sum;

    assign sum = {1'b0, a} + {1'b0, b};
    assign y = sum[7:0];
    assign c = sum[8];
    assign z = (y == 8'b00000000);
endmodule

`default_nettype wire
