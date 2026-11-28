; tables.inc: made by tools/make_tables.py from tools/piton_model.py.
; Do not edit: change the model and run make.

G_LO            = 44
PUMP            = 4
HOOK_HI         = 3             ; the piton moves whole pairs and pixels
SPLAT_HI        = 4             ; SPLAT has a zero low byte
W_MAX_HI        = 7             ; so has W_MAX
WALK_HI         = 1
L_MIN           = 12
L_MAX           = 64
ANGLE_MAX       = 56
HEIGHT          = 10
FLOOR_TOP       = 76
PIT_DEPTH       = 89            ; feet this low: in the pit
STAND_Y         = 66
START_X         = 12
RESPAWN         = 64
WIDTH_HI        = 160
ROOF_TAPS       = $E1
LIVES           = 3
ECHO_NEAR       = 32
ECHO_FAR        = 64
RELIC_X         = 76
RELIC_P         = 36
RAIL_X          = 76
RAIL_P          = 20
TOUCH_X         = 5
TOUCH_P         = 6
BAT_P           = 30
START_ROOM_BACK = $05             ; one room back from the first, $BA
ROOF_XOR        = $5A
SND_THROW       = $08             ; sound: tone in the low four bits, pitch in the low five
SND_STRIKE      = $04
SND_BREAK       = $18
SND_LAND        = $06
SND_DIE         = $07
SND_RELIC       = $14
SND_ECHO        = $0C
CREAK           = $01
PING            = $1C             ; tone and count in one

; the floor's PF1 and PF2 by room bits 1-2; PF0 is always $F0, the ledges
FloorPF1
        .byte 255, 255, 240, 0
FloorPF2
        .byte 255, 3, 0, 0

; 127 sin(2 i units), i = 0 to 32: index with |angle unit| / 2
SinTab
        .byte 0, 6, 12, 19, 25, 31, 37, 43, 49, 54, 60, 65, 71, 76, 81, 85, 90
        .byte 94, 98, 102, 106, 109, 112, 115, 117, 120, 122, 123, 125, 126, 126, 127, 127

; atan(r / 32) in angle units, r = 0 to 32
AtanTab
        .byte 0, 1, 3, 4, 5, 6, 8, 9, 10, 11, 12, 13, 15, 16, 17, 18, 19
        .byte 20, 21, 22, 23, 24, 25, 25, 26, 27, 28, 29, 29, 30, 31, 31, 32

; 1794 / L for every fourth length: index with L / 4, from 3
KTab = * - 3
        .byte 149, 112, 89, 74, 64, 56, 49, 44, 40, 37, 34, 32, 29, 28
