TOP ?= mux2

.PHONY: lint synth

lint:
	verilator --lint-only -Wall rtl/$(TOP).sv

synth:
	yosys -p "read_verilog -sv rtl/$(TOP).sv; synth -top $(TOP); stat"
