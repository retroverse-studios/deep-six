; pages.inc: made by tools/make_pages.py. Do not edit.
; The code says HTTPS://DEEP-SIX.RETROVERSE.STUDIO/3
PAGE_HOW         = 29
PAGE_CODE        = 45
PAGE_END         = 68

        MAC PAGEDATA
PageData
        .byte 0, <(Glyphs+190), <(Glyphs+210), <(Glyphs+200), <(Glyphs+155), <(Glyphs+140), <(Glyphs+200), 9, <(Glyphs+0), <(Glyphs+145), <(Glyphs+160), <(Glyphs+195), <(Glyphs+140), <(Glyphs+0), 9, <(Glyphs+0)
        .byte <(Glyphs+135), <(Glyphs+160), <(Glyphs+150), <(Glyphs+200), <(Glyphs+0), 9, <(Glyphs+200), <(Glyphs+205), <(Glyphs+160), <(Glyphs+130), <(Glyphs+165), <(Glyphs+0), 9, 61, 0, <(Glyphs+175)
        .byte <(Glyphs+125), <(Glyphs+180), <(Glyphs+210), <(Glyphs+125), <(Glyphs+170), 9, <(Glyphs+0), <(Glyphs+25), <(Glyphs+50), <(Glyphs+75), <(Glyphs+100), <(Glyphs+0), 49, 50, 0, <(Glyphs+155)
        .byte <(Glyphs+185), <(Glyphs+170), <(Glyphs+170), <(Glyphs+185), <(Glyphs+215), 9, <(Glyphs+0), <(Glyphs+205), <(Glyphs+155), <(Glyphs+140), <(Glyphs+0), <(Glyphs+0), 9, <(Glyphs+0), <(Glyphs+160), <(Glyphs+180)
        .byte <(Glyphs+205), <(Glyphs+185), <(Glyphs+0), 9, 69
PageDataEnd
        ENDM

; Glyphs: in one page, in the room the kernel's page leaves
        MAC GLYPHS
Glyphs
        .byte $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00
        .byte $00, $00, $00, $00, $00, $00, $00, $00, $00, $0F, $08, $0B, $0B, $0B, $08, $0F
        .byte $00, $0E, $00, $0E, $02, $00, $03, $0C, $00, $0A, $00, $0F, $08, $0B, $0B, $0B
        .byte $08, $0F, $EA, $27, $A9, $A3, $A1, $22, $E9, $0E, $28, $DB, $E4, $42, $3B, $53
        .byte $24, $4B, $35, $06, $EA, $2D, $A5, $A2, $AD, $23, $EF, $A0, $95, $48, $37, $BF
        .byte $E8, $EA, $48, $BF, $DC, $92, $93, $B4, $8D, $42, $B9, $E9, $08, $AB, $A2, $5A
        .byte $B2, $52, $D2, $13, $B8, $C8, $D8, $10, $B8, $E8, $B8, $F8, $98, $10, $D0, $C8
        .byte $70, $C8, $A8, $48, $28, $00, $F8, $08, $E8, $E8, $E8, $08, $F8, $CC, $CC, $FC
        .byte $CC, $30, $3C, $C0, $C0, $C0, $3C, $F0, $CC, $CC, $CC, $F0, $FC, $C0, $F0, $C0
        .byte $FC, $C0, $C0, $F0, $C0, $FC, $3C, $CC, $CC, $C0, $3C, $CC, $CC, $FC, $CC, $CC
        .byte $FC, $30, $30, $30, $FC, $CC, $CC, $F0, $CC, $CC, $FC, $C0, $C0, $C0, $C0, $CC
        .byte $CC, $FC, $FC, $CC, $CC, $CC, $CC, $CC, $F0, $30, $CC, $CC, $CC, $30, $C0, $C0
        .byte $F0, $CC, $F0, $CC, $CC, $F0, $CC, $F0, $F0, $0C, $30, $C0, $3C, $30, $30, $30
        .byte $30, $FC, $FC, $CC, $CC, $CC, $CC, $CC, $FC, $FC, $CC, $CC
GlyphsEnd
        ENDM
