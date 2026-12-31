; Downclimb. Deep Six No. 2.
;
; Milestones M2 and M4, in part: the cave, and a climber who can move
; through it. The cave is made from two hashes of a cell's byte, as
; tools/downclimb_model.py makes it, a screen of four cells at a time. The
; climber walks, jumps a hole, falls, climbs a ladder, hangs a rope at a
; hole and climbs it, and picks up coils. Falling two levels costs a life.
; No shovel, hazards, clock, title or sound yet: M5 and M6.
;
; The rules are in game.inc, ported from the model. Gate 8 runs the two
; side by side.
;
; Built with SWEEP defined (make sweep), it is M1's kernel test instead
; (test.inc): no game, the stick moving the climber anywhere, everything
; made again at random each frame while fire is held, SELECT held keeping
; the picture still.
;
; The status strip, at the bottom as in Piton and Soundings:
;   the game    characters 0-1 the level, 0 to 15; 3 the ropes; 5 the lives
;   the test    characters 0-2 the climber's x, 4-5 the pair his boots are on
;
; Build with `make` in games/02-downclimb.

        processor 6502
        include "vcs.h"
OVERSCAN_TIM    = 34            ; the strip ends overscan's first line at about cycle 40
T48_NO_PREP     = 1             ; the strip's pointers are set under the cave, not by T48Prep
        include "frame.inc"

COL_TEXT        = $0E           ; white
COL_FIG         = $1C           ; yellow: the figure's colour in every cart
COL_ROCK        = $F4           ; walls, ledges and, since it is the ball, the rope
COL_OVER        = $06           ; once a game is over, the colour goes out of the rock
BANDS           = 4             ; levels. The fifth band is the floor's ledge
X_MIN           = 16
X_MAX           = 136
G_MAX           = 96            ; the pair the climber's boots are on, from the top: 0 to 96
KIND_MOVER      = 5             ; a drip, and only a drip: its picture is raised by hazOff

; ---------------------------------------------------------------------
        SEG.U ram
        ORG $80
mark            ds 1            ; $80, fixed for the series
variation       ds 1            ; $81, fixed for the series
swPrev          ds 1            ; switches.inc
        IFCONST SWEEP
frameCnt        ds 1
randLo          ds 1            ; rand.inc
randHi          ds 1
digs            ds 6            ; the strip's six characters
        ELSE
ClearFrom                       ; a new game clears from here to ClearEnd
frameCnt        ds 1
gState          ds 1            ; PLAY 0, WAIT 1, OVER $80
lives           ds 1
ropes           ds 1            ; coils he is carrying
firePrev        ds 1            ; last frame's fire: $80 held
press           ds 1            ; bit 7: fire was pressed this frame
flags           ds 1            ; bit 6: the left difficulty was at A when the game began. Bit 7: he has the shovel.
                                ; Bit 0: SELECT made this wait, so the title card comes second
building        ds 1            ; not 0: the screen is to be made again, on a black frame
top             ds 1            ; the level at the top of the screen: 0, 4, 8 or 12
shaft           ds 1
lvl             ds 1            ; the cell he is in, counted from the top of the screen: 0 to 4
mode            ds 1            ; WALK, FALL, JUMP, ON_LADDER, ON_ROPE
tmr             ds 1            ; frames into a jump, or pairs fallen
jdir            ds 1            ; the way a jump is going: -1, 0, 1
safeCell        ds 1            ; where he last stood: level << 4 | shaft,
safeX           ds 1            ; and his x there
nHung           ds 1            ; ropes hung so far,
hung            ds MAX_HUNG     ; and the cells whose holes they are at: level << 4 | shaft
coils           ds 4            ; a bit a coil taken: coil_bit() in the model
pose            ds 1
clockF          ds 1            ; the clock: frames, then seconds and minutes in BCD
clockS          ds 1
clockM          ds 1
snd0            ds 1            ; channel 0's count: its low four bits are the volume
snd1            ds 1            ; and channel 1's, the ping
batDir          ds 1            ; a bit a level: its bat is flying left
prevDist        ds 1            ; cells to the ping's goal, when it last sounded
pgCnt           ds 1            ; frameCnt's wraps: which page the wait shows
ClearEnd
rot             ds 1            ; frames he has stood on a rotten patch. BuildScreen clears it
holeL           ds 1            ; the ledge byte of a floor with this shaft's hole
        ENDIF
