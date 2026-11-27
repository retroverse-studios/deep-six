; frame.inc: the 262-line NTSC frame every Deep Six cart keeps.
;
;   3 lines VSYNC, 37 VBLANK, 192 visible, 30 overscan.
;
; Use, once per frame:
;
;   MainLoop:
;       FRAME_START            ; VSYNC, then starts the VBLANK timer
;       ...logic...            ; must end before the timer
;       VBLANK_END             ; waits, ends on the first visible line
;       ...192 lines of kernel, each ended by sta WSYNC...
;       OVERSCAN_START         ; starts the overscan timer
;       ...logic...
;       OVERSCAN_END           ; waits until late in line 261
;       jmp MainLoop           ; FRAME_START's first WSYNC ends line 261
;
; The kernel must end with the WSYNC that finishes visible line 191.
; tools/gates.py checks every frame: VSYNC on line 0, VBLANK off on
; line 40, on again on line 232, and 262 lines from VSYNC to VSYNC.
;
; The timer waits are `bit TIMINT / bpl`, kept inside one page by the
; SAME_PAGE checks below, so each turn is 7 cycles.

VBLANK_TIM      = 43            ; 43 * 64 = 2,752 cycles, 36.2 lines
; Overscan's timer must expire in line 261. 35 suits a kernel that starts
; overscan within the first 20 or so cycles of line 232. A game whose
; kernel starts it later sets its own value before including this file.
        IFNCONST OVERSCAN_TIM
OVERSCAN_TIM    = 35            ; 35 * 64 = 2,240 cycles, 29.5 lines
        ENDIF

; SAME_PAGE first, last: stop the build if the two addresses are in
; different pages. For a loop, `last` is the address after its branch,
; because a branch costs a cycle more when its target is in a different
; page from the instruction after it. Tables read with (zp),y use it too.
; It works with global labels only: dasm gives each macro its own scope
; for labels that start with a dot, so loops with local labels write the
; same IF inline, as the waits below do.
        MAC SAME_PAGE
        IF (({1}) / 256) != (({2}) / 256)
            ECHO "page crossed between", {1}, "and", {2}
            ERR
        ENDIF
        ENDM

; COLD_START: the reset vector's first job. Clears the TIA and all of
; RAM, $00 to $FF, and leaves the stack pointer at $FF. Documented
; opcodes only, unlike CLEAN_START in dasm's macro.h.
        MAC COLD_START
        sei
        cld
        ldx #0
        txa
.cs_clear
        dex
        txs
        pha
        bne .cs_clear
        ENDM

        MAC FRAME_START
        lda #2
        sta WSYNC
        sta VSYNC               ; line 0
        sta WSYNC
        sta WSYNC
        lda #0
        sta WSYNC
        sta VSYNC               ; off at the start of line 3
        lda #VBLANK_TIM
        sta TIM64T
        ENDM

        MAC VBLANK_END
.vb_wait
        bit TIMINT
        bpl .vb_wait
        IF ((.vb_wait) / 256) != ((.vb_wait+5) / 256)
            ECHO "the VBLANK wait crosses a page"
            ERR
        ENDIF
        lda #0
        sta WSYNC
        sta VBLANK              ; picture on, early in line 40
        ENDM

        MAC OVERSCAN_START
        lda #2
        sta VBLANK              ; picture off, early in line 232
        lda #OVERSCAN_TIM
        sta TIM64T
        ENDM

        MAC OVERSCAN_END
.os_wait
        bit TIMINT
        bpl .os_wait
        IF ((.os_wait) / 256) != ((.os_wait+5) / 256)
            ECHO "the overscan wait crosses a page"
            ERR
        ENDIF
        ENDM                    ; FRAME_START's WSYNC ends line 261
