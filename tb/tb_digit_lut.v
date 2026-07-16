`timescale 1ns/1ps

module tb_digit_lut;

    reg  [2:0] upper_transitions;
    reg  [2:0] lower_transitions;
    reg  [2:0] middle_vertical_transitions;
    reg  [1:0] upper_side_bias;
    reg  [1:0] lower_side_bias;
    wire [3:0] digit;
    wire       valid;

    digit_lut dut (
        .upper_transitions(upper_transitions),
        .lower_transitions(lower_transitions),
        .middle_vertical_transitions(middle_vertical_transitions),
        .upper_side_bias(upper_side_bias),
        .lower_side_bias(lower_side_bias),
        .digit(digit),
        .valid(valid)
    );

    task expect_digit;
        input [2:0] ut;
        input [2:0] lt;
        input [2:0] mt;
        input [1:0] ub;
        input [1:0] lb;
        input [3:0] expected;
        begin
            upper_transitions = ut;
            lower_transitions = lt;
            middle_vertical_transitions = mt;
            upper_side_bias = ub;
            lower_side_bias = lb;
            #1;
            if (!valid || digit !== expected) begin
                $display("FAIL feature=(%0d,%0d,%0d,%0d,%0d), digit=%0d, valid=%0d, expected=%0d",
                    ut, lt, mt, ub, lb, digit, valid, expected);
                $finish;
            end
        end
    endtask

    initial begin
        expect_digit(3'd4, 3'd4, 3'd4, 2'd0, 2'd0, 4'd0);
        expect_digit(3'd2, 3'd2, 3'd0, 2'd2, 2'd2, 4'd1);
        expect_digit(3'd2, 3'd2, 3'd6, 2'd2, 2'd1, 4'd2);
        expect_digit(3'd2, 3'd2, 3'd6, 2'd2, 2'd2, 4'd3);
        expect_digit(3'd4, 3'd2, 3'd2, 2'd0, 2'd2, 4'd4);
        expect_digit(3'd2, 3'd2, 3'd6, 2'd1, 2'd2, 4'd5);
        expect_digit(3'd2, 3'd4, 3'd6, 2'd1, 2'd0, 4'd6);
        expect_digit(3'd2, 3'd2, 3'd2, 2'd2, 2'd2, 4'd7);
        expect_digit(3'd4, 3'd4, 3'd6, 2'd0, 2'd0, 4'd8);
        expect_digit(3'd4, 3'd2, 3'd6, 2'd0, 2'd2, 4'd9);

        upper_transitions = 3'd0;
        lower_transitions = 3'd0;
        middle_vertical_transitions = 3'd0;
        upper_side_bias = 2'd0;
        lower_side_bias = 2'd0;
        #1;
        if (valid) begin
            $display("FAIL unknown feature should be invalid");
            $finish;
        end

        $display("tb_digit_lut PASS");
        $finish;
    end

endmodule
