; pages.inc: made by tools/make_pages.py. Do not edit.
PAGE_HOW         = 25
PAGE_END         = 45

        MAC PAGEDATA
PageData
        .byte 0, <(Letters+25), <(Letters+70), <(Letters+40), <(Letters+50), <(Letters+60), <(Letters+85), <(Letters+85), <(Letters+10), <(Letters+20), <(Letters+55), <(Letters+5), <(Letters+85), <(Letters+40), <(Letters+45), <(Letters+75)
        .byte <(Letters+5), <(Letters+60), <(Letters+85), <(Letters+60), <(Letters+65), <(Letters+20), <(Letters+0), <(Letters+30), <(Letters+85), 61, 0, <(Letters+60), <(Letters+15), <(Letters+45), <(Letters+75), <(Letters+5)
        .byte <(Letters+35), <(Letters+85), <(Letters+80), <(Letters+20), <(Letters+65), <(Letters+15), <(Letters+85), <(Letters+85), <(Letters+45), <(Letters+70), <(Letters+65), <(Letters+85), <(Letters+85), 69
PageDataEnd
        ENDM

        MAC LETTERS
Letters
        .byte $3C, $C0, $C0, $C0, $3C, $FC, $C0, $F0, $C0, $FC, $C0, $C0, $F0, $C0, $FC, $CC
        .byte $CC, $FC, $CC, $CC, $FC, $30, $30, $30, $FC, $30, $CC, $0C, $0C, $0C, $CC, $CC
        .byte $F0, $CC, $CC, $FC, $C0, $C0, $C0, $C0, $CC, $CC, $FC, $FC, $CC, $30, $CC, $CC
        .byte $CC, $30, $C0, $C0, $F0, $CC, $F0, $CC, $CC, $F0, $CC, $F0, $F0, $0C, $30, $C0
        .byte $3C, $30, $30, $30, $30, $FC, $FC, $CC, $CC, $CC, $CC, $30, $CC, $CC, $CC, $CC
        .byte $CC, $FC, $FC, $CC, $CC, $00, $00, $00, $00, $00
LettersEnd
        ENDM
