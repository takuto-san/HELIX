`timescale 1ns/1ps
`default_nettype none

module hx8_flags_tb;
    reg clk;
    reg reset;
    reg update;
    reg next_carry;
    reg next_zero;
    wire carry;
    wire zero;

    integer checks;
    integer errors;

    hx8_flags dut (
        .clk(clk),
        .reset(reset),
        .update(update),
        .next_carry(next_carry),
        .next_zero(next_zero),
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

    task expect_flags;
        input expected_carry;
        input expected_zero;
        begin
            checks = checks + 2;
            if (carry !== expected_carry || zero !== expected_zero) begin
                errors = errors + 1;
                $display(
                    "FAIL: expected C=%0d Z=%0d got C=%0d Z=%0d at %0t",
                    expected_carry, expected_zero, carry, zero, $time
                );
            end
        end
    endtask

    task set_flags;
        input carry_value;
        input zero_value;
        begin
            update = 1'b1;
            next_carry = carry_value;
            next_zero = zero_value;
            step_clock;
            update = 1'b0;
            expect_flags(carry_value, zero_value);
        end
    endtask

    task hold_against;
        input carry_value;
        input zero_value;
        input expected_carry;
        input expected_zero;
        begin
            update = 1'b0;
            next_carry = carry_value;
            next_zero = zero_value;
            #1;
            expect_flags(expected_carry, expected_zero);
            step_clock;
            expect_flags(expected_carry, expected_zero);
        end
    endtask

    initial begin
        clk = 0;
        reset = 0;
        update = 0;
        next_carry = 0;
        next_zero = 0;
        checks = 0;
        errors = 0;

        // Reset initializes both saved flags even with different ALU inputs.
        reset = 1;
        next_carry = 1;
        next_zero = 1;
        step_clock;
        reset = 0;
        expect_flags(1'b0, 1'b0);

        // Every flag combination can be saved at an enabled rising edge.
        set_flags(1'b0, 1'b1);
        hold_against(1'b1, 1'b0, 1'b0, 1'b1);
        set_flags(1'b1, 1'b0);
        hold_against(1'b0, 1'b0, 1'b1, 1'b0);
        set_flags(1'b1, 1'b1);
        set_flags(1'b0, 1'b0);
        hold_against(1'b1, 1'b1, 1'b0, 1'b0);

        // Reset has priority even if update is requested at the same edge.
        set_flags(1'b1, 1'b1);
        update = 1;
        next_carry = 1;
        next_zero = 0;
        reset = 1;
        step_clock;
        expect_flags(1'b0, 1'b0);

        // When reset and update are both off, reset values are retained.
        reset = 0;
        update = 0;
        next_carry = 1;
        next_zero = 1;
        step_clock;
        expect_flags(1'b0, 1'b0);

        if (errors != 0) begin
            $fatal(1, "FAIL: %0d errors in %0d flag checks", errors, checks);
        end
        $display("PASS: hx8_flags passed %0d checks", checks);
        $finish;
    end
endmodule

`default_nettype wire
