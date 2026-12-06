"""
Hack Assembler (Part B of Nand to Tetris Capstone Project)
Student: Deepak Sorot | Roll No: 2601012369 | K = 69 (K mod 3 == 0)
Extra feature (K mod 3 == 0): Save all labels and variables with their addresses in symbols.txt.
"""

import sys
from pathlib import Path

PREDEFINED_SYMBOLS: dict[str, int] = {
    "SP": 0,
    "LCL": 1,
    "ARG": 2,
    "THIS": 3,
    "THAT": 4,
    **{f"R{i}": i for i in range(16)},
    "SCREEN": 16384,
    "KBD": 24576,
}

COMP_TABLE: dict[str, str] = {
    # a = 0
    "0": "0101010",
    "1": "0111111",
    "-1": "0111010",
    "D": "0001100",
    "A": "0110000",
    "!D": "0001101",
    "!A": "0110001",
    "-D": "0001111",
    "-A": "0110011",
    "D+1": "0011111",
    "A+1": "0110111",
    "D-1": "0001110",
    "A-1": "0110010",
    "D+A": "0000010",
    "D-A": "0010011",
    "A-D": "0000111",
    "D&A": "0000000",
    "D|A": "0010101",
    # a = 1
    "M": "1110000",
    "!M": "1110001",
    "-M": "1110011",
    "M+1": "1110111",
    "M-1": "1110010",
    "D+M": "1000010",
    "D-M": "1010011",
    "M-D": "1000111",
    "D&M": "1000000",
    "D|M": "1010101",
}

DEST_TABLE: dict[str, str] = {
    "": "000",
    "M": "001",
    "D": "010",
    "MD": "011",
    "DM": "011",
    "A": "100",
    "AM": "101",
    "MA": "101",
    "AD": "110",
    "DA": "110",
    "AMD": "111",
    "ADM": "111",
}

JUMP_TABLE: dict[str, str] = {
    "": "000",
    "JGT": "001",
    "JEQ": "010",
    "JGE": "011",
    "JLT": "100",
    "JNE": "101",
    "JLE": "110",
    "JMP": "111",
}


def clean_line(raw: str) -> str:
    """Strip inline comments and all whitespace from a Hack assembly line."""
    no_comment = raw.split("//", 1)[0]
    return "".join(no_comment.split())


def first_pass(lines: list[str], symbol_table: dict[str, int]) -> tuple[list[str], dict[str, int]]:
    """Remove comments/blank lines and record (LABEL) -> ROM address."""
    instructions: list[str] = []
    labels: dict[str, int] = {}
    rom_addr = 0

    for raw in lines:
        line = clean_line(raw)
        if not line:
            continue
        if line.startswith("(") and line.endswith(")"):
            label = line[1:-1]
            symbol_table[label] = rom_addr
            labels[label] = rom_addr
        else:
            instructions.append(line)
            rom_addr += 1

    return instructions, labels


def encode_a_instruction(
    symbol: str,
    symbol_table: dict[str, int],
    variables: dict[str, int],
    next_ram_addr: int,
) -> tuple[str, int]:
    """Encode an @value or @symbol instruction into 16 bits."""
    if symbol.isdigit():
        addr = int(symbol)
    else:
        if symbol not in symbol_table:
            symbol_table[symbol] = next_ram_addr
            variables[symbol] = next_ram_addr
            next_ram_addr += 1
        addr = symbol_table[symbol]
    return f"0{addr:015b}", next_ram_addr


def encode_c_instruction(line: str) -> str:
    """Encode a dest=comp;jump C-instruction into 16 bits."""
    dest = ""
    jump = ""
    rest = line

    if "=" in rest:
        dest, rest = rest.split("=", 1)
    if ";" in rest:
        comp, jump = rest.split(";", 1)
    else:
        comp = rest

    if comp not in COMP_TABLE:
        raise ValueError(f"Unknown comp mnemonic: {comp!r}")
    if dest not in DEST_TABLE:
        raise ValueError(f"Unknown dest mnemonic: {dest!r}")
    if jump not in JUMP_TABLE:
        raise ValueError(f"Unknown jump mnemonic: {jump!r}")

    return f"111{COMP_TABLE[comp]}{DEST_TABLE[dest]}{JUMP_TABLE[jump]}"


def second_pass(
    instructions: list[str], symbol_table: dict[str, int]
) -> tuple[list[str], dict[str, int]]:
    """Translate cleaned instructions into 16-bit Hack binary strings."""
    binary_lines: list[str] = []
    variables: dict[str, int] = {}
    next_ram_addr = 16

    for line in instructions:
        if line.startswith("@"):
            bits, next_ram_addr = encode_a_instruction(
                line[1:], symbol_table, variables, next_ram_addr
            )
        else:
            bits = encode_c_instruction(line)
        binary_lines.append(bits)

    return binary_lines, variables


def write_symbols_file(
    symbols_path: Path, labels: dict[str, int], variables: dict[str, int]
) -> None:
    """Save all labels (ROM addresses) and variables (RAM addresses) to symbols.txt."""
    lines = ["# Hack Assembler Symbol Table (K = 69, K mod 3 = 0)", ""]
    lines.append("[Labels (ROM addresses)]")
    if labels:
        for name, addr in labels.items():
            lines.append(f"{name} = {addr}")
    else:
        lines.append("(none)")

    lines.append("")
    lines.append("[Variables (RAM addresses)]")
    if variables:
        for name, addr in variables.items():
            lines.append(f"{name} = {addr}")
    else:
        lines.append("(none)")

    symbols_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def assemble_file(asm_path: Path, hack_path: Path | None = None) -> tuple[Path, Path]:
    """Assemble a .asm file to .hack and write symbols.txt alongside it."""
    if hack_path is None:
        hack_path = asm_path.with_suffix(".hack")

    raw_lines = asm_path.read_text(encoding="utf-8").splitlines()
    symbol_table = dict(PREDEFINED_SYMBOLS)

    instructions, labels = first_pass(raw_lines, symbol_table)
    binary_lines, variables = second_pass(instructions, symbol_table)

    hack_path.write_text("\n".join(binary_lines) + "\n", encoding="utf-8")

    symbols_path = hack_path.parent / "symbols.txt"
    write_symbols_file(symbols_path, labels, variables)

    return hack_path, symbols_path


def main(argv: list[str]) -> int:
    if len(argv) < 2 or len(argv) > 3:
        print("Usage: python assembler.py <input.asm> [output.hack]")
        return 1

    asm_path = Path(argv[1])
    if not asm_path.exists():
        print(f"Error: file not found: {asm_path}")
        return 1

    hack_path = Path(argv[2]) if len(argv) == 3 else None
    out_hack, out_symbols = assemble_file(asm_path, hack_path)
    print(f"Assembled {asm_path.name} -> {out_hack}")
    print(f"Saved symbols -> {out_symbols}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
