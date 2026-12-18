// Fixed WIDTH=8 exploration. Reverse both sides to reuse the left barrel.
module candidate(input [7:0] a,b, input [2:0] op,
                 output reg [7:0] y, output carry,zero);
    function automatic [7:0] reverse(input [7:0] x);
        integer k;
        for(k=0;k<8;k=k+1) reverse[k] = x[7-k];
    endfunction
    wire right_shift = op == 6;
    wire [7:0] operand = right_shift ? reverse(a) : a;
    wire [7:0] shifted = operand << b[2:0];
    wire [7:0] barrel = right_shift ? reverse(shifted) : shifted;
`ifdef SHARE_ADD
    wire [8:0] sum = {1'b0,a} + {1'b0,(b ^ {8{op[0]}})} + op[0];
    wire [7:0] difference = sum[7:0];
`else
    wire [8:0] sum = {1'b0,a} + {1'b0,b};
    wire [7:0] difference = a - b;
`endif
    assign carry = (op == 0) && sum[8];
    assign zero = ~|y;
    always @* begin
        case (op)
            0: y = sum[7:0];
            1: y = difference;
            2: y = a & b;
            3: y = a | b;
            4: y = a ^ b;
            5,6: y = barrel;
            7: y = ~(a ^ b);
            default: y = 0;
        endcase
    end
endmodule
