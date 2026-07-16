module scanline_feature #(
    parameter X0 = 12'd20,
    parameter Y0 = 12'd15,
    parameter X1 = 12'd140,
    parameter Y1 = 12'd245,
    parameter UPPER_Y = 12'd80,
    parameter LOWER_Y = 12'd180,
    parameter MIDDLE_X = 12'd80
) (
    input  wire        clk,
    input  wire        rst,
    input  wire        frame_start,
    input  wire        frame_done,
    input  wire        pixel_valid,
    input  wire [11:0] x,
    input  wire [11:0] y,
    input  wire        binary_pixel,
    output reg  [2:0]  upper_transitions,
    output reg  [2:0]  lower_transitions,
    output reg  [2:0]  middle_vertical_transitions,
    output reg  [1:0]  upper_side_bias,
    output reg  [1:0]  lower_side_bias,
    output reg         feature_valid
);

    localparam SIDE_BALANCED = 2'd0;
    localparam SIDE_LEFT     = 2'd1;
    localparam SIDE_RIGHT    = 2'd2;
    localparam MID_X         = (X0 + X1) / 2;

    reg [2:0] upper_count;
    reg [2:0] lower_count;
    reg [2:0] middle_count;
    reg       upper_last;
    reg       lower_last;
    reg       middle_last;
    reg [7:0] upper_left_pixels;
    reg [7:0] upper_right_pixels;
    reg [7:0] lower_left_pixels;
    reg [7:0] lower_right_pixels;

    wire in_upper_line = pixel_valid && (y == UPPER_Y) && (x >= X0) && (x < X1);
    wire in_lower_line = pixel_valid && (y == LOWER_Y) && (x >= X0) && (x < X1);
    wire in_middle_line = pixel_valid && (x == MIDDLE_X) && (y >= Y0) && (y < Y1);
    wire upper_left_half = in_upper_line && (x < MID_X);
    wire lower_left_half = in_lower_line && (x < MID_X);
    wire upper_last_pixel = in_upper_line && (x == (X1 - 1));
    wire lower_last_pixel = in_lower_line && (x == (X1 - 1));
    wire middle_last_pixel = in_middle_line && (y == (Y1 - 1));

    always @(posedge clk or posedge rst) begin
        if (rst) begin
            upper_count <= 3'd0;
            lower_count <= 3'd0;
            middle_count <= 3'd0;
            upper_last <= 1'b0;
            lower_last <= 1'b0;
            middle_last <= 1'b0;
            upper_left_pixels <= 8'd0;
            upper_right_pixels <= 8'd0;
            lower_left_pixels <= 8'd0;
            lower_right_pixels <= 8'd0;
            upper_transitions <= 3'd0;
            lower_transitions <= 3'd0;
            middle_vertical_transitions <= 3'd0;
            upper_side_bias <= SIDE_BALANCED;
            lower_side_bias <= SIDE_BALANCED;
            feature_valid <= 1'b0;
        end else begin
            feature_valid <= 1'b0;

            if (frame_start) begin
                upper_count <= 3'd0;
                lower_count <= 3'd0;
                middle_count <= 3'd0;
                upper_last <= 1'b0;
                lower_last <= 1'b0;
                middle_last <= 1'b0;
                upper_left_pixels <= 8'd0;
                upper_right_pixels <= 8'd0;
                lower_left_pixels <= 8'd0;
                lower_right_pixels <= 8'd0;
            end

            if (in_upper_line) begin
                upper_count <= upper_count
                    + (binary_pixel != upper_last)
                    + (upper_last_pixel && binary_pixel);
                upper_last <= upper_last_pixel ? 1'b0 : binary_pixel;
                if (binary_pixel) begin
                    if (upper_left_half) begin
                        upper_left_pixels <= upper_left_pixels + 8'd1;
                    end else begin
                        upper_right_pixels <= upper_right_pixels + 8'd1;
                    end
                end
            end

            if (in_lower_line) begin
                lower_count <= lower_count
                    + (binary_pixel != lower_last)
                    + (lower_last_pixel && binary_pixel);
                lower_last <= lower_last_pixel ? 1'b0 : binary_pixel;
                if (binary_pixel) begin
                    if (lower_left_half) begin
                        lower_left_pixels <= lower_left_pixels + 8'd1;
                    end else begin
                        lower_right_pixels <= lower_right_pixels + 8'd1;
                    end
                end
            end

            if (in_middle_line) begin
                middle_count <= middle_count
                    + (binary_pixel != middle_last)
                    + (middle_last_pixel && binary_pixel);
                middle_last <= middle_last_pixel ? 1'b0 : binary_pixel;
            end

            if (frame_done) begin
                upper_transitions <= upper_count;
                lower_transitions <= lower_count;
                middle_vertical_transitions <= middle_count;

                if (upper_left_pixels > upper_right_pixels) begin
                    upper_side_bias <= SIDE_LEFT;
                end else if (upper_right_pixels > upper_left_pixels) begin
                    upper_side_bias <= SIDE_RIGHT;
                end else begin
                    upper_side_bias <= SIDE_BALANCED;
                end

                if (lower_left_pixels > lower_right_pixels) begin
                    lower_side_bias <= SIDE_LEFT;
                end else if (lower_right_pixels > lower_left_pixels) begin
                    lower_side_bias <= SIDE_RIGHT;
                end else begin
                    lower_side_bias <= SIDE_BALANCED;
                end

                feature_valid <= 1'b1;
            end
        end
    end

endmodule
