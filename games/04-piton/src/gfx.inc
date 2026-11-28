; gfx.inc: the kernel's page. Everything here is read inside the kernel,
; so it all sits in one page and no indexed read of it crosses a page.
; Include it straight after an ALIGN 256.
;
; MaskTab: 89 zeros, ten $FF, 89 zeros. A sprite is drawn with
;   lda (gfx),y / and (mask),y
; where mask = MaskTab + 98 - yTop and gfx = Sprite + 9 - yTop, and yTop is
; the Y of the sprite's top pair. Outside the sprite's ten pairs the mask
; is 0, so whatever gfx points at there does not matter. yTop may be 0 to
; 98; mask = MaskTab + 99 hides the sprite. Sprites are ten pairs tall and
; stored bottom row first, because Y counts down.

MaskTab
        ds 89, $00
        ds 10, $FF
        ds 89, $00

RoofRowTab                      ; Y 72-88 -> roof row. Y 72 is the first cave pair
        .byte 3
        .byte 3, 3, 3, 3, 2, 2, 2, 2, 1, 1, 1, 1, 0, 0, 0, 0

RoofCol                         ; COLUPF by roof row: solid grey, rotten brown
        .byte $06, $06, $F2, $F2

CaveBg                          ; COLUBK by Y / 8, lighter near the roof
        .byte $80, $80, $80, $82, $82, $84, $84, $86, $86, $88, $88, $88

Climber                         ; hands at columns 3 and 4 of the top row
        .byte %01100110         ; 9  boots
        .byte %00100100         ; 8  legs
        .byte %00100100         ; 7
        .byte %00011000         ; 6  body
        .byte %00011000         ; 5
        .byte %00111100         ; 4  shoulders
        .byte %00011000         ; 3  head
        .byte %00100100         ; 2  arms
        .byte %00100100         ; 1
        .byte %00011000         ; 0  hands
CLIMBER_HANDS   = 3             ; the hands' left column
ClimberStride                   ; walking: this and Climber in turn, legs together
        .byte %00011000         ; 9  boots
        .byte %00011000         ; 8  legs
        .byte %00011000         ; 7
        .byte %00011000         ; 6  body
        .byte %00011000         ; 5
        .byte %00111100         ; 4  shoulders
        .byte %00011000         ; 3  head
        .byte %00100100         ; 2  arms
        .byte %00100100         ; 1
        .byte %00011000         ; 0  hands

Bat
        .byte 0, 0, 0, 0
        .byte %00100100
        .byte %01111110
        .byte %11011011
        .byte %10000001
        .byte 0, 0
GfxPageEnd
        IF (MaskTab / 256) != ((GfxPageEnd - 1) / 256)
            ECHO "gfx.inc does not fit its page"
            ERR
        ENDIF
