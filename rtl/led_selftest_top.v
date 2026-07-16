module led_selftest_top #(
    parameter CLK_FREQ_HZ = 100_000_000,
    parameter STEP_HZ = 1
) (
    input  wire       clk,
    input  wire       rst,
    output wire [3:0] led_digit,
    output wire       led_valid
);

    localparam SIDE_BALANCED = 2'd0;
    localparam SIDE_LEFT     = 2'd1;
    localparam SIDE_RIGHT    = 2'd2;
    localparam [31:0] STEP_COUNT_MAX = (CLK_FREQ_HZ / STEP_HZ) - 1;

    reg [31:0] tick_count;
    reg [3:0]  test_index;
    reg [2:0]  upper_transitions;
    reg [2:0]  lower_transitions;
    reg [2:0]  middle_vertical_transitions;
    reg [1:0]  upper_side_bias;
    reg [1:0]  lower_side_bias;

    wire [3:0] digit;
    wire       valid;

    always @(posedge clk or posedge rst) begin
        if (rst) begin
            tick_count <= 32'd0;
            test_index <= 4'd0;
        end else if (tick_count >= STEP_COUNT_MAX) begin
            tick_count <= 32'd0;
            test_index <= (test_index == 4'd9) ? 4'd0 : (test_index + 4'd1);
        end else begin
            tick_count <= tick_count + 32'd1;
        end
    end

    always @* begin
        upper_transitions = 3'd0;
        lower_transitions = 3'd0;
        middle_vertical_transitions = 3'd0;
        upper_side_bias = SIDE_BALANCED;
        lower_side_bias = SIDE_BALANCED;

        case (test_index)
            4'd0: begin
                upper_transitions = 3'd4;
                lower_transitions = 3'd4;
                middle_vertical_transitions = 3'd4;
                upper_side_bias = SIDE_BALANCED;
                lower_side_bias = SIDE_BALANCED;
            end
            4'd1: begin
                upper_transitions = 3'd2;
                lower_transitions = 3'd2;
                middle_vertical_transitions = 3'd0;
                upper_side_bias = SIDE_RIGHT;
                lower_side_bias = SIDE_RIGHT;
            end
            4'd2: begin
                upper_transitions = 3'd2;
                lower_transitions = 3'd2;
                middle_vertical_transitions = 3'd6;
                upper_side_bias = SIDE_RIGHT;
                lower_side_bias = SIDE_LEFT;
            end
            4'd3: begin
                upper_transitions = 3'd2;
                lower_transitions = 3'd2;
                middle_vertical_transitions = 3'd6;
                upper_side_bias = SIDE_RIGHT;
                lower_side_bias = SIDE_RIGHT;
            end
            4'd4: begin
                upper_transitions = 3'd4;
                lower_transitions = 3'd2;
                middle_vertical_transitions = 3'd2;
                upper_side_bias = SIDE_BALANCED;
                lower_side_bias = SIDE_RIGHT;
            end
            4'd5: begin
                upper_transitions = 3'd2;
                lower_transitions = 3'd2;
                middle_vertical_transitions = 3'd6;
                upper_side_bias = SIDE_LEFT;
                lower_side_bias = SIDE_RIGHT;
            end
            4'd6: begin
                upper_transitions = 3'd2;
                lower_transitions = 3'd4;
                middle_vertical_transitions = 3'd6;
                upper_side_bias = SIDE_LEFT;
                lower_side_bias = SIDE_BALANCED;
            end
            4'd7: begin
                upper_transitions = 3'd2;
                lower_transitions = 3'd2;
                middle_vertical_transitions = 3'd2;
                upper_side_bias = SIDE_RIGHT;
                lower_side_bias = SIDE_RIGHT;
            end
            4'd8: begin
                upper_transitions = 3'd4;
                lower_transitions = 3'd4;
                middle_vertical_transitions = 3'd6;
                upper_side_bias = SIDE_BALANCED;
                lower_side_bias = SIDE_BALANCED;
            end
            4'd9: begin
                upper_transitions = 3'd4;
                lower_transitions = 3'd2;
                middle_vertical_transitions = 3'd6;
                upper_side_bias = SIDE_BALANCED;
                lower_side_bias = SIDE_RIGHT;
            end
            default: begin
            end
        endcase
    end

    digit_lut u_digit_lut (
        .upper_transitions(upper_transitions),
        .lower_transitions(lower_transitions),
        .middle_vertical_transitions(middle_vertical_transitions),
        .upper_side_bias(upper_side_bias),
        .lower_side_bias(lower_side_bias),
        .digit(digit),
        .valid(valid)
    );

    assign led_digit = digit;
    assign led_valid = valid;

endmodule
