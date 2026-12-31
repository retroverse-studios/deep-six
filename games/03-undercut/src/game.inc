; game.inc: Undercut's rules, ported from tools/undercut_model.py. Gate 8
; runs the two side by side, a frame at a time, and compares every byte.
;
; The screen's twelve rows are the game's world: four bytes of dirt and a
; thing byte each. A row that scrolls off the top is gone, and a new one is
; made at the bottom from the LFSR. The movers, two falling boulders and
; the grub and the worm, live in mpos. Each frame Show puts them in their rows' thing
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
K_ROCK          = 10
K_PICK          = 11
K_WORM          = 12
K_PITON         = 13            ; the one he catches as he breaks through
COL_BAR         = $C6           ; the stamina bar: green,
COL_TIRED       = $46           ; and red while he is tired
COL_FLASH       = $44           ; red, behind him for a moment when he is hit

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
cost            = T48Tmp        ; Tire: what he loses. T48Tmp is free outside the strip; T48Line
                                ; is not, since Page sets Text48's height in it
cardLate        = saved         ; $80 after a game made on a black frame, 0 from power-on:
                                ; see TitleFrame. No mover is out while the game waits,
                                ; so saved's first byte is free then

; ---------------------------------------------------------------------
Reset
        COLD_START
        lda #9                  ; Text48's height for the first strip
        sta T48Line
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
        lda flags               ; the pick, once he has it, beside the score
        and #F_PICK
        beq .noPick
        lda #<PickGlyph
        sta T48Ptr+8
        lda #>PickGlyph
        sta T48Ptr+9
.noPick
        jsr Choose              ; X: 0 the shaft, 1 the title card, or a page
        dex
        beq TitleFrame
        bpl PageFrame
.shaft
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
        lda #$80                ; from SELECT, the waiting screen shows before the card
        sta cardLate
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
Late
        sta WSYNC               ; line 232
        ldx #6                  ; overscan's timer is set for a start at about cycle 35,
.late                           ; which is where the strip leaves a frame with a picture
        dex
        bne .late
        jmp KernelDone          ; 34

; TitleFrame: the series' title card in place of the shaft. While the game
; waits, the card and the waiting screen take turns every 128 frames by the
; frame count's top bit, the card first from power-on and the waiting
; screen first after SELECT. Vertical blank has run as for the shaft, so
; Show, Pose and KernelSetup leave RAM as they do on any frame, and the
; kernel changes none that the rules read. Only the strip's pointers
; differ: T48Prep has set their high bytes to the font's page, and the
; name is in it.
TitleFrame
        ldx #10
        lda #<(Name+25)
.name
        sta T48Ptr,x
        sec
        sbc #5
        dex
        dex
        bpl .name
        VBLANK_END              ; line 40, A = 0
        jsr TitleCard           ; lines 40 to 230, and early in 231
        jmp Late                ; overscan from cycle 34 of line 232, 2 after the strip's

; PageFrame: a page in place of the shaft, as the title card is. X is one
; less than its offset in PageData.
PageFrame
        inx
        VBLANK_END              ; line 40, A = 0
        jsr Page                ; lines 40 to 230, and early in 231
        jmp Late

; Choose: in vertical blank, what this frame shows, in X: 0 the shaft, 1
; the title card, or a page's offset in PageData. A game shows the shaft.
; The wait goes round eight turns of 128 frames, by PhaseShow, a turn
; later after SELECT. After a game that broke through, every other turn
; shows the ending.
        SUBROUTINE
Choose
        ldx #0
        lda gState
        beq .rts                ; a game
        bmi .over
        lda frameCnt
        eor cardLate            ; $80 after SELECT
        asl                     ; its top bit in C
        lda pgCnt
        rol
        and #7
        tay
        ldx PhaseShow,y
.rts
        rts
.over
        bit flags               ; bit 7: he broke through
        bpl .rts
        bit frameCnt
        bpl .rts
        ldx #PAGE_END
        rts

