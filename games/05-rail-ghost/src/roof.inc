; roof.inc: the roof's teeth. Both builds.
;
; pfA to pfD hold the playfield's four bytes for each of the three rows of
; teeth, 0 the lowest: PF1's left half, its bit 7 the first column; PF2's
; left, bit 0 first; PF2's right, bit 7 first; PF1's right, bit 0 first.
; Index 3 is the strip's bar.

; RoofStep: the teeth move a column to the left, and a new column comes in
; at the right, 0 to 3 rows long, from the roof's own 8-bit LFSR. The
; model's Game.roof_step(). Keeps Y.
        SUBROUTINE
RoofStep
        lda roofR
        ldx #2
.lfsr
        lsr
        bcc .no
        eor #$B8
.no
        dex
        bne .lfsr
        sta roofR
        and #3                  ; the new column's length. X = 0, the lowest row,
        cmp #3                  ; which only a column of 3 reaches
        jsr ShiftRow
        inx
        cmp #2
        jsr ShiftRow
        inx
        cmp #1
                                ; and into ShiftRow
; ShiftRow: row X a column to the left, C its new right column. Keeps A.
ShiftRow
        ror pfD,x
        rol pfC,x
        ror pfB,x
        rol pfA,x
        rts
