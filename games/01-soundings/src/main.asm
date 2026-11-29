; Soundings. Deep Six No. 1.
;
; Milestone M1: the scrolling Band kernel with packed wall rows, the
; submarine, and one thing per band. No game yet: no ping, no oxygen, no
; generator. The walls are lit all the time so that they can be checked.
;
;   - 16 wall rows from 16 bytes of RAM, a width and a pillar each;
;   - 8 bands, one thing each, of any kind at any x from 16 to 143;
;   - the submarine at a fixed height, steered left and right;
;   - the oxygen gauge above the trench: up fills the tank and down
;     empties it, until the game has a use for them;
;   - the trench scrolling up a pair of lines every second frame.
;
; Every 12 pairs the bands move up a slot and a new one is made at the
; bottom, from the LFSR. While fire is held, every row and band, the
; scroll and the submarine's x are made again at random each frame, which
; is how tools/trench_sweep.py samples the kernel. While SELECT is held
; nothing moves, so gate 6's scenes can set RAM and wait for the picture.
;
; The status strip, at the bottom as in Piton (decision 20):
;   characters 0-1   pairs scrolled within the band, 00 to 11
;   characters 3-5   the submarine's x
;
; Build with `make` in games/01-soundings.

        processor 6502
        include "vcs.h"
OVERSCAN_TIM    = 34            ; the strip ends overscan's first line at about cycle 40
        include "frame.inc"

COL_TEXT        = $0E           ; white
COL_SUB         = $1C           ; yellow: the figure's colour in every cart
COL_WALL        = $94           ; the walls, lit: M3 makes this the ping's light
COL_O2_OK       = $C8           ; the gauge: green from half a tank up,
COL_O2_LOW      = $1A           ; yellow from a quarter,
COL_O2_OUT      = $44           ; red below that
O2_FULL         = 64
BANDS           = 8
ROWS            = 16
SUB_MIN         = 16
SUB_MAX         = 136

; ---------------------------------------------------------------------
        SEG.U ram
        ORG $80
mark            ds 1            ; $80, fixed for the series
variation       ds 1            ; $81, fixed for the series
swPrev          ds 1            ; switches.inc
frameCnt        ds 1
randLo          ds 1            ; rand.inc
randHi          ds 1
scroll          ds 1            ; pairs of band 0 scrolled away, 0 to 11
subX            ds 1            ; the submarine's left edge
oxygen          ds 1            ; 0 to 64
rowByte         ds ROWS         ; wall width << 3 | pillar code
bandX           ds BANDS        ; the band's thing: its left edge,
bandKind        ds BANDS        ; its kind, 0 to 7,
bandPos         ds BANDS        ; and its place packed for the kernel: fine shift, count
; the kernel's scratch
pf0             ds 1            ; the row on screen
pf1             ds 1
pf2             ds 1
pfCol           ds 1
rowW            ds 1            ; the next row's wall width
rowPil          ds 1            ; and its pillar's bits of PF2
rowNext         ds 1            ; the row after that one
g0              ds 1            ; the next pair's pictures
g1              ds 1
gfx1            ds 2            ; the band's thing's picture, less the pair it starts on
pairsLeft       ds 1            ; pairs left in the band, 11 to 0
bandIdx         ds 1
ev              ds 2            ; the event's address
tmp             ds 1
; The gauge's playfield bytes and colour. The kernel draws the gauge first
; and sets these five of its own bytes after it, so they cost no RAM.
gaugeA          = g0            ; left PF1
gaugeB          = g1            ; left PF2
gaugeC          = pairsLeft     ; right PF0
gaugeD          = bandIdx       ; right PF1
gaugeE          = tmp           ; right PF2
gaugeCol        = ev
T48Ptr          ds 12           ; text48.inc
T48Line         ds 1
T48Tmp          ds 1
RamEnd

; ---------------------------------------------------------------------
        SEG code
        ORG $F000

        include "kernel.inc"    ; $F000: the Band kernel's pairs

        ALIGN 256
        include "text48.inc"    ; Text48's loops and the font
        include "font.inc"

        ALIGN 256
        include "kernel2.inc"   ; the way in, the oxygen gauge, line 219

