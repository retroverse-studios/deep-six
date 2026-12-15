; kernel.inc: Cloudbase's Band kernel, lines 40 to 231. It scrolls both
; ways because vertical blank makes every band afresh each frame.
;
; A two-line kernel. The sky is 90 pairs, lines 42 to 221. Y counts them,
; 90 at the top down to 1. A band is 12 pairs; pairsLeft counts the pairs
; left in it after this one, 11 to 0, so pair p of a band has
; pairsLeft 11 - p.
;
;   line A   HMOVE; the wing's colour, the sky's colour, the wing's row,
;            which also shows the thing's row (VDELP1); the wing's next
;            colour; then this pair's event
;   line B   HMOVE; the band's playfield and CTRLPF; the wing's and the
;            thing's rows for the next pair, the thing's straight into
;            GRP1's delayed copy; count; jump to the next pair's line A
;
; Each pair's event has its own line A, in one page, and line B jumps
; through `ev` to the right one, from NextLo by pairsLeft:
;
;   pair 0    the band's playfield: the next band's, read on pairs 9 and
;             10, becomes this band's
;   pair 1    the thing's fine shift into HMP1, and its count
;   pair 2    the reposition pair: RESP1 on line A, the move on line B
;   pair 3    the thing's pointer, colour and copies
;   pair 9    the next band's PF0 and PF1
;   pair 10   its PF2 and CTRLPF, and its colour straight into COLUPF
;   pair 11   its sky colour, which the next line A shows
;
; The thing's rows are pairs 4 to 11. A band's playfield shows from line B
; of its pair 0: line A of pair 0 still shows the band above's. Its sky
; colour shows from line A of pair 0.
;
; HMOVE is strobed at cycle 3 of every line, so the left edge has an even
; black bar 8 pixels wide. The HM registers are all clear except HMP1
; between pair 1's event and the reposition pair's line B.
;
; Landing cycles are in the comments. tools/timing.py holds gate 5 to them.

; BAR_LINES base: X lines of a bar, from its five bytes at base. The
; playfield is in repeat mode and its two halves differ, so each line writes
; the left half's PF1 and PF2, then the right half's PF0, PF1 and PF2 as
; the beam reaches them, then clears PF0 for the next line's left edge.
; Soundings' gauge. No HMOVE: the strip is black either side.
        MAC BAR_LINES
.bar
        sta WSYNC
        lda {1}
        sta PF1                 ; 6   left PF1: by 27
        lda {1}+1
        sta PF2                 ; 12  left PF2: by 37
        lda {1}+2
        nop
        nop
        nop
        nop                     ; 23
        bit {1}                 ; 26
        sta PF0                 ; 29  right PF0: 29 to 48
        lda {1}+3               ; 32
        nop                     ; 34
        bit {1}                 ; 37
        sta PF1                 ; 40  right PF1: 40 to 53
        lda {1}+4               ; 43
        nop                     ; 45
        bit {1}                 ; 48
        sta PF2                 ; 51  right PF2: 51 to 64
        lda #0                  ; 53
        sta PF0                 ; 56  cleared after 54, before the next line
        dex                     ; 58
        bne .bar                ; 61, or 62 across a page: the WSYNC comes first anyway
        ENDM

; LINE_A: the part every line A shares. Ends at cycle 29.
        MAC LINE_A
        sta WSYNC
        sta HMOVE               ; 3
        lda c0
        sta COLUP0              ; 9
        lda bg
        sta COLUBK              ; 15
        lda g0
        sta GRP0                ; 21  and the thing's row, from GRP1's delayed copy
        lda (c0p),y             ; 26  the next pair's colour: c0p is a pair ahead
        sta c0                  ; 29
        ENDM

        SUBROUTINE
PairsA
; pairs 4 to 8: nothing more
PlainA
        LINE_A
        jmp LineB               ; 32

