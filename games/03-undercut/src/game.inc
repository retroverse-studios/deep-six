; game.inc: Undercut's rules, ported from tools/undercut_model.py. Gate 8
; runs the two side by side, a frame at a time, and compares every byte.
;
; The screen's twelve rows are the game's world: four bytes of dirt and a
; thing byte each. A row that scrolls off the top is gone, and a new one is
; made at the bottom from the LFSR. The movers, two falling boulders and
; the grub, live in mpos. Each frame Show puts them in their rows' thing
; bytes for the kernel to draw, and Hide puts back what they covered
; before the logic runs. A mover that shares a row with a resting thing
; shows on odd frames.

PLAY            = 0
WAIT            = 1
OVER            = $80
K_BOULDER       = 1             ; a thing's kind, its byte's high four bits
K_WOBBLE3       = 4             ; 2 to 4: wobbling
K_GEM           = 5
K_DIAMOND       = 6
K_FALLING       = 7
K_GRUB          = 8             ; 8 facing left, 9 right

        include "rules.inc"     ; the model's numbers and the cell tables

; The logic's temporaries, in Text48's bytes: they are free in overscan.
cr              = T48Ptr        ; a cell: its row,
cc              = T48Ptr+1      ; its column,
ck              = T48Ptr+2      ; and the kind of thing in it
t0              = T48Ptr+3
t1              = T48Ptr+4
t2              = T48Ptr+5
t3              = T48Ptr+6
under           = T48Ptr+7      ; MakeRow: the column of the thing above, or $FF
lines           = T48Ptr+8      ; Creep: lines to scroll this frame
dr              = T48Ptr+9      ; Dig: the way the stick points
dc              = T48Ptr+10

; ---------------------------------------------------------------------
Reset
        COLD_START
        ldx #WAIT               ; power-on: the first screen, waiting, is the title
        jsr NewGame

MainLoop
        FRAME_START
        lda pending             ; a new game asked for last frame: its twelve rows
        beq .show               ; are made on a frame with no picture
        jmp BlankFrame
.show
        lda gState              ; the creep, and a new row when it is due: in
        bne .still              ; vertical blank, which has the time for it
        jsr Creep
.still
        jsr Show                ; the movers into their rows, for the picture
        jsr KernelSetup
        jsr Strip
        jsr T48Prep
        VBLANK_END              ; line 40, A = 0
        jmp GridKernel          ; lines 40 to 231
KernelDone
        OVERSCAN_START          ; line 232
        jsr Hide                ; and out again
        jsr Logic
        OVERSCAN_END
        jmp MainLoop

; BlankFrame: a frame with no picture, in which a new game is made: twelve
; rows take longer than vertical blank has. Everything is off after the
; strip, so the frame is black. The timer runs out in line 231.
        SUBROUTINE
BlankFrame
        VBLANK_END              ; line 40
        lda #227
        sta TIM64T
        ldx pending
        dex
        jsr NewGame
        lda gState              ; and this frame's creep, as on any frame
        bne .wait
        jsr Creep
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

; Show: each mover into its row's thing byte, keeping what was there. In a
; row with a resting thing a mover shows on odd frames.
        SUBROUTINE
Show
        ldx #0
.mover
        lda mpos,x
        cmp #$FF
        beq .next
        lsr
        lsr
        lsr
        lsr
        tay
        lda rowThing,y
        sta saved,x
        beq .put
        lda frameCnt
        lsr
        bcc .next
.put
        lda #K_FALLING << 4
        cpx #2
        bne .kind
        lda gtim                ; the grub: 8 facing left, 9 right
        and #$80
        lsr
        lsr
        lsr
        ora #K_GRUB << 4
.kind
        sta t0
        lda mpos,x
        and #$0F
        ora t0
        sta rowThing,y
.next
        inx
        cpx #3
        bne .mover
        rts

; Hide: Show undone, the last mover first.
        SUBROUTINE
Hide
        ldx #2
