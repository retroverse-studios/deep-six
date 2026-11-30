;;; made by tools/make_tables.py from tools/downclimb_model.py: do not edit

START_SHAFT     = 10
START_X         = 48
ROPES           = 3
LIVES           = 3
MAX_HUNG        = 12
JUMP_T          = 19
FALL_DEAD       = 42
HATCH_G         = 10
ROT_T           = 30
ROT_REACH       = 11
TITLE_X         = 66
REACH_LADDER    = 4
REACH_ROPE      = 8
BAT_UP          = 11
DRIP_TOP        = 16
DRIP_FALL       = 17
DRIP_EVERY      = 127
SND_JUMP        = 20
SND_LAND        = 6
SND_HANG        = 15
SND_COIL        = 4
SND_SHOVEL      = 20
SND_KNOCKED     = 8
SND_LOST        = 7
SND_OUT         = 12
PING_TONE       = 12
PING_NEAR       = 4
HashK                   ; the two hashes' constants
        .byte $AB, $66
Floors                  ; a floor, by two bits of the first hash: sealed, a ladder, a hole
        .byte 0, 1, 2, 2
Things                  ; a cell's thing, by three more
        .byte 0, 0, 2, 4, 5, 6, 0, 0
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
