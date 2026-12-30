module decoder
(
    input logic [31:0] instr,
    output logic [4:0] rs1,
    output logic [4:0] rs2,
    output logic [4:0] rd,
    output logic [3:0] alu_op,
    output logic use_imm,
    output logic reg_write,
    output logic mem_read,
    output logic mem_write,
    output logic branch,
    output logic use_pc,
    output logic jump,
    output logic imm_to_rd,
    output logic illegal
);

assign rs1 = instr[19:15];
assign rs2 = instr[24:20];
assign rd = instr[11:7];

always_comb begin
    alu_op = 4'b0000;
    use_imm = 1'b0;
    reg_write = 1'b0;
    illegal = 1'b0;
    mem_read = 1'b0;
    mem_write = 1'b0;
    branch = 1'b0;
    use_pc = 1'b0;
    jump = 1'b0;
    imm_to_rd = 1'b0;
    case (instr[6:0])
        7'b0110011 : begin
            if (instr[31:25] == 7'd0 || (instr[31:25] == 7'b0100000 && (instr[14:12] == 3'd0 || instr[14:12] == 3'd5))) begin
                alu_op = {instr[30], instr[14:12]};
                use_imm = 1'b0;
                reg_write = 1'b1;
            end else begin
                illegal = 1'b1;
            end
        end
        7'b0010011 : begin
            if(instr[14:12] == 3'b101) begin
                alu_op = {instr[30], instr[14:12]};
            end else begin
                alu_op = {1'b0, instr[14:12]};
            end
            use_imm = 1'b1;
            reg_write = 1'b1;
            if(instr[14:12] == 3'b001 && instr[31:25] != 7'b0000000) begin
                illegal = 1'b1;
                reg_write = 1'b0;
            end
            if(instr[14:12] == 3'b101 && instr[31:25] != 7'b0000000 && instr[31:25] != 7'b0100000) begin
                illegal = 1'b1;
                reg_write = 1'b0;
            end
        end
        7'b0000011 : begin
            use_imm = 1'b1;
            reg_write = 1'b1;
            mem_read = 1'b1;
            if(instr[14:12] == 3'b011 || instr[14:12] == 3'b110 || instr[14:12] == 3'b111) begin
                illegal = 1'b1;
                reg_write = 1'b0;
                mem_read = 1'b0;
            end
        end
        7'b0100011 : begin
            use_imm = 1'b1;
            mem_write = 1'b1;
            if(instr[14:12] > 3'b010) begin
                illegal = 1'b1;
                mem_write = 1'b0;
            end
        end
        7'b1100011 : begin
            use_imm = 1'b1;
            branch = 1'b1;
            use_pc = 1'b1;
            if(instr[14:12] == 3'b010 || instr[14:12] == 3'b011) begin
                illegal = 1'b1;
                branch = 1'b0;
            end
        end
        7'b1101111 : begin
            use_imm = 1'b1;
            reg_write = 1'b1;
            use_pc = 1'b1;
            jump = 1'b1;
        end
        7'b1100111 : begin
            if(instr[14:12] == 3'b000)begin
                use_imm = 1'b1;
                reg_write = 1'b1;
                jump = 1'b1;
            end else begin
                illegal = 1'b1;
            end
        end
        7'b0110111 : begin
            reg_write = 1'b1;
            imm_to_rd = 1'b1;
        end
        7'b0010111 : begin
            reg_write = 1'b1;
            use_imm = 1'b1;
            use_pc = 1'b1;
        end
        default : illegal = 1'b1;
    endcase
end

endmodule