.mover
        lda mpos,x
        cmp #$FF
        beq .next
        lsr
        lsr
        lsr
        lsr
        tay
        lda saved,x
        sta rowThing,y
.next
        dex
        bpl .mover
        rts

; Strip: the score's four digits, a blank, and the lives, or when the game
; is over the mark.
        SUBROUTINE
Strip
        lda scoreHi
        ldx #0
        jsr T48Bcd
        lda scoreLo
        ldx #4
        jsr T48Bcd
        lda #GLYPH_BLANK
        sta T48Ptr+8
        lda lives
        bit gState
        bpl .lives
        lda mark
.lives
        sta T48Ptr+10
        rts

; NewGame: the first twelve rows, the digger on the ledge, in state X.
        SUBROUTINE
NewGame
        lda #0
        sta pending
        sta mark
        ldy #ClearEnd-ClearFrom-1
.clear
        sta ClearFrom,y
        dey
        bpl .clear
        stx gState
        lda #$80
        sta firePrev            ; fire has to be let go before it counts
        lda variation
        clc
        adc #LIVES
        sta lives
        lda SWCHB
        and #$40
        sta flags
        lda #<SEED
        sta randLo
        lda #>SEED
        sta randHi
        lda #$FF
        sta mpos
        sta mpos+1
        sta mpos+2
        lda #START_OPEN-1
        sta digRow
        sta deepest
        lda #8
        sta digCol
        ldx #0
.row
        jsr MakeRow
        inx
        cpx #ROWS
        bne .row
        rts

; MakeRow: row X, the next row of the shaft. Keeps X. The model's make_row().
        SUBROUTINE
MakeRow
        lda #0
        sta rowThing,x
        lda madeLo              ; n: the rows made before this one
        sta t0
        lda madeHi
        sta t1
        inc madeLo
        bne .counted
        inc madeHi
.counted
        lda t0                  ; open above the dirt and past it
        cmp #<END_ROW
        lda t1
        sbc #>END_ROW
        bcs .open
        lda t1
        bne .dirt
        lda t0
        cmp #START_OPEN
        bcc .open
.dirt
        lda #$FF
        bne .fill
.open
        lda #0
.fill
        sta dirtA,x
        sta dirtB,x
        sta dirtC,x
        sta dirtD,x
        bne .made
        rts
.made
        stx cr
        ldy #$FF                ; the column of the thing above, which nothing
        txa                     ; may be made under
        beq .noAbove
        lda rowThing-1,x
        beq .noAbove
        and #$0F
        tay
.noAbove
        sty under
        lda t0                  ; the depth band, n / 128
        asl
        lda t1
        rol
        sta t2
        jsr Rand16              ; a pocket?
        cmp #POCKET_SHARE
        bcs .noPocket
        ldy #2                  ; 2 to 4 wide
        lsr
        lsr
        bcc .w1
        iny
.w1
        lsr
        bcc .w2
        iny
.w2
        sty t3
        lda #16
        sec
        sbc t3
        sta dc                  ; the last place it can start
        lda randHi
        and #$0F
        cmp dc
        bcc .start
        lda dc
.start
        sta cc
        lda under               ; not if it is under the thing above
        cmp cc
        bcc .pocket
        lda cc
        clc
        adc t3
        sta dc
        lda under
        cmp dc
        bcc .noPocket
.pocket
        jsr ClearCell
        inc cc
        dec t3
        bne .pocket
.noPocket
        jsr Rand16              ; a thing?
        ldy t2
        cmp BoulderShare,y
        bcc .boulder
        cmp ThingShare,y
        bcs .rts
        lda #K_GEM << 4
        .byte $2C               ; bit abs: steps over the lda
.boulder
        lda #K_BOULDER << 4
        sta t3
        lda t0                  ; none in the last row, over the Hollow
        cmp #<(END_ROW-1)
        bne .thing
        lda t1
        cmp #>(END_ROW-1)
        beq .rts
