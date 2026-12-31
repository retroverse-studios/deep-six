; pages.inc: made by tools/make_pages.py. Do not edit.
; The code says HTTPS://DEEP-SIX.RETROVERSE.STUDIO/1
PAGE_HOW         = 57
PAGE_CODE        = 73
PAGE_END         = 110

        MAC PAGEDATA
PageData
        .byte $00, $9B, $7D, $CD, $82, $9B, $00, $09, $00, $91, $A0, $B4, $87, $00, $09, $BE
        .byte $A0, $B4, $96, $C8, $00, $09, $00, $91, $A0, $C3, $8C, $00, $09, $91, $7D, $C8
        .byte $CD, $8C, $C3, $09, $00, $87, $B9, $D7, $B4, $00, $09, $C8, $CD, $8C, $8C, $C3
        .byte $C8, $09, $C8, $CD, $A0, $82, $A5, $00, $09, $1D, $00, $AF, $7D, $B4, $D2, $7D
        .byte $AA, $09, $00, $19, $32, $4B, $64, $00, $31, $32, $00, $C8, $9B, $7D, $91, $CD
        .byte $00, $09, $00, $CD, $9B, $8C, $00, $00, $09, $00, $87, $B9, $D7, $B4, $00, $09
        .byte $B9, $BE, $8C, $B4, $C8, $00, $09, $9B, $7D, $CD, $82, $9B, $00, $09, $35
PageDataEnd
        ENDM

; GlyphPage: its own page, after the code above it
        MAC GLYPHS
Glyphs
        .byte $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00
        .byte $00, $00, $00, $00, $00, $00, $00, $00, $00, $0F, $08, $0B, $0B, $0B, $08, $0F
        .byte $00, $0E, $01, $0C, $04, $0F, $09, $0B, $0F, $0A, $00, $0F, $08, $0B, $0B, $0B
        .byte $08, $0F, $EC, $25, $A9, $A3, $A1, $24, $ED, $0A, $6C, $97, $76, $0A, $EC, $DE
        .byte $6F, $D9, $30, $07, $EA, $2E, $A6, $A7, $AB, $26, $EC, $A0, $95, $48, $37, $BF
        .byte $68, $EA, $48, $BF, $DC, $92, $93, $B4, $8D, $42, $B9, $E9, $88, $AB, $A2, $5A
        .byte $32, $52, $D2, $93, $B8, $C8, $D8, $10, $B8, $E8, $B8, $F8, $98, $10, $D0, $C8
        .byte $70, $C8, $A8, $48, $28, $00, $F8, $08, $E8, $E8, $E8, $08, $F8, $CC, $CC, $FC
        .byte $CC, $30, $3C, $C0, $C0, $C0, $3C, $F0, $CC, $CC, $CC, $F0, $FC, $C0, $F0, $C0
        .byte $FC, $C0, $C0, $F0, $C0, $FC, $3C, $CC, $CC, $C0, $3C, $CC, $CC, $FC, $CC, $CC
        .byte $FC, $30, $30, $30, $FC, $CC, $CC, $F0, $CC, $CC, $FC, $C0, $C0, $C0, $C0, $CC
        .byte $CC, $FC, $FC, $CC, $CC, $CC, $CC, $CC, $F0, $30, $CC, $CC, $CC, $30, $C0, $C0
        .byte $F0, $CC, $F0, $CC, $CC, $F0, $CC, $F0, $F0, $0C, $30, $C0, $3C, $30, $30, $30
        .byte $30, $FC, $FC, $CC, $CC, $CC, $CC, $CC, $FC, $FC, $CC, $CC
GlyphsEnd
        ENDM
