; tune.inc: the numbers the author tunes after playing, one place each.
; tools/railghost_model.py reads this file too, so the model, the proof and
; gate 8 follow a change here. tools/make_tables.py makes the jump's arc and
; the slide from it. After a change: make, which proves the lines again.

; How sparse the hazards are: a lane's objects are at least this many
; segments apart. The kernel draws one object a lane, and an object needs
; the screen for 5 segments, so 5 is the least.
SPACING         = 5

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
JUMP_HIGH       = 6
JUMP_EARLY      = 8
LATE_GRACE      = 4

; Junctions: fire is remembered for FIRE_EARLY frames, and a slide to the
; next lane takes LANE_CHANGE frames.
FIRE_EARLY      = 12
LANE_CHANGE     = 12

; The generator: a barricade comes 5 to BARRICADE_AFTER segments after its
; lane's junction, and a junction's far end is plain rail for FAR_END
; segments, its own and the next.
BARRICADE_AFTER = 7
FAR_END         = 3

; The nudge: left and right move the cart along its lane, from its rest
; place to NUDGE_RANGE pixels in front of it. Speed in 64ths of a pixel a
; frame: it builds by NUDGE_ACC a frame toward NUDGE_TOP while the stick is
; held, and when it is let go the cart drifts back at NUDGE_DRIFT. Keep
; NUDGE_TOP under 64 and NUDGE_RANGE at 32 or less.
NUDGE_RANGE     = 32
NUDGE_TOP       = 48
NUDGE_ACC       = 4
NUDGE_DRIFT     = 16

; A crash: the lane flashes this many frames, and fire waits for the end.
CRASH_FRAMES    = 48
