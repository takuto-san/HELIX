`timescale 1ns/1ps
`default_nettype none

// Connect R0-R3 to the ALU and support direct or ALU-result write-back.
module hx8_datapath (
    input  wire       clk,
    input  wire       reset,
    input  wire       write_enable,
    input  wire       write_from_alu,
    input  wire [1:0] write_address,
    input  wire [7:0] immediate,
    input  wire [1:0] source_a_address,
    input  wire [1:0] source_b_address,
    output wire [7:0] source_a_value,
    output wire [7:0] source_b_value,
    output wire [7:0] result,
    output wire       carry,
    output wire       zero
);
    wire [7:0] selected_write_data;
    wire alu_carry;
    wire alu_zero;
    wire update_flags;

    assign selected_write_data = write_from_alu ? result : immediate;
    assign update_flags = write_enable && write_from_alu;

    hx8_registers registers (
        .clk(clk),
        .reset(reset),
        .write_enable(write_enable),
        .write_address(write_address),
        .write_data(selected_write_data),
        .read_address_a(source_a_address),
        .read_address_b(source_b_address),
        .read_data_a(source_a_value),
        .read_data_b(source_b_value)
    );

    hx8_alu alu (
        .a(source_a_value),
        .b(source_b_value),
        .y(result),
        .c(alu_carry),
        .z(alu_zero)
    );

    hx8_flags flags (
        .clk(clk),
        .reset(reset),
        .update(update_flags),
        .next_carry(alu_carry),
        .next_zero(alu_zero),
        .carry(carry),
        .zero(zero)
    );
endmodule

`default_nettype wire
