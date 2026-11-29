; tables.inc: made by tools/make_tables.py. Do not edit: change it and run make.

SUB_LO          = 49
WallPF0                         ; by wall width in columns
        .byte $00, $10, $30, $70, $F0, $F0, $F0, $F0
        .byte $F0, $F0, $F0, $F0, $F0, $F0, $F0, $F0
        .byte $F0, $F0, $F0, $F0, $F0, $F0, $F0, $F0
        .byte $F0, $F0, $F0, $F0, $F0, $F0, $F0, $F0
WallPF1                         ; 
        .byte $00, $00, $00, $00, $00, $80, $C0, $E0
        .byte $F0, $F8, $FC, $FE, $FF, $FF, $FF, $FF
        .byte $FF, $FF, $FF, $FF, $FF, $FF, $FF, $FF
        .byte $FF, $FF, $FF, $FF, $FF, $FF, $FF, $FF
WallPF2                         ; 
        .byte $00, $00, $00, $00, $00, $00, $00, $00
        .byte $00, $00, $00, $00, $00, $01, $03, $07
        .byte $0F, $1F, $3F, $7F, $FF, $FF, $FF, $FF
        .byte $FF, $FF, $FF, $FF, $FF, $FF, $FF, $FF
PillarPF2                       ; by pillar code: rock in the middle
        .byte $00, $80, $C0, $E0, $40, $60, $20, $F0
SubRow                          ; the submarine's picture by pair, 84 down to 1
        .byte $00, $00, $00, $00, $00, $00, $00, $00
        .byte $00, $00, $00, $00, $00, $00, $00, $00
        .byte $00, $00, $00, $00, $00, $00, $00, $00
        .byte $00, $00, $00, $00, $00, $00, $00, $00
        .byte $00, $00, $00, $00, $00, $00, $00, $00
        .byte $00, $00, $00, $00, $00, $00, $00, $00
        .byte $00, $00, $24, $7E, $FF, $FF, $7E, $18
        .byte $18, $00, $00, $00, $00, $00, $00, $00
        .byte $00, $00, $00, $00, $00, $00, $00, $00
        .byte $00, $00, $00, $00, $00, $00, $00, $00
        .byte $00, $00, $00, $00, $00