; What the kernel draws from. The test's first screen is copied over these in
; this order.
climbX          ds 1            ; the climber's left edge
climbG          ds 1            ; the pair his boots are on: 21 * level + 20 standing on its floor
        IFCONST SWEEP
pose            ds 1
        ENDIF
ropeX           ds 1
info            ds BANDS+1      ; a band's walls and rope: bits 7 and 6 the left wall, 5 and 4 the right, 1 the rope
ledge           ds BANDS+1      ; a ledge's two patterns: the right half's << 3 | the left's
kind            ds BANDS+1      ; a level's object. The fifth is a ladder down through the floor, or nothing
objX            ds BANDS+1      ; and its left edge
hazOff          ds 1            ; pairs a bat or a drip is above its ledge
pos             ds BANDS+1      ; objX packed for the reposition pair: fine shift << 4 | count
p1lo            ds BANDS+1      ; each level's picture, less hazOff if it moves
band            ds 1            ; the kernel's
mptr            ds 2            ; the climber's mask. Its high byte is set once
hit             ds 1            ; what the climber touched last frame: bit 7 rock, 6 the rope, 5 an object
tmp             ds 1
T48Ptr          ds 12           ; text48.inc. The high bytes are set once and stay
T48Line         ds 1
T48Tmp          ds 1
RamEnd
; While the cave is drawn Text48's bytes are the kernel's:
gptr            = T48Ptr        ; the climber's picture
p1ptr           = T48Ptr+2      ; the level's object's
l1              = T48Ptr+4      ; the ledge: the left half's PF1
l2              = T48Ptr+6      ; and PF2,
r0              = T48Ptr+8      ; the right half's PF0,
r1              = T48Ptr+10     ; PF1
r2              = T48Line       ; and PF2
g0              = T48Tmp        ; the climber's next row
; and while the logic runs their low bytes are its temporaries:
hC              = T48Ptr        ; Hash: the cell
hT              = T48Ptr+2
hF              = T48Ptr+4      ; a cell's first hash
hG              = T48Ptr+6      ; and somewhere to keep it, or the second
lips            = T48Ptr+8      ; BuildScreen: a bit a hung rope in this shaft, for levels top - 4 to top + 3
roped           = T48Ptr+10     ; not 0: a rope hangs through the band being made
bK              = T48Line       ; the ledge being made
prevF           = T48Tmp        ; the floor above it
fK              = band          ; and its own
cB              = hit           ; a cell's byte

; ---------------------------------------------------------------------
        SEG code
        ORG $F000

; The layout. Four blocks must each lie inside one page: Text48's loops, the
; kernel's tables, the font's page with the pictures, and the climber's mask.
; They are packed after the kernel with no more padding than one ALIGN, and
; each is checked. Touch fills the end of the font's page, and the mask
; starts the next.
        include "kernel.inc"    ; $F000: the cave, two and a bit pages

        IF (. / 256) != ((. + 110) / 256)
        ALIGN 256               ; Text48 is 106 bytes: the test build's shorter kernel
        ENDIF                   ; would leave it across a page
        include "text48.inc"    ; Text48's loops
        SAME_PAGE Text48, Text48End-1
; The kernel's tables, in the same page as each other: an indexed read that
; crossed a page would cost the kernel a cycle.
TablePage
KindPic                         ; a kind's picture
        .byte <PicBlank, <PicLadder, <PicCoil, <PicShovel, <(PicBat-BAT_UP), <PicDrip, <PicRotten, <PicBlank
