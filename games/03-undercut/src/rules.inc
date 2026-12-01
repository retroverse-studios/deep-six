;;; made by tools/make_tables.py from tools/undercut_model.py: do not edit

SEED            = 11175
START_OPEN      = 3
END_ROW         = 1003
SCROLL_LINES    = 14
POCKET_SHARE    = 64
STEP_MOVE       = 6
STEP_DIG        = 10
BOULDER_EVERY   = 7
WOBBLE_EVERY    = 15
DIAMOND_FALL    = 3
GRUB_STEP       = 24
GRUB_FRAME      = 4
CATCH_UP        = 6
CREEP_A         = 16
GRACE           = 120
END_WAIT        = 60
SCORE_GEM       = 5
SCORE_DIAMOND   = 32
SCORE_GRUB      = 16
F_DUG           = 1
F_WORM_R        = 2
F_PICK          = 4
CAVE_FROM       = 60
PICK_ROW        = 317
STEP_PICK       = 6
TIRED_EXTRA     = 6
STAM_START      = 255
TIRED           = 64
GEM_STAM        = 24
DIAMOND_STAM    = 64
CRUSH_STAM      = 16
HURT_ROOF       = 48
HURT_BOULDER    = 64
HURT_GRUB       = 24
HURT_WORM       = 16
WORM_FRAME      = 140
WORM_PHASE      = 9
SND_BITE        = 24
SND_PUSH        = 22
SND_WOBBLE      = 15
SND_LAND        = 6
SND_SHATTER     = 8
SND_DIAMOND     = 20
SND_GEM         = 4
SND_GRUB        = 19
SND_LOST        = 7
SND_OUT         = 12
RUMBLE          = 31
RUMBLE_N        = 6
BITE_N          = 5
PUSH_N          = 8
WOBBLE_N        = 10
LONG            = 31
ColOff          ; a column's byte: dirtA + this + the row
        .byte $00, $00, $00, $00, $0C, $0C, $0C, $0C, $18, $18, $18, $18, $24, $24, $24, $24
LeftBit         ; a cell's left half
        .byte $80, $20, $08, $02, $01, $04, $10, $40, $80, $20, $08, $02, $01, $04, $10, $40
RightBit        ; and its right half
        .byte $40, $10, $04, $01, $02, $08, $20, $80, $40, $10, $04, $01, $02, $08, $20, $80
Both            ; both
        .byte $C0, $30, $0C, $03, $03, $0C, $30, $C0, $C0, $30, $0C, $03, $03, $0C, $30, $C0
CreepTab        ; 256ths of a line a frame, by depth band
        .byte $2C, $32, $38, $3E, $44, $4A, $50, $58
BoulderShare    ; a new row's boulder, out of 256, by depth band
        .byte $50, $58, $60, $68, $70, $78, $80, $88
ThingShare      ; and a boulder or a gem
        .byte $74, $7C, $84, $8C, $94, $9C, $A4, $AC
RockShare       ; and a boulder, a gem or a rock
        .byte $74, $88, $98, $A8, $B8, $C8, $D8, $E8
BarL            ; the stamina bar's PF1, by its length: the low bits, by the middle
        .byte $00, $00, $00, $00, $00, $00, $00, $00, $00, $01, $03, $07, $0F, $1F, $3F, $7F
BarR            ; and its PF2: the high bits
        .byte $00, $80, $C0, $E0, $F0, $F8, $FC, $FE, $FF, $FF, $FF, $FF, $FF, $FF, $FF, $FF
