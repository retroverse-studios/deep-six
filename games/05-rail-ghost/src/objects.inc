; objects.inc: made by tools/make_tables.py. Do not edit.
; The track's objects' pictures, the bats' two flaps and the beam's
; tables, packed where their zeros allow: 181 bytes in one page.

ObjPics
        .byte $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00
        .byte $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $3C, $3C, $3C, $3C, $00
        .byte $00, $00, $00, $00, $00, $00, $18, $18, $18, $1C, $3C, $3C, $3E, $7E, $7E, $7F
        .byte $FF, $FF, $FF, $00, $00, $FF, $FF, $FF, $FF, $00, $00, $00, $00, $00, $00, $00
        .byte $00, $00, $00, $00, $38, $7C, $38, $18, $10, $00, $00, $00, $00, $18, $18, $24
        .byte $24, $42, $42, $A5, $FF, $7E, $3C, $00, $00, $00, $00, $00, $00, $00, $00, $3C
        .byte $DB, $81, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00
        .byte $00, $00, $81, $FF, $18, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00
        .byte $00, $00, $00, $00, $00, $00, $80, $C0, $E0, $F0, $F8, $FC, $FE, $FF, $FF, $FF
        .byte $FF, $FF, $FF, $FF, $FF, $FF, $FF, $FF, $FF, $FF, $FF, $FF, $FF, $00, $00, $00
        .byte $00, $00, $00, $00, $00, $00, $01, $03, $07, $0F, $1F, $3F, $7F, $FF, $FF, $FF
        .byte $FF, $FF, $FF, $FF, $FF
ObjPicsEnd
        SAME_PAGE ObjPics, ObjPicsEnd-1
ObjBlank         = ObjPics + 0
ObjGap           = ObjPics + 25
ObjLow           = ObjPics + 24
ObjBatLow        = ObjPics + 0
ObjBatHigh       = ObjPics + 0
ObjGapDouble     = ObjPics + 51
ObjGem           = ObjPics + 50
ObjCanopy        = ObjPics + 66
BatA             = ObjPics + 87
BatB             = ObjPics + 106
BeamL2           = ObjPics + 117
BeamR1           = BeamL2 + 16
BeamR2           = ObjPics + 157
