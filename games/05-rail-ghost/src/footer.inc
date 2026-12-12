; footer.inc: the lines under the band, outside the kernel's page, and
; PFBody, which draws a line of the roof's teeth or of the bar.

; ---- lines 158 to 219: the latches, the strip's set-up, the ground under
; the track and the cavern under it
Footer
        sta WSYNC               ; line 158
        lda #0                  ; 2
        sta GRP0                ; 5   the cart, before its x
        sta GRP1                ; 8
        sta GRP0                ; 11  and the copies vertical delay keeps, which Text48 shows
        lda rockCol             ; 14  the ground under the track: solid
        sta COLUPF              ; 17
        lda #$FF                ; 19
        sta PF1                 ; 22
        sta PF2                 ; 25
        lda CXP0FB              ; what the cart touched since pair 6: bit 7 the
        and #$80                ; playfield, bit 6 the pit
        sta tmp
        lda CXPPMM
        and #$80
        lsr
        ora tmp
        ldx ghostOn             ; but on a ghost frame what the ghost touched:
        bne .ghost              ; the last cart frame's stands
        sta hit
.ghost
        sta WSYNC               ; line 159
        sta WSYNC               ; line 160: Text48's six pointers, now that the band
                                ; has no more use for them
        IFCONST SWEEP
        ldy digs                ; and the low bytes: the test's six characters
        lda GlyphLo,y
        sta T48Ptr
        ldy digs+1
        lda GlyphLo,y
        sta T48Ptr+2
        ldy digs+2
        lda GlyphLo,y
        sta T48Ptr+4
        ldy digs+3
        lda GlyphLo,y
        sta T48Ptr+6
        ldy digs+4
        lda GlyphLo,y
        sta T48Ptr+8
        ldy digs+5
        lda GlyphLo,y
        sta T48Ptr+10           ; 60
        ELSE
        lda #<FontBlank         ; and the low bytes: five blanks and the game's
        ldx #8                  ; number
.blank
        sta T48Ptr,x
        dex
        dex
        bpl .blank
        ldy variation
        lda GlyphLo,y
        sta T48Ptr+10
        ENDIF
        jmp Below               ; lines 161 to 219: the ground and the cavern under it
Strip
        sta WSYNC               ; line 220
        bit $80                 ; 3
        lda #COL_TEXT           ; 5
        jsr Text48              ; 11  lines 220-231
        jmp KernelDone          ; early in line 232: overscan starts there
FooterEnd

; PFBody: a line of the playfield from four bytes, pfA to pfD at X, the
; right half written again between its halves. Called straight after a
; WSYNC, so it starts at cycle 6. It returns at 61. Keeps X and Y.
        SUBROUTINE
PFBody
        lda pfA,x               ; 10
        sta PF1                 ; 13  left half, by 28
        lda pfB,x               ; 17
        sta PF2                 ; 20  left half, by 33
        pha                     ; 23
        pla                     ; 27
        pha                     ; 30
        pla                     ; 34
        pha                     ; 37
        pla                     ; 41
        lda pfC,x               ; 45
        sta PF2                 ; 48  right half, at 48
        lda pfD,x               ; 52
        sta PF1                 ; 55  right half, at 54 to 57
        rts                     ; 61
PFBodyEnd
