; Piton. Deep Six No. 4.
;
; Milestone M0: the shared skeleton. A 262-line frame and the status
; strip with six characters, and nothing else.
;
;   character 0   the game number, 1 to 4, chosen with SELECT
;   character 1   a pip while the left difficulty switch is at A
;   characters 2 to 5   seconds since RESET, in decimal
;
; RESET clears every byte of RAM except `variation`. See decision 19.
;
; Build with `make` in games/04-piton.

        processor 6502
        include "vcs.h"
        include "frame.inc"

COL_TEXT        = $0E           ; white

; ---------------------------------------------------------------------
        SEG.U ram
        ORG $80
mark            ds 1            ; $80, fixed for the series
variation       ds 1            ; $81, fixed for the series: game number - 1
frameCnt        ds 1
secLo           ds 1            ; BCD seconds, two digits
secHi           ds 1            ; and two more
swPrev          ds 1            ; switches.inc
T48Ptr          ds 12           ; text48.inc
T48Line         ds 1
T48Tmp          ds 1
RamEnd

; ---------------------------------------------------------------------
        SEG code
        ORG $F000

Reset
        COLD_START

MainLoop
        FRAME_START

        jsr ReadSwitches
        lsr                     ; C = RESET pressed
        bcc .noReset
        ldy variation
        ldx #RamEnd-$80-1
        lda #0
.clear
        sta $80,x
        dex
        bpl .clear
        sty variation
        lda #%11                ; switches still held count as seen
        sta swPrev
        bne .switchesDone
.noReset
        lsr                     ; C = SELECT pressed
        bcc .switchesDone
        lda variation
        adc #0                  ; C is set: + 1
        and #3
        sta variation
.switchesDone

        inc frameCnt            ; the clock
        lda frameCnt
        cmp #60
        bcc .sameSecond
        lda #0
        sta frameCnt
        sed
        sec
        lda secLo
        adc #0
        sta secLo
        lda secHi
        adc #0
        sta secHi
        cld
.sameSecond

        ldx variation           ; the six characters
        inx
        stx T48Ptr
        lda #GLYPH_BLANK
        bit SWCHB
        bvc .noPip
        lda #GLYPH_PIP
.noPip
        sta T48Ptr+2
        lda secHi
        ldx #4
        jsr T48Bcd
        lda secLo
        ldx #8
        jsr T48Bcd
        jsr T48Prep

        VBLANK_END              ; line 40
        TEXT48_STRIP COL_TEXT   ; lines 40 to 51

        ldx #180                ; lines 52 to 231: the play area, empty in M0
.empty
        sta WSYNC
        dex
        bne .empty

        OVERSCAN_START          ; line 232
        OVERSCAN_END
        jmp MainLoop

; ---------------------------------------------------------------------
        include "switches.inc"

        ALIGN 256               ; Text48's loops and the font share one page
        include "text48.inc"
        include "font.inc"

CodeEnd
        ECHO "ROM bytes free:", [$FFFA - CodeEnd]d
        ECHO "RAM bytes used:", [RamEnd - $80]d, "of 128, plus the stack"

        ORG $FFFA
        .word Reset             ; NMI
        .word Reset             ; RESET
        .word Reset             ; IRQ
