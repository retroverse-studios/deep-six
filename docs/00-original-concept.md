# Atari 2600 4K Game Concepts & Kernel Scaffold

Nov 27, 2026 · @Michael Borck

## Overview

Six new game concepts that fit a 4K ROM and 128 bytes of RAM, plus one shared kernel scaffold that all six can be built on.

The design rule is the one River Raid and Pitfall followed: never store a level. Worlds come from a small LFSR seed, graphics are reused through reflection and copies, and one display kernel is reskinned for every game phase. That leaves most of the 4K for gameplay logic instead of data.

| Budget | Hardware limit | Target for these designs |
| --- | --- | --- |
| ROM | 4,096 bytes (no bankswitching) | \~1,200 kernel + \~1,800 logic + \~800 graphics/sound + \~300 slack |
| RAM | 128 bytes, shared with the stack | \~100 bytes game state, \~16 bytes stack, \~12 spare |
| Scanline | 76 CPU cycles | kernel lines kept to \~70 cycles, with a 2-line kernel where needed |
| Frame (NTSC) | 262 lines | 3 VSYNC + 37 VBLANK + 192 visible + 30 overscan |

## The six game concepts

| Game | Genre | Scroll | World source | Core 4K trick |
| --- | --- | --- | --- | --- |
| Undertow | Vertical shooter / sub | Vertical | 16-bit LFSR | Sonar-ping visibility mask |
| Undermine | Dig-down falling rocks | Vertical | 16-bit LFSR, RAM window | Only visible dirt rows stored |
| Tether | Grapple swinger | Flip-screen horizontal | Reversible 8-bit LFSR | Quarter-wave sine table |
| Terminal Velocity | Skydiving falling game | Vertical | Altitude counter + LFSR | Per-line COLUBK sky gradient |
| Rail Ghost | Mine-cart runner | Horizontal | 2 bits per segment from LFSR | One AND for global lighting |
| Long Fall | Vertical Pitfall | Flip-screen vertical | Reversible 8-bit LFSR | 8 ledge patterns × 4 reflections |

### 1. Undertow

You pilot a submarine down an endless ocean trench, managing oxygen instead of fuel. The trench walls are invisible except for a few frames after a sonar ping, when they flash in and fade out ring by ring. Mines and eels appear only when pinged, but their TIA noise cues play constantly, so you navigate from memory and sound.

**4K trick:** The trench is a 16-bit LFSR feeding playfield bytes row by row, like River Raid's river, so there is no level data. Sonar costs about a dozen bytes: each band compares its distance from the sub against the ping radius and writes either the real PF value or zero.

### 2. Undermine

You tunnel downward through dirt forever. Boulders wobble and drop when you dig out their support, crushing you or enemies below. Gems thin out and boulders thicken with depth, mixing Boulder Dash and Mr. Do! around constant descent.

**4K trick:** This is a RAM puzzle. A mirrored playfield row needs 20 bits (3 bytes), so 16 visible rows cost 48 bytes. Rows that scroll off the top are dropped; new rows at the bottom are generated solid from the LFSR. Boulders are player sprites, flickered past two per band, and gravity is a test of the PF bit under each one.

### 3. Tether

A 255-screen side-scrolling cave where you cannot jump. You fire a grapple (ball or missile) at the ceiling and swing with real momentum: release at the bottom of the arc for speed, at the top for height. Crumbly ceiling rock won't hold the hook.

**4K trick:** Pitfall's reversible 8-bit LFSR: step forward to go right a room, backward to go left, with no world map. The byte's bits pick ceiling type, floor hazard and treasure. Swing physics use one 16–32 byte quarter-wave sine table, mirrored in code for the other quadrants.

### 4. Terminal Velocity

A skydiver falling through clouds, birds and other jumpers. Tucking to dive faster scores more but makes dodging harder. The tension is the ripcord: too early and you drift off target, too late and you crash. A short landing phase follows, aiming for a ground target.

**4K trick:** The sky gradient is a COLUBK change on selected scanlines, nearly free. Clouds are playfield scrolled by the altitude counter; bird flocks use NUSIZ copies, so three birds cost one sprite. The landing reuses the same kernel with a ground line.

### 5. Rail Ghost

An auto-scrolling mine cart across three stacked rail lanes. You switch lanes at junctions, duck beams and jump gaps, with switches telegraphed just ahead so it plays like a rhythm game. Lanterns keep the tunnel lit; the screen darkens as your light runs low.

**4K trick:** The track is a seeded LFSR stream, 2 bits per segment (gap, beam, switch, straight). The three lanes share one PF row drawn three times in different colors. Darkness is one AND on every color write, giving the whole game a lighting system.

### 6. Long Fall

Pitfall turned 90 degrees: climb down a giant shaft room by room past ledges, ropes, ladders, acid drips and bats. You can climb back up and the world stays consistent. A hidden treasure sits at a depth the game hints at.

**4K trick:** A reversible LFSR for up and down screens. Ledge layouts come from 8 PF patterns indexed by LFSR bits, and REFP plus asymmetric writes give 4 variations of each. One bat sprite flipped with REFP0 covers both directions.

## General 4K techniques

The biggest saving is generating the world instead of storing it; everything else is reuse.

