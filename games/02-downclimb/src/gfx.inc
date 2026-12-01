; gfx.inc: the font's page. The climber and every level's object are read
; through pointers whose high byte is the font's, so that the six pointers
; Text48 uses can be the kernel's scratch while the cave is drawn: only
; their low bytes change. Include it straight after an ALIGN 256.
;
; A level's object is read at its pointer plus Y, for Y 19 to 0: 0 is the
; pair above the ledge it stands on, and 19 to 17 are in the ledge over its
; head. A still object's pointer is its picture. A bat's or a drip's is its
; picture less the pairs it is above the ledge, so each has blank rows on
; both sides: 18 before and 19 after. A bat flies at one height, over a
; walker's head; a drip's height is `hazOff`.

        include "font.inc"

PicRotten                       ; stones lying on a rotten floor, and PicBlank's rows above them
        .byte %10110101
        .byte %01001010
PicBlank
        ds 20, 0
PicLadder                       ; from the ledge it stands on up through the one above
        .byte %01000010, %01000010, %01111110, %01000010
        .byte %01000010, %01000010, %01111110, %01000010
        .byte %01000010, %01000010, %01111110, %01000010
        .byte %01000010, %01000010, %01111110, %01000010
        .byte %01000010, %01000010, %01111110, %01000010
PicCoil                         ; a coil of rope, lying on the ledge
        .byte %00111100
        .byte %01000010
        .byte %01011010
        .byte %01000010
        .byte %00111100
        ds 15, 0
PicShovel                       ; standing on its blade
        .byte %00011000
        .byte %00111100
        .byte %00111100
        .byte %00111100
        .byte %00011000
        .byte %00011000
        .byte %00011000
        .byte %00011000
        .byte %00111100
        ds 11, 0
        ds 7, 0                 ; with the shovel's 11, the drip's 18
PicDrip
        .byte %00010000
        .byte %00010000
        ds 18, 0                ; the drip's and the bat's
PicBat
        .byte %00100100
        .byte %01111110
        .byte %11011011
        .byte %10000001
        ds 16, 0

; The climber: the series' figure, as in Piton. Ten rows, the boots first.
Climber
        .byte %01100110         ; boots
        .byte %00100100         ; legs
        .byte %00100100
        .byte %00011000         ; body
        .byte %00011000
        .byte %00111100         ; shoulders
        .byte %00011000         ; head
        .byte %00100100         ; arms
        .byte %00100100
        .byte %00011000         ; hands
ClimberStride                   ; walking: this and Climber in turn
        .byte %00011000
        .byte %00011000
        .byte %00011000
        .byte %00011000
        .byte %00011000
        .byte %00111100
        .byte %00011000
        .byte %00100100
        .byte %00100100
        .byte %00011000

; The title card's name, DOWNCLIMB, as six more glyphs in the font's page.
; Letters 4 pixels wide as in Soundings' name, with the same D, O, N and I;
; W and M 5, L 3, I 1. Rows bottom first, as the font's.
Logo
        .byte $1C,$12,$12,$12,$1C
        .byte $64,$96,$95,$94,$64
        .byte $52,$D2,$56,$5A,$52
        .byte $77,$84,$84,$84,$74
        .byte $51,$51,$55,$5B,$51
        .byte $70,$48,$70,$48,$70
GfxPageEnd
        SAME_PAGE Font, GfxPageEnd-1
