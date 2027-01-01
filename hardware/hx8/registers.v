`timescale 1ns/1ps
`default_nettype none

// Four independently writable 8-bit registers with two asynchronous read ports.
module hx8_registers (
    input  wire       clk,
    input  wire       reset,
    input  wire       write_enable,
    input  wire [1:0] write_address,
    input  wire [7:0] write_data,
    input  wire [1:0] read_address_a,
    input  wire [1:0] read_address_b,
    output wire [7:0] read_data_a,
    output wire [7:0] read_data_b
);
    reg [7:0] r0;
    reg [7:0] r1;
    reg [7:0] r2;
    reg [7:0] r3;

    assign read_data_a = (read_address_a == 2'd0) ? r0 :
                         (read_address_a == 2'd1) ? r1 :
                         (read_address_a == 2'd2) ? r2 : r3;
    assign read_data_b = (read_address_b == 2'd0) ? r0 :
                         (read_address_b == 2'd1) ? r1 :
                         (read_address_b == 2'd2) ? r2 : r3;

    always @(posedge clk) begin
        if (reset) begin
            r0 <= 8'd0;
            r1 <= 8'd0;
            r2 <= 8'd0;
            r3 <= 8'd0;
        end else if (write_enable) begin
            case (write_address)
                2'd0: r0 <= write_data;
                2'd1: r1 <= write_data;
                2'd2: r2 <= write_data;
                2'd3: r3 <= write_data;
                default: r0 <= write_data;
            endcase
        end
    end
endmodule

`default_nettype wire
