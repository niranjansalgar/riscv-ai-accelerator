module mux2 #(
    parameter int W = 32
)(
    input logic [W-1:0] a,
    input logic [W-1:0] b,
    input logic sel,
    output logic [W-1:0] y
);

always_comb begin
    if(sel) begin
        y = b;
    end else begin
        y = a;
    end
end

endmodule
