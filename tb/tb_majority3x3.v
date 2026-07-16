`timescale 1ns/1ps

module tb_majority3x3;

    reg clk;
    reg rst;
    reg frame_start;
    reg frame_done;
    reg pixel_valid;
    reg [11:0] x;
    reg [11:0] y;
    reg binary_in;
    wire frame_start_out;
    wire frame_done_out;
    wire pixel_valid_out;
    wire [11:0] x_out;
    wire [11:0] y_out;
    wire binary_out;

    integer xx;
    integer yy;
    reg pixels [0:4][0:4];

    majority3x3 #(
        .IMAGE_WIDTH(5)
    ) dut (
        .clk(clk),
        .rst(rst),
        .frame_start(frame_start),
        .frame_done(frame_done),
        .pixel_valid(pixel_valid),
        .x(x),
        .y(y),
        .binary_in(binary_in),
        .frame_start_out(frame_start_out),
        .frame_done_out(frame_done_out),
        .pixel_valid_out(pixel_valid_out),
        .x_out(x_out),
        .y_out(y_out),
        .binary_out(binary_out)
    );

    initial begin
        clk = 1'b0;
        forever #5 clk = ~clk;
    end

    task send_frame;
        begin
            @(posedge clk);
            frame_start <= 1'b1;
            pixel_valid <= 1'b0;
            frame_done <= 1'b0;
            @(posedge clk);
            frame_start <= 1'b0;

            for (yy = 0; yy < 5; yy = yy + 1) begin
                for (xx = 0; xx < 5; xx = xx + 1) begin
                    x <= xx[11:0];
                    y <= yy[11:0];
                    binary_in <= pixels[yy][xx];
                    pixel_valid <= 1'b1;
                    @(posedge clk);
                    #1;
                    if (pixel_valid_out && x_out == 12'd1 && y_out == 12'd1 &&
                        binary_out !== 1'b0) begin
                        $display("FAIL isolated noise was not removed");
                        $finish;
                    end
                    if (pixel_valid_out && x_out == 12'd3 && y_out == 12'd3 &&
                        binary_out !== 1'b1) begin
                        $display("FAIL dense region was not preserved");
                        $finish;
                    end
                end
            end

            pixel_valid <= 1'b0;
            frame_done <= 1'b1;
            @(posedge clk);
            frame_done <= 1'b0;
        end
    endtask

    initial begin
        rst = 1'b1;
        frame_start = 1'b0;
        frame_done = 1'b0;
        pixel_valid = 1'b0;
        x = 12'd0;
        y = 12'd0;
        binary_in = 1'b0;

        for (yy = 0; yy < 5; yy = yy + 1) begin
            for (xx = 0; xx < 5; xx = xx + 1) begin
                pixels[yy][xx] = 1'b0;
            end
        end
        pixels[1][1] = 1'b1;
        for (yy = 2; yy < 5; yy = yy + 1) begin
            for (xx = 2; xx < 5; xx = xx + 1) begin
                pixels[yy][xx] = 1'b1;
            end
        end

        repeat (4) @(posedge clk);
        rst = 1'b0;

        send_frame();

        $display("tb_majority3x3 PASS");
        $finish;
    end

endmodule
