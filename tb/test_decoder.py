import random
import cocotb
from cocotb.triggers import Timer

# instruction, text, rs1, rs2 (None = not used), rd, alu_op, use_imm
CASES = [
    (0x003102b3, "add x5, x2, x3",      2,  3,    5,  0b0000, 0),
    (0x40628533, "sub x10, x5, x6",     5,  6,    10, 0b1000, 0),
    (0x4014d233, "sra x4, x9, x1",      9,  1,    4,  0b1101, 0),
    (0x01df7fb3, "and x31, x30, x29",   30, 29,   31, 0b0111, 0),
    (0x00500113, "addi x2, x0, 5",      0,  None, 2,  0b0000, 1),
    (0xfff34313, "xori x6, x6, -1",     6,  None, 6,  0b0100, 1),
    (0x00441413, "slli x8, x8, 4",      8,  None, 8,  0b0001, 1),
    (0x00445413, "srli x8, x8, 4",      8,  None, 8,  0b0101, 1),
    (0x40445413, "srai x8, x8, 4",      8,  None, 8,  0b1101, 1),
    (0xfff23193, "sltiu x3, x4, -1",    4,  None, 3,  0b0011, 1),
    (0xffd28393, "addi x7, x5, -3",     5,  None, 7,  0b0000, 1),
]

@cocotb.test()
async def known_instructions(dut):
    wrong = 0
    for instr, text, rs1, rs2, rd, op, use_imm in CASES:
        dut.instr.value = instr
        await Timer(1, unit="ns")
        want = dict(rs1=rs1, rs2=rs2, rd=rd, alu_op=op, use_imm=use_imm, reg_write=1, illegal=0)
        bad = [f"{k}: want {v} got {getattr(dut, k).value}" for k, v in want.items()
               if v is not None and int(getattr(dut, k).value) != v]
        wrong += bool(bad)
        dut._log.info(f"{'WRONG' if bad else 'ok   '} {text:20s} {'; '.join(bad)}")
    assert wrong == 0, f"{wrong} of {len(CASES)} wrong"

@cocotb.test()
async def garbage_is_illegal(dut):
    for instr in (0x00000000, 0xffffffff):
        dut.instr.value = instr
        await Timer(1, unit="ns")
        assert dut.illegal.value == 1, f"{instr:08x} should be illegal"
        assert dut.reg_write.value == 0, f"{instr:08x} must not write a register"

@cocotb.test()
async def mul_is_illegal(dut):
    dut.instr.value = 0x023102b3
    await Timer(1, unit="ns")
    assert dut.illegal.value == 1, "bad mul should be illegal"
    assert dut.reg_write.value == 0, "bad mul must not write a register"

@cocotb.test()
async def bad_sub_is_illegal(dut):
    dut.instr.value = 0x42628533
    await Timer(1, unit="ns")
    assert dut.illegal.value == 1, "bad sub should be illegal"
    assert dut.reg_write.value == 0, "bad sub must not write a register"

@cocotb.test()
async def bad_slli_is_illegal(dut):
    dut.instr.value = 0x02441413
    await Timer(1, unit="ns")
    assert dut.illegal.value == 1, "bad slli should be illegal"
    assert dut.reg_write.value == 0, "bad slli must not write a register"

@cocotb.test()
async def bad_srai_is_illegal(dut):
    dut.instr.value = 0x42445413
    await Timer(1, unit="ns")
    assert dut.illegal.value == 1, "bad srai should be illegal"
    assert dut.reg_write.value == 0, "bad srai must not write a register"

@cocotb.test()
async def lw_works(dut):
    dut.instr.value = 0x00c22483
    await Timer(1, unit="ns")
    assert dut.rs1.value == 4
    assert dut.rd.value == 9
    assert dut.alu_op.value == 0b0000
    assert dut.use_imm.value == 1
    assert dut.reg_write.value == 1
    assert dut.mem_read.value == 1
    assert dut.mem_write.value == 0
    assert dut.illegal.value == 0

