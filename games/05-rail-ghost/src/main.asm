; Rail Ghost. Deep Six No. 5.
;
; Milestone M1: the lane kernel and its test. No game. Three lanes, each
; with its rail and one object, the cart at any height, the ghost in its
; lane on every other frame, and each lane in its own light, all from RAM.
;
; The test (test.inc): up and down move the cart a pair at a time, left and
; right turn the lantern down and up, fire ducks, and the objects scroll left
; a pixel a frame. SELECT held keeps everything still. RESET brings back the
; first screen. Built with SWEEP defined (make sweep), fire instead makes
; everything again at random every frame it is held, for tools/lane_sweep.py.
;
; The status strip, at the bottom as in the other four games: the pair the
; cart's wheels are on, the lantern's level, and the ghost's lane.
;
; Build with `make` in games/05-rail-ghost.

        processor 6502
        include "vcs.h"
OVERSCAN_TIM    = 34            ; the strip ends overscan's first line at about cycle 40
T48_NO_PREP     = 1             ; the strip's pointers are set under the lanes, not by T48Prep
        include "frame.inc"

COL_TEXT        = $0E           ; white
COL_FIG         = $1C           ; yellow: the figure's colour in every cart
COL_ROCK        = $06           ; the rock between the lanes, in the Hollow's grey
COL_RAIL        = $8E
COL_SLEEPER     = $F4
LANES           = 3
CART_X          = 32            ; the cart's left edge, and the ghost's. It never changes
G_MAX           = 92            ; the pair the cart's wheels are on: 0 is lane 0's
                                ; reposition pair, 83 the last pair of lane 2
RIDE            = 21            ; the wheels on the rail: pair 6 of a lane, 21 below its top

; ---------------------------------------------------------------------
        SEG.U ram
        ORG $80
mark            ds 1            ; $80, fixed for the series
variation       ds 1            ; $81, fixed for the series
swPrev          ds 1            ; switches.inc
frameCnt        ds 1            ; bit 0 set: a ghost frame
randLo          ds 1            ; rand.inc
randHi          ds 1
light           ds 1            ; the test's lantern, 0 to 4
cartG           ds 1            ; the pair the cart's wheels are on, 0 to G_MAX
pose            ds 1            ; 0 riding, 1 ducking
ghostLane       ds 1            ; 0 to 2, or 3 for none
rockCol         ds 1            ; the rock's colour, before the masks
objX            ds LANES        ; each lane's object: its left edge, 0 to 159
laneK           ds LANES        ; its kind << 3 | NUSIZ1
mask            ds LANES        ; each lane's light
pos             ds LANES        ; objX packed for the reposition pair: fine shift << 4 | count
gLo             ds LANES        ; the cart's picture pointer in each lane
cLo             ds LANES        ; and its colour pointer
p1ptr           ds 2            ; the lane's object. Its high byte is set once
hit             ds 1            ; what the cart touched last frame: bit 7 the playfield, 6 an object
digs            ds 6            ; the strip's six characters
tmp             ds 1
T48Ptr          ds 12           ; text48.inc. The high bytes are set once and stay
T48Line         ds 1
T48Tmp          ds 1
RamEnd
; While the lanes are drawn Text48's bytes are the kernel's. The cart's
; pictures share the font's page, so two pointers keep their high bytes.
gptr            = T48Ptr        ; the cart's row
cptr            = T48Ptr+2      ; and its colour
g0              = T48Ptr+4      ; the row for line B
c0              = T48Ptr+6
lane            = T48Ptr+8      ; 0 to 2
lmask           = T48Ptr+10     ; this lane's mask

; ---------------------------------------------------------------------
        SEG code
        ORG $F000

        include "gfx.inc"       ; $F000: the font, the cart and its colours
; The rows' tables, in the font's page too: an indexed read that crossed a
; page would cost the kernel a cycle.
RowPF                           ; the playfield's byte on pair Y
        .byte $FF, $FF, $FF, $FF        ; 0 to 3: rock
        .byte $AA                       ; 4: the sleepers
        .byte $FF                       ; 5: the rail
        ds 17, 0                        ; 6 to 22: the tunnel
        .byte $FF, $FF, $FF, $FF        ; 23 to 26: rock
RowCol                          ; its colour, or 0 for the rock's
        .byte 0, 0, 0, 0, COL_SLEEPER, COL_RAIL
        ds 21, 0
RowEnd
        SAME_PAGE Font, RowEnd-1

        ALIGN 256
        include "kernel.inc"    ; the lanes and the footer
KindPic                         ; a kind's picture
        .byte <ObjBlank, <ObjGap, <ObjBeam, <ObjJunctionUp
        .byte <ObjJunctionDown, <ObjLantern, <ObjGem, <ObjBarricade
KindCol                         ; and its colour: $xE, so that every mask has its own step
        .byte $00, $00, $3E, COL_RAIL, COL_RAIL, $1E, $CE, $4E
KindEnd
        SAME_PAGE LaneKernel, KindEnd-1

        ALIGN 256
        include "objects.inc"   ; the lane objects' pictures, in one page
GlyphLo                         ; a character's rows
        .byte <Font, <(Font+5), <(Font+10), <(Font+15), <(Font+20), <(Font+25)
        .byte <(Font+30), <(Font+35), <(Font+40), <(Font+45), <(Font+50), <(Font+55)
