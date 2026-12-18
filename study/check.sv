module check;
    reg [7:0] a,b;
    reg [2:0] op;
    wire [7:0] y;
    wire carry, zero;
    alu dut(.*);
    integer i,j,k,expected,tests,scale;
    initial begin
        tests=0;
        for(k=0;k<8;k=k+1)
          for(j=0;j<256;j=j+1)
            for(i=0;i<256;i=i+1) begin
                a=i; b=j; op=k;
                scale=2**(j%8);
                case(k)
                  0: expected=i+j;
                  1: expected=(256+i-j)%256;
                  2: expected=i&j;
                  3: expected=i|j;
                  4: expected=i^j;
                  5: expected=(i*scale)%256;
                  6: expected=i/scale;
                  7: expected=255-(i^j);
                endcase
                #1;
                if({zero,carry,y} !== {(expected%256==0),(expected>255),expected[7:0]})
                   $fatal(1,"MISMATCH op=%0d a=%0d b=%0d expected=%0d got=%b",k,i,j,expected,{zero,carry,y});
                tests=tests+1;
            end
        if(tests!=524288) $fatal(1,"incomplete");
        $display("ALU_EXHAUSTIVE_PASS %0d",tests);
        $finish;
    end
endmodule
