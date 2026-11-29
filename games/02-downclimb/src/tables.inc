;;; made by tools/make_tables.py: do not edit

LedL1                   ; the left half: PF1
        .byte $FF, $FC, $FF, $00, $E3, $00, $F0, $3F
LedL2                   ; and PF2
        .byte $FF, $FC, $00, $FF, $E3, $00, $F0, $3F
LedR0                   ; the right half: PF0
        .byte $F0, $F0, $F0, $00, $70, $00, $F0, $C0
LedR1                   ; PF1
        .byte $FF, $C3, $F0, $0F, $3C, $00, $00, $FF
LedR2                   ; and PF2, with the right wall
        .byte $3F, $3F, $30, $3F, $3E, $30, $3F, $33
LedBitsA                ; for the logic: columns 0 to 7, the left in bit 7
        .byte $FF, $FC, $FF, $00, $E3, $00, $F0, $3F
LedBitsB                ; and 8 to 15
        .byte $FF, $3F, $00, $FF, $C7, $00, $0F, $FC