; The things' pictures: 8 rows each, the bottom row first, with 4 blank
; rows before each one and after the last. The kernel reads a thing's
; picture with the pair counter, which runs on down past its bottom row
; for 4 pairs before the next band's picture takes over.
ShapePage
        ds 4, 0
SNone
        ds 8, 0
        ds 4, 0
SMine
        .byte %00100100
        .byte %01111110
        .byte %11111111
        .byte %01111110
        .byte %11111111
        .byte %01111110
        .byte %00100100
        .byte %00011000
        ds 4, 0
SEel
        .byte %00000000
        .byte %00000110
        .byte %11001111
        .byte %11111111
        .byte %01111001
        .byte %00110000
        .byte %00000000
        .byte %00000000
        ds 4, 0
SVent
        .byte %11111111
        .byte %01111110
        .byte %00111100
        .byte %00011000
        .byte %00000000
        .byte %00010000
        .byte %00000100
        .byte %00100000
        ds 4, 0
SJelly
        .byte %01010101
        .byte %10101010
        .byte %01010101
        .byte %11111111
        .byte %11111111
        .byte %11011011
        .byte %01111110
        .byte %00111100
        ds 4, 0
SWreck
        .byte %11111111
        .byte %01111110
        .byte %00010000
        .byte %00010000
        .byte %00111000
        .byte %00010000
        .byte %00010000
        .byte %00000000
        ds 4, 0

ShapeTop                        ; by kind: the low byte of the picture's address, plus 8
        .byte <(SNone+8), <(SMine+8), <(SEel+8), <(SVent+8)
        .byte <(SJelly+8), <(SWreck+8), <(SNone+8), <(SNone+8)
KindCol
        .byte $00, $36, $C8, $0E, $5A, $28, $00, $00
ShapePageEnd
        IF (ShapePage / 256) != ((ShapePageEnd - 1) / 256)
            ECHO "the things' pictures do not fit their page"
            ERR
        ENDIF

        include "tables.inc"    ; the walls, the pillars, the submarine

; ---------------------------------------------------------------------
Reset
        COLD_START
        lda #$5D                ; any seed but zero
        sta randLo
        jsr World

; Each frame: vertical blank makes the picture of the state overscan left.
MainLoop
        FRAME_START
        jsr KernelSetup         ; the bands' places, the top row, the players
        jsr Strip               ; the strip's six characters
        jsr T48Prep
        VBLANK_END              ; line 40, A = 0
        jmp BandKernel          ; lines 40 to 231
KernelDone
        OVERSCAN_START          ; line 232

        inc frameCnt
        jsr ReadSwitches
        lsr                     ; C = RESET pressed
        bcc .noReset
        jsr World
        jmp .frameDone
.noReset
        bit INPT4
        bmi .play
        jsr Random              ; fire: everything at random, every frame
        jmp .frameDone
.play
        lda SWCHB
        and #%10
        beq .frameDone          ; SELECT held: nothing moves, for the picture gate
        jsr Stick
        jsr Creep
.frameDone
        OVERSCAN_END
        jmp MainLoop

; ---------------------------------------------------------------------
; KernelSetup: in vertical blank. What kernel.inc expects on entry.
        SUBROUTINE
KernelSetup
        ldx #BANDS-1            ; each band's place, packed for the reposition pair
.pack
        lda bandX,x
        jsr Pack
        sta bandPos,x
        dex
        bpl .pack

        ldx #0                  ; the top row: row 0, or row 1 from pair 6 on
        lda scroll
        cmp #6
        bcc .row0
        inx