; pair 0: the band's playfield, read on pairs 9 and 10 of the band above.
; Its colour went to COLUPF on pair 10: see tables1.inc
CopyA
        LINE_A
        lda npf0
        sta pf0                 ; 35
        lda npf1
        sta pf1                 ; 41
        lda npf2
        sta pf2                 ; 47
        lda nctrl
        sta ctrl                ; 53
        jmp LineB               ; 56

; pair 1: the thing's fine shift, 24 cycles and more after HMOVE, and its count
ArmA
        LINE_A
        ldx bandIdx             ; 32
        lda sPos,x              ; 36
        sta HMP1                ; 39
        and #$0F                ; 41
        sta cnt                 ; 44
        jmp LineB               ; 47

; pair 9: the next band's PF0 and PF1
Next1A
        LINE_A
        ldx bandIdx             ; 32
        lda sPf+1,x             ; 36
        tax                     ; 38
        lda PatPF0,x            ; 42
        sta npf0                ; 45
        lda PatPF1,x            ; 49
        sta npf1                ; 52
        jmp LineB               ; 55

; pair 10: its PF2, CTRLPF and colour
Next2A
        LINE_A
        ldx bandIdx             ; 32
        lda sPf+1,x             ; 36
        tax                     ; 38
        lda PatPF2,x            ; 42
        sta npf2                ; 45
        lda PatCtl,x            ; 49
        sta nctrl               ; 52
        lda PatCol,x            ; 56
        eor bump                ; 59  the rock flashes while it pushes the wing off
        sta COLUPF              ; 62  two pairs early: no band shows its
        jmp LineB               ; 65  playfield in a colour that is not the next's

; pair 11: the next band's sky, which the next line A shows
BgA
        LINE_A
        ldx bandIdx             ; 32
        lda sBg+1,x             ; 36
        sta bg                  ; 39
        jmp LineB               ; 42

; pair 3: the thing's pointer, so that its first row shows on pair 4:
; g1p = shape + 8 - Y. Its colour and copies: it is blank here.
ThingA
        LINE_A
        sty tmp                 ; 32
        ldx bandIdx             ; 35
        lda sKind,x             ; 39
        tax                     ; 41
        lda KShape,x            ; 45
        sec                     ; 47
        sbc tmp                 ; 50
        sta g1p                 ; 53
        lda KCol,x              ; 57
        sta COLUP1              ; 60
        lda KNus,x              ; 64
        sta NUSIZ1              ; 67
        jmp LineB               ; 70

; pair 2: the reposition pair. Line A strobes RESP1; its HMOVE moves the
; old place, and the thing is blank. A comes in holding the wing's row.
ReposA
        lda g0                  ; 72
        sta WSYNC               ; 75
        sta HMOVE               ; 3
        sta GRP0                ; 6
        ldx cnt                 ; 9
.wait
        dex
        bpl .wait               ; 5 cycles a turn, less 1
.waitEnd
        IF (.wait / 256) != (.waitEnd / 256)
            ECHO "the reposition's wait crosses a page"
            ERR
        ENDIF
        sta RESP1               ; 16 + 5 * count, counts 2 to 11: 26 to 71
        sta WSYNC
        sta HMOVE               ; 3   and this one moves it into place
        lda c0
        sta COLUP0              ; 9   line A kept the pair above's colour
        lda (c0p),y             ; 14
        sta c0                  ; 17
        dey                     ; 19
        beq .end                ; 21
        lda (p0p),y             ; 26
        sta g0                  ; 29
        sta HMCLR               ; 32  24 cycles and more after HMOVE
        lda #0                  ; 34
        sta GRP1                ; 37  pair 3's thing row: blank
        dec pairsLeft           ; 42
        jmp ThingA              ; 45
.end
        jmp Footer
