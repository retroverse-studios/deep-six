; Downclimb. Deep Six No. 2.
;
; Milestone M1: the cave kernel and its test. No game. A room of five ledges
; and four levels, each level with one object, a rope, and the climber, all
; from RAM. The stick moves the climber anywhere. Fire makes everything
; again at random every frame it is held. SELECT held keeps the picture
; still. RESET brings back the first room.
;
; The status strip, at the bottom as in Piton and Soundings: the climber's x,
; a blank, and the pair his boots are on, 9 to 87.
;
; Build with `make` in games/02-downclimb.

        processor 6502
        include "vcs.h"
OVERSCAN_TIM    = 34            ; the strip ends overscan's first line at about cycle 40
        include "frame.inc"

COL_TEXT        = $0E           ; white
COL_FIG         = $1C           ; yellow: the figure's colour in every cart
COL_ROCK        = $F4           ; walls, ledges and, since it is the ball, the rope
BANDS           = 4             ; levels. The fifth band is the floor's ledge
X_MIN           = 16
X_MAX           = 136
G_MIN           = 9             ; the pair the climber's boots are on, from the top
G_MAX           = 87
KIND_MOVER      = 4             ; kinds from here up are raised by hazOff

; ---------------------------------------------------------------------
        SEG.U ram
        ORG $80
mark            ds 1            ; $80, fixed for the series
variation       ds 1            ; $81, fixed for the series
swPrev          ds 1            ; switches.inc
frameCnt        ds 1
randLo          ds 1            ; rand.inc
randHi          ds 1
climbX          ds 1            ; the climber's left edge
climbG          ds 1            ; the pair his boots are on: 21 * level + 20 standing on its ledge
pose            ds 1
ropeX           ds 1
info            ds BANDS+1      ; a band's walls and rope: bits 7 and 6 the left wall, 5 and 4 the right, 1 the rope
ledge           ds BANDS+1      ; a ledge's two patterns: the right half's << 3 | the left's
kind            ds BANDS+1      ; a level's object. The fifth is never set: the floor's ledge has none
objX            ds BANDS        ; and its left edge
hazOff          ds 1            ; pairs a bat or a drip is above its ledge
pos             ds BANDS+1      ; objX packed for the reposition pair: fine shift << 4 | count
p1lo            ds BANDS+1      ; each level's picture, less hazOff if it moves
band            ds 1            ; the kernel's
mptr            ds 2            ; the climber's mask. Its high byte is set once
hit             ds 1            ; what the climber touched last frame: bit 7 rock, 6 the rope, 5 an object
digs            ds 6            ; the strip's six characters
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

; ---------------------------------------------------------------------
        SEG code
        ORG $F000

        include "kernel.inc"    ; $F000: the cave

        ALIGN 256
        include "text48.inc"    ; Text48's loops
; The kernel's tables, in the same page as each other: an indexed read that
; crossed a page would cost the kernel a cycle.
TablePage
        include "tables.inc"    ; the ledges' patterns
KindPic                         ; a kind's picture
        .byte <PicBlank, <PicLadder, <PicCoil, <PicShovel, <PicBat, <PicDrip, <PicBlank, <PicBlank
KindCol                         ; and colour
        .byte $00, $28, $FA, $0E, $56, $9A, $00, $00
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

        ALIGN 256
        include "gfx.inc"       ; the font, the objects, the climber

        ALIGN 256
; The climber's mask: at any height in any band his pointer plus Y is inside
; it: 87 blank pairs, his ten, 78 more. Only the pointer's low byte is
; stepped from band to band, so the pointer itself must stay in the page
; too: with the climber at the top it is 95 below the ten in the last band,
; and 8 more blanks at the front keep it in.
MaskPage
        ds 95, 0
MaskOnes
        ds 10, $FF
        ds 78, 0
MaskPageEnd
        SAME_PAGE MaskPage, MaskPageEnd-1

; ---------------------------------------------------------------------
Reset
        COLD_START
        lda #>Font              ; the high bytes of the six pointers, for good
        ldx #10
.high
        sta T48Ptr+1,x
        dex
        dex
        bpl .high
        lda #>MaskOnes
        sta mptr+1
        jsr Start

; Each frame: vertical blank makes the picture of the state overscan left,
; and overscan's logic makes the next state.
MainLoop
        FRAME_START
        jsr KernelSetup
        VBLANK_END              ; line 40, A = 0
        sta CXCLR               ; this frame's collisions start from nothing
        lda pos
        sta HMP1
        and #$0F
        tax
        jmp CaveKernel          ; lines 41 to 231
KernelDone
        OVERSCAN_START          ; line 232
        jsr Logic
        OVERSCAN_END
        jmp MainLoop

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
        ldx #BANDS-1            ; each object's place, packed for the reposition pair:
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
        bcc .still
        sbc hazOff
.still
        sta p1lo,x
        dex
        bpl .pack
        sta HMCLR               ; long after HMOVE
        lda #0
        sta pos+BANDS           ; the floor's ledge has no object: a count that ends
        sta band                ; the wait at once, and a blank picture
        lda #<PicBlank
        sta p1lo+BANDS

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
        sta COLUPF
        lda #COL_FIG
        sta COLUP0
        rts