.thing
        lda randHi
        and #$0F
        cmp under
        bne .column
        eor #8
.column
        sta cc
        ora t3
        sta rowThing,x
        jmp ClearCell           ; a thing sits in an open cell
.rts
        rts

; Cell: A = a column, cr = a row -> X = the cell's byte, from dirtA, Y = the column.
        SUBROUTINE
Cell
        tay
        lda ColOff,y
        clc
        adc cr
        tax
        rts

; ClearCell: the cell at cr, cc, dug out. Ends with X = cr.
ClearCell
        lda cc
        jsr Cell
        lda Both,y
        eor #$FF
        and dirtA,x
        sta dirtA,x
        ldx cr
        rts

; ThingAt: A = the kind of thing resting in the cell at cr, cc, or 0. Also in ck.
        SUBROUTINE
ThingAt
        ldx cr
        lda rowThing,x
        beq .kind
        eor cc
        and #$0F
        bne .none
        lda rowThing,x
        lsr
        lsr
        lsr
        lsr
        .byte $2C               ; bit abs: steps over the lda
.none
        lda #0
.kind
        sta ck
        cmp #0                  ; Z for the caller: the bit abs above set it from memory
        rts

; FallerAt: C set if a falling boulder is in the cell at cr, cc. A = the
; cell as row << 4 | column.
        SUBROUTINE
FallerAt
        lda cr
        asl
        asl
        asl
        asl
        ora cc
        cmp mpos
        beq .yes                ; C is set
        cmp mpos+1
        beq .yes
        clc
.yes
        rts

; Dirt: Z clear if the cell at cr, cc has dirt in it. X and Y as Cell leaves them.
Dirt
        lda cc
        jsr Cell
        lda dirtA,x
        and Both,y
        rts

; OpenCell: C set if the cell at cr, cc has no dirt, thing or falling boulder.
        SUBROUTINE
OpenCell
        jsr Dirt
        bne .no
        jsr ThingAt
        bne .no
        jsr FallerAt
        bcs .no
        sec
        rts
.no
        clc
        rts

; Supported: C set if dirt, a thing or a falling boulder is under the cell at
; cr, cc. The bottom row's floor is out of sight and taken as there. Dirt,
; the usual answer, is looked at first and quickly: the row under is the
; next byte in the same column's block.
        SUBROUTINE
Supported
        lda cr
        cmp #ROWS-1
        beq .rts                ; C is set
        ldy cc
        lda ColOff,y
        adc cr                  ; C is clear
        tax
        lda dirtA+1,x
        and Both,y
        beq .look
        sec
        rts
.look
        inc cr
        jsr OpenCell
        dec cr
        lda #0                  ; C = not open
        rol
        eor #1
        lsr
.rts
        rts

; AddScore: A, in BCD, to the score, which stops at 9999.
        SUBROUTINE
AddScore
        sed
        clc
        adc scoreLo
        sta scoreLo
        lda scoreHi
        adc #0
        sta scoreHi
        cld
        bcc .rts
        lda #$99
        sta scoreLo
        sta scoreHi
.rts
        rts

; DigCell: A = the digger's cell as row << 4 | column.
DigCell
        lda digRow
        asl
        asl
        asl
        asl
        ora digCol
        rts

; ---------------------------------------------------------------------
; Logic: one frame. The model's step().
        SUBROUTINE
Logic
        jsr ReadSwitches        ; RESET or SELECT, newly pressed: a new game
        beq .noSwitch
        ldx #PLAY               ; RESET starts one
        and #%10
        beq .new
        inc variation           ; SELECT: the next game number, and it waits
        lda variation
        and #3
        sta variation
        ldx #WAIT
.new
        inx                     ; made in the next vertical blank
        stx pending
        rts
