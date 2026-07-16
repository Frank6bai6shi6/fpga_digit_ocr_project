module grayscale (
    input  wire [7:0] pixel_in,
    output wire [7:0] gray_out
);

    assign gray_out = pixel_in;

endmodule
