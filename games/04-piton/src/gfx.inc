; gfx.inc: the kernel's page. Everything here is read inside the kernel,
; so it all sits in one page and no indexed read of it crosses a page.
; Include it straight after an ALIGN 256.
;
; MaskTab: 89 zeros, ten $FF, 89 zeros. A sprite is drawn with
;   lda (gfx),y / and (mask),y
; where mask = MaskTab + 98 - yTop and gfx = Sprite + 9 - yTop, and yTop is
; the Y of the sprite's top pair. Outside the sprite's ten pairs the mask
; is 0, so whatever gfx points at there does not matter. yTop is 0 to 88;
; mask = MaskTab + 99 hides the sprite. Sprites are ten pairs tall and
; stored bottom row first, because Y counts down.
;
; The kernel reads MaskTab at 98 - yTop + Y, for Y 0 to 88: 10 to 187. So
; the first 10 zeros are never read, and MaskTab starts 10 bytes before the
; page; its pointers are always inside it. The last 89 zeros end with the
; bat's four blank bottom rows, and the sprites after it share blank rows
; the same way: the relic starts on the bat's last two, the rail end on the
; relic's.

MaskTab = MaskStart - 10
MaskStart
        ds 79, $00
        ds 10, $FF
        ds 85, $00
Bat                             ; rows 9-6 are MaskTab's last four zeros
        .byte 0, 0, 0, 0
        .byte %00100100
        .byte %01111110
        .byte %11011011
        .byte %10000001
Relic                           ; rows 9 and 8 are the bat's 1 and 0
        .byte 0, 0
        .byte 0
        .byte %00011000
        .byte %00111100
        .byte %01111110
        .byte %00111100
        .byte %00011000
RailEnd                         ; rows 9 and 8 are the relic's 1 and 0
        .byte 0, 0
        .byte 0
        .byte %01100110         ; 6  the end, splayed
        .byte %00111100
        .byte %00011000         ; 4  the rail, up into the roof
        .byte %00011000
        .byte %00011000
        .byte %00011000
        .byte %00011000         ; 0
RoofRowTab                      ; Y 72-88 -> roof row. Y 72 is the first cave pair
        .byte 3
        .byte 3, 3, 3, 3, 2, 2, 2, 2, 1, 1, 1, 1, 0, 0, 0, 0

RoofCol                         ; COLUPF by roof row: solid grey, rotten brown
        .byte $06, $06, $F2, $F2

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

RailLantern                     ; a run won: the lantern hangs from the rail
        .byte %00111100         ; 9  its base
        .byte %01111110
        .byte %01011010         ; 7  its panes
        .byte %01011010
        .byte %01111110
        .byte %00100100         ; 4  its bail, on
        .byte %01100110         ; 3  the end, splayed: RailEnd's rows 6 to 3,
        .byte %00111100         ;    drawn three pairs lower so that they stay
        .byte %00011000         ;    where they were
        .byte %00011000         ; 0

GfxPageEnd
        IF (MaskStart / 256) != ((GfxPageEnd - 1) / 256)
            ECHO "gfx.inc does not fit its page"
            ERR
        ENDIF
        IF (MaskStart & $FF) != 0
            ECHO "MaskStart must start its page: SetPointers takes the pair as the mask's low byte"
            ERR
        ENDIF
