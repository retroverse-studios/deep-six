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
stam            ds 1            ; stamina, 0 to 255: 1 a cell dug out
firePrev        ds 1            ; $80: fire was held last frame
flags           ds 1            ; bit 0: his last act was a bite. Bit 1: the worm goes right. Bit 2: he has the pick. Bit 6: the left difficulty was at A when the game began. Bit 7: he broke through
madeLo          ds 1            ; rows made, counting the open ones at the top
madeHi          ds 1
creep           ds 1            ; the creep's fraction of a line
timer           ds 1            ; frames to the digger's next step or bite
deepest         ds 1            ; the deepest row he has stood in, on this screen: signed
scoreLo         ds 1            ; BCD
scoreHi         ds 1
grace           ds 1            ; frames the creep waits after a life, or fire after the end
mpos            ds 4            ; the movers, two falling boulders, the grub and the worm: row << 4 | column, $FF for none
fdist           ds 2            ; the rows each falling boulder has fallen
gtim            ds 1            ; frames to the grub's next step, with bit 7 set facing right
snd0            ds 1            ; channel 0's count: its low four bits are the volume
snd1            ds 1            ; and channel 1's, the rumble
pgCnt           ds 1            ; frameCnt's wraps: which page the wait shows
ClearEnd
saved           ds 4            ; what each mover hid in its row for the picture. No
                                ; mover is out while the game waits, so there the
                                ; first byte is cardLate (game.inc)
pending         ds 1            ; not 0: a new game, in state pending - 1, to be made in vertical blank
        ENDIF
dirtA           ds ROWS         ; the dirt: four bytes a row. See kernel.inc
dirtB           ds ROWS
dirtC           ds ROWS
dirtD           ds ROWS
rowThing        ds ROWS         ; kind << 4 | column
; the kernel's scratch
digPic          ds 1            ; the digger's shape in this frame: standing, or a swing of the shovel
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
        IFNCONST SWEEP          ; the card's relics and words, in the room the
                                ; kernel's page leaves
; The title card's relics, ten rows each, the bottom first, and each one's
; colour. On the title, the shovel Downclimb hands on, as Downclimb draws it.
; At the end, the piton he catches at the bottom, driven through a coil of
; its rope.
TitleRelics
TitleShovel
        .byte $18,$3C,$3C,$3C,$18,$18,$18,$18,$3C,0, $0E
TitlePiton
        .byte %00111100
        .byte %01000010
        .byte %10011001
        .byte %10100101
        .byte %10011001
        .byte %01000010
        .byte %00111100
        .byte %01000000
        .byte %10000000
        .byte %00000000
        .byte $2A
TitleRelicsEnd
        SAME_PAGE TitleRelics, TitleRelicsEnd-1
; The ending's words, THE HOLLOW, where Piton begins: in the series' narrow
; letters (shared/tools/end_words.py).
EndText
        .byte $01,$01,$01,$01,$03
        .byte $2B,$2A,$3B,$2A,$AB
        .byte $82,$02,$03,$02,$82
        .byte $BB,$AA,$AA,$AA,$BA
        .byte $BB,$22,$22,$22,$23
        .byte $A8,$B8,$B8,$A8,$A8
EndTextEnd
        SAME_PAGE EndText, EndTextEnd-1
        ENDIF

        ALIGN 256
T48_LINES       = 1             ; the callers set Text48's height in T48Line
        include "text48.inc"    ; Text48's loops and the font
        include "font.inc"
PickGlyph                       ; the pick in the strip, rows bottom first. Read
        .byte $30,$30,$30,$30,$FC       ; as Text48's glyphs are, in the font's page
; The title, UNDERCUT, as six more glyphs, for the title card. Letters 4
; pixels wide and the T 3, with the U, N and D of Soundings' title. Rows
; bottom first, as the font's. Its pointers are set straight, not by code.
Name
        .byte $03,$04,$04,$04,$04
        .byte $25,$A5,$AD,$B5,$A5
        .byte $CF,$28,$2E,$28,$CF
        .byte $49,$52,$72,$4A,$71
        .byte $CC,$12,$12,$12,$D2
        .byte $40,$40,$40,$40,$E0
NameEnd
        SAME_PAGE Font, NameEnd-1
        IFNCONST SWEEP
PhaseShow                       ; the wait's eight turns of 128 frames: the title and
        .byte 1, 0, 1, 0, 1, 0, 1, 0    ; the shaft in turn
        ENDIF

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
DigUp                           ; a bite's first frames: the shovel raised
        .byte 0, 0
        .byte %01100110         ; 2
        .byte %00100100
        .byte %00100100
        .byte %00011000
        .byte %00011000
        .byte %00111100
        .byte %00011000
        .byte %00100100
        .byte %00100100
        .byte %00011000         ; 11 hands
        .byte %00001000         ; the shaft
        .byte %00000111         ; the blade
        .byte %00000111         ; 14
