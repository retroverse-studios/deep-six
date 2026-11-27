; font.inc: ten digits, a blank and a pip, for Text48.
;
; Each glyph is 3 blocks wide and 5 rows tall. A block is 2 pixels wide,
; and Text48 shows each row on 2 lines, so a block is 2 by 2. Bits 1 and
; 0 are always clear, which leaves a 2-pixel gap between characters.
;
; Rows are stored bottom first, because Text48 counts down. 60 bytes,
; all in one page, which T48Prep and the (zp),y loads rely on.
;
; Codes: 0 to 9 the digits, 10 (GLYPH_BLANK) blank, 11 (GLYPH_PIP) pip.

Font
        .byte $FC,$CC,$CC,$CC,$FC   ; 0   ### #.# #.# #.# ###  (top to bottom)
        .byte $FC,$30,$30,$F0,$30   ; 1   .#. ##. .#. .#. ###
        .byte $FC,$C0,$FC,$0C,$FC   ; 2   ### ..# ### #.. ###
        .byte $FC,$0C,$3C,$0C,$FC   ; 3   ### ..# .## ..# ###
        .byte $0C,$0C,$FC,$CC,$CC   ; 4   #.# #.# ### ..# ..#
        .byte $FC,$0C,$FC,$C0,$FC   ; 5   ### #.. ### ..# ###
        .byte $FC,$CC,$FC,$C0,$FC   ; 6   ### #.. ### #.# ###
        .byte $30,$30,$0C,$0C,$FC   ; 7   ### ..# ..# .#. .#.
        .byte $FC,$CC,$FC,$CC,$FC   ; 8   ### #.# ### #.# ###
        .byte $FC,$0C,$FC,$CC,$FC   ; 9   ### #.# ### ..# ###
        .byte $00,$00,$00,$00,$00   ; blank
        .byte $00,$30,$FC,$30,$00   ; pip  ... .#. ### .#. ...
FontEnd
        SAME_PAGE Font, FontEnd-1
