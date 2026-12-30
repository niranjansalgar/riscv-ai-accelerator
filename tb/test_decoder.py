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