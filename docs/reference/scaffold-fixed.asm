; ============================================================
;  4K SCROLLER SCAFFOLD  (DASM syntax, NTSC)
; ============================================================
        processor 6502
        include "vcs.h"
        include "macro.h"

; ---------- constants ----------
NUM_ROWS     = 17       ; 16 visible + 1 partial for fine scroll
ROW_PAIRS    = 6        ; row height in 2-line units (12 scanlines)
KERNEL_PAIRS = 96       ; 192 lines / 2
SPRITE_H     = 8        ; sprite height in line pairs
MIN_WALL     = 2        ; must be >= 1
MAX_WALL     = 14
SCROLL_MASK  = $01      ; scroll when (frameCnt & mask) == 0

; ---------- RAM map: 72 bytes used, 56 left ----------
        SEG.U vars
        ORG $80
frameCnt    ds 1
lfsrLo      ds 1        ; 16-bit world LFSR (vertical games)
lfsrHi      ds 1
roomSeed    ds 1        ; 8-bit reversible LFSR (flip-screen games)
p0X         ds 1
p0Y         ds 1        ; in kernel pairs, 1..96
p1X         ds 1
p1Y         ds 1
p0Ptr       ds 2        ; = P0Gfx - p0Y
p1Ptr       ds 2
fineScroll  ds 1        ; 0..ROW_PAIRS-1
rowCount    ds 1        ; kernel scratch
wallWidth   ds 1        ; columns filled from each edge
colorMask   ds 1        ; AND mask on colors (lighting)
gameState   ds 1
score       ds 2        ; BCD
sfxTimer    ds 1
temp        ds 1
PF0buf      ds NUM_ROWS
PF1buf      ds NUM_ROWS
PF2buf      ds NUM_ROWS

; ============================================================
        SEG code
        ORG $F000

        SUBROUTINE
Reset:
        CLEAN_START
        lda #$A5            ; fixed seed = same world every game
        sta lfsrLo
        lda #$1E
        sta lfsrHi
        lda #$01
        sta roomSeed
        lda #8
        sta wallWidth
        lda #$FF
        sta colorMask
        lda #76
        sta p0X
        lda #70
        sta p0Y
        lda #%00000001      ; reflected playfield
        sta CTRLPF
        ldy #NUM_ROWS       ; pre-fill the row buffer
.fill:  jsr CoarseScroll
        dey
        bne .fill

; ------------------------------------------------------------
        SUBROUTINE
MainLoop:
; --- VSYNC: 3 lines ---
        lda #2
        sta VBLANK
        sta VSYNC
        sta WSYNC
        sta WSYNC
        sta WSYNC
        lda #0
        sta VSYNC

; --- VBLANK: 37 lines of game logic ---
        lda #43
        sta TIM64T

        inc frameCnt
        jsr ReadJoystick
        lda frameCnt
        and #SCROLL_MASK
        bne .noScroll
        jsr FineScroll
.noScroll:
        ; HOOK: game logic (physics, enemies, sonar radius, swing angle)

        jsr SetSpritePtrs
        lda p0X
        ldx #0
        jsr PosObject
        lda p1X
        ldx #1
        jsr PosObject
        sta WSYNC
        sta HMOVE

        lda #$1E
        sta COLUP0
        lda #$46
        sta COLUP1
        lda #$C6
        and colorMask       ; lighting hook
        sta COLUPF
        lda #$80
        and colorMask
        sta COLUBK

        lda PF0buf          ; row 0 ready before the first line
        sta PF0
        lda PF1buf
        sta PF1
        lda PF2buf
        sta PF2

        lda #ROW_PAIRS      ; top row shortened by fineScroll
        sec
        sbc fineScroll
        sta rowCount
        ldx #0              ; X = playfield row index
        ldy #KERNEL_PAIRS   ; Y = line-pair counter (counts down)

.waitVB:
        lda INTIM
        bne .waitVB
        sta WSYNC
        sta VBLANK          ; A = 0: beam on

; --- KERNEL: 96 x 2 lines ---  (ALIGN 256 here if a branch crosses a page)
        SUBROUTINE
Kernel:
; line 1: player 0
        sta WSYNC
        tya                 ; 2
        sec                 ; 2
        sbc p0Y             ; 3   A = line - sprite top
        cmp #SPRITE_H       ; 2
        bcs .blank0         ; 2/3
        lda (p0Ptr),y       ; 5
        .byte $2C           ; 4   BIT abs: skips LDA #0
.blank0:
        lda #0              ; 2
        sta GRP0            ; 3   ~23 cycles
        ; HOOK: per-line COLUBK/COLUPF write (~45 cycles free)

; line 2: playfield + player 1
        sta WSYNC
        lda PF0buf,x        ; 4
        sta PF0             ; 3
        lda PF1buf,x        ; 4
        sta PF1             ; 3
        lda PF2buf,x        ; 4
        sta PF2             ; 3   21 cycles
        ; HOOK: Undertow sonar mask goes here (zero PF if out of radius)
        tya
        sec
        sbc p1Y
        cmp #SPRITE_H
        bcs .blank1
        lda (p1Ptr),y
        .byte $2C
.blank1:
        lda #0
        sta GRP1            ; ~44 cycles
        dec rowCount        ; 5
        bne .sameRow        ; 2/3
        inx                 ; 2
        lda #ROW_PAIRS      ; 2
        sta rowCount        ; 3
.sameRow:
        dey                 ; 2
        bne Kernel          ; 3   ~63 worst case

