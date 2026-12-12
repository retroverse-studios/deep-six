; tune.inc: the numbers the author tunes after playing, one place each.
; tools/railghost_model.py reads this file too, so the model, the proof and
; gate 8 follow a change here. tools/make_tables.py makes the jump's arc and
; the slide from it. After a change: make, which proves the lines again.

; How sparse the hazards are: pits are at least this many segments apart,
; and so are the things in the air. The kernel draws one of each, and an
; object needs the screen for 5 segments, so 5 is the least.
SPACING         = 5

; A pit and a thing in the air: in the first stretch of the line, segments
; 0 to 63, they are SPACING apart like everything else, so the two are
; never on the screen together. In the stretches after it, 64 to 127, 128
; to 255 and 256 on, at least this many segments apart. Decision 72.
MIX_1           = 3
MIX_2           = 2
MIX_3           = 1

; What comes after a pit needs room for the cart to land first. A dip is at
; least this many segments after a pit, and a bat, low or high, which flies
; to meet the cart, at least this many.
DIP_AFTER_PIT   = 2
BAT_AFTER_PIT   = 4

; The speed: 256ths of a pixel a frame, 1.5 at the start, up SPEED_STEP
; every 16 segments, held at SPEED_TOP. 40 reaches 3.5 at segment 208.
SPEED_START     = 384
SPEED_STEP      = 40
SPEED_TOP       = 896

; The jump: JUMP_PX pixels long at every speed, JUMP_HIGH pairs of lines at
; its top. Up is remembered for JUMP_EARLY frames, and a press that early,
; which would land in a hole, jumps at the hole's edge. LATE_GRACE is how
; many frames the wheels may be over a hole before the cart falls, so a jump
; just after the edge still counts.
JUMP_PX         = 48
JUMP_HIGH       = 10
JUMP_EARLY      = 8
LATE_GRACE      = 4

; The nudge: left and right move the cart along the track, in a window of
; NUDGE_RANGE pixels. Its rest place is NUDGE_REST pixels from the back of
; the window, the middle of the screen: forward is nearer what comes, back
; is nearer the ghost. Speed in 64ths of a pixel a frame: it builds by
; NUDGE_ACC a frame toward NUDGE_TOP while the stick is held, and when it
; is let go the cart drifts to its rest place at NUDGE_DRIFT. Keep
; NUDGE_TOP under 64 and NUDGE_RANGE at 64 or less.
NUDGE_RANGE     = 64
NUDGE_REST      = 32
NUDGE_TOP       = 48
NUDGE_ACC       = 4
NUDGE_DRIFT     = 16

; Bats fly at half their speed until the cart has ridden this many
; segments, so the first ones can be learned. A multiple of 8.
BAT_EARLY       = 128

; A bat squeaks when it is this many pixels ahead of the cart, two segments,
; where the other hazards warn one segment, 32 pixels, ahead.
BAT_WARN        = 64

; The ghost, a pale cart behind the cart: its gap to the cart's back, in
; pixels, closes by GHOST_C0 to GHOST_C3 256ths of a pixel a frame while the
; fuel is 0 to 31, 32 to 63, 64 to 95 and 96 to 127, and opens by GHOST_O4
; to GHOST_O7 while it is 128 to 255, up to 255 pixels. A run starts with
; the ghost GHOST_START pixels behind. It always shows, an eighth of its
; gap behind the cart's rest place, so at the cave's left edge when it is
; furthest, and faint (a frame in 4) while the gap is 128 or more. Where
; it shows it is: it touching the cart costs a heart, so the cart nudged
; back meets it, even at its furthest, just short of the window's back.
GHOST_C0        = 24
GHOST_C1        = 12
GHOST_C2        = 6
GHOST_C3        = 3
GHOST_O4        = 4
GHOST_O5        = 8
GHOST_O6        = 16
GHOST_O7        = 32
GHOST_START     = 255

; Hearts: a run has this many. A pit, a dip or a bat costs one: the track
; flashes, and the cart rides on from where it fell, with nothing on the
; track for 5 segments. The last one lost ends the run. Each heart lost to
; the track lets the ghost GHOST_CRASH pixels nearer, but no nearer than 16
; behind. The ghost touching the cart costs a heart too: the cart is put
; at its rest place and the ghost GHOST_BACK pixels behind. Decision 74.
HEARTS          = 3
GHOST_CRASH     = 64
GHOST_BACK      = 128

; A crash: the track flashes this many frames.
CRASH_FRAMES    = 48

; The lamp: starts full (255), drains 1 every FUEL_TICK frames (5 -> 21.2 s),
; and each fuel flame adds FUEL_ADD, a third of a full lamp (85 -> 7.1 s,
; capped at 255). Decision 71.
FUEL_TICK       = 5
FUEL_ADD        = 85

; The lamp's beam: a cone with its point at the lamp, opening out to the
; light's reach. Each pair of lines below the lamp starts BEAM_FALL half
; columns (2 pixels each) further from the cart, and each pair above it
; BEAM_RISE half columns further. Decision 72.
BEAM_FALL       = 2
BEAM_RISE       = 2

; The three games, easy, normal and hard: each keeps this many eighths of
; its fuel rolls and quarters of its bat rolls, its bats fly toward the cart
; this many pixels a frame faster than the track, and it has this many spare
; wicks. A wick relights a dead lamp once, to WICK_FUEL.
FUEL_KEEP_1     = 4
FUEL_KEEP_2     = 3
FUEL_KEEP_3     = 2
BAT_KEEP_1      = 1
BAT_KEEP_2      = 3
BAT_KEEP_3      = 4
BAT_SPEED_1     = 1
BAT_SPEED_2     = 1
BAT_SPEED_3     = 2
WICKS_1         = 3
WICKS_2         = 1
WICKS_3         = 0
WICK_FUEL       = 48
