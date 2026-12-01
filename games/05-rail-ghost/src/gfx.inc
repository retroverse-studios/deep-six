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

        include "font.inc"

        ds 27, 0
CartRide                        ; riding, or jumping: the rider stands
        .byte %00100100         ; wheels
        .byte %01111110
        .byte %11111111         ; the cart
        .byte %11111111         ; its rim
        .byte %00111000         ; arms on the rim
        .byte %01111100         ; shoulders
        .byte %00111000         ; neck
        .byte %01100100         ; helmet: the dark visor is the gap at the front
        .byte %01111100         ; helmet
        .byte %00111000         ; its crown
        ds 27, 0
CartDuck                        ; ducking: only the helmet shows over the rim
        .byte %00100100
        .byte %01111110
        .byte %11111111
        .byte %11111111
        .byte %00111000         ; neck, down in the cart
        .byte %01100100         ; helmet and visor
        .byte %01111100
        .byte %00111000
        .byte 0, 0
Blank
        ds 28, 0

COL_WHEEL       = $04
COL_CART        = $08
COL_GHOST       = $9E           ; pale blue, and the lantern does not dim it
ColRide
        .byte COL_WHEEL, COL_CART, COL_CART, COL_CART
        .byte COL_FIG, COL_FIG, COL_FIG, COL_FIG, COL_FIG, COL_FIG
ColDuck
        .byte COL_WHEEL, COL_CART, COL_CART, COL_CART
        .byte COL_FIG, COL_FIG, COL_FIG, COL_FIG, COL_FIG, COL_FIG
ColGhost
        ds 10, COL_GHOST
GfxPageEnd
        SAME_PAGE Font, GfxPageEnd-1
; The farthest reads: ColDuck plus 36, and ColRide less 27.
        SAME_PAGE ColRide-27, ColDuck+36