- **Seeded LFSR worlds.** River Raid used a fixed 16-bit LFSR seed, so the same river appeared every game with zero map data. An 8-bit LFSR gives 255 states; a 16-bit one gives 65,535.
- **Reversible LFSR.** Pitfall steps its counter forward or backward to move between rooms, so travel in both directions needs no stored map. Keep the inverse routine next to the forward one (both appear in the scaffold below).
- **Bits as table indices.** Split one LFSR byte into fields (2 bits terrain, 2 bits hazard, 3 bits object, 1 bit treasure) that index tiny tables of 4–8 entries.
- **Hardware reuse.** REFP0/REFP1 flip sprites, so store only one facing. NUSIZ copies give 2–3 enemies from one object. Mirrored playfield halves PF data.
- **Overlapped tables.** End one sprite's bytes where another's begin when their patterns match. Zero padding at the top and bottom of sprites can be shared.
- **One kernel, many skins.** Title, play, death and landing phases all run through the same kernel with different pointers and colors.
- **Dual-use data.** The TIA does not care where a byte came from: a graphics or code table can double as AUDF frequencies or random-looking noise.
- **Code size habits.** Prefer zero-page variables, fall-through instead of JMP, shared subroutine tails, and indexed loops over unrolled code everywhere except inside the kernel.

## Kernel scaffold

One shared engine covers all six games: a vertically scrolling, reflected playfield fed from a 17-row RAM buffer, two sprites, and both LFSR flavors. It assembles to roughly 450–500 bytes in DASM, leaving about 3.5K for each game.

### Frame structure

| Phase | Scanlines | Timer | What runs |
| --- | --- | --- | --- |
| VSYNC | 3 | none | Start of frame |
| VBLANK | 37 | TIM64T = 43 | Input, scrolling, world generation, sprite pointers, horizontal positioning |
| Kernel | 192 | none | 96 iterations of a 2-line kernel |
| Overscan | 30 | TIM64T = 35 | Collisions, sound, score |

Tune the timer values until Stella reports exactly 262 lines.

### Kernel line budget

Line 1 of each pair draws player 0 (\~23 cycles) and leaves \~45 cycles free for a per-line color hook. Line 2 writes PF0/PF1/PF2 from the row buffer (21 cycles, so PF0 lands before cycle 22), draws player 1, and advances the row counter, \~63 cycles worst case out of 76. Sprites therefore have 2-line vertical resolution and the playfield has 12-line rows.

### Scrolling model

The screen shows 16 rows of 6 line-pairs each. `fineScroll` (0–5) shortens the top row, so the world creeps up one pair per step. When it wraps, `CoarseScroll` shifts the buffer up one row and `GenRow` builds a fresh bottom row from the LFSR. Row 17 absorbs the partial row at the bottom.

### Source (DASM, NTSC)

```asm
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

FineScroll:
        inc fineScroll
        lda fineScroll
        cmp #ROW_PAIRS
        bcc .done
        lda #0
        sta fineScroll
        jsr CoarseScroll
.done:  rts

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

StepLFSR16:                 ; Galois, taps $B400, period 65,535
        lsr lfsrHi
        ror lfsrLo
        bcc .noTap
        lda lfsrHi
        eor #$B4
        sta lfsrHi
.noTap: rts

NextRoom:                   ; 8-bit Galois LFSR forward, taps $B8, period 255
        lda roomSeed
        lsr
        bcc .noTap
        eor #$B8
.noTap: sta roomSeed
        rts

PrevRoom:                   ; exact inverse of NextRoom
        lda roomSeed
        cmp #$80            ; C = bit 7 = "tap was applied"
        bcc .noTap
        eor #$B8            ; undo taps (also clears bit 7)
.noTap: rol                 ; shift back, C -> bit 0
        sta roomSeed
        rts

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
```

## Per-game adaptations

Each game changes only the hooks, the generator and the scroll trigger; the kernel loop itself stays the same. ROM figures are rough planning estimates on top of the \~0.5K scaffold.

| Game | Kernel hook change | Scroll / world change | Extra RAM | Est. extra ROM |
| --- | --- | --- | --- | --- |
| Undertow | Line 2: `cpx sonarLo` / `cpx sonarHi` around the PF writes, zeroing PF outside the ping band (\~10 cycles) | Auto-scroll; GenRow as written | \~8 bytes (oxygen, ping radius, 4 mine slots) | \~2.0K |
| Undermine | None; P1 flickers between boulders on alternate frames | Scroll only when the player nears the bottom; digging clears bits in the PF buffers via a 40-byte column-to-bit table | \~14 bytes (4 boulders × 3, dig state) | \~2.3K |
| Tether | Line 1: `sta HMOVE` with an HMBL slope to draw the rope as a diagonal ball line | FineScroll off; on room change, rebuild the buffer from `roomSeed` bits using NextRoom/PrevRoom | \~6 bytes (angle, angular speed, hook x/y) | \~2.2K |
| Terminal Velocity | Line 1: `tya` / `lsr` ×3 / `ora #$80` / `sta COLUBK` computes the sky gradient with no table (\~11 cycles) | Scroll speed tied to dive state; GenRow ORs cloud bits instead of walls | \~5 bytes (altitude, speed, chute state) | \~1.8K |
| Rail Ghost | None; `colorMask` already darkens everything | PF rails stay static; beams and gaps are sprites and missiles moved left with HMOVE, which avoids horizontal PF scrolling | \~8 bytes (lane, lantern, 3 obstacle slots) | \~2.0K |
| Long Fall | Line 2: optional REFP flip per room for bat direction | FineScroll off; flip-screen vertical, rebuilding from 8 ledge patterns when the player exits top or bottom | \~6 bytes (room depth, rope/ladder state, bat) | \~2.4K |

Every row stays under the \~3.5K left after the scaffold, so each game keeps roughly 1K of headroom for a title screen, score display and polish.