; ---------------------------------------------------------------------
; The test's logic. M2 replaces it with the game's.

; Start: at power-on.
        SUBROUTINE
Start
        lda #$5D                ; any seed but zero
        sta randLo
                                ; and into Scene
; Scene: the first room. A hole in the ceiling with a rope down through it to
; the first ledge; a ladder, a bat, a coil and the shovel, one a level; a
; doorway on the right of the bottom level; the climber on the second ledge.
Scene
        ldx #SceneEnd-SceneData-1
.copy
        lda SceneData,x
        sta climbX,x
        dex
        bpl .copy
        jmp Digits
SceneData
        .byte 60, 41, 0         ; climbX, climbG, pose
        .byte 78                ; ropeX
        .byte $F2, $F0, $F0, $C0, $00           ; info: a rope in band 0, a doorway right of level 3
        .byte %011010, %010000, %000011, %100110, %000000  ; ledge: the ceiling's hole is in the middle
        .byte 1, 4, 2, 3, 0     ; kind: ladder, bat, coil, shovel
        .byte 112, 60, 100, 28  ; objX
        .byte 9                 ; hazOff
SceneEnd

; Logic: overscan.
        SUBROUTINE
Logic
        inc frameCnt
        jsr ReadSwitches
        lsr                     ; C = RESET pressed
        bcs Scene
        bit INPT4
        bmi .play
        jsr Random              ; fire: everything at random, every frame
        jmp Digits
.play
        lda SWCHB
        and #%10
        beq .rts                ; SELECT held: nothing moves, for the picture gate
        jsr Stick
        jmp Digits
.rts
        rts

; Stick: the climber goes where it points.
        SUBROUTINE
Stick
        lda SWCHA
        asl                     ; right
        bcs .notR
        ldx climbX
        cpx #X_MAX
        bcs .notR
        inc climbX
.notR
        asl                     ; left
        bcs .notL
        ldx climbX
        cpx #X_MIN+1
        bcc .notL
        dec climbX
.notL
        asl                     ; down
        bcs .notD
        ldx climbG
        cpx #G_MAX
        bcs .notD
        inc climbG
.notD
        asl                     ; up
        bcs .notU
        ldx climbG
        cpx #G_MIN+1
        bcc .notU
        dec climbG
.notU
        lda frameCnt            ; and he strides
        lsr
        lsr
        lsr
        and #1
        sta pose
        rts

; Random: everything the kernel draws from, at random.
        SUBROUTINE
Random
        jsr .x
        sta climbX
        jsr Rand16              ; 9 to 87
        and #$7F
        cmp #79
        bcc .g
        sbc #64
.g
        clc
        adc #G_MIN
        sta climbG
        jsr Rand16
        and #1
        sta pose
        jsr Rand16              ; 16 to 143
        and #$7F
        clc
        adc #16
        sta ropeX
        jsr Rand16
        and #$0F
        sta hazOff
        ldx #BANDS
.band
        jsr Rand16              ; walls and rope: a doorway one time in four a side
        and #3
        tay
        lda .walls,y
        sta tmp
        jsr Rand16
        and #3
        tay
        lda .walls,y
        lsr
        lsr
        ora tmp
        sta tmp
        jsr Rand16
        and #2
        ora tmp
        sta info,x
        jsr Rand16
        and #$3F
        sta ledge,x
        cpx #BANDS
        beq .next               ; the floor's ledge has no object
        jsr Rand16
        and #7
        cmp #6
        bcc .kind
        lda #0
.kind
        sta kind,x
        stx tmp
        jsr .x
        ldx tmp
        sta objX,x
.next
        dex
        bpl .band
        rts
.walls
        .byte $C0, $C0, $C0, $00
.x                              ; 16 to 136
        jsr Rand16
        and #$7F
        cmp #121
        bcc .xOk
        sbc #64
.xOk
        clc
        adc #X_MIN
        rts

; Digits: the strip's characters: the climber's x, a blank, his pair.
        SUBROUTINE
Digits
        lda #GLYPH_BLANK
        sta digs+3
        lda climbX
        ldy #0
.hundreds
        cmp #100
        bcc .rest
        sbc #100
        iny
        bne .hundreds
.rest
        sty digs
        ldx #1
        jsr .two
        lda climbG
        ldx #4
.two                            ; A, under 100, as two digits at digs + X
        ldy #0
.tens
        cmp #10
        bcc .ones
        sbc #10
        iny
        bne .tens
.ones
        sty digs,x
        sta digs+1,x
        rts

        include "pos.inc"
        include "switches.inc"
        include "rand.inc"
CodeEnd

        ECHO "ROM bytes free:", [$FFE0 - CodeEnd]d, "below $FFE0"
        ECHO "RAM bytes used:", [RamEnd - $80]d, "of 128, plus the stack"

        ORG $FFFA
        .word Reset             ; NMI
        .word Reset             ; RESET
        .word Reset             ; IRQ
