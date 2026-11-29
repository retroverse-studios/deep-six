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
LedEnd

; ---- the cave: tools/downclimb_model.py's numbers ----
START_SHAFT     = 10
START_X         = 48
ROPES           = 3
LIVES           = 3
MAX_HUNG        = 12
JUMP_T          = 19
FALL_DEAD       = 42
HATCH_G         = 10
REACH_LADDER    = 4
REACH_ROPE      = 8
HashK                   ; the two hashes' constants
        .byte $AB, $66
Floors                  ; a floor, by two bits of the first hash: sealed, a ladder, a hole
        .byte 0, 1, 2, 2
Things                  ; a cell's thing, by three more. A rotten floor is M5's
        .byte 0, 0, 2, 4, 5, 0, 0, 0
HoleX                   ; a shaft's hole: its left edge
        .byte 28, 84, 60, 116, 44, 100, 28, 84, 60, 116, 44, 100, 28, 84, 60, 116
HoleLedge                ; and the ledge byte of a floor with it
        .byte $03, $10, $07, $30, $05, $20, $03, $10, $07, $30, $05, $20, $03, $10, $07, $30
ShovelCell                ; the shovel's cell: left difficulty B, A
        .byte $9C, $F2
FloorG                  ; the pair the climber's boots are on, standing on each floor
        .byte 20, 41, 62, 83, 104
JumpArc                 ; a jump's height, by frame
        .byte $00, $FF, $FE, $FD, $FD, $FC, $FC, $FC, $FB, $FB, $FB, $FB, $FC, $FC, $FC, $FD, $FD, $FE, $FF, $00