@cocotb.test()
async def sw_works(dut):
    dut.instr.value = 0x00942a23
    await Timer(1, unit="ns")
    assert dut.rs1.value == 8
    assert dut.rs2.value == 9
    assert dut.alu_op.value == 0b0000
    assert dut.use_imm.value == 1
    assert dut.reg_write.value == 0
    assert dut.mem_read.value == 0
    assert dut.mem_write.value == 1
    assert dut.illegal.value == 0

@cocotb.test()
async def bad_load_is_illegal(dut):
    dut.instr.value = 0x00c23483
    await Timer(1, unit="ns")
    assert dut.illegal.value == 1, "bad lw should be illegal"
    assert dut.reg_write.value == 0, "bad lw must not write a register"
    assert dut.mem_read.value == 0, "bad lw must not read a memory"

@cocotb.test()
async def bad_store_is_illegal(dut):
    dut.instr.value = 0x00943a23
    await Timer(1, unit="ns")
    assert dut.illegal.value == 1, "bad sw should be illegal"
    assert dut.mem_write.value == 0, "bad sw must not write a memory"

@cocotb.test()
async def beq_works(dut):
    dut.instr.value = 0xfe208ce3
    await Timer(1, unit="ns")
    assert dut.rs1.value == 1
    assert dut.rs2.value == 2
    assert dut.alu_op.value == 0b0000
    assert dut.use_imm.value == 1
    assert dut.reg_write.value == 0
    assert dut.mem_read.value == 0
    assert dut.mem_write.value == 0
    assert dut.branch.value == 1
    assert dut.use_pc.value == 1
    assert dut.illegal.value == 0

@cocotb.test()
async def bad_branch_is_illegal(dut):
    dut.instr.value = 0xfe20ace3
    await Timer(1, unit="ns")
    assert dut.illegal.value == 1, "bad branch should be illegal"
    assert dut.branch.value == 0, "bad branch must not branch"

@cocotb.test()
async def jal_works(dut):
    dut.instr.value = 0xffdff0ef
    await Timer(1, unit="ns")
    assert dut.rd.value == 1
    assert dut.alu_op.value == 0b0000
    assert dut.use_imm.value == 1
    assert dut.reg_write.value == 1
    assert dut.mem_read.value == 0
    assert dut.mem_write.value == 0
    assert dut.branch.value == 0
    assert dut.use_pc.value == 1
    assert dut.jump.value == 1
    assert dut.illegal.value == 0

@cocotb.test()
async def jalr_works(dut):
    dut.instr.value = 0xff8280e7
    await Timer(1, unit="ns")
    assert dut.rs1.value == 5
    assert dut.rd.value == 1
    assert dut.alu_op.value == 0b0000
    assert dut.use_imm.value == 1
    assert dut.reg_write.value == 1
    assert dut.mem_read.value == 0
    assert dut.mem_write.value == 0
    assert dut.branch.value == 0
    assert dut.use_pc.value == 0
    assert dut.jump.value == 1
    assert dut.illegal.value == 0

@cocotb.test()
async def bad_jalr_is_illegal(dut):
    dut.instr.value = 0xff8290e7
    await Timer(1, unit="ns")
    assert dut.illegal.value == 1, "bad jump should be illegal"
    assert dut.reg_write.value == 0, "bad jump must not write register"
    assert dut.jump.value == 0, "bad jump should not jump"

@cocotb.test()
async def lui_works(dut):
    dut.instr.value = 0x123452b7
    await Timer(1, unit="ns")
    assert dut.rd.value == 5
    assert dut.reg_write.value == 1
    assert dut.imm_to_rd.value == 1
    assert dut.mem_read.value == 0
    assert dut.mem_write.value == 0
    assert dut.branch.value == 0
    assert dut.jump.value == 0
    assert dut.illegal.value == 0