.row0
        jsr RowOf               ; its width and pillar, as pairs 5 and 11 leave them
        inx
        stx rowNext
        ldy rowW                ; and its playfield, as pairs 6 and 0 do
        lda WallPF0,y
        sta pf0
        lda WallPF1,y
        sta pf1
        lda WallPF2,y
        ora rowPil
        sta pf2
        lda #COL_WALL
        sta pfCol

        ldx bandKind            ; band 0's thing: its colour and its picture. Pair 3
        lda KindCol,x           ; of band 0 would have been pair 81 + scroll
        sta COLUP1
        lda scroll
        clc
        adc #PAIRS-3
        sta tmp
        lda ShapeTop,x
        sec
        sbc tmp
        sta gfx1
        lda #>ShapePage
        sbc #0
        sta gfx1+1

        lda subX                ; place the players
        ldx #0
        jsr PosObject
        lda bandX
        ldx #1
        jsr PosObject
        sta WSYNC
        sta HMOVE               ; 3
        lda #COL_SUB
        sta COLUP0
        lda #>PairW
        sta ev+1

; The gauge: n = oxygen / 2 columns, 0 to 32, across five playfield bytes.
; It takes far more than the 24 cycles HMCLR must wait after HMOVE.
        lda #COL_O2_OUT
        ldx oxygen
        cpx #O2_FULL/4
        bcc .colour
        lda #COL_O2_LOW
        cpx #O2_FULL/2
        bcc .colour
        lda #COL_O2_OK
.colour
        sta gaugeCol
        txa
        lsr
        cmp #33
        bcc .n
        lda #32
.n
        tax                     ; X = columns still to place
        jsr Seg8
        lda FillHi,y
        sta gaugeA              ; left PF1: columns 0 to 7, from its top bit
        jsr Seg8
        lda FillLo,y
        sta gaugeB              ; left PF2: 8 to 15, from its bottom bit
        ldy #4
        jsr SegN
        lda FillLo,y
        asl
        asl
        asl
        asl
        sta gaugeC              ; right PF0: 16 to 19, bits 4 to 7
        jsr Seg8
        lda FillHi,y
        sta gaugeD              ; right PF1: 20 to 27
        jsr Seg8                ; uses tmp, which is gaugeE, before it is set
        lda FillLo,y
        sta gaugeE              ; right PF2: 28 to 31
        sta HMCLR
        rts

; Seg8, SegN: take up to 8, or Y, columns from X. Y = how many, X = what is left.
        SUBROUTINE
Seg8
        ldy #8
SegN
        sty tmp
        cpx tmp
        bcs .full
        txa
        tay
        ldx #0
        rts
.full
        txa
        sec
        sbc tmp
        tax
        rts

FillHi  .byte $00, $80, $C0, $E0, $F0, $F8, $FC, $FE, $FF
FillLo  .byte $00, $01, $03, $07, $0F, $1F, $3F, $7F, $FF

; Pack: A = x, 16 to 151 -> A = the place packed: fine shift << 4 | count.
; The reposition pair strobes RESP1 at cycle 16 + 5 * count, which puts a
; player at x = 15 * count - 15, and HMOVE then moves it left by the fine
; shift, -7 to 7. So count = (x + 22) / 15 and the shift is 7 less the
; remainder. Keeps X.
        SUBROUTINE
Pack
        clc
        adc #22
        ldy #$FF
        sec
.div
        iny
        sbc #15
        bcs .div                ; A = remainder - 15, Y = count
        eor #$FF
        sec
        sbc #7                  ; 7 - remainder
        asl
        asl
        asl
        asl
        sty tmp
        ora tmp
        rts

; RowOf: row X's pillar bits and wall width, into rowPil and rowW. Keeps X.
        SUBROUTINE
RowOf
        lda rowByte,x
        and #7
        tay
        lda PillarPF2,y
        sta rowPil
        lda rowByte,x
        lsr
        lsr
        lsr
        sta rowW
        rts

; Strip: the scroll and the submarine's x, in decimal.
        SUBROUTINE
Strip
        lda #GLYPH_BLANK
        sta T48Ptr+4
        lda scroll
        ldx #0
        jsr .two                ; characters 0 and 1
        lda subX
        ldy #0
.hundreds
        cmp #100
        bcc .rest
        sbc #100
        iny
        bne .hundreds
