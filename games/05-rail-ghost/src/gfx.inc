; gfx.inc: the font's page. The cart's pictures and its colours are read
; through pointers whose high byte is the font's, so that two of the six
; pointers Text48 uses are the kernel's cart pointers while the lanes are
; drawn: only their low bytes change. Include it straight after an ALIGN 256.
;
; The cart is read at its pointer plus Y, for Y 27 to 0 in each lane, and
; row 0 is its wheels. In a lane it reaches, the pointer is the picture
; less 27 at the least and plus 9 at the most, so each picture has 27 blank
; rows on both sides, shared between the two. Blank is 28 zeros for a lane
; the cart does not reach. The colour tables need no blank rows: where the
; picture is blank the colour is never seen. They only need to stay in the
; page, which costs a cycle when crossed.
;
; The rider is the series' figure: a full yellow helmet with a dark visor,
; facing the way the cart goes. Each bit is two pixels wide (NUSIZ0 double).

        IFCONST SWEEP
        include "font.inc"      ; the test shows digits
FontBlank       = Font+5*GLYPH_BLANK
        ELSE
; The game's own font: its three numbers and its name, RAIL GHOST, in
; letters 3 pixels wide, two to a glyph. Rows bottom first, as font.inc's.
; A blank glyph is any five of the page's zeros.
Font
Font1
        .byte $FC,$30,$30,$F0,$30   ; 1
        .byte $FC,$C0,$FC,$0C,$FC   ; 2
        .byte $FC,$0C,$3C,$0C,$FC   ; 3
Logo
        .byte $0A,$0A,$0C,$0A,$0C   ; ' R'
        .byte $AE,$A4,$E4,$A4,$4E   ; 'AI'
        .byte $E0,$80,$80,$80,$80   ; 'L '
        .byte $6A,$AA,$AE,$8A,$6A   ; 'GH'
        .byte $EC,$A2,$A4,$A8,$E6   ; 'OS'
        .byte $40,$40,$40,$40,$E0   ; 'T '
LogoEnd
RowCol                          ; a pair's colour, or 0 for the rock's: its 21 zeros
        .byte 0, 0, 0, 0, COL_SLEEPER, COL_RAIL ; are the first of the 27 under it
        ENDIF

        ds 27, 0
CartRide                        ; riding, or jumping: rider stands, lamp on front prow
        .byte %00100100         ; wheels
        .byte %01111110
        .byte %11111111         ; the cart
        .byte %11111111         ; its rim
        .byte %01110011         ; arms on the rim + the lamp, 4 pixels on the prow
        .byte %11111011         ; shoulders + the lamp
        .byte %01110000         ; neck
        .byte %11001000         ; helmet: the dark visor is the gap at the front
        .byte %11111000         ; helmet
        .byte %01110000         ; its crown
        ds 27, 0
CartDuck                        ; ducking: helmet over the rim, lamp on front prow
        .byte %00100100
        .byte %01111110
        .byte %11111111
        .byte %11111111
        .byte %01110011         ; neck, down in the cart + the lamp
        .byte %11001011         ; helmet and visor + the lamp
        .byte %11111000
        .byte %01110000
        .byte 0, 0
Blank
        IFNCONST SWEEP
FontBlank
        ENDIF
        ds 28, 0

COL_WHEEL       = $04
COL_CART        = $08
COL_LAMP        = $1E           ; bright lamp yellow on rows 4 and 5
COL_GHOST       = $9E           ; pale blue, and the lantern does not dim it
ColRide
        .byte COL_WHEEL, COL_CART, COL_CART, COL_CART
        .byte COL_LAMP, COL_LAMP, COL_FIG, COL_FIG, COL_FIG, COL_FIG
ColDuck
        .byte COL_WHEEL, COL_CART, COL_CART, COL_CART
        .byte COL_LAMP, COL_LAMP, COL_FIG, COL_FIG, COL_FIG, COL_FIG
ColGhost
        ds 10, COL_GHOST
GfxPageEnd
        SAME_PAGE Font, GfxPageEnd-1
; The farthest reads: ColDuck plus 36, and ColRide less 27.
        SAME_PAGE ColRide-27, ColDuck+36
