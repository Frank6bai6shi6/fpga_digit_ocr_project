module binarize #(
    parameter THRESHOLD = 8'd128
) (
    input  wire [7:0] gray_in,
    output wire       binary_out
);

    assign binary_out = gray_in < THRESHOLD;

endmodule