PairsAEnd
        IF (PlainA/256 != PairsA/256) || (CopyA/256 != PairsA/256) || (ArmA/256 != PairsA/256) || (ThingA/256 != PairsA/256) || (Next1A/256 != PairsA/256) || (Next2A/256 != PairsA/256) || (BgA/256 != PairsA/256)
            ECHO "a line A starts outside the page that ev points at"
            ERR
        ENDIF

NextLo                          ; the line A for each pair, by pairsLeft 0 to 11
        .byte <BgA, <Next2A, <Next1A, <PlainA, <PlainA, <PlainA
        .byte <PlainA, <PlainA, <ThingA, <ReposA, <ArmA, <CopyA

; ---- line B ----------------------------------------------------------
        SUBROUTINE
LineB
        sta WSYNC
        sta HMOVE               ; 3
        lda pf0
        sta PF0                 ; 9   by 25
        lda pf1
        sta PF1                 ; 15  by 28
        lda pf2
        sta PF2                 ; 21  by 33
        lda ctrl
        sta CTRLPF              ; 27  before the right half
        dey                     ; 29
        beq .end                ; 31
        lda (p0p),y             ; 36
        sta g0                  ; 39
        lda (g1p),y             ; 44
        sta GRP1                ; 47  into the delayed copy: shown from the next line A
        dec pairsLeft           ; 52
        bmi .newBand            ; 54
        ldx pairsLeft           ; 57
        lda NextLo,x            ; 61
        sta ev                  ; 64
        jmp (ev)                ; 69, and the line A's WSYNC by 72
.newBand                        ; 55
        lda #11
        sta pairsLeft           ; 60
        inc bandIdx             ; 65
        jmp CopyA               ; 68, and WSYNC by 71
.end
        jmp Footer
LineBEnd
        IF (LineB / 256) != ((LineBEnd - 1) / 256)
            ECHO "line B crosses a page"
            ERR
        ENDIF

; ---- the way in: lines 40 and 41 -------------------------------------
; Entered just after VBLANK_END, early in line 40, with the players placed,
; the HM registers clear, and the first band's playfield, colours and
; pointers set by Prepare.
        SUBROUTINE
Kernel
        sta CXCLR               ; this frame's collisions start from nothing
        lda pf0                 ; the top band's playfield, for the first line A
        sta PF0
        lda pf1
        sta PF1
        lda pf2
        sta PF2
        lda ctrl
        sta CTRLPF
        lda npfc
        sta COLUPF
        ldy #PAIRS+1            ; the thing's row for the top pair, into the delayed copy
        lda (g1p),y
        sta GRP1
        sta WSYNC               ; line 41
        lda pairsLeft           ; the screen starts on the reposition pair: its
        cmp #9                  ; fine shift, as pair 1 would have set it
        bne .notRepos
        lda sPos
        sta HMP1                ; no HMOVE until line 42's, then RESP1 resets it
.notRepos
        ldy #PAIRS
        ldx pairsLeft
        lda NextLo,x
        sta ev
        jmp (ev)                ; the top pair's line A, whose WSYNC ends line 41

; ---- the way out: line 222 and the strip -----------------------------
        SUBROUTINE
Footer
        sta WSYNC               ; line 222
        sta HMOVE               ; 3   the bar stays even to the sky's last line
        lda #0
        sta COLUBK              ; 8
        sta COLUPF
        sta GRP1
        sta GRP0                ; and the delayed copy
        sta VDELP1
        sta PF0
        sta PF1
        sta PF2
        sta CTRLPF
        sta REFP0
        lda #COL_BAR
        sta COLUPF
        ldx #4
        BAR_LINES hA            ; lines 223 to 226
        sta WSYNC               ; line 227
        lda #0
        sta PF1
        sta PF2
        lda #COL_DAY
        sta COLUPF
        ldx #3
        BAR_LINES dA            ; lines 228 to 230
        sta WSYNC               ; line 231
        lda #0
        sta PF1
        sta PF2
        sta WSYNC               ; line 232
        jmp KernelDone
KernelEnd
