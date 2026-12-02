; objects.inc: made by tools/make_tables.py. Do not edit.
; The lane objects' pictures, row Y at the pointer plus Y, overlapping
; where their blank rows allow: 203 bytes for 9 pictures of 27.

ObjPics
        .byte $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00
        .byte $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $3C, $3C, $3C, $3C, $00
        .byte $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00
        .byte $00, $00, $00, $00, $FF, $FF, $81, $81, $81, $81, $81, $81, $81, $00, $00, $00
        .byte $00, $00, $00, $18, $18, $18, $18, $18, $18, $18, $18, $00, $18, $18, $18, $FF
        .byte $7E, $3C, $18, $00, $00, $00, $00, $00, $00, $18, $18, $18, $18, $18, $18, $18
        .byte $18, $00, $18, $3C, $7E, $FF, $18, $18, $18, $00, $00, $00, $00, $00, $00, $00
        .byte $00, $00, $38, $7C, $6C, $7C, $38, $10, $10, $10, $10, $10, $10, $10, $10, $10
        .byte $00, $00, $00, $00, $00, $00, $10, $38, $7C, $38, $10, $00, $00, $00, $00, $00
        .byte $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $42, $42, $42, $42, $FF
        .byte $C3, $66, $3C, $18, $3C, $66, $C3, $FF, $00, $00, $00, $00, $00, $00, $00, $00
        .byte $00, $00, $FF, $FF, $FF, $FF, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00
        .byte $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00
ObjPicsEnd
        SAME_PAGE ObjPics, ObjPicsEnd-1
ObjBlank         = ObjPics + 0
ObjGap           = ObjPics + 25
ObjBeam          = ObjPics + 38
ObjJunctionUp    = ObjPics + 61
ObjJunctionDown  = ObjPics + 83
ObjLantern       = ObjPics + 105
ObjGem           = ObjPics + 128
ObjBarricade     = ObjPics + 151
ObjGapDouble     = ObjPics + 176