@cocotb.test()
async def auipc_works(dut):
    dut.instr.value = 0xfffff317
    await Timer(1, unit="ns")
    assert dut.rd.value == 6
    assert dut.alu_op.value == 0b0000
    assert dut.imm_to_rd.value == 0
    assert dut.use_imm.value == 1
    assert dut.reg_write.value == 1
    assert dut.mem_read.value == 0
    assert dut.mem_write.value == 0
    assert dut.branch.value == 0
    assert dut.use_pc.value == 1
    assert dut.jump.value == 0
    assert dut.illegal.value == 0

# opcode: (use_imm, reg_write, mem_read, mem_write, branch, use_pc, jump, imm_to_rd)
ROWS = {
    0b0110011: (0, 1, 0, 0, 0, 0, 0, 0),   # R-type
    0b0000011: (1, 1, 1, 0, 0, 0, 0, 0),   # load
    0b0010011: (1, 1, 0, 0, 0, 0, 0, 0),   # I-type arithmetic
    0b0100011: (1, 0, 0, 1, 0, 0, 0, 0),   # store
    0b1100011: (1, 0, 0, 0, 1, 1, 0, 0),   # branch
    0b1101111: (1, 1, 0, 0, 0, 1, 1, 0),   # jal
    0b1100111: (1, 1, 0, 0, 0, 0, 1, 0),   # jalr
    0b0110111: (0, 1, 0, 0, 0, 0, 0, 1),   # lui
    0b0010111: (1, 1, 0, 0, 0, 1, 0, 0),   # auipc
}

def is_real(op, f3, f7):
    if op == 0b0110011: return f7 == 0 or (f7 == 0b0100000 and f3 in (0, 5))
    if op == 0b0010011 and f3 == 1: return f7 == 0
    if op == 0b0010011 and f3 == 5: return f7 in (0, 0b0100000)
    if op == 0b0000011: return f3 in (0, 1, 2, 4, 5)
    if op == 0b0100011: return f3 in (0, 1, 2)   # store: which f3 are real?
    if op == 0b1100011: return f3 in (0, 1, 4, 5, 6, 7)   # branch: which f3 are real?
    if op == 0b1100111: return f3 == 0   # jalr: which f3 is real?
    return op in ROWS

def model_alu_op(op, f3, f7):
    bit30 = (f7 >> 5) & 1
    if op == 0b0110011: return bit30 * 8 + f3                # R-type
    if op == 0b0010011 and f3 == 5: return bit30 * 8 + f3    # srli, srai
    if op == 0b0010011: return f3  # other I-type: bit 30 belongs to the immediate
    return 0                        # everything else: the ALU just adds

@cocotb.test()
async def random_test(dut):
    for i in range(10000):
        instr = random.getrandbits(32)
        if i % 10 != 0:                       # 9 times in 10: use an opcode from the table
            instr = (instr & ~0x7f) | random.choice(list(ROWS))
        if i % 2 == 0:                        # half the time: use a funct7 that can be real
            instr = (instr & 0x01ffffff) | (random.choice([0, 0b0100000]) << 25)

        op = instr & 0x7f
        f3 = (instr >> 12) & 7
        f7 = instr >> 25

        dut.instr.value = instr
        await Timer(1, unit="ns")

        if is_real(op, f3, f7):
            got = (int(dut.use_imm.value), int(dut.reg_write.value), int(dut.mem_read.value),
                   int(dut.mem_write.value), int(dut.branch.value), int(dut.use_pc.value),
                   int(dut.jump.value), int(dut.imm_to_rd.value))
            assert dut.illegal.value == 0, f"{instr:08x} is real but marked illegal"
            assert got == ROWS[op], f"{instr:08x} got={got} want={ROWS[op]}"
            assert dut.alu_op.value == model_alu_op(op, f3, f7), f"{instr:08x} wrong alu_op"
        else:
            assert dut.illegal.value == 1, f"{instr:08x} is fake but not marked illegal"
            assert dut.reg_write.value == 0, f"{instr:08x} is fake but writes a register"
            assert dut.mem_write.value == 0, f"{instr:08x} is fake but writes memory"
            assert dut.branch.value == 0, f"{instr:08x} is fake but branches"
            assert dut.jump.value == 0, f"{instr:08x} is fake but jumps"