; --- OVERSCAN: 30 lines ---
        lda #2
        sta WSYNC
        sta VBLANK
        lda #35
        sta TIM64T
        lda #0
        sta GRP0
        sta GRP1
        sta PF0
        sta PF1
        sta PF2

        bit CXP0FB          ; bit 7 = player 0 hit playfield
        bpl .noHit
        ; HOOK: crash / dig / land / grapple attach
.noHit:
        sta CXCLR
        jsr UpdateSound
.waitOS:
        lda INTIM
        bne .waitOS
        jmp MainLoop

; ============================================================
;  SUBROUTINES
; ============================================================
        SUBROUTINE
ReadJoystick:               ; SWCHA high nibble = P0 R/L/D/U, 0 = pressed
        lda SWCHA
        asl
        bcs .noR
        inc p0X
.noR:   asl
        bcs .noL
        dec p0X
.noL:   asl
        bcs .noD
        dec p0Y             ; kernel Y counts down the screen
.noD:   asl
        bcs .noU
        inc p0Y
.noU:   rts                 ; HOOK: clamp p0X to 0..159, p0Y to 1..96

        SUBROUTINE
SetSpritePtrs:              ; ptr = gfx - Y so (ptr),y indexes the sprite
        lda #<P0Gfx
        sec
        sbc p0Y
        sta p0Ptr
        lda #>P0Gfx
        sbc #0
        sta p0Ptr+1
        lda #<P1Gfx
        sec
        sbc p1Y
        sta p1Ptr
        lda #>P1Gfx
        sbc #0
        sta p1Ptr+1
        rts

        SUBROUTINE
PosObject:                  ; A = x (0-159), X = 0 P0, 1 P1, 2 M0, 3 M1, 4 BL
        sec
        sta WSYNC
.div:   sbc #15
        bcs .div
        eor #7
        asl
        asl
        asl
        asl
        sta HMP0,x
        sta RESP0,x
        rts

        SUBROUTINE
FineScroll:
        inc fineScroll
        lda fineScroll
        cmp #ROW_PAIRS
        bcc .done
        lda #0
        sta fineScroll
        jsr CoarseScroll
.done:  rts

        SUBROUTINE
CoarseScroll:               ; shift rows up, then fall into GenRow
        ldx #0
.shift: lda PF0buf+1,x
        sta PF0buf,x
        lda PF1buf+1,x
        sta PF1buf,x
        lda PF2buf+1,x
        sta PF2buf,x
        inx
        cpx #NUM_ROWS-1
        bne .shift
                            ; fall through: saves a JSR/RTS pair
        SUBROUTINE
GenRow:                     ; build bottom row from the LFSR
        jsr StepLFSR16
        lda lfsrLo
        and #$03            ; 0 = narrow, 3 = widen, 1-2 = hold
        beq .narrow
        cmp #$03
        bne .clamp
        inc wallWidth
        bne .clamp          ; always taken
.narrow:
        dec wallWidth
.clamp: lda wallWidth
        cmp #MIN_WALL
        bcs .okLo
        lda #MIN_WALL
.okLo:  cmp #MAX_WALL+1
        bcc .okHi
        lda #MAX_WALL
.okHi:  sta wallWidth
        tax
        lda PF0Wall,x
        sta PF0buf+NUM_ROWS-1
        lda PF1Wall,x
        sta PF1buf+NUM_ROWS-1
        lda PF2Wall,x
        sta PF2buf+NUM_ROWS-1
        ; HOOK: ORA in game bits (rocks, gems, ledges, rails)
        rts

        SUBROUTINE
StepLFSR16:                 ; Galois, taps $B400, period 65,535
        lsr lfsrHi
        ror lfsrLo
        bcc .noTap
        lda lfsrHi
        eor #$B4
        sta lfsrHi
.noTap: rts

        SUBROUTINE
NextRoom:                   ; 8-bit Galois LFSR forward, taps $B8, period 255
        lda roomSeed
        lsr
        bcc .noTap
        eor #$B8
.noTap: sta roomSeed
        rts

        SUBROUTINE
PrevRoom:                   ; exact inverse of NextRoom
        lda roomSeed
        cmp #$80            ; C = bit 7 = "tap was applied"
        bcc .noTap
        eor #$B8            ; undo taps (also clears bit 7)
.noTap: rol                 ; shift back, C -> bit 0
        sta roomSeed
        rts

        SUBROUTINE
UpdateSound:                ; one decaying noise effect; set sfxTimer = 15 to fire
        lda sfxTimer
        beq .silent
        dec sfxTimer
        sta AUDV0
        lda #8
        sta AUDC0
        lda #20
        sta AUDF0
        rts
.silent:
        sta AUDV0
        rts

; ============================================================
;  DATA
; ============================================================
; Wall tables: index = columns filled from the screen edge (0-20)
PF0Wall: .byte $00,$10,$30,$70,$F0,$F0,$F0,$F0,$F0,$F0,$F0
         .byte $F0,$F0,$F0,$F0,$F0,$F0,$F0,$F0,$F0,$F0
PF1Wall: .byte $00,$00,$00,$00,$00,$80,$C0,$E0,$F0,$F8,$FC
         .byte $FE,$FF,$FF,$FF,$FF,$FF,$FF,$FF,$FF,$FF
PF2Wall: .byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
         .byte $00,$00,$01,$03,$07,$0F,$1F,$3F,$7F,$FF

; Sprites stored bottom-up (kernel Y counts down)
P0Gfx:   .byte $00,$24,$7E,$FF,$FF,$7E,$3C,$18
P1Gfx:   .byte $00,$42,$24,$7E,$DB,$7E,$3C,$00

        ORG $FFFC
        .word Reset
        .word Reset