KindCol                         ; and colour
        .byte $00, $28, $FA, $0E, $56, $9A, $F8, $00
PoseLo                          ; the climber's picture, less the 20 that mptr is less
        .byte <(Climber-20), <(ClimberStride-20)
GlyphLo                         ; a character's rows
        .byte <Font, <(Font+5), <(Font+10), <(Font+15), <(Font+20), <(Font+25)
        .byte <(Font+30), <(Font+35), <(Font+40), <(Font+45), <(Font+50), <(Font+55)
PackQ                           ; (x + 22) / 15 and its remainder, for x = 0, 16 ... 144
        .byte 1, 2, 3, 4, 5, 6, 7, 8, 10, 11
PackR
        .byte 7, 8, 9, 10, 11, 12, 13, 14, 0, 1
TablePageEnd
        SAME_PAGE TablePage, TablePageEnd-1
        include "tables.inc"    ; the ledges' patterns, which the kernel reads
        SAME_PAGE LedL1, LedEnd-1

; SetHigh: A in the high bytes of Text48's six pointers. Keeps X, which is
; Page's place in PageData. Here, in the room the font's ALIGN leaves.
        SUBROUTINE
SetHigh
        ldy #10
.high
        sta.w T48Ptr+1,y
        dey
        dey
        bpl .high
        rts
        IFNCONST SWEEP
; Two of the logic's small routines, here in the room the ALIGN leaves.
; Stride: the walking picture, by the frame count. Keeps X.
Stride
        lda frameCnt
        lsr
        lsr
        lsr
        and #1
        sta pose
        rts

; Abs: A = a difference just made by sbc -> its size.
        SUBROUTINE
Abs
        bcs .pos
        eor #$FF
        adc #1
.pos
        rts

        ENDIF

        ALIGN 256
        include "gfx.inc"       ; the font, the objects, the climber, the title's name

; Touch: what the climber touched, from the collision latches: bit 7 rock,
; bit 6 the rope, bit 5 a level's object. Read in the footer's first line,
; before the strip puts the players side by side, and after the title card.
        SUBROUTINE
Touch
        lda CXPPMM
        and #$80
        lsr
        lsr
        sta hit
        lda CXP0FB
        and #$C0
        ora hit
        sta hit
        rts

        IF (. / 256) != ((. + 200) / 256)
        ALIGN 256               ; the mask is 201 bytes
        ENDIF

; The climber's mask: at any height in any band his pointer plus Y is inside
; it. His boots can be on any pair from 0, with only his boots on the screen,
; to 96, with only his hands. Only the pointer's low byte is stepped from
; band to band, so the pointer itself must stay in the page too: with his
; boots on pair 0 it is 104 below the ten in the last band.
MaskPage
        ds 104, 0
MaskOnes
        ds 10, $FF
        ds 87, 0
MaskPageEnd
        SAME_PAGE MaskPage, MaskPageEnd-1
        include "cave.inc"      ; the cave's numbers, from the model: read by the logic alone
        include "pages.inc"     ; the pages' numbers and data

; ---------------------------------------------------------------------
        IFCONST SWEEP
        ds 8, 0                 ; in the test build the wait for line 40 would cross a page
        ENDIF
Reset
        COLD_START
        lda #>Font              ; the high bytes of the six pointers, for good, but
        jsr SetHigh             ; while a page is drawn
        lda #>MaskOnes
        sta mptr+1
        jsr Start

; Each frame: vertical blank makes the picture of the state overscan left,
; and overscan's logic makes the next state.
MainLoop
        FRAME_START
        IFNCONST SWEEP
        lda building
        bne BlankFrame
        jsr Choose              ; A: the cave, the title card or a page
        bne .card
        ENDIF
        jsr KernelSetup
        VBLANK_END              ; line 40, A = 0
        sta CXCLR               ; this frame's collisions start from nothing
        lda pos
        sta HMP1
        and #$0F
        tax
        jmp CaveKernel          ; lines 41 to 231
        IFNCONST SWEEP