.noSwitch
        inc frameCnt
        lda INPT4               ; pressed = fire and not firePrev, in bit 7
        eor #$80
        and #$80
        tax
        lda firePrev
        eor #$80
        stx firePrev
        and firePrev
        sta t0
        lda gState
        beq .play
        lda grace               ; no game on: fire starts one, at once from the
        beq .waited             ; title and after the end once it has waited
        dec grace
.waited
        bit t0
        bpl .rts
        lda gState
        cmp #WAIT
        beq .start
        lda grace
        bne .rts
.start
        ldx #PLAY
        beq .new
.play
        jsr Dig
        lda gState
        bne .rts
        jsr Boulders
        lda gState
        bne .rts
        jmp Crawl
.rts
        rts

; Creep: the view moves up a fraction of a line a frame, faster with depth,
; or two lines a frame while the digger is low. After 14 lines the rows move up.
        SUBROUTINE
Creep
        lda grace
        beq .go
        dec grace
        rts
.go
        lda digRow
        cmp #CATCH_UP+1
        bcc .slow
        lda #2
        bne .lines
.slow
        lda madeLo              ; the depth band: rows made / 128
        asl
        lda madeHi
        rol
        tay
        lda CreepTab,y
        bit flags
        bvc .rate
        clc
        adc #CREEP_A
.rate
        clc
        adc creep
        sta creep
        lda #0
        rol                     ; the carry: a line
        beq .rts
.lines
        sta lines
.line
        inc scroll
        lda scroll
        cmp #SCROLL_LINES
        bne .next
        lda #0
        sta scroll
        jsr Shift
        lda gState
        bne .rts
.next
        dec lines
        bne .line
.rts
        rts

; Shift: every row up a slot, a new one at the bottom. The digger and the
; movers go up with their rows, and the roof takes one that goes above row 0.
        SUBROUTINE
Shift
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
        jsr MakeRow             ; X = 11
        dec digRow
        dec deepest
        ldx #2
.mover
        lda mpos,x
        cmp #$FF
        beq .next
        sec
        sbc #$10
        bcs .keep
        lda #$FF                ; off the top: gone
.keep
        sta mpos,x
.next
        dex
        bpl .mover
        lda digRow
        bpl .rts
        lda #0                  ; the roof has him: back in the top row, his cell open
        sta digRow
        sta cr
        lda digCol
        sta cc
        jsr ClearCell
        jsr ThingAt
        beq .die
        lda #0
        sta rowThing
.die
        jmp Die
.rts
        rts

; Die: a life lost. What took it goes: the grub, or the boulder, by the
; caller. The creep waits.
        SUBROUTINE
Die
        dec lives
        lda #GRACE
        sta grace
        lda #$FF
        sta mpos+2
        lda lives
        bne .rts
                                ; into End
; End: the game is over, and its mark: one each for 100, 250 and 500, and
; one for breaking through.
End
        lda #OVER
        sta gState
        lda #END_WAIT
        sta grace
        ldx #0
        lda scoreHi
        beq .mark
        inx                     ; 100
        lda scoreLo
        cmp #$50
        lda scoreHi
        sbc #$02
        bcc .mark
        inx                     ; 250
        lda scoreHi
        cmp #$05
        bcc .mark
        inx                     ; 500
.mark
        bit flags
        bpl .noBreak
        inx
.noBreak
        stx mark
.rts
        rts

; ---- the digger --------------------------------------------------------------
; Dig: while the stick is held, every 6 frames a step, or every 10 a bite.
        SUBROUTINE
Dig
        lda SWCHA               ; right, left, down, up: bits 7 to 4, 0 = held
        and #$F0
        cmp #$F0
        bne .held
        lda #0
        sta timer
        rts
.held
        lda timer
        beq .act
        dec timer
.rts
        rts
.act
        ldx #1
        lda SWCHA
        and #$20
        beq .vertical           ; down
        ldx #$FF
        lda SWCHA
        and #$10
        beq .vertical           ; up
        ldx #0
        ldy #1
        lda SWCHA
        bpl .across             ; right
        ldy #$FF
        asl
        bmi .rts                ; not left either
