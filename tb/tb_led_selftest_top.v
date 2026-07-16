`timescale 1ns/1ps

module tb_led_selftest_top;

    reg        clk;
    reg        rst;
    wire [3:0] led_digit;
    wire       led_valid;

    integer expected_digit;

    led_selftest_top #(
        .CLK_FREQ_HZ(10),
        .STEP_HZ(1)
    ) dut (
        .clk(clk),
        .rst(rst),
        .led_digit(led_digit),
        .led_valid(led_valid)
    );

    initial begin
        clk = 1'b0;
        forever #5 clk = ~clk;
    end

    initial begin
        rst = 1'b1;
        expected_digit = 0;
        repeat (3) @(posedge clk);
        rst = 1'b0;

        for (expected_digit = 0; expected_digit < 10; expected_digit = expected_digit + 1) begin
            if (!led_valid || led_digit !== expected_digit[3:0]) begin
                $display("FAIL selftest digit %0d, got led_digit=%0d valid=%0d",
                    expected_digit, led_digit, led_valid);
                $finish;
            end
            repeat (10) @(posedge clk);
            #1;
        end

        if (!led_valid || led_digit !== 4'd0) begin
            $display("FAIL selftest did not wrap to 0, got led_digit=%0d valid=%0d",
                led_digit, led_valid);
            $finish;
        end

        $display("tb_led_selftest_top PASS");
        $finish;
    end

endmodule
