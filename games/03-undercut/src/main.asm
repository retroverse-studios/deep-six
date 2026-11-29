; Undercut. Deep Six No. 3.
;
; Milestone S: the kernel spike (SPEC.md, section 11). No game. It shows
; what the Grid kernel has to show before the game is started:
;
;   - a 16 by 12 grid of dirt from 48 bytes of RAM, with left and right
;     halves that differ,
;   - the digger at any cell,
;   - one thing in every row, at any of the 16 columns,
;   - the picture scrolling a line a frame, with part rows top and bottom.
;
; Every 14 lines of scroll the rows move up a slot and a new one is made
; at the bottom, from the LFSR: random dirt, and a thing of any kind at
; any column. The stick moves the digger a cell. While fire is held,
; every row, the digger's cell and the scroll are made again at random
; each frame, which is how tools/grid_sweep.py samples the kernel. While
; SELECT is held nothing moves, so gate 6's scenes can set RAM and wait a
; frame for the picture.
;
; The status strip, at the bottom as in Piton (decision 20):
;   characters 0-1   the digger's column, 00 to 15
;   characters 3-4   lines scrolled within the row, 00 to 13
;
; Build with `make` in games/03-undercut.

        processor 6502
        include "vcs.h"
OVERSCAN_TIM    = 34            ; the strip ends overscan's first line at about cycle 40
        include "frame.inc"

COL_TEXT        = $0E           ; white
COL_DIGGER      = $1C           ; yellow: the figure's colour in every cart
ROWS            = 12

; ---------------------------------------------------------------------
        SEG.U ram
        ORG $80
mark            ds 1            ; $80, fixed for the series
variation       ds 1            ; $81, fixed for the series
swPrev          ds 1            ; switches.inc
frameCnt        ds 1
randLo          ds 1            ; rand.inc
randHi          ds 1
scroll          ds 1            ; body lines of row 0 scrolled away, 0 to 13
digRow          ds 1            ; the digger's cell
digCol          ds 1
dirtA           ds ROWS         ; the dirt: four bytes a row. See kernel.inc
dirtB           ds ROWS
dirtC           ds ROWS
dirtD           ds ROWS
rowThing        ds ROWS         ; kind << 4 | column
; the kernel's scratch
gfx0            ds 2            ; the digger's shape, or Blank
gfx1            ds 2            ; the row's thing's shape, less 1
topY            ds 1            ; body lines of row 0 that show, 14 to 1
T48Ptr          ds 12           ; text48.inc
T48Line         ds 1
T48Tmp          ds 1
RamEnd

; ---------------------------------------------------------------------
        SEG code
        ORG $F000

        include "kernel.inc"    ; $F000: the Grid kernel, in one page

        ALIGN 256
        include "text48.inc"    ; Text48's loops and the font
        include "font.inc"

        ALIGN 256
; Everything the kernel reads, in one page, so (gfx),y never crosses one.
; A shape is 14 rows, read with Y = 14 at the top down to 1. Row 1 is
; blank in every shape. gfx1 points a byte before its shape.
GfxPage
        .byte 0                 ; so that Blank - 1 is in this page
Blank
        ds 15, 0
Digger                          ; Y = 0 is never read
        .byte 0, 0
        .byte %01100110         ; 2  boots
        .byte %00100100
        .byte %00100100         ; legs
        .byte %00111100
        .byte %00011000         ; body
        .byte %01011010
        .byte %01111110         ; arms
        .byte %00011000
        .byte %00111100         ; head
        .byte %00111100
        .byte %00011000
        .byte %00000000         ; 13
        .byte %00000000         ; 14
Boulder
        .byte 0, 0
        .byte %00111100         ; 2
        .byte %01111110
        .byte %11111111
        .byte %11111111
        .byte %11111111
        .byte %11111111
        .byte %11111111
        .byte %11111111
        .byte %11111111
        .byte %11111111
        .byte %01111110
        .byte %00111100         ; 13
        .byte %00000000         ; 14
Gem
        .byte 0, 0
        .byte %00000000         ; 2
        .byte %00011000
        .byte %00111100
        .byte %01111110
        .byte %11111111
        .byte %11111111
        .byte %01111110
        .byte %00111100
        .byte %00011000
        .byte %00000000
        .byte %00000000
        .byte %00000000         ; 13
        .byte %00000000         ; 14
Grub
        .byte 0, 0
        .byte %00000000         ; 2
        .byte %00000000
        .byte %01111110
        .byte %11111111
        .byte %11111111
        .byte %10110111
        .byte %11111111
        .byte %01111110
        .byte %00000000
        .byte %00000000
        .byte %00000000
        .byte %00000000         ; 13
        .byte %00000000         ; 14

Shade                           ; COLUPF by body line: lighter at the top of a row
        .byte $00
        .byte $F0, $F0, $F2, $F2, $F2, $F4, $F4, $F4, $F4, $F6, $F6, $F6, $F8, $FA

ShapeLo                         ; by kind: 0 nothing, 1 boulder, 2-4 wobbling, 5 gem,
        .byte <(Blank-1), <(Boulder-1), <(Boulder-1), <(Boulder-1)      ; 6 diamond,
        .byte <(Boulder-1), <(Gem-1), <(Gem-1), <(Boulder-1)            ; 7 falling,
        .byte <(Grub-1), <(Grub-1), <(Blank-1), <(Blank-1)              ; 8, 9 grub
        .byte <(Blank-1), <(Blank-1), <(Blank-1), <(Blank-1)
