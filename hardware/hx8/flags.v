`timescale 1ns/1ps
`default_nettype none

// One-bit carry and zero state registers. Hold them unless update is enabled.
module hx8_flags (
    input  wire clk,
    input  wire reset,
    input  wire update,
    input  wire next_carry,
    input  wire next_zero,
    output reg  carry,
    output reg  zero
);
    always @(posedge clk) begin
        if (reset) begin
            carry <= 1'b0;
            zero  <= 1'b0;
        end else if (update) begin
            carry <= next_carry;
            zero  <= next_zero;
        end
    end
endmodule

`default_nettype wire
