;;; made by tools/make_tables.py: do not edit

LedL1                   ; the left half: PF1
        .byte $FF, $00, $87, $E1, $F8, $FE, $FF, $FF
LedL2                   ; and PF2
        .byte $FF, $00, $FF, $FF, $FE, $F8, $E1, $87
LedR0                   ; the right half: PF0
        .byte $F0, $00, $10, $70, $F0, $F0, $F0, $F0
LedR1                   ; PF1
        .byte $FF, $00, $7F, $1F, $87, $E1, $F8, $FE
LedR2                   ; and PF2, with the right wall
        .byte $3F, $30, $3F, $3F, $3F, $3F, $3E, $38
LedBitsA                ; for the logic: columns 0 to 7, the left in bit 7
        .byte $FF, $00, $87, $E1, $F8, $FE, $FF, $FF
LedBitsB                ; and 8 to 15
        .byte $FF, $00, $FF, $FF, $7F, $1F, $87, $E1
