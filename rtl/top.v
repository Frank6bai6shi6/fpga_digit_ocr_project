module top (
    input  wire        clk,
    input  wire        rst,
    input  wire        frame_start,
    input  wire        frame_done,
    input  wire        pixel_valid,
    input  wire [11:0] x,
    input  wire [11:0] y,
    input  wire [7:0]  pixel_in,
    output wire [3:0]  digit,
    output wire        digit_valid
);

    wire [7:0] gray_pixel;
    wire       binary_pixel;
    wire       denoised_pixel;
    wire [11:0] denoised_x;
    wire [11:0] denoised_y;
    wire       denoised_valid;
    wire       denoised_frame_start;
    wire       denoised_frame_done;
    wire [2:0] upper_transitions;
    wire [2:0] lower_transitions;
    wire [2:0] middle_vertical_transitions;
    wire [1:0] upper_side_bias;
    wire [1:0] lower_side_bias;
    wire       feature_valid;
    wire       lut_valid;

    grayscale u_grayscale (
        .pixel_in(pixel_in),
        .gray_out(gray_pixel)
    );

    binarize u_binarize (
        .gray_in(gray_pixel),
        .binary_out(binary_pixel)
    );

    majority3x3 u_majority3x3 (
        .clk(clk),
        .rst(rst),
        .frame_start(frame_start),
        .frame_done(frame_done),
        .pixel_valid(pixel_valid),
        .x(x),
        .y(y),
        .binary_in(binary_pixel),
        .frame_start_out(denoised_frame_start),
        .frame_done_out(denoised_frame_done),
        .pixel_valid_out(denoised_valid),
        .x_out(denoised_x),
        .y_out(denoised_y),
        .binary_out(denoised_pixel)
    );

    scanline_feature #(
        .UPPER_Y(12'd55),
        .LOWER_Y(12'd165),
        .MIDDLE_X(12'd70)
    ) u_scanline_feature (
        .clk(clk),
        .rst(rst),
        .frame_start(denoised_frame_start),
        .frame_done(denoised_frame_done),
        .pixel_valid(denoised_valid),
        .x(denoised_x),
        .y(denoised_y),
        .binary_pixel(denoised_pixel),
        .upper_transitions(upper_transitions),
        .lower_transitions(lower_transitions),
        .middle_vertical_transitions(middle_vertical_transitions),
        .upper_side_bias(upper_side_bias),
        .lower_side_bias(lower_side_bias),
        .feature_valid(feature_valid)
    );

    digit_lut u_digit_lut (
        .upper_transitions(upper_transitions),
        .lower_transitions(lower_transitions),
        .middle_vertical_transitions(middle_vertical_transitions),
        .upper_side_bias(upper_side_bias),
        .lower_side_bias(lower_side_bias),
        .digit(digit),
        .valid(lut_valid)
    );

    assign digit_valid = feature_valid && lut_valid;

endmodule
