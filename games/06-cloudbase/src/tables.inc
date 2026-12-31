; tables.inc: the sky's colours, the playfield patterns, the things', and
; the small tables the slots are made with.

PoseLo  .byte <Pics, <(Pics+PICS_TILT), <(Pics+PICS_TILT)
PoseRef .byte $00, $00, $08

Swing   .byte 0, 3, 6, 8, 9, 8, 6, 3, 0, -3, -6, -8, -9, -8, -6, -3
TargetLo                        ; the sideways speed's target plus $200, by mode, east then west
        .byte <[VX_STILL+VX_HANDS], <[VX_STILL+VX_BRAKE], <[VX_STILL+VX_BAR], <[VX_STILL+VX_EARS]
        .byte <[VX_STILL-VX_HANDS], <[VX_STILL-VX_BRAKE], <[VX_STILL-VX_BAR], <[VX_STILL-VX_EARS]
TargetHi
        .byte >[VX_STILL+VX_HANDS], >[VX_STILL+VX_BRAKE], >[VX_STILL+VX_BAR], >[VX_STILL+VX_EARS]
        .byte >[[VX_STILL-VX_HANDS]&$FFFF], >[[VX_STILL-VX_BRAKE]&$FFFF], >[[VX_STILL-VX_BAR]&$FFFF], >[[VX_STILL-VX_EARS]&$FFFF]

Wobble  .byte -4, 0, 4, 0

SkyCol                          ; by band / 8. Its page also holds PilCol,
        .byte $F6, $F6, $F8, $F8, $FA, $FA                      ; the gorge's haze
        .byte $9C, $9C, $9A, $98                                ; the valley
        .byte $98, $96, $96, $96                                ; the blue
        .byte $98, $98, $9A, $9A                                ; the eagles
        .byte $0A, $0C, $0C, $0C, $0C                           ; the cloud, and above it to band 176
PilCol                          ; the wing's colours, pairs 23 to 30: read through
        .byte $1C, $1C, $08, $08, $08, $46, $46, $46            ; c0p = PilCol - 24
        .byte $46               ; pair 31: the reposition pair's line A keeps the
                                ; pair above's colour, so pair 30 may show it
PilColEnd
        IF (PilCol - 23) / 256 != (PilCol + 67) / 256
            ECHO "PilCol's reach crosses a page"
            ERR
        ENDIF

; A band's playfield colour goes to COLUPF on pair 10 of the band above,
; so that band's last two pairs show its playfield in the colour of the
; band below. Bands with a playfield meet only bands in their own colour,
; or clear bands: a clear band takes the colour of the wisps, the only
; playfield that has clear sky under it, and a wall's colour shows only
; from the clear band above the gorge, where nothing is drawn.
PAT_CLEAR       = 0             ; the open sky, in the wisps' colour
PAT_ROCK        = 1
PAT_WALL        = 2             ; 2 the wall, 3 with a spur
PAT_WISP        = 4             ; 4, 5 reflected; 6, 7 repeated
PAT_HAZE        = 8             ; the blue's wisps, behind the wing, wide and flat: 8 at x 28
                                ; and 108, reflected; 9 at x 60 and 140, repeated, wrapping to x 8
PatPF0  .byte $00, $FF, $F0, $F0, $00, $30, $00, $C0, $00, $C0
PatPF1  .byte $00, $FF, $00, $80, $0F, $00, $E0, $03, $1F, $00
PatPF2  .byte $00, $FF, $00, $00, $00, $78, $0E, $00, $01, $F8
PatCtl  .byte $01, $01, $01, $01, $05, $05, $04, $04, $01, $00   ; reflect; wisps in front
PatCol  .byte COL_WISP, COL_ROCK, COL_ROCK, COL_ROCK, COL_WISP, COL_WISP, COL_WISP, COL_WISP, COL_WISP, COL_WISP
        IF (PatPF0 / 256) != ((PatCol + 9) / 256)
            ECHO "a pattern table crosses a page: the kernel reads them with X"
            ERR
        ENDIF

SinkLo  .byte <SINK_HANDS, <SINK_BRAKE, <SINK_BAR, <SINK_EARS
SinkHi  .byte >SINK_HANDS, >SINK_BRAKE, >SINK_BAR, >SINK_EARS
WindLo  .byte <[0-2*WIND_PUSH], <[0-WIND_PUSH], <WIND_PUSH, <[2*WIND_PUSH]   ; by the wind
WindHi  .byte $FF, $FF, 0, 0
DayMul  .byte [8192+DAY_1-1]/DAY_1, [8192+DAY_2-1]/DAY_2, [8192+DAY_3-1]/DAY_3  ; bar columns a second, in 256ths
DayLo   .byte <[DAY_1*[[8192+DAY_1-1]/DAY_1]], <[DAY_2*[[8192+DAY_2-1]/DAY_2]], <[DAY_3*[[8192+DAY_3-1]/DAY_3]]
DayHi   .byte >[DAY_1*[[8192+DAY_1-1]/DAY_1]], >[DAY_2*[[8192+DAY_2-1]/DAY_2]], >[DAY_3*[[8192+DAY_3-1]/DAY_3]]   ; a full day's dayP

Fill    .byte $00, $80, $C0, $E0, $F0, $F8, $FC, $FE, $FF      ; from the top bit
        .byte $00, $01, $03, $07, $0F, $1F, $3F, $7F, $FF      ; from the bottom bit
        .byte $00, $10, $30, $70, $F0                          ; PF0, from bit 4
SegSize .byte 8, 8, 4, 8, 4
SegBase .byte 0, 9, 18, 0, 9

; PackT: x -> fine shift << 4 | count, for the reposition pair. RESP1 lands
; at 16 + 5 * count and, with HMOVE on every line, puts the player at
; 15 * count - 15. HMOVE then moves it by m, -7 to 7, which HMP1 holds as
; -m: count = (x + 22) / 15 and m = x + 15 - 15 * count. Counts 2 to 11 for
; x 8 to 157; the other x are never asked for, so they are not stored.
PackT   = . - 8
X       SET 8
        REPEAT 150
C       SET [X + 22] / 15
M       SET X + 15 - 15 * C
        .byte [[[0 - M] & 15] << 4] | C
X       SET X + 1
        REPEND
