// Box.asm — Nand to Tetris Capstone Project (Part C)
// Student: Deepak Sorot | Roll No: 2601012369 | K = 69
// Box specification for K = 69:
//   Start row = K = 69 -> base address = SCREEN (16384) + 32 * 69 = 18592
//   Height    = 20 rows (rows 69 to 88)
//   Width     = 16 * ((69 mod 4) + 1) = 32 pixels = 2 words per row from left edge
// Behavior:
//   While any key is pressed (KBD != 0), draw the black box (-1 = 0xFFFF).
//   When no key is pressed (KBD == 0), clear the box (0 = 0x0000).

(LOOP)
    @KBD
    D=M             // Read keyboard memory map (24576)
    @SET_BLACK
    D;JNE           // If any key is pressed (D != 0), draw black

    @color
    M=0             // color = 0 (white)
    @INIT_DRAW
    0;JMP

(SET_BLACK)
    @color
    M=-1            // color = -1 (1111111111111111 = black)

(INIT_DRAW)
    @18592          // SCREEN + 32 * 69 = 16384 + 2208 = 18592
    D=A
    @addr
    M=D             // addr = start of row 69

    @20
    D=A
    @rows
    M=D             // rows = 20

(DRAW_ROW)
    @color
    D=M
    @addr
    A=M
    M=D             // Word 0 (pixels 0..15)

    @color
    D=M
    @addr
    A=M+1
    M=D             // Word 1 (pixels 16..31)

    @32
    D=A
    @addr
    M=D+M           // Move down 1 row (+32 words)

    @rows
    MD=M-1          // Decrement row counter
    @DRAW_ROW
    D;JGT           // Repeat while rows > 0

    @LOOP
    0;JMP           // Poll keyboard again
