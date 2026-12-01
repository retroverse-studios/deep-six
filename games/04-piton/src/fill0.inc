; fill0.inc: helpers with no page rule, in the space the kernel's first
; page leaves. main.asm checks that they fit.

; Add16: the 16 bits at X += Y:A.
Add16
        clc
        adc 0,x
        sta 0,x
        tya
        adc 1,x
        sta 1,x
        rts

; Neg16: the 16 bits at X = minus themselves.
Neg16
        lda #0
        sec
        sbc 0,x
        sta 0,x
        lda #0
        sbc 1,x
        sta 1,x
        rts

; StepPose: Y = the climber's top row: ClimberStride's while walking on the
; second half of every 8 pixels, a two-pose walk from x and no RAM.
        SUBROUTINE
StepPose
        ldy #<(Climber+9)
        lda pMode               ; standing, free or tied on
        beq .ground
        cmp #TIED
        bne .rts
.ground
        lda vxHi                ; and walking this frame
        beq .rts
        lda cxHi
        and #4
        beq .rts
        ldy #<(ClimberStride+9)
.rts
        rts