.card                           ; no KernelSetup: nothing of the cave is drawn
        pha
        ldx #10                 ; the name in Text48's six pointers
        lda #<(Logo+25)
.name
        sta T48Ptr,x
        sec
        sbc #5
        dex
        dex
        bpl .name
        pla
        tax
        sta CXCLR               ; nothing is drawn yet: the card's collisions start
        VBLANK_END              ; from nothing too. A = 0
        jsr Page                ; or the title card: lines 40 to 230, early in 231
        sta WSYNC               ; line 232
        jsr Touch               ; 35: what the footer reads, so that hit is made on
        ENDIF                   ; every frame. Overscan starts 3 cycles after the strip's
KernelDone
        OVERSCAN_START          ; line 232
        jsr Logic
        OVERSCAN_END
        jmp MainLoop

        IFNCONST SWEEP
; A frame with no picture, while the screen is made again: a new screen, a
; rope hung, a coil taken. Making it takes about 30 lines' time, more than
; vertical blank and overscan have between them. Everything is off after a
; cave, so the frame is black. The timer runs out in line 231.
        SUBROUTINE
BlankFrame
        VBLANK_END              ; line 40
        lda #227
        sta TIM64T
        jsr BuildScreen
.wait
        bit TIMINT
        bpl .wait
        IF ((.wait) / 256) != ((.wait+5) / 256)
            ECHO "the black frame's wait crosses a page"
            ERR
        ENDIF
        sta WSYNC               ; line 232
        ldx #6                  ; overscan's timer is set for a start at about cycle 35,
.late                           ; which is where the strip leaves a frame with a picture
        dex
        bne .late
        jmp KernelDone
        ENDIF

; ---------------------------------------------------------------------
; KernelSetup: in vertical blank. What kernel.inc expects on entry.
        SUBROUTINE
KernelSetup
        lda climbX
        ldx #0
        jsr PosObject           ; a line
        lda ropeX
        clc
        adc #1                  ; the ball is drawn a pixel left of a player
        ldx #4
        jsr PosObject           ; and another
        sta WSYNC
        sta HMOVE
        ldx #BANDS              ; each object's place, packed for the reposition pair:
.pack                           ; fine shift << 4 | count. The pair strobes RESP1 at
        lda objX,x              ; cycle 16 + 5 * count, which puts a player at
        lsr                     ; x = 15 * count - 15, and HMOVE moves it left by the
        lsr                     ; shift, -7 to 7. As in Soundings
        lsr
        lsr
        tay
        lda objX,x
        and #$0F
        clc
        adc PackR,y
        cmp #15
        bcc .rem
        sbc #15
.rem
        sta tmp                 ; the remainder. C is set if a 15 came off
        lda PackQ,y
        adc #0
        sta pos,x               ; the count
        lda #7
        sec
        sbc tmp
        asl
        asl
        asl
        asl
        ora pos,x
        sta pos,x
        ldy kind,x              ; and its picture, lower in the table the higher it
        lda KindPic,y           ; is above its ledge
        cpy #KIND_MOVER
        bne .still
        sbc hazOff
.still
        sta p1lo,x
        dex
        bpl .pack
        sta HMCLR               ; long after HMOVE
        lda #0
        sta band

        lda climbG              ; the climber's two pointers, for band 0
        clc
        adc #<(MaskOnes-20)
        sta mptr
        ldx pose
        lda climbG
        clc
        adc PoseLo,x
        sta gptr
        ldy #20
        lda (gptr),y
        and (mptr),y
        sta g0                  ; his row on the first pair

        lda p1lo
        sta p1ptr
        lda ledge               ; the ceiling's ledge
        and #7
        tay
        lda LedL1,y
        sta l1
        lda LedL2,y
        sta l2
        lda ledge
        lsr
        lsr
        lsr
        tay
        lda LedR0,y
        sta r0
        lda LedR1,y
        sta r1
        lda LedR2,y
        sta r2

        lda info
        sta ENABL               ; the rope, if it comes through the ceiling
        lda #WALL
        sta PF0
        lda #0
        sta PF1
        sta PF2
        sta COLUBK
        lda #CT_REFLECT
        sta CTRLPF
        lda #COL_ROCK
        IFNCONST SWEEP
        bit gState
        bpl .lit
        lda #COL_OVER
