import random
import cocotb
from cocotb.triggers import Timer

MASK = 0xFFFFFFFF

@cocotb.test()
async def add_works(dut):
    dut.a.value = 5
    dut.b.value = 7
    dut.op.value = 0b0000
    await Timer(1, unit="ns")
    assert int(dut.y.value) == 12

@cocotb.test()
async def sub_works(dut):
    dut.a.value = 7
    dut.b.value = 5
    dut.op.value = 0b1000
    await Timer(1, unit="ns")
    assert int(dut.y.value) == 2

def to_signed(x):
    if x >= 2**31:
        return x - 4294967296
    return x

def model(a,b,op):
    if op == 0b0000: return (a + b) & MASK
    if op == 0b1000: return (a - b) & MASK
    if op == 0b0100: return (a ^ b)
    if op == 0b0110: return (a | b)
    if op == 0b0111: return (a & b)
    if op == 0b0011: return (a < b)
    if op == 0b0001: return (a << (b & 31)) & MASK
    if op == 0b0101: return (a >> (b & 31))
    if op == 0b0010: return (to_signed(a) < to_signed(b))
    if op == 0b1101: return (to_signed(a) >> (b & 31)) & MASK
    return 0

@cocotb.test()
async def random_test(dut):
    for i in range(10000):
        a  = random.getrandbits(32)
        b  = random.getrandbits(32)
        op = random.getrandbits(4)
        dut.a.value = a
        dut.b.value = b
        dut.op.value = op
        await Timer(1, unit="ns")
        got  = int(dut.y.value)
        want = model(a, b, op)
        assert got == want, f"op={op:04b} a={a:08x} b={b:08x} got={got:08x} want={want:08x}"