ThingCol
        .byte $00, $06, $08, $0A, $0C, $9A, $7E, $36
        .byte $C8, $C8, $00, $00, $00, $00, $00, $00

        include "tables.inc"    ; PosTab
GfxPageEnd
        IF (GfxPage / 256) != ((GfxPageEnd - 1) / 256)
            ECHO "the kernel's tables do not fit their page"
            ERR
        ENDIF

; ---------------------------------------------------------------------
Reset
        COLD_START
        lda #$A7                ; any seed but zero
        sta randLo
        jsr World

; Each frame: vertical blank makes the picture of the state overscan left.
MainLoop
        FRAME_START
        jsr KernelSetup         ; the players' places, row 0, the TIA
        jsr Strip               ; the strip's six characters
        jsr T48Prep
        VBLANK_END              ; line 40, A = 0
        jmp GridKernel          ; lines 40 to 231
KernelDone
        OVERSCAN_START          ; line 232

        inc frameCnt
        jsr ReadSwitches
        lsr                     ; C = RESET pressed
        bcc .noReset
        jsr World               ; the same rows again from where the LFSR is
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
        lda #14
        sec
        sbc scroll
        sta topY
        lda rowThing            ; row 0's thing: its shape and colour
        lsr
        lsr
        lsr
        lsr
        tay
        lda ShapeLo,y
        sta gfx1
        lda ThingCol,y
        sta COLUP1
        lda #<Blank
        ldx digRow
        bne .noDigger
        lda #<Digger
.noDigger
        sta gfx0
        lda #>GfxPage
        sta gfx0+1
        sta gfx1+1
        lda digCol              ; the digger: x = 16 + 8 * column
        asl
        asl
        asl
        adc #16                 ; C is clear: the column is under 16
        ldx #0
        jsr PosObject
        lda rowThing            ; and row 0's thing
        and #$0F
        asl
        asl
        asl
        adc #16
        ldx #1
        jsr PosObject
        sta WSYNC
        sta HMOVE               ; 3
        lda #1                  ; 5
        sta CTRLPF              ; 8   reflected playfield
        sta VDELP1              ; 11
        lda #$F0                ; 13
        sta PF0                 ; 16  the walls
        lda #COL_DIGGER         ; 18
        sta COLUP0              ; 21
        lda #0                  ; 23
        sta COLUPF              ; 26  line 40 is black
        sta HMCLR               ; 29  24 cycles after HMOVE
        rts

; Strip: the digger's column and the scroll, in decimal.
        SUBROUTINE
Strip
        lda #GLYPH_BLANK
        sta T48Ptr+4
        sta T48Ptr+10
        lda digCol
        ldx #0
        jsr .two
        lda scroll
        ldx #6
.two                            ; A, under 100, as two digits at character X / 2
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

; World: twelve new rows, the digger in the middle, no scroll.
        SUBROUTINE
World
        ldx #ROWS-1
.row
        jsr NewRow
        dex
        bpl .row
        lda #5
        sta digRow
        lda #7
        sta digCol
        lda #0
        sta scroll
        rts

; NewRow: row X, from the LFSR: random dirt, a thing of any kind anywhere.
        SUBROUTINE
NewRow
        jsr Rand16
        sta dirtA,x
        lda randHi
        sta dirtB,x
        jsr Rand16
        sta dirtC,x
        lda randHi
        sta dirtD,x
        eor dirtA,x
        sta rowThing,x
        rts

; Random: every row, the digger's cell and the scroll, at random.
        SUBROUTINE
Random
        ldx #ROWS-1
.row
        jsr NewRow
        dex
        bpl .row
        jsr Rand16
        and #$0F
        sta digCol
        lda randHi
        and #$0F
        cmp #ROWS
        bcc .rowOk
        sbc #ROWS
.rowOk
        sta digRow
        jsr Rand16
        and #$0F
        cmp #14
        bcc .scrollOk
        sbc #14
.scrollOk
        sta scroll
        rts

; Stick: the digger moves a cell every 8 frames the stick is held.
        SUBROUTINE
Stick
        lda frameCnt
        and #7
        bne .rts
        lda SWCHA               ; right, left, down, up: bits 7 to 4, 0 = held
        asl
        bcs .noRight
        inc digCol
.noRight
        asl
        bcs .noLeft
        dec digCol
.noLeft
        asl
        bcs .noDown
        inc digRow
.noDown
        asl
        bcs .noUp
        dec digRow
.noUp
        lda digCol
        and #$0F
        sta digCol
        lda digRow              ; 0 to 11, round and round
        bpl .notOver
        lda #ROWS-1
.notOver
        cmp #ROWS
        bcc .rowOk
        lda #0
.rowOk
        sta digRow
.rts
        rts

; Creep: the picture scrolls a line. After 14, every row moves up a slot,
; a new one is made at the bottom, and the digger goes up with his row.
        SUBROUTINE
Creep
        inc scroll
        lda scroll
        cmp #14
        bcc .rts
        lda #0
        sta scroll
        ldx #0
.up
        lda dirtA+1,x
        sta dirtA,x
        lda dirtB+1,x
        sta dirtB,x
        lda dirtC+1,x
        sta dirtC,x
        lda dirtD+1,x
        sta dirtD,x
        lda rowThing+1,x
        sta rowThing,x
        inx
        cpx #ROWS-1
        bne .up
        jsr NewRow              ; X = 11
        dec digRow
        bpl .rts
        lda #ROWS-1
        sta digRow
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
