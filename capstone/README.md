# Nand to Tetris – I (ETCCNT301) Capstone Project

- **Student Name:** Deepak Sorot
- **Roll Number:** 2601012369
- **Submitted To:** Alina Banerjee
- **Personal Number ($K$):** 69
- **Course:** Nand to Tetris – I (ETCCNT301), School of Engineering & Technology, K.R. Mangalam University

## Project Parameters ($K = 69$)
- **Assembler Extra Feature ($K \bmod 3 = 0$):** Save all labels and variables with their addresses in `symbols.txt`.
- **Box Dimensions:**
  - Start Row: $r = K = 69$ (base screen address `16384 + 32 * 69 = 18592`)
  - Height: `20` rows (rows `69` to `88`)
  - Width: `16 * ((69 mod 4) + 1) = 32` pixels (`2` words per row from the left edge)

## Files in `capstone/`
- `CPU.hdl` — Hack CPU combining ALU, A/D registers, and Program Counter
- `Memory.hdl` — Hack Memory map (`RAM16K`, `Screen`, `Keyboard`)
- `Computer.hdl` — Top-level Hack Computer (`ROM32K`, `CPU`, `Memory`)
- `assembler.py` — Two-pass Hack Assembler in Python with `symbols.txt` export
- `Box.asm` — Hack Assembly program drawing a 32×20 black box at row 69 while a key is pressed
- `Box.hack` — 16-bit machine code assembled from `Box.asm` using `assembler.py`
- `symbols.txt` — Labels and variables extracted by `assembler.py`

## Usage
```bash
python assembler.py Box.asm
```
Then load `Box.hack` into the Nand to Tetris **CPU Emulator** (`reset` = 0, run) and press any key to display the box.
