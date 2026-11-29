; rand.inc: the series' two LFSRs, checked in the original scaffold and
; again by shared/tools/test_rand.py against the ROM.
;
; Rand16: 16-bit Galois LFSR, taps $B400, period 65,535. Never zero.
;   Needs `randLo`, `randHi`. Seed with any non-zero value.
;   Returns the new low byte in A.
;
; NextRoom / PrevRoom: 8-bit Galois LFSR, taps $B8, period 255, and its
;   exact inverse. Needs `roomSeed`, never zero. Returns it in A.
;
; Downclimb's and Cloudbase's 8-bit hash will go here when those games
; are built. It is not needed by Piton.

        IFCONST randLo          ; only for a game that has its RAM
        SUBROUTINE
Rand16
        lsr randHi
        ror randLo
        bcc .done
        lda randHi
        eor #$B4
        sta randHi
.done
        lda randLo
        rts
        ENDIF

        IFCONST roomSeed        ; and these only for a game with a room byte
        SUBROUTINE
NextRoom
        lda roomSeed
        lsr
        bcc .noTap
        eor #$B8
.noTap
        sta roomSeed
        rts

        SUBROUTINE
PrevRoom
        lda roomSeed
        cmp #$80                ; C = bit 7 = the tap was applied
        bcc .noTap
        eor #$B8                ; undo the taps, which also clears bit 7
.noTap
        rol                     ; shift back, C into bit 0
        sta roomSeed
        rts
        ENDIF
