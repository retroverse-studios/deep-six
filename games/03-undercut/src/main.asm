; Undercut. Deep Six No. 3.
;
; Dig down through dirt that keeps every hole you make. A boulder stays up
; only while something is under it. Built with SWEEP, the same kernel runs
; the spike's test logic (test.inc) for tools/grid_sweep.py; without it,
; the game (game.inc), whose rules are tools/undercut_model.py's.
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
randLo          ds 1            ; rand.inc
randHi          ds 1
        IFCONST SWEEP
frameCnt        ds 1
scroll          ds 1            ; body lines of row 0 scrolled away, 0 to 13
digRow          ds 1            ; the digger's cell
digCol          ds 1
        ELSE
ClearFrom                       ; a new game clears from here to ClearEnd
frameCnt        ds 1
scroll          ds 1            ; body lines of row 0 scrolled away, 0 to 13
digRow          ds 1            ; the digger's cell
digCol          ds 1
gState          ds 1            ; PLAY 0, WAIT 1, OVER $80
lives           ds 1
firePrev        ds 1            ; $80: fire was held last frame
flags           ds 1            ; bit 6: the left difficulty was at A when the game began. Bit 7: he broke through
madeLo          ds 1            ; rows made, counting the open ones at the top
madeHi          ds 1
creep           ds 1            ; the creep's fraction of a line
timer           ds 1            ; frames to the digger's next step or bite
deepest         ds 1            ; the deepest row he has stood in, on this screen: signed
scoreLo         ds 1            ; BCD
scoreHi         ds 1
grace           ds 1            ; frames the creep waits after a life, or fire after the end
mpos            ds 3            ; the movers, two falling boulders and the grub: row << 4 | column, $FF for none
fdist           ds 2            ; the rows each falling boulder has fallen
gtim            ds 1            ; frames to the grub's next step, with bit 7 set facing right
ClearEnd
saved           ds 3            ; what each mover hid in its row for the picture
pending         ds 1            ; not 0: a new game, in state pending - 1, to be made in vertical blank
        ENDIF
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
Digger                          ; Y = 0 is never read. The series' figure, as in Piton and Downclimb
        .byte 0, 0
        .byte %01100110         ; 2  boots
        .byte %00100100         ; legs
        .byte %00100100
        .byte %00011000         ; body
        .byte %00011000
        .byte %00111100         ; shoulders
        .byte %00011000         ; head
        .byte %00100100         ; arms
        .byte %00100100
        .byte %00011000         ; 11 hands
        .byte %00000000
        .byte %00000000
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
        .byte $00, $06, $08, $0A, $0C, $9A, $7E, $06    ; a falling boulder looks like any other
        .byte $C8, $C8, $00, $00, $00, $00, $00, $00

        include "tables.inc"    ; PosTab
GfxPageEnd
        IF (GfxPage / 256) != ((GfxPageEnd - 1) / 256)
            ECHO "the kernel's tables do not fit their page"
            ERR
        ENDIF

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

        IFCONST SWEEP
        include "test.inc"      ; the kernel spike's logic
        ELSE
        include "game.inc"      ; the game's
        ENDIF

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
