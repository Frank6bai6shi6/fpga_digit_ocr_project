module led_selftest_board_top (
    input  wire sys_clk,
    input  wire sys_rst_n,
    output wire [1:0] led,
    output wire core_led
);

    wire [3:0] led_digit;
    wire       led_valid;

    led_selftest_top #(
        .CLK_FREQ_HZ(50_000_000),
        .STEP_HZ(1)
    ) u_led_selftest_top (
        .clk(sys_clk),
        .rst(~sys_rst_n),
        .led_digit(led_digit),
        .led_valid(led_valid)
    );

    assign led[0] = led_valid;
    assign led[1] = led_digit[0];
    assign core_led = led_digit[1];

endmodule
