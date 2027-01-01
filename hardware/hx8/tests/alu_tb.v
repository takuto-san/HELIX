`timescale 1ns/1ps
`default_nettype none

module hx8_alu_tb;
    reg  [7:0] a;
    reg  [7:0] b;
    wire [7:0] y;
    wire       c;
    wire       z;

    integer a_value;
    integer b_value;
    integer errors;
    reg [8:0] expected_sum;
    reg       expected_z;

    hx8_alu dut (
        .a(a),
        .b(b),
        .y(y),
        .c(c),
        .z(z)
    );

    initial begin
        errors = 0;
        a = 0;
        b = 0;

        // Every possible pair of unsigned eight-bit inputs.
        for (a_value = 0; a_value < 256; a_value = a_value + 1) begin
            for (b_value = 0; b_value < 256; b_value = b_value + 1) begin
                a = a_value[7:0];
                b = b_value[7:0];
                expected_sum = a_value + b_value;
                expected_z = (expected_sum[7:0] == 8'b00000000);
                #1;

                if ({c, y} !== expected_sum || z !== expected_z) begin
                    errors = errors + 1;
                    if (errors <= 10) begin
                        $display(
                            "FAIL: A=%0d B=%0d expected Y=%0d C=%0d Z=%0d got Y=%0d C=%0d Z=%0d",
                            a_value, b_value,
                            expected_sum[7:0], expected_sum[8], expected_z,
                            y, c, z
                        );
                    end
                end
            end
        end

        if (errors != 0) begin
            $fatal(1, "FAIL: %0d errors in 65536 input combinations", errors);
        end

        $display("PASS: hx8_alu matches all 65536 input combinations");
        $finish;
    end
endmodule

`default_nettype wire