.across
        stx dr
        sty dc
        jmp .target
.vertical
        stx dr
        lda #0
        sta dc
.target
        lda digRow
        clc
        adc dr
        sta cr
        cmp #ROWS
        bcs .rts                ; above row 0 or below row 11
        lda digCol
        clc
        adc dc
        sta cc
        cmp #16
        bcs .rts                ; the walls
        jsr ThingAt
        sec
        sbc #K_BOULDER
        cmp #K_WOBBLE3
        bcc .rts                ; a boulder: in version 1 it cannot be pushed
        jsr FallerAt
        bcs .rts
        jsr Dirt
        beq .move
        lda dc                  ; a bite: the half nearer him, or the left
        bmi .right              ; going up or down
        lda LeftBit,y
        bne .half
.right
        lda RightBit,y
.half
        and dirtA,x
        bne .bite
        lda Both,y              ; that half is gone: the other
.bite
        eor #$FF
        and dirtA,x
        sta dirtA,x
        lda #STEP_DIG-1
        sta timer
        rts
.move
        lda cr
        sta digRow
        lda cc
        sta digCol
        lda #STEP_MOVE-1
        sta timer
        lda ck                  ; a gem or a diamond: taken
        cmp #K_GEM
        bcc .deeper
        ldx cr
        ldy #0
        sty rowThing,x
        ldy #SCORE_GEM
        cmp #K_GEM
        beq .add
        ldy #SCORE_DIAMOND
.add
        tya
        jsr AddScore
.deeper
        lda deepest             ; a row deeper than he has been: a point
        bmi .point
        cmp cr
        bcs .grub
.point
        lda cr
        sta deepest
        lda #1
        jsr AddScore
.grub
        jsr DigCell
        cmp mpos+2
        bne .through
        jmp Die
.through
        lda cr                  ; made - 12 + row >= END_ROW: through into the Hollow
        clc
        adc madeLo
        tax
        lda madeHi
        adc #0
        cpx #<(END_ROW+ROWS)
        sbc #>(END_ROW+ROWS)
        bcc .done
        lda flags
        ora #$80
        sta flags
        jmp End
.done
        rts

; ---- boulders ------------------------------------------------------------------
; Boulders: every 8 frames. The falling ones move or land, then the resting
; ones, from the bottom up, wobble when nothing holds them and then fall.
        SUBROUTINE
Boulders
        lda frameCnt
        and #BOULDER_EVERY
        beq .go
        rts
.go
        ldx #0
.faller
        lda mpos,x
        cmp #$FF
        beq .nextFaller
        stx t1
        lsr
        lsr
        lsr
        lsr
        sta t0                  ; its row
        clc
        adc #1
        sta cr                  ; and the cell under it
        lda mpos,x
        and #$0F
        sta cc
        lda cr
        cmp #ROWS
        bcs .land
        jsr OpenCell
        bcc .land
        ldx t1                  ; down a cell
        lda mpos,x
        clc
        adc #$10
        sta mpos,x
        inc fdist,x
        jsr DigCell
        cmp mpos,x
        bne .notDigger
        lda #$FF                ; onto the digger
        sta mpos,x
        jsr Die
        lda gState
        beq .restore
        rts
.notDigger
        lda mpos,x
        cmp mpos+2
        bne .restore
        lda #$FF                ; onto the grub
        sta mpos+2
        lda #SCORE_GRUB
        jsr AddScore
        jmp .restore
.land
        ldx t1
        lda #$FF
        sta mpos,x
        ldy t0
        lda rowThing,y
        bne .restore            ; a row with a thing already: it shatters
        lda #K_BOULDER << 4
        ldy fdist,x
        cpy #DIAMOND_FALL
        bcc .landed
        lda #K_DIAMOND << 4     ; a long fall: a diamond
.landed
        ora cc
        ldy t0
        sta rowThing,y
.restore
        ldx t1
