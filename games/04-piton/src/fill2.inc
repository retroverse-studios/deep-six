; fill2.inc: helpers with no page rule, in the space Text48's page leaves
; after the font and the title's name. main.asm checks that they fit.

; RelicHere: C set if this room holds a relic not yet collected: room bits
; 5-7 are 101 and bits 0-4 number it. X = its byte of relicBits, A = its bit.
        SUBROUTINE
RelicHere
        lda roomSeed            ; bits 3-4: the byte
        lsr
        lsr
        lsr
        and #3
        tax
        lda roomSeed
        and #7
        tay
        lda roomSeed
        and #%11100000
        cmp #%10100000
        bne .no
        lda Bits,y
        and relicBits,x
        bne .no
        lda Bits,y              ; C is set: bits 5-7 were 101
        rts
.no
        clc
        rts
