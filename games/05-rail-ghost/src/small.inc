; small.inc: small tables read outside the kernel, which can sit anywhere.
; Three macros, so that the game's build can put them in three gaps: the
; font's page, the end of the kernel's second page, and the objects' page.
; The test's build puts all three together.

        MAC SMALL_A             ; 12 bytes
SleepA                          ; the sleepers, 8 pixels on and 8 off, by phase: PF1 left,
        .byte $CC, $99, $33, $66        ; PF2 right
SleepB                          ; the same, reflected: PF2 left, PF1 right
        .byte $33, $99, $CC, $66
BeamCol                         ; the beam's colour by fuel / 64: dim, as it is drawn on one
        .byte $42, $36, $2A, $16        ; line of each pair
        ENDM

        MAC SMALL_B             ; 12 bytes in the game's build
LightMask                       ; the five levels of light
        .byte $00, $F1, $F3, $F7, $FF
        IFCONST SWEEP
GlyphLo                         ; a character's rows
        .byte <Font, <(Font+5), <(Font+10), <(Font+15), <(Font+20), <(Font+25)
        .byte <(Font+30), <(Font+35), <(Font+40), <(Font+45), <(Font+50), <(Font+55)
        ELSE
GlyphLo                         ; the game's number
        .byte <Font1, <(Font1+5), <(Font1+10)
        ENDIF
PoseLo                          ; the cart's picture and colours, less the 27 the
        .byte <(CartRide-27), <(CartDuck-27)    ; pointer can be below them
PoseColLo
        .byte <(ColRide-27), <(ColDuck-27)
        ENDM

        MAC SMALL_C             ; 18 bytes
MaskTab                         ; 0..8 bits set: 0..8 MSB-first (PF1L/PF2R), 9..17 LSB-first (PF2L/PF1R)
        .byte $00, $80, $C0, $E0, $F0, $F8, $FC, $FE, $FF
        .byte $00, $01, $03, $07, $0F, $1F, $3F, $7F, $FF
        ENDM