.nextFaller
        inx
        cpx #2
        bne .faller

        lda frameCnt
        and #WOBBLE_EVERY
        sta t2                  ; 0: a wobble frame
        ldx #ROWS-1
.resting
        stx t3
        lda rowThing,x
        lsr
        lsr
        lsr
        lsr
        beq .nextRow
        cmp #K_WOBBLE3+1
        bcs .nextRow
        sta t0                  ; its kind
        stx cr
        lda rowThing,x
        and #$0F
        sta cc
        jsr Supported
        ldx t3
        bcc .unheld
        lda cc
        ora #K_BOULDER << 4
        sta rowThing,x
        bne .nextRow
.unheld
        lda t2
        bne .nextRow
        lda t0
        cmp #K_WOBBLE3
        bcs .fall
        lda rowThing,x          ; a stage more
        clc
        adc #$10
        sta rowThing,x
        bne .nextRow
.fall
        ldy #0                  ; it falls, if one of the two places is free
        lda mpos
        cmp #$FF
        beq .free
        iny
        lda mpos+1
        cmp #$FF
        bne .nextRow
.free
        lda #0
        sta rowThing,x
        sta fdist,y
        txa
        asl
        asl
        asl
        asl
        ora cc
        sta mpos,y
.nextRow
        ldx t3
        dex
        bpl .resting
.rts
        rts

; ---- the grub ------------------------------------------------------------------
; Crawl: the grub. When there is none, one comes out of the first open cell in the top
; row every 256 frames, on frame 4 of them, which is not the boulders'. It steps every 32 frames toward the digger, up or
; down first, through open cells only.
        SUBROUTINE
Crawl
        lda mpos+2
        cmp #$FF
        bne .live
        lda frameCnt
        cmp #GRUB_FRAME
        bne .rts
        lda #0
        sta cr
        tay
.find
        ldx ColOff,y            ; row 0: no dirt in the cell?
        lda dirtA,x
        and Both,y
        bne .nextCol
        sty cc
        jsr OpenCell
        bcc .nextCol0
        jsr DigCell
        cmp cc                  ; row 0: the cell's byte is its column
        bne .spawn
.nextCol0
        ldy cc
.nextCol
        iny
        cpy #16
        bne .find
.rts
        rts
.spawn
        lda cc
        sta mpos+2
        lda #GRUB_STEP
        sta gtim
        rts
.live
        dec gtim
        lda gtim
        and #$7F
        bne .rts
        lda gtim
        and #$80
        ora #GRUB_STEP
        sta gtim
        lda mpos+2
        and #$0F
        sta t1                  ; its column
        lda mpos+2
        lsr
        lsr
        lsr
        lsr
        sta t0                  ; and row
        cmp digRow
        beq .across
        bcc .down
        sbc #1
        .byte $2C               ; bit abs: steps over the adc
.down
        adc #1
        sta cr
        lda t1
        sta cc
        jsr GrubTo
        bcs .rts
.across
        lda t1
        cmp digCol
        beq .rts
        bcc .right
        sbc #1
        .byte $2C               ; bit abs: steps over the adc
.right
        adc #1
        sta cc
        lda t0
        sta cr
                                ; into GrubTo
; GrubTo: the grub steps to cr, cc if it is open or the digger is there.
; C set if it did.
GrubTo
        lda cr
        asl
        asl
        asl
        asl
        ora cc
        sta t2
        jsr DigCell
        cmp t2
        beq .go
        lda cr
        cmp #ROWS
        bcs .no
        lda cc
        cmp #16
        bcs .no
        jsr OpenCell
        bcc .no
.go
        lda cc                  ; it faces the way it went across
        cmp t1
        beq .same
        lda gtim
        and #$7F
        bcc .facing
        ora #$80
.facing
        sta gtim
.same
        lda t2
        sta mpos+2
        jsr DigCell
        cmp t2
        bne .moved
        jsr Die
.moved
        sec
        rts
.no
        clc
        rts
