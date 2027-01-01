`timescale 1ns/1ps
`default_nettype none

module hx8_datapath_tb;
    reg clk;
    reg reset;
    reg write_enable;
    reg write_from_alu;
    reg [1:0] write_address;
    reg [7:0] immediate;
    reg [1:0] source_a_address;
    reg [1:0] source_b_address;
    wire [7:0] source_a_value;
    wire [7:0] source_b_value;
    wire [7:0] result;
    wire carry;
    wire zero;

    integer checks;
    integer errors;

    hx8_datapath dut (
        .clk(clk),
        .reset(reset),
        .write_enable(write_enable),
        .write_from_alu(write_from_alu),
        .write_address(write_address),
        .immediate(immediate),
        .source_a_address(source_a_address),
        .source_b_address(source_b_address),
        .source_a_value(source_a_value),
        .source_b_value(source_b_value),
        .result(result),
        .carry(carry),
        .zero(zero)
    );

    always #5 clk = ~clk;

    task step_clock;
        begin
            @(posedge clk);
            #1;
        end
    endtask

    task expect_value;
        input [8*32-1:0] label;
        input [7:0] actual;
        input [7:0] expected;
        begin
            checks = checks + 1;
            if (actual !== expected) begin
                errors = errors + 1;
                $display("FAIL: %0s expected=%0d got=%0d", label, expected, actual);
            end
        end
    endtask

    task expect_register;
        input [1:0] address;
        input [7:0] expected;
        begin
            source_a_address = address;
            source_b_address = 2'd0;
            #1;
            if (source_a_value !== expected) begin
                $display("DEBUG: R%0d check at %0t", address, $time);
            end
            expect_value("register", source_a_value, expected);
        end
    endtask

    task expect_all_zero;
        begin
            expect_register(2'd0, 8'd0);
            expect_register(2'd1, 8'd0);
            expect_register(2'd2, 8'd0);
            expect_register(2'd3, 8'd0);
        end
    endtask

    task write_direct;
        input [1:0] address;
        input [7:0] value;
        begin
            write_enable = 1'b1;
            write_from_alu = 1'b0;
            write_address = address;
            immediate = value;
            step_clock;
            write_enable = 1'b0;
        end
    endtask

    task add_register;
        input [1:0] destination;
        input [1:0] left;
        input [1:0] right;
        begin
            source_a_address = left;
            source_b_address = right;
            write_address = destination;
            write_from_alu = 1'b1;
            write_enable = 1'b1;
            step_clock;
            write_enable = 1'b0;
        end
    endtask

    task expect_alu;
        input [7:0] expected_result;
        input expected_carry;
        input expected_zero;
        begin
            #1;
            expect_value("ALU result", result, expected_result);
            expect_value("saved carry", carry, expected_carry);
            expect_value("saved zero", zero, expected_zero);
        end
    endtask

    task expect_flags;
        input expected_carry;
        input expected_zero;
        begin
            #1;
            expect_value("saved carry", carry, expected_carry);
            expect_value("saved zero", zero, expected_zero);
        end
    endtask

    initial begin
        clk = 0;
        reset = 0;
        write_enable = 0;
        write_from_alu = 0;
        write_address = 0;
        immediate = 0;
        source_a_address = 0;
        source_b_address = 0;
        checks = 0;
        errors = 0;

        // Synchronous reset clears every register.
        write_direct(2'd0, 8'd99);
        write_direct(2'd1, 8'd88);
        write_direct(2'd2, 8'd77);
        write_direct(2'd3, 8'd66);
        reset = 1;
        step_clock;
        reset = 0;
        expect_flags(1'b0, 1'b0);
        expect_all_zero;

        // Each register accepts a direct write independently.
        write_direct(2'd0, 8'd3);
        write_direct(2'd1, 8'd5);
        write_direct(2'd2, 8'd250);
        write_direct(2'd3, 8'd10);
        expect_register(2'd0, 8'd3);
        expect_register(2'd1, 8'd5);
        expect_register(2'd2, 8'd250);
        expect_register(2'd3, 8'd10);

        // ADD destinations R2, R0 and partial arithmetic cases.
        add_register(2'd2, 2'd0, 2'd1);
        expect_alu(8'd8, 1'b0, 1'b0);
        expect_register(2'd2, 8'd8);

        write_direct(2'd0, 8'd0);
        write_direct(2'd1, 8'd0);
        add_register(2'd2, 2'd0, 2'd1);
        expect_alu(8'd0, 1'b0, 1'b1);
        expect_register(2'd2, 8'd0);

        write_direct(2'd0, 8'd250);
        write_direct(2'd1, 8'd10);
        // SET-like writes must retain the previous C=0 and Z=1.
        expect_flags(1'b0, 1'b1);
        add_register(2'd2, 2'd0, 2'd1);
        expect_alu(8'd4, 1'b1, 1'b0);
        expect_register(2'd2, 8'd4);

        write_direct(2'd0, 8'd255);
        write_direct(2'd1, 8'd1);
        add_register(2'd2, 2'd0, 2'd1);
        expect_alu(8'd0, 1'b1, 1'b1);
        expect_register(2'd2, 8'd0);

        add_register(2'd3, 2'd0, 2'd0);
        expect_alu(8'd254, 1'b1, 1'b0);
        expect_register(2'd3, 8'd254);

        write_direct(2'd0, 8'd250);
        write_direct(2'd1, 8'd10);
        add_register(2'd0, 2'd0, 2'd1);
        // R0 = 4 proves the old 250 was read. Saved flags stay 4 => C=1, Z=0.
        expect_alu(8'd14, 1'b1, 1'b0);
        expect_register(2'd0, 8'd4);

        // Two independent read ports select different registers in parallel.
        write_direct(2'd0, 8'd11);
        write_direct(2'd1, 8'd22);
        write_direct(2'd2, 8'd33);
        write_direct(2'd3, 8'd44);
        source_a_address = 2'd2;
        source_b_address = 2'd3;
        write_from_alu = 1'b1;
        #1;
        expect_value("source A", source_a_value, 8'd33);
        expect_value("source B", source_b_value, 8'd44);
        // Reading new sources changes the ALU result but must not update flags.
        expect_alu(8'd77, 1'b1, 1'b0);

        // Write-enable low preserves the destination across a clock edge.
        write_enable = 1'b0;
        write_from_alu = 1'b0;
        write_address = 2'd0;
        immediate = 8'd123;
        step_clock;
        expect_register(2'd0, 8'd11);
        expect_flags(1'b1, 1'b0);

        // A requested value is invisible until the next rising edge.
        write_address = 2'd0;
        immediate = 8'd42;
        write_enable = 1'b1;
        source_a_address = 2'd0;
        source_b_address = 2'd0;
        #1;
        expect_value("pre-clock value", source_a_value, 8'd11);
        step_clock;
        write_enable = 1'b0;
        expect_register(2'd0, 8'd42);
        expect_flags(1'b1, 1'b0);

        // Reset also works after several writes and ALU operations.
        reset = 1;
        step_clock;
        reset = 0;
        expect_flags(1'b0, 1'b0);
        expect_all_zero;

        if (errors != 0) begin
            $fatal(1, "FAIL: %0d of %0d datapath checks failed", errors, checks);
        end
        $display("PASS: hx8_datapath passed %0d checks", checks);
        $finish;
    end
endmodule

`default_nettype wire
