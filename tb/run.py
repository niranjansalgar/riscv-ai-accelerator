import sys
from pathlib import Path
from cocotb_tools.runner import get_runner

top = sys.argv[1]
root = Path(__file__).resolve().parent.parent
runner = get_runner("icarus")
runner.build(sources=[root / "rtl" / f"{top}.sv"], hdl_toplevel=top,
             timescale=("1ns", "1ps"), always=True)
runner.test(hdl_toplevel=top, test_module=f"test_{top}", test_dir=root / "tb")