; Page: the page whose offset in PageData is X, in place of a kernel. Early
; in line 40 with A = 0, it returns early in line 231, as TitleCard does.
; pages.inc says how PageData is laid out. The timer, set here, ends the
; page. Uses A, X, Y, topY (the kernel's, not drawn this frame), the
; strip's pointers, which T48Prep makes again each frame, and Text48's bytes.
PAGE_TIM        = 226           ; 226 * 64 cycles: to about cycle 48 of line 230
QR_QUIET        = 8             ; light lines above and below the code
QR_LIGHT        = $0E
        SUBROUTINE
Page
        sta PF0                 ; no walls: KernelSetup has set them for the shaft
        ldy #PAGE_TIM
        sty TIM64T
        lda #>Glyphs            ; every glyph is in the one page
        ldy #10
.hi
        sta.w T48Ptr+1,y
        dey
        dey
        bpl .hi
        ldy PageData,x          ; the top margin
        jsr Wait                ; keeps X
.line
        dex
        lda PageData,x          ; the line's height, or 0 at the end
        beq .done
        sta T48Line
        ldy #10
.glyph
        dex
        lda PageData,x          ; its glyphs, the last first
        sta.w T48Ptr,y
        dey
        dey
        bpl .glyph
        stx topY                ; Text48 uses X
        lda T48Line
        cmp #9
        bne .code
        sta WSYNC
        bit $80                 ; 3
        lda #COL_TEXT           ; 5
        jsr Text48              ; 11  twelve lines, and early in the 13th
        ldy #2
        jsr Wait
        beq .next
.code
        sta WSYNC               ; the code: dark squares on light, light all
        lda #QR_LIGHT           ; across, with light lines above and below
        sta COLUBK
        ldy #QR_QUIET
        jsr Wait
        sta WSYNC
        bit $80                 ; 3
        lda #0                  ; 5
        jsr Text48              ; 11  52 lines, and early in the 53rd
        ldy #QR_QUIET
        jsr Wait
        sty COLUBK              ; Y is 0: black again, in the blanking
.next
        ldx topY                ; never 0: the page's 0 is below its lines
        bne .line
.done
        bit TIMINT
        bpl .done
        sta WSYNC
        rts
        PAGEDATA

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
        bcc .kind
        lda #K_WORM << 4
        cpx #3
        beq .kind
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
        cpx #4
        bne .mover
        rts

; Hide: Show undone, the last mover first.
        SUBROUTINE
Hide
        ldx #3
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

; Strip: the score's four digits, a blank or the pick, and a blank, or
; when the game is over the mark. The stamina bar is drawn by the footer.
        SUBROUTINE
Strip
        lda scoreHi
        ldx #0
        jsr T48Bcd
        lda scoreLo
        ldx #4
        jsr T48Bcd
        lda #GLYPH_BLANK        ; the pick goes here, after T48Prep
        sta T48Ptr+8
        bit gState
        bpl .play
        lda mark
.play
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
        lda #STAM_START
        sta stam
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
        sta mpos+3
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
        lda t0                  ; a cavern: rows 60 to 62 of every 64, from the second 64
        and #63
        cmp #CAVE_FROM
        bcc .notCave
        cmp #CAVE_FROM+3
        bcs .notCave
        lda t0
        and #$C0
        ora t1
        beq .notCave
        jsr Rand16              ; the pocket's number, not used
        lda #0                  ; open,
        sta dirtA,x
        sta dirtB,x
        sta dirtC,x
        sta dirtD,x
        lda under               ; but for a pillar under the thing above
        bmi .noPocket
        jsr Cell
        lda Both,y
        ora dirtA,x
        sta dirtA,x
        ldx cr
        jmp .noPocket
.notCave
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
        bcc .gem
        cmp RockShare,y
        bcs .none
        lda #K_ROCK << 4
        bne .kind
.gem
        lda #K_GEM << 4
        bne .kind
.none
        lda #0
        beq .kind
.boulder
        lda #K_BOULDER << 4
.kind
        sta t3
        lda t0                  ; the pick, in its row
        cmp #<PICK_ROW
        bne .notPick
        lda t1
        cmp #>PICK_ROW
        bne .notPick
        lda #K_PICK << 4
        sta t3
.notPick
        lda t3
        beq .rts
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
        ldy snd0                ; the driver: each channel's count runs down, and
        beq .q0                 ; its low four bits are the volume
        dey
        sty snd0
.q0
        sty AUDV0
        ldy snd1
        beq .q1
        dey
        sty snd1
.q1
        sty AUDV1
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
        bne .noWrap
        inc pgCnt               ; which page the wait shows
.noWrap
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
        jsr Crawl
        lda gState
        bne .rts
        jmp Worm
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
        lda #RUMBLE             ; the rumble: a knock each time the rows move up,
        sta AUDC1               ; so it keeps the creep's time
        sta AUDF1
        lda #RUMBLE_N
        sta snd1
        dec digRow
        dec deepest
        ldx #3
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
        beq .hurt
        lda #0
        sta rowThing
.hurt
        lda #HURT_ROOF
        jmp Hurt
.rts
        rts

; Hurt: he is hit, and loses A of his stamina. The creep waits and the grub
; goes. What else hit him goes too, by the caller.
        SUBROUTINE
Hurt
        tay
        lda #SND_LOST
        jsr SndL                ; keeps Y
        lda #GRACE
        sta grace
        lda #$FF
        sta mpos+2
        tya
                                ; into Tire
; Tire: A of his stamina gone. At 0 the game is over.
Tire
        sta cost
        lda stam
        sec
        sbc cost
        bcs .left
        lda #0
.left
        sta stam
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
        stx mark
        lda #SND_OUT            ; through into the Hollow
        jmp SndL
.noBreak
        stx mark
        lda #SND_LOST           ; worn out
        jmp SndL
.rts
        rts

; Rest: A more stamina, up to 255.
Rest
        clc
        adc stam
        bcc .rest
        lda #255
.rest
        sta stam
        rts

; Crushed: a grub or a worm under a falling boulder.
Crushed
        lda #SCORE_GRUB
        jsr AddScore
        lda #CRUSH_STAM
        jsr Rest
        lda #SND_GRUB
        jmp Snd

; Bite: a bite taken, which costs A. Its time depends on the pick and on
; how tired he is.
        SUBROUTINE
Bite
        tay
        lda flags
        and #F_PICK
        beq .shovel
        lda #STEP_PICK-1
        bne .tired
.shovel
        lda #STEP_DIG-1
.tired
        ldx stam
        cpx #TIRED
        bcs .fresh
        adc #TIRED_EXTRA        ; C is clear
.fresh
        sta timer
        lda flags               ; he swings the shovel
        ora #F_DUG
        sta flags
        lda #SND_BITE
        ldx #BITE_N
        jsr SndX                ; keeps Y
        tya
        beq .rts
        jmp Tire
.rts
        rts

; Snd: channel 0 plays A, whose low four bits are the tone and low five the
; pitch, as one fading note. SndL: twice over. SndX: for X frames. Keeps Y.
SndL
        ldx #LONG
        bne SndX
Snd
        ldx #15
SndX
        sta AUDC0
        sta AUDF0
        stx snd0
        rts

; Pose: A = the digger's shape for this frame, and the colour behind the
; shaft. While the creep waits after he is hit he blinks, and for its first
; frames the shaft flashes red behind him. After a bite he swings the shovel.
        SUBROUTINE
Pose
        ldx #0
        lda gState
        bne .stand
        lda grace
        beq .act
        and #4
        beq .act
        lda grace
        cmp #GRACE-16
        bcc .hide
        ldx #COL_FLASH
.hide
        lda #<Blank
        bne .set
.act
        lda flags
        lsr                     ; C = F_DUG
        bcc .stand
        lda timer
        cmp #STEP_MOVE
        lda #<DigUp             ; the shovel raised, for a bite's first frames
        bcs .set
        lda #<DigDown           ; and then in the dirt
        bne .set
.stand
        lda #<Digger
        bit flags
        bpl .set
        lda #<Hang              ; through into the Hollow: on the rope
.set
        stx COLUBK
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
        bcs .notBoulder
        jmp Push                ; a boulder: with fire, pushed
.notBoulder
        jsr FallerAt
        bcs .rts
        lda ck                  ; a rock: with the pick, gone in one bite
        cmp #K_ROCK
        bne .notRock
        lda flags
        and #F_PICK
        beq .rts
        ldx cr
        lda #0
        sta rowThing,x
        lda #2
        jmp Bite
.notRock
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
        and Both,y              ; a cell dug out costs 1
        beq .out
        lda #0
        jmp Bite
.out
        lda #1
        jmp Bite
.move
        lda flags
        and #~F_DUG & $FF
        sta flags
        lda cr
        sta digRow
        lda cc
        sta digCol
        lda #STEP_MOVE-1
        sta timer
        lda ck                  ; a gem, a diamond or the pick: taken
        beq .deeper
        ldx cr
        ldy #0
        sty rowThing,x
        cmp #K_PICK
        bne .gem
        lda flags
        ora #F_PICK
        sta flags
        lda #SND_OUT
        jsr SndL
        jmp .deeper
.gem
        ldy #SCORE_GEM          ; a gem: one note. A diamond: two
        ldx #15
        cmp #K_GEM
        beq .add
        ldy #SCORE_DIAMOND
        ldx #LONG
.add
        lda #SND_GEM
        jsr SndX
        tya
        jsr AddScore
        lda #DIAMOND_STAM       ; and stamina: a gem 24, and 8 more a game number
        ldx ck
        cpx #K_GEM
        bne .rest
        lda variation
        asl
        asl
        asl
        adc #GEM_STAM           ; C is clear
.rest
        jsr Rest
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
        bne .worm
        lda #HURT_GRUB
        jmp Hurt
.worm
        cmp mpos+3
        bne .through
        lda #$FF
        sta mpos+3
        lda #HURT_WORM
        jmp Hurt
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
        lda digCol              ; the piton, in the side of the hole he came
        ora #K_PITON << 4       ; down: row 0 is never the one he came from
        ldx digRow
        sta rowThing-1,x
        jmp End
.done
        rts

; Push: the stick points left or right at a boulder in cr, cc. With fire
; held, it moves a cell along its row if the cell beyond has no dirt, no
; falling boulder and no grub, and he steps where it was.
        SUBROUTINE
Push
        lda dc
        beq .no                 ; up or down: no
        bit firePrev
        bpl .no                 ; fire is not held
        clc
        adc cc
        cmp #16
        bcs .no                 ; the wall
        ldy cc
        sty t1                  ; where it is
        sta cc                  ; and the cell beyond
        jsr FallerAt
        bcs .no
        cmp mpos+2
        beq .no
        jsr Dirt
        bne .no
        lda cc
        ora #K_BOULDER << 4
        ldx cr
        sta rowThing,x
        lda t1
        sta digCol
        lda #STEP_MOVE-1
        sta timer
        lda flags
        and #~F_DUG & $FF
        sta flags
        lda #SND_PUSH
        ldx #PUSH_N
        jmp SndX
.no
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
        lda #HURT_BOULDER
        jsr Hurt
        lda gState
        beq .restore
        rts
.notDigger
        lda mpos,x
        ldy #2
        cmp mpos+2
        beq .crush              ; onto the grub
        iny
        cmp mpos+3
        bne .restore            ; or the worm
.crush
        lda #$FF
        sta mpos,y
        jsr Crushed
        jmp .restore
.land
        jsr Land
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
        lda rowThing,x          ; a stage more, and a rattle: the warning
        clc
        adc #$10
        sta rowThing,x
        lda #SND_WOBBLE
        ldx #WOBBLE_N
        jsr SndX
        jmp .nextRow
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

; Land: falling boulder t1 lands in row t0, column cc. In a row with a
; thing already it shatters. After a fall of three rows or more it is a diamond.
        SUBROUTINE
Land
        ldx t1
        lda #$FF
        sta mpos,x
        ldy t0
        lda rowThing,y
        beq .lands
        lda #SND_SHATTER
        jmp Snd
.lands
        lda fdist,x
        cmp #DIAMOND_FALL
        bcs .diamond
        lda #K_BOULDER << 4
        ora cc
        sta rowThing,y
        lda #SND_LAND
        jmp Snd
.diamond
        lda #K_DIAMOND << 4
        ora cc
        sta rowThing,y
        lda #SND_DIAMOND
        jmp SndL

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
        lda #HURT_GRUB
        jsr Hurt
.moved
        sec
        rts
.no
        clc
        rts

; ---- the worm ------------------------------------------------------------------
; Worm: one comes out of a wall two rows below him on frame WORM_FRAME, if
; there is none: the left wall when the rows made are even. Every 16 frames
; it eats the next cell along its row, until a thing is in the way or it
; reaches the other wall, and then it goes back into the dirt.
        SUBROUTINE
Worm
        lda mpos+3
        cmp #$FF
        bne .live
        lda frameCnt
        cmp #WORM_FRAME
        bne .rts
        lda digRow
        clc
        adc #2
        cmp #ROWS
        bcs .rts
        sta cr
        lda madeLo
        lsr                     ; C: odd, from the right
        lda flags
        and #~F_WORM_R & $FF
        ldx #15
        bcs .side
        ora #F_WORM_R
        ldx #0
.side
        sta t0                  ; the flags it will have
        stx cc
        jsr ThingAt
        bne .rts
        jsr FallerAt
        bcs .rts                ; A = the cell
        sta mpos+3
        lda t0
        sta flags
        jmp ClearCell
.rts
        rts
.live
        lda frameCnt
        and #15
        cmp #WORM_PHASE
        bne .rts
        lda mpos+3
        lsr
        lsr
        lsr
        lsr
        sta cr
        lda mpos+3
        and #$0F
        tax
        inx
        lda flags
        and #F_WORM_R
        bne .on
        dex
        dex
.on
        cpx #16
        bcs .gone               ; a wall: -1 is 255
        stx cc
        jsr ThingAt
        bne .gone
        jsr FallerAt
        bcs .gone               ; A = the cell
        sta mpos+3
        jsr ClearCell
        jsr DigCell
        cmp mpos+3
        bne .rts
        lda #HURT_WORM          ; into him
        ldx #$FF
        stx mpos+3
        jmp Hurt
.gone
        lda #$FF
        sta mpos+3
        rts
