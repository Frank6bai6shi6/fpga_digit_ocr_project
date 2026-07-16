`timescale 1ns/1ps

module tb_top;

    reg         clk;
    reg         rst;
    reg         frame_start;
    reg         frame_done;
    reg         pixel_valid;
    reg  [11:0] x;
    reg  [11:0] y;
    reg  [7:0]  pixel_in;
    wire [3:0]  digit;
    wire        digit_valid;

    integer current_digit;
    integer xx;
    integer yy;

    top dut (
        .clk(clk),
        .rst(rst),
        .frame_start(frame_start),
        .frame_done(frame_done),
        .pixel_valid(pixel_valid),
        .x(x),
        .y(y),
        .pixel_in(pixel_in),
        .digit(digit),
        .digit_valid(digit_valid)
    );

    initial begin
        clk = 1'b0;
        forever #5 clk = ~clk;
    end

    function segment_enabled;
        input integer d;
        input [7:0] segment;
        begin
            case (d)
                0: segment_enabled = (segment == "a") || (segment == "b") ||
                                     (segment == "c") || (segment == "d") ||
                                     (segment == "e") || (segment == "f");
                1: segment_enabled = (segment == "b") || (segment == "c");
                2: segment_enabled = (segment == "a") || (segment == "b") ||
                                     (segment == "d") || (segment == "e") ||
                                     (segment == "g");
                3: segment_enabled = (segment == "a") || (segment == "b") ||
                                     (segment == "c") || (segment == "d") ||
                                     (segment == "g");
                4: segment_enabled = (segment == "b") || (segment == "c") ||
                                     (segment == "f") || (segment == "g");
                5: segment_enabled = (segment == "a") || (segment == "c") ||
                                     (segment == "d") || (segment == "f") ||
                                     (segment == "g");
                6: segment_enabled = (segment == "a") || (segment == "c") ||
                                     (segment == "d") || (segment == "e") ||
                                     (segment == "f") || (segment == "g");
                7: segment_enabled = (segment == "a") || (segment == "b") ||
                                     (segment == "c");
                8: segment_enabled = 1'b1;
                9: segment_enabled = (segment == "a") || (segment == "b") ||
                                     (segment == "c") || (segment == "d") ||
                                     (segment == "f") || (segment == "g");
                default: segment_enabled = 1'b0;
            endcase
        end
    endfunction

    function in_rect;
        input integer px;
        input integer py;
        input integer x0;
        input integer y0;
        input integer x1;
        input integer y1;
        begin
            in_rect = (px >= x0) && (px <= x1) && (py >= y0) && (py <= y1);
        end
    endfunction

    function lit_pixel;
        input integer d;
        input integer px;
        input integer py;
        begin
            lit_pixel =
                (segment_enabled(d, "a") && in_rect(px, py, 45, 25, 115, 42)) ||
                (segment_enabled(d, "b") && in_rect(px, py, 112, 38, 129, 125)) ||
                (segment_enabled(d, "c") && in_rect(px, py, 112, 135, 129, 222)) ||
                (segment_enabled(d, "d") && in_rect(px, py, 45, 218, 115, 235)) ||
                (segment_enabled(d, "e") && in_rect(px, py, 31, 135, 48, 222)) ||
                (segment_enabled(d, "f") && in_rect(px, py, 31, 38, 48, 125)) ||
                (segment_enabled(d, "g") && in_rect(px, py, 45, 121, 115, 138));
        end
    endfunction

    task send_frame;
        input integer d;
        integer wait_count;
        begin
            @(posedge clk);
            frame_start <= 1'b1;
            frame_done <= 1'b0;
            pixel_valid <= 1'b0;
            @(posedge clk);
            frame_start <= 1'b0;

            for (yy = 0; yy < 260; yy = yy + 1) begin
                for (xx = 0; xx < 160; xx = xx + 1) begin
                    x <= xx[11:0];
                    y <= yy[11:0];
                    pixel_in <= lit_pixel(d, xx, yy) ? 8'd20 : 8'd245;
                    pixel_valid <= 1'b1;
                    @(posedge clk);
                end
            end

            pixel_valid <= 1'b0;
            frame_done <= 1'b1;
            @(posedge clk);
            frame_done <= 1'b0;
            wait_count = 0;
            #1;
            while (!digit_valid && wait_count < 8) begin
                wait_count = wait_count + 1;
                @(posedge clk);
                #1;
            end
            if (!digit_valid || digit !== d[3:0]) begin
                $display("FAIL digit %0d, got digit=%0d valid=%0d", d, digit, digit_valid);
                $finish;
            end
            @(posedge clk);
        end
    endtask

    initial begin
        rst = 1'b1;
        frame_start = 1'b0;
        frame_done = 1'b0;
        pixel_valid = 1'b0;
        x = 12'd0;
        y = 12'd0;
        pixel_in = 8'd245;

        repeat (4) @(posedge clk);
        rst = 1'b0;

        for (current_digit = 0; current_digit < 10; current_digit = current_digit + 1) begin
            send_frame(current_digit);
        end

        $display("tb_top PASS");
        $finish;
    end

endmodule