DigDown                         ; and the rest: the blade in the dirt, until he moves
        .byte 0, 0
        .byte %01100111         ; 2  boots, and the blade
        .byte %00100111
        .byte %00100101
        .byte %00011010
        .byte %00011110         ; his arm to the shaft
        .byte %00111100
        .byte %00011000         ; 8  head
        .byte 0, 0, 0, 0, 0     ; 13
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
PicRock                         ; it cannot be dug without the pick
        .byte 0, 0
        .byte %01111110         ; 2
        .byte %11111111
        .byte %11101111
        .byte %11111011
        .byte %10111111
        .byte %11111111
        .byte %11110111
        .byte %11011111
        .byte %11111101
        .byte %11111111
        .byte %01111110         ; 12
        .byte 0, 0              ; 14
PicPick                         ; the pick, lying in its cavern
        .byte 0, 0
        .byte %00000000         ; 2
        .byte %00010000
        .byte %00010000
        .byte %00010000
        .byte %00010000
        .byte %00010000
        .byte %00010000
        .byte %10010001
        .byte %01111110
        .byte %00111100         ; 11
        .byte 0, 0, 0           ; 14
PicWorm                         ; segments, eating along a row
        .byte 0, 0
        .byte %00000000         ; 2
        .byte %00000000
        .byte %00000000
        .byte %00000000
        .byte %01101101
        .byte %11111111
        .byte %11011011
        .byte %00000000
        .byte 0, 0, 0, 0, 0     ; 14
Diamond                         ; flat on top, so it is not taken for a gem
        .byte 0, 0
        .byte %00000000         ; 2
        .byte %00000000
        .byte %00000000
        .byte %00000000
        .byte %00011000         ; 6
        .byte %00111100
        .byte %01111110
        .byte %11111111
        .byte %11011011
        .byte %01111110         ; 11
        .byte %00000000
        .byte %00000000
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
Hang                            ; 0 and 1 are Grub's last two. Through into the Hollow:
        .byte %00000000         ; 13  he hangs from the rope he caught
        .byte %00000000         ; 14
        .byte %00011000         ; 2  boots together
        .byte %00011000
        .byte %00011000
        .byte %00011000
        .byte %00011000
        .byte %00111100         ; shoulders
        .byte %00011000         ; head
        .byte %00100100         ; arms
        .byte %00100100
        .byte %00011000         ; 11 hands
        .byte %00010000         ; the rope
        .byte %00010000
        .byte %00010000         ; 14
PicPiton                        ; the piton in the side of his hole, and its rope.
        .byte 0, 0              ; Its 14 is Shade's first byte
        .byte %00010000         ; 2
        .byte %00010000
        .byte %00010000
        .byte %00010000
        .byte %00010000
        .byte %00010000
        .byte %00010000
        .byte %00010000
        .byte %00010000
        .byte %00010000         ; 11
        .byte %00011000         ; 12 the eye
        .byte %11110000         ; 13 the spike, driven into the wall
Shade                           ; COLUPF by body line: lighter at the top of a row
        .byte $00
        .byte $F0, $F0, $F2, $F2, $F2, $F4, $F4, $F4, $F4, $F6, $F6, $F6, $F8, $FA

ShapeLo                         ; by kind: 0 nothing, 1 boulder, 2-4 wobbling, 5 gem,
        .byte <(Blank-1), <(Boulder-1), <(Boulder-1), <(Boulder-1)      ; 6 diamond,
        .byte <(Boulder-1), <(Gem-1), <(Diamond-1), <(Boulder-1)        ; 7 falling,
        .byte <(Grub-1), <(Grub-1), <(PicRock-1), <(PicPick-1)                ; 8, 9 grub, 10 rock, 11 pick,
        .byte <(PicWorm-1), <(PicPiton-1), <(Blank-1), <(Blank-1)       ; 12 worm, 13 piton
ThingCol
        .byte $00, $06, $08, $0A, $0C, $46, $AE, $06    ; a ruby gem, a pale diamond. A falling boulder looks like any other
        .byte $C8, $C8, $92, $2C, $5A, $1C, $00, $00    ; a slate rock, a tan pick, a pink worm, a piton his colour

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
        IFCONST SWEEP
        lda #<Digger
        ELSE
        jsr Pose                ; and his colour behind him: a flash when he is hit
        ENDIF
        sta digPic
        ldx digRow
        beq .digger
        lda #<Blank
.digger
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
BarL                            ; no stamina bar in the kernel's test
BarR
        .byte 0
        include "test.inc"      ; the kernel spike's logic
        ELSE
        include "game.inc"      ; the game's
        ENDIF

        include "pos.inc"
        include "switches.inc"
        include "rand.inc"
TITLE_HERO      = Digger+2      ; the figure's ten rows, from the boots
TITLE_RELIC_PTR = gfx0          ; the shovel, or the piton: TitleFrame points it.
                                ; The kernel's, made again before every picture
TITLE_COUNT     = frameCnt
        include "title.inc"     ; the series' title card

CodeEnd

; Nothing may read $FFE0 to $FFF9, where bankswitched cartridges keep their
; switches: gate 1. The Makefile stops the build if CodeEnd is past $FFE0.
        ECHO "ROM bytes free:", [$FFE0 - CodeEnd]d, "below $FFE0"
        ECHO "RAM bytes used:", [RamEnd - $80]d, "of 128, plus the stack"

        ORG $FFFA
        .word Reset             ; NMI
        .word Reset             ; RESET
        .word Reset             ; IRQ
