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
GRUB_STEP       = 32
GRUB_FRAME      = 4
CATCH_UP        = 6
CREEP_A         = 12
GRACE           = 120
END_WAIT        = 60
SCORE_GEM       = 5
SCORE_DIAMOND   = 32
SCORE_GRUB      = 16
LIVES           = 3
ColOff          ; a column's byte: dirtA + this + the row
        .byte $00, $00, $00, $00, $0C, $0C, $0C, $0C, $18, $18, $18, $18, $24, $24, $24, $24
LeftBit         ; a cell's left half
        .byte $80, $20, $08, $02, $01, $04, $10, $40, $80, $20, $08, $02, $01, $04, $10, $40
RightBit        ; and its right half
        .byte $40, $10, $04, $01, $02, $08, $20, $80, $40, $10, $04, $01, $02, $08, $20, $80
Both            ; both
        .byte $C0, $30, $0C, $03, $03, $0C, $30, $C0, $C0, $30, $0C, $03, $03, $0C, $30, $C0
CreepTab        ; 256ths of a line a frame, by depth band
        .byte $14, $18, $1C, $20, $24, $28, $2E, $34
BoulderShare    ; a new row's boulder, out of 256, by depth band
        .byte $50, $58, $60, $68, $70, $78, $80, $88
ThingShare      ; and a boulder or a gem
        .byte $74, $78, $7C, $80, $84, $8A, $90, $96
