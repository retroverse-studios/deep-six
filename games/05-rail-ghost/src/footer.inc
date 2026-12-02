; footer.inc: the lines under the lanes, outside the kernel's page.

; ---- lines 214 to 219: the rock under the lanes, the latches, the strip's six pointers
Footer
        sta WSYNC               ; line 214
        lda #0                  ; 2
        sta GRP0                ; 5   the cart, before its x
        sta GRP1                ; 8
        sta GRP0                ; 11  and the copies vertical delay keeps, which Text48 shows
        lda CXP0FB              ; what the cart touched: bit 7 the playfield,
        and #$80                ; bit 6 the lane's object
        sta hit
        lda CXPPMM
        and #$80
        lsr
        ora hit
        sta hit
        sta WSYNC               ; line 215: the low bytes of Text48's six pointers,
        ldy digs                ; now that the lanes have no more use for them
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
        sta WSYNC               ; line 216
        sta WSYNC               ; line 217
        sta WSYNC               ; line 218: the rock ends
        lda #0                  ; 2
        sta PF1                 ; 5
        sta PF2                 ; 8
        sta WSYNC               ; line 219
        sta WSYNC               ; line 220
        bit $80                 ; 3
        lda #COL_TEXT           ; 5
        jsr Text48              ; 11  lines 220-231
        jmp KernelDone          ; early in line 232: overscan starts there
FooterEnd