.lit
        ENDIF
        sta COLUPF
        lda #COL_FIG
        sta COLUP0
        rts

        IFCONST SWEEP
        include "test.inc"      ; the kernel test's logic
        ELSE
        include "game.inc"      ; the game's
        ENDIF

        include "pos.inc"
        include "switches.inc"
        include "rand.inc"
        IFNCONST SWEEP
TITLE_HERO      = Climber       ; the title card's figure and relic: the climber, and
TITLE_RELIC     = PicShovel     ; the diggers' shovel, white as in the shaft
TITLE_RELIC_COL = $0E
TITLE_COUNT     = frameCnt
        include "title.inc"     ; the series' title card

; Choose: in vertical blank, what this frame shows, in A, with Z from it: 0
; the cave, 1 the title card, or a page's offset in PageData. A game shows
; the cave. The wait goes round four turns of 128 frames, by PhaseShow,
; starting on the first screen if SELECT made the wait. After a game won
; with the shovel, every other turn shows the ending.
        SUBROUTINE
Choose
        lda gState
        beq .rts                ; a game
        bmi .over
        lda frameCnt
        asl                     ; its top bit in C
        lda pgCnt
        rol
        eor flags               ; bit 0: SELECT made the wait; bit 1 is never set
        and #3
        tay
        lda PhaseShow,y
.rts
        rts
.over
        lda mark                ; 0 only if the game was lost
        beq .rts
        lda #0
        bit frameCnt
        bpl .rts
        lda #PAGE_END
        rts
PhaseShow                       ; the wait's four turns
        .byte 1, 0, PAGE_HOW, PAGE_HOW

; Page: the page whose offset in PageData is X, in place of a kernel, or the
; title card when X is 1. Early in line 40 with A = 0, it returns early in
; line 231, as TitleCard does. pages.inc says how PageData is laid out. The
; timer, set here, ends the page. Uses A, X, Y, tmp and Text48's bytes, and
; gives the six pointers back the font's high byte.
PAGE_TIM        = 226           ; 226 * 64 cycles: to about cycle 48 of line 230
        SUBROUTINE
Page
        cpx #1
        bne .page
        jmp TitleCard
.page
        ldy #PAGE_TIM
        sty TIM64T
        lda #>Letters
        jsr SetHigh
        ldy PageData,x          ; the top margin
        jsr Wait                ; keeps X
.line
        dex
        lda PageData,x          ; the line's last glyph, or 0 at the end
        beq .done
        ldy #10
        bne .put
.glyph
        dex
        lda PageData,x
.put
        sta T48Ptr,y
        dey
        dey
        bpl .glyph
        stx tmp                 ; Text48 uses X
        sta WSYNC
        bit $80                 ; 3
        lda #COL_TEXT           ; 5
        jsr Text48              ; 11  twelve lines, and early in the 13th
        ldy #2
        jsr Wait
        ldx tmp                 ; never 0: the page's 0 is below its lines
        bne .line
.done
        lda #>Font
        jsr SetHigh
.wait
        bit TIMINT
        bpl .wait
        sta WSYNC
        rts
        PAGEDATA
        LETTERS
        SAME_PAGE Letters, LettersEnd-1
        ENDIF
CodeEnd

        ECHO "ROM bytes free:", [$FFE0 - CodeEnd]d, "below $FFE0"
        ECHO "RAM bytes used:", [RamEnd - $80]d, "of 128, plus the stack"

        ORG $FFFA
        .word Reset             ; NMI
        .word Reset             ; RESET
        .word Reset             ; IRQ
