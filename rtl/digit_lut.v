module digit_lut (
    input  wire [2:0] upper_transitions,
    input  wire [2:0] lower_transitions,
    input  wire [2:0] middle_vertical_transitions,
    input  wire [1:0] upper_side_bias,
    input  wire [1:0] lower_side_bias,
    output reg  [3:0] digit,
    output reg        valid
);

    localparam SIDE_BALANCED = 2'd0;
    localparam SIDE_LEFT     = 2'd1;
    localparam SIDE_RIGHT    = 2'd2;

    always @* begin
        digit = 4'd15;
        valid = 1'b1;

        case ({
            upper_transitions,
            lower_transitions,
            middle_vertical_transitions,
            upper_side_bias,
            lower_side_bias
        })
            {3'd4, 3'd4, 3'd4, SIDE_BALANCED, SIDE_BALANCED}: digit = 4'd0;
            {3'd2, 3'd2, 3'd0, SIDE_RIGHT,    SIDE_RIGHT}:    digit = 4'd1;
            {3'd2, 3'd2, 3'd6, SIDE_RIGHT,    SIDE_LEFT}:     digit = 4'd2;
            {3'd2, 3'd2, 3'd6, SIDE_RIGHT,    SIDE_RIGHT}:    digit = 4'd3;
            {3'd4, 3'd2, 3'd2, SIDE_BALANCED, SIDE_RIGHT}:    digit = 4'd4;
            {3'd2, 3'd2, 3'd6, SIDE_LEFT,     SIDE_RIGHT}:    digit = 4'd5;
            {3'd2, 3'd4, 3'd6, SIDE_LEFT,     SIDE_BALANCED}: digit = 4'd6;
            {3'd2, 3'd2, 3'd2, SIDE_RIGHT,    SIDE_RIGHT}:    digit = 4'd7;
            {3'd4, 3'd4, 3'd6, SIDE_BALANCED, SIDE_BALANCED}: digit = 4'd8;
            {3'd4, 3'd2, 3'd6, SIDE_BALANCED, SIDE_RIGHT}:    digit = 4'd9;
            default: begin
                digit = 4'd15;
                valid = 1'b0;
            end
        endcase
    end

endmodule
