module majority3x3 #(
    parameter IMAGE_WIDTH = 160
) (
    input  wire        clk,
    input  wire        rst,
    input  wire        frame_start,
    input  wire        frame_done,
    input  wire        pixel_valid,
    input  wire [11:0] x,
    input  wire [11:0] y,
    input  wire        binary_in,
    output reg         frame_start_out,
    output reg         frame_done_out,
    output reg         pixel_valid_out,
    output reg  [11:0] x_out,
    output reg  [11:0] y_out,
    output reg         binary_out
);

    reg line_prev1 [0:IMAGE_WIDTH-1];
    reg line_prev2 [0:IMAGE_WIDTH-1];
    reg curr_xm1;
    reg curr_xm2;
    reg prev1_xm1;
    reg prev1_xm2;
    reg prev2_xm1;
    reg prev2_xm2;

    wire prev1_x = line_prev1[x];
    wire prev2_x = line_prev2[x];
    wire [3:0] active_count =
        curr_xm2 + curr_xm1 + binary_in +
        prev1_xm2 + prev1_xm1 + prev1_x +
        prev2_xm2 + prev2_xm1 + prev2_x;
    wire window_valid = pixel_valid && (x >= 12'd2) && (y >= 12'd2);

    integer i;

    always @(posedge clk or posedge rst) begin
        if (rst) begin
            for (i = 0; i < IMAGE_WIDTH; i = i + 1) begin
                line_prev1[i] <= 1'b0;
                line_prev2[i] <= 1'b0;
            end
            curr_xm1 <= 1'b0;
            curr_xm2 <= 1'b0;
            prev1_xm1 <= 1'b0;
            prev1_xm2 <= 1'b0;
            prev2_xm1 <= 1'b0;
            prev2_xm2 <= 1'b0;
            frame_start_out <= 1'b0;
            frame_done_out <= 1'b0;
            pixel_valid_out <= 1'b0;
            x_out <= 12'd0;
            y_out <= 12'd0;
            binary_out <= 1'b0;
        end else begin
            frame_start_out <= frame_start;
            frame_done_out <= frame_done;
            pixel_valid_out <= window_valid;
            x_out <= x - 12'd1;
            y_out <= y - 12'd1;
            binary_out <= active_count >= 4'd5;

            if (frame_start) begin
                for (i = 0; i < IMAGE_WIDTH; i = i + 1) begin
                    line_prev1[i] <= 1'b0;
                    line_prev2[i] <= 1'b0;
                end
                curr_xm1 <= 1'b0;
                curr_xm2 <= 1'b0;
                prev1_xm1 <= 1'b0;
                prev1_xm2 <= 1'b0;
                prev2_xm1 <= 1'b0;
                prev2_xm2 <= 1'b0;
            end else if (pixel_valid) begin
                line_prev2[x] <= prev1_x;
                line_prev1[x] <= binary_in;

                if (x == 12'd0) begin
                    curr_xm2 <= 1'b0;
                    curr_xm1 <= binary_in;
                    prev1_xm2 <= 1'b0;
                    prev1_xm1 <= prev1_x;
                    prev2_xm2 <= 1'b0;
                    prev2_xm1 <= prev2_x;
                end else begin
                    curr_xm2 <= curr_xm1;
                    curr_xm1 <= binary_in;
                    prev1_xm2 <= prev1_xm1;
                    prev1_xm1 <= prev1_x;
                    prev2_xm2 <= prev2_xm1;
                    prev2_xm1 <= prev2_x;
                end
            end
        end
    end

endmodule