.rest
        sty T48Ptr+6            ; character 3
        ldx #8                  ; and 4 and 5
.two                            ; A, under 100, as two digits at T48Ptr + X and + X + 2
        ldy #0
.tens
        cmp #10
        bcc .ones
        sbc #10
        iny
        bne .tens
.ones
        sta T48Ptr+2,x
        sty T48Ptr,x
        rts

; World: eight new bands and their rows, the submarine in the middle.
        SUBROUTINE
World
        ldx #BANDS-1
.band
        jsr NewBand
        dex
        bpl .band
        lda #76
        sta subX
        lda #O2_FULL
        sta oxygen
        lda #0
        sta scroll
        rts

; NewBand: band X and its two rows, from the LFSR: a thing of any kind at
; any x from 16 to 143, and any two row bytes. Keeps X.
        SUBROUTINE
NewBand
        jsr Rand16
        and #$7F
        clc
        adc #16
        sta bandX,x
        lda randHi
        and #7
        sta bandKind,x
        txa
        asl
        tay                     ; its rows are 2X and 2X + 1
        jsr Rand16
        sta rowByte,y
        lda randHi
        sta rowByte+1,y
        rts

; Random: every band and row, the scroll and the submarine's x, at random.
        SUBROUTINE
Random
        ldx #BANDS-1
.band
        jsr NewBand
        dex
        bpl .band
        jsr Rand16
        and #$7F
        clc
        adc #SUB_MIN
        cmp #SUB_MAX+1
        bcc .xOk
        lda #SUB_MAX
.xOk
        sta subX
        lda randHi
        and #$0F
        cmp #12
        bcc .scrollOk
        sbc #12
.scrollOk
        sta scroll
        jsr Rand16
        and #$7F
        cmp #O2_FULL+1
        bcc .o2Ok
        lda #O2_FULL
.o2Ok
        sta oxygen
        rts

; Stick: the submarine goes left and right, a pixel a frame.
        SUBROUTINE
Stick
        lda SWCHA               ; right, left: bits 7 and 6, 0 = held
        asl
        bcs .noRight
        ldx subX
        cpx #SUB_MAX
        bcs .noRight
        inc subX
.noRight
        asl
        bcs .noLeft
        ldx subX
        cpx #SUB_MIN+1
        bcc .noLeft
        dec subX
.noLeft
        asl                     ; down, up: bits 5 and 4. For now they empty and
        bcs .noDown             ; fill the tank, so that the gauge can be seen
        ldx oxygen
        beq .noDown
        dec oxygen
.noDown
        asl
        bcs .noUp
        ldx oxygen
        cpx #O2_FULL
        bcs .noUp
        inc oxygen
.noUp
        rts

; Creep: the trench scrolls up a pair every second frame. After 12 pairs
; every band moves up a slot, with its two rows, and a new one is made.
        SUBROUTINE
Creep
        lda frameCnt
        lsr
        bcs .rts
        inc scroll
        lda scroll
        cmp #12
        bcc .rts
        lda #0
        sta scroll
        ldx #0
.bandUp
        lda bandX+1,x
        sta bandX,x
        lda bandKind+1,x
        sta bandKind,x
        inx
        cpx #BANDS-1
        bne .bandUp
        ldx #0
.rowUp
        lda rowByte+2,x
        sta rowByte,x
        inx
        cpx #ROWS-2
        bne .rowUp
        ldx #BANDS-1
        jsr NewBand
.rts
        rts

        include "pos.inc"
        include "switches.inc"
        include "rand.inc"

CodeEnd

; Nothing may read $FFE0 to $FFF9, where bankswitched cartridges keep their
; switches: gate 1. The Makefile stops the build if CodeEnd is past $FFE0.
        ECHO "ROM bytes free:", [$FFE0 - CodeEnd]d, "below $FFE0"
        ECHO "RAM bytes used:", [RamEnd - $80]d, "of 128, plus the stack"

        ORG $FFFA
        .word Reset             ; NMI
        .word Reset             ; RESET
        .word Reset             ; IRQ
