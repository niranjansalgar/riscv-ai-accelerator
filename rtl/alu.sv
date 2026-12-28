module alu
(
    input logic [31:0] a,
    input logic [31:0] b,
    input logic [3:0] op,
    output logic [31:0] y 
);

always_comb begin
    case (op)
        4'b0000 : y = a+b;
        4'b0001 : y = a << b[4:0];
    //    4'b0001 : y = a << 1;

        /*
        We can also do
        y = {31'b0,$signed(a) < $signed(b)};
        */

        4'b0010 : if($signed(a) < $signed(b))begin
                y = 1;
            end else begin
                y = 0;
            end
        4'b0011 : if(a < b)begin
                y = 1;
            end else begin
                y = 0;
            end
        4'b0100 : y = a ^ b;
        4'b0101 : y = a >> b[4:0];
        4'b0110 : y = a | b;
        4'b0111 : y = a & b;
        4'b1000 : y = a - b;
        4'b1101: y = $signed(a) >>> b[4:0];
        default: y = 32'b0;
    endcase
end    

endmodule
