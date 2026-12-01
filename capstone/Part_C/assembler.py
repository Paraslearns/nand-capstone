#!/usr/bin/env python3
"""Two-pass assembler for the Hack machine language (Nand2Tetris)."""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

DEST = {"": "000", "M": "001", "D": "010", "MD": "011", "A": "100", "AM": "101", "AD": "110", "AMD": "111"}
JUMP = {"": "000", "JGT": "001", "JEQ": "010", "JGE": "011", "JLT": "100", "JNE": "101", "JLE": "110", "JMP": "111"}
COMP = {
    "0": "0101010", "1": "0111111", "-1": "0111010", "D": "0001100", "A": "0110000", "M": "1110000",
    "!D": "0001101", "!A": "0110001", "!M": "1110001", "-D": "0001111", "-A": "0110011", "-M": "1110011",
    "D+1": "0011111", "A+1": "0110111", "M+1": "1110111", "D-1": "0001110", "A-1": "0110010", "M-1": "1110010",
    "D+A": "0000010", "D+M": "1000010", "D-A": "0010011", "D-M": "1010011", "A-D": "0000111", "M-D": "1000111",
    "D&A": "0000000", "D&M": "1000000", "D|A": "0010101", "D|M": "1010101",
}
PREDEFINED = {"SP": 0, "LCL": 1, "ARG": 2, "THIS": 3, "THAT": 4, **{f"R{i}": i for i in range(16)}, "SCREEN": 16384, "KBD": 24576}
SYMBOL_RE = re.compile(r"^[A-Za-z_.$:][\w.$:]*$")


class AssemblyError(Exception):
    def __init__(self, line: int, message: str):
        super().__init__(f"Line {line}: {message}")


def clean_lines(path: Path) -> list[tuple[int, str]]:
    result = []
    for number, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = raw.split("//", 1)[0].strip()
        if line:
            result.append((number, re.sub(r"\s+", "", line)))
    return result
def assemble(source: Path, k: int) -> tuple[list[str], dict[str, int]]:
    lines = clean_lines(source)
    symbols = dict(PREDEFINED)
    labels: dict[str, int] = {}
    pc = 0
    for line_no, text in lines:
        if text.startswith("("):
            if not text.endswith(")") or text.count("(") != 1 or text.count(")") != 1:
                raise AssemblyError(line_no, "invalid label declaration")
            name = text[1:-1]
            if not SYMBOL_RE.match(name):
                raise AssemblyError(line_no, "invalid label name")
            if name in labels:
                if k % 3 == 2:
                    print(f"Warning: Line {line_no}: label '{name}' is already defined at ROM address {labels[name]}", file=sys.stderr)
                continue
            labels[name] = pc
            symbols[name] = pc
        else:
            pc += 1

    next_var = 16
    output: list[str] = []
    for line_no, text in lines:
        if text.startswith("("):
            continue
        try:
            if text.startswith("@"):
                value = text[1:]
                if value.isdigit():
                    address = int(value)
                    if address > 32767:
                        raise AssemblyError(line_no, "A-instruction value must be between 0 and 32767")
                else:
                    if not SYMBOL_RE.match(value):
                        raise AssemblyError(line_no, "invalid instruction")
                    if value not in symbols:
                        symbols[value] = next_var
                        next_var += 1
                    address = symbols[value]
                output.append(f"{address:016b}")
                continue
            if text.count(";") > 1 or text.count("=") > 1:
                raise AssemblyError(line_no, "invalid instruction")
            before_jump, *jump_parts = text.split(";")
            if jump_parts and jump_parts[0] not in JUMP:
                raise AssemblyError(line_no, "invalid instruction")
            dest, *comp_parts = before_jump.split("=")
            comp = comp_parts[0] if comp_parts else dest
            if comp not in COMP:
                raise AssemblyError(line_no, "invalid instruction")
            if comp_parts:
                if not dest or any(register not in "ADM" for register in dest) or len(set(dest)) != len(dest):
                    raise AssemblyError(line_no, "invalid instruction")
                dest_value = (4 if "A" in dest else 0) | (2 if "D" in dest else 0) | (1 if "M" in dest else 0)
                dest_bits = f"{dest_value:03b}"
            else:
                dest_bits = DEST[""]
            output.append("111" + COMP[comp] + dest_bits + JUMP[jump_parts[0] if jump_parts else ""])
        except AssemblyError:
            raise
        except Exception as exc:
            raise AssemblyError(line_no, "invalid instruction") from exc
    # Invalid instructions always receive a clear source-numbered error; for K mod 3 == 1
    # this is the selected extra feature. Duplicate-label warnings are selected only for K mod 3 == 2.
    return output, symbols


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="input .asm file")
    parser.add_argument("--k", type=int, default=40, help="personal number K (default: 40)")
    parser.add_argument("-o", "--output", type=Path, help="output .hack path (default: beside source)")
    args = parser.parse_args()
    if not 0 <= args.k <= 99:
        parser.error("K must be between 0 and 99")
    output_path = args.output or args.source.with_suffix(".hack")
    try:
        machine_code, symbols = assemble(args.source, args.k)
        output_path.write_text("\n".join(machine_code) + "\n", encoding="utf-8")
        print(f"Wrote {len(machine_code)} instructions to {output_path}")
        if args.k % 3 == 0:
            symbol_path = output_path.with_name("symbols.txt")
            with symbol_path.open("w", encoding="utf-8") as f:
                f.write("Symbol\tAddress\n")
                for name, address in sorted(symbols.items(), key=lambda item: (item[1], item[0])):
                    if name not in PREDEFINED:
                        f.write(f"{name}\t{address}\n")
            print(f"Wrote symbols to {symbol_path}")
        return 0
    except (OSError, AssemblyError) as exc:
        print(exc, file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
