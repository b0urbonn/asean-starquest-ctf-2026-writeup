# Spectre Core

- **Category:** Reverse Engineering
- **Result:** Solved

## Walkthrough

A runner ELF plus `firmware.spc`: 564 instructions of custom VM bytecode. I reversed the dispatch loop, wrote a disassembler, and read the firmware like normal code.

1. Reverse `spectre_runner` first: the instruction set lives in its dispatch loop.
2. Map each opcode: load, compare, XOR, jump, and so on.
3. Disassemble `firmware.spc` with that opcode map.
4. The token checks are in the disassembly. Invert them: token is `SP3CTR3!`. Run the VM with it.

## Why it works

A custom VM is obfuscation with extra steps. Twenty minutes on a disassembler beats an hour of guessing inputs.

## PoC

Script: [`poc.py`](poc.py)

Usage: `python3 poc.py ./spectre_runner firmware.spc`

## Flag

`AJCCBC{sp3ctr3_vm_d1s4ss3mbl3r-239e49647dcbff55196a86bd59272d1b}`

## Lesson learned

Reverse the interpreter, then the bytecode is just code.
