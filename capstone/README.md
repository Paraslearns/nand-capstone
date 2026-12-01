# Capstone: Make the Computer Draw a Box

Personal number: **K = 40** (roll number ending in 40)

## Box dimensions

- Top row: 40
- Height: 20 rows
- Width: `16 × ((40 mod 4) + 1) = 16` pixels (one screen word)
- First screen word: `SCREEN + 32 × 40 = 17664`

`Part_C/Box.asm` polls `KBD`. A nonzero key value draws `-1` into the 20 screen words, stepping 32 words per row. With no key pressed it clears those words to zero.

## Assembler

Run from this folder with `python Part_B/assembler.py Part_C/Box.asm --k 40`. It creates `Part_C/Box.hack`. Part A HDL files are in `Part_A/`. For another input, pass its `.asm` path. The assembler performs two passes, handles predefined symbols, labels and RAM variables, and reports malformed instructions with source line numbers. K=40 has `K mod 3 = 1`, so the selected extra feature is clear line-numbered diagnostics. `symbols.txt` is generated only for K values where `K mod 3 = 0`.

## HDL

`Part_A/CPU.hdl`, `Part_A/Memory.hdl`, and `Part_A/Computer.hdl` follow the standard Hack interfaces. They expect the supporting chips (`ARegister`, `DRegister`, `ALU`, `PC`, `RAM16K`, `Screen`, `Keyboard`, `ROM32K`, and the logic/mux chips) to be available in the Hardware Simulator library or the same project. Official test scripts and screenshots were not present in the supplied workspace; place captured simulator results and CPU Emulator screenshot in the report before submission.