PoseLo                          ; the cart's picture and colours, less the 27 the
        .byte <(CartRide-27), <(CartDuck-27)    ; pointer can be below them
PoseColLo
        .byte <(ColRide-27), <(ColDuck-27)
LaneTop                         ; the pair a lane starts on: 28 * lane
        .byte 0, 28, 56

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
        lda #>ObjPics
        sta p1ptr+1
        jsr Start

; Each frame: vertical blank makes the picture of the state overscan left,
; and overscan's logic makes the next state.
MainLoop
        FRAME_START
        jsr KernelSetup
        VBLANK_END              ; line 40, A = 0
        sta CXCLR               ; this frame's collisions start from nothing
        ldy #4
.top
        sta WSYNC               ; lines 40 to 44: rock
        dey
        bpl .top
        lda pos                 ; line 45
        and #$0F
        tax
        jmp LaneKernel          ; lines 46 to 231
KernelDone
        OVERSCAN_START          ; line 232
        jsr Logic
        OVERSCAN_END
        jmp MainLoop

; ---------------------------------------------------------------------
; KernelSetup: in vertical blank. What kernel.inc expects on entry.
        SUBROUTINE
KernelSetup
        lda #CART_X
        ldx #0
        jsr PosObject           ; a line
        sta WSYNC
        sta HMOVE
        ldx #LANES-1
.lane
        lda objX,x              ; the object's place, packed for the reposition pair.
        cmp #14                 ; RESP1 at cycle 13 + 5 * count, counts 3 to 12,
        bcs .far                ; puts a player at x = 15 * count - 24, and HMOVE
        cmp #5                  ; then moves it by the remainder less 7:
        bcs .near               ; count = (x + 31) / 15. That reaches x 14 to 164.
        adc #160                ; x 0 to 4 are 160 to 164. For x 5 to 13, count 2
        bcc .far                ; strobes RESP1 at cycle 23, inside the HMOVE
.near                           ; blank, and the player is drawn 5 later than the
        sbc #5                  ; sum says, measured in two emulators. C was set
.far
        clc
        adc #31                 ; x + 31 is 16q + r, which is 15q + (q + r)
        tay
        and #$0F
        sta tmp
        tya
        lsr
        lsr
        lsr
        lsr
        tay                     ; q
        clc
        adc tmp                 ; q + r, at most 26
        cmp #15
        bcc .rem
        sbc #15
        iny
.rem
        cpy #13                 ; count 13 is past the line, for x 164 alone:
        bcc .count              ; count 12 and the remainder 15
        dey
        lda #15
.count
        sta tmp                 ; the remainder, 0 to 15
        lda #7                  ; HMP1 moves left by 7 less it, -8 to 7
        sec
        sbc tmp
        asl
        asl
        asl
        asl
        sta tmp
        tya                     ; the count, 2 to 12
        ora tmp
        sta pos,x

        lda cartG               ; the cart's pointers. It shows in this lane if
        sec                     ; cartG - 28 * lane is 0 to 36, its wheels from
        sbc LaneTop,x           ; the reposition pair down to 9 pairs under the lane
        cmp #37
        bcs .noCart
        sta tmp
        ldy pose
        adc PoseLo,y            ; C is clear, and stays clear: all in one page
        sta gLo,x
        lda tmp
        adc PoseColLo,y
        sta cLo,x
        jmp .next
.noCart
        lda frameCnt            ; a ghost frame, and the ghost in this lane
        lsr
        bcc .blank
        cpx ghostLane
        bne .blank
        lda #<(CartRide+RIDE-27)  ; the cart at the riding height, in pale blue
        sta gLo,x
        lda #<(ColGhost+RIDE-27)
        sta cLo,x
        jmp .next
.blank
        lda #<Blank
        sta gLo,x
        sta cLo,x
.next
        dex
        bpl .lane
        sta HMCLR               ; long after HMOVE

        lda gLo                 ; lane 0's, for the kernel's entry
        sta gptr
        lda cLo
        sta cptr
        lda mask
        sta lmask
        lda pos
        sta HMP1
        lda #0
        sta lane
        sta COLUBK
        sta PF0
        sta REFP0
        sta REFP1
        lda #CT_REFLECT
        sta CTRLPF
        lda #5                  ; the cart twice as wide
        sta NUSIZ0
        lda #$FF                ; rock above the lanes, in lane 0's light
        sta PF1
        sta PF2
        lda rockCol
        and lmask
        sta COLUPF
        rts

        include "pos.inc"
        include "switches.inc"
        include "rand.inc"
        include "text48.inc"    ; its loops check their own pages
        include "test.inc"      ; the test's logic, last: M2 replaces it with the game's
CodeEnd

        ECHO "ROM bytes free:", [$FFE0 - CodeEnd]d, "below $FFE0"
        ECHO "RAM bytes used:", [RamEnd - $80]d, "of 128, plus the stack"
        ECHO "Lane kernel:", [FooterEnd - LaneKernel]d, "bytes; its tables", [KindEnd - FooterEnd + RowEnd - RowPF]d, "and the cart's", [GfxPageEnd - FontEnd]d, "and the objects'", [ObjPicsEnd - ObjPics]d

        ORG $FFFA
        .word Reset             ; NMI
        .word Reset             ; RESET
        .word Reset             ; IRQ
