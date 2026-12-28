import cocotb
from cocotb.triggers import Timer

# (instruction, what it is, expected immediate)
CASES = [
    (0x00500113, "addi x2, x0, 5",      5),
    (0xffd28393, "addi x7, x5, -3",    -3),
    (0x00c22483, "lw x9, 12(x4)",       12),
    (0xff8280e7, "jalr x1, -8(x5)",    -8),
    (0x00942a23, "sw x9, 20(x8)",       20),
    (0xfe712e23, "sw x7, -4(x2)",      -4),
    (0xfe208ce3, "beq x1, x2, -8",     -8),
    (0x004191e3, "bne x3, x4, +2050",   2050),
    (0x123452b7, "lui x5, 0x12345",     0x12345000),
    (0xfffff317, "auipc x6, 0xfffff",  -4096),
    (0xffdff0ef, "jal x1, -4",         -4),
    (0x0070006f, "jal x0, +2054",       2054),
    (0x003102b3, "add x5, x2, x3",      0),
]

@cocotb.test()
async def known_instructions(dut):
    wrong = 0
    for instr, text, imm in CASES:
        dut.instr.value = instr
        await Timer(1, unit="ns")
        got = dut.imm.value.to_signed()
        ok = got == imm
        wrong += not ok
        dut._log.info(f"{'ok   ' if ok else 'WRONG'} {text:20s} want={imm:<10} got={got}")
    assert wrong == 0, f"{wrong} of {len(CASES)} wrong"
