; tune.inc: the numbers the author tunes, and the only place they live.
; tools/air_model.py reads this file too, so the model, the window that
; flies it and the cartridge always agree. Starting values from the spec's
; section 6. Vertical speeds are in 256ths of a scanline a frame, up is
; positive; sideways speeds in 256ths of a pixel a frame.

; Sink through the air around the wing, by what the pilot holds.
SINK_HANDS      = 192           ; hands off: 0.75
SINK_BRAKE      = 128           ; up, the brake: 0.5
SINK_BAR        = 320           ; down, the speed bar: 1.25
SINK_EARS       = 640           ; fire, big ears: 2.5
SINK_TURN       = 64            ; more while the wing is turning: 0.25

; Sideways speed, by the same.
VX_HANDS        = 256           ; 1.0
VX_BRAKE        = 160           ; 0.625
VX_BAR          = 384           ; 1.5
VX_EARS         = 192           ; 0.75
TURN_ACC        = 32            ; the speed moves toward its target by 1/8 a frame

; The air. A column's core lifts by CORE_1 to CORE_3 for strength 1 to 3.
; Its profile, in tune.py's tables, sets how that fades with distance and
; where the ring of sinking air is.
CORE_1          = 320           ; 1.25
CORE_2          = 448           ; 1.75
CORE_3          = 640           ; 2.5
GORGE_STRENGTH  = 3             ; the gorge's lift, wide and strong: the lesson
WIND_PUSH       = 32            ; sideways drift per unit of wind: 1/8 pixel a frame
LEAN            = 2             ; pixels a column leans per band, per unit of wind
; A column's middle stays from COL_EDGE to COL_EDGE + COL_SPAN, so that
; its lift never crosses the screen's edge: the lean bends back first.
COL_EDGE        = 24
COL_SPAN        = 112

; The wing. Its tips are TIP pixels each side of its middle, and it tilts
; when the lift under them differs by TILT or more.
TIP             = 6
TILT            = 48

; A collapsed wing falls COLLAPSE_SINK for COLLAPSE_FRAMES, with no control.
COLLAPSE_SINK   = 512           ; 2.0
COLLAPSE_FRAMES = 45

; Rock pushes the wing off: it turns away from the wall and drops
; ROCK_DROP lines. The rock flashes for BUMP_FRAMES. Nothing else is lost.
ROCK_DROP       = 8
BUMP_FRAMES     = 16

; An eagle column has one eagle, in band EAGLE_ROW of its stage. While the
; wing is in that band the eagle flies at it, EAGLE_STEP pixels a frame,
; from the far side of the screen; within EAGLE_HIT pixels it collapses
; the wing, unless big ears are held.
EAGLE_ROW       = 12            ; the first of the column's weak bands
EAGLE_STEP      = 1
EAGLE_HIT       = 6

; The variometer is silent while the wing climbs or sinks by less than
; VARIO_QUIET; climbing, each beep lasts BEEP_FRAMES.
VARIO_QUIET     = 32            ; 1/8 of a line a frame
BEEP_FRAMES     = 2

; Cloud floors: in games 1 to FLOOR_GAMES, a cloud cap once reached is a
; floor. The wing cannot sink below the base of the next column, 6 bands
; under the cap, and skims there until it finds lift. 1: game 1 only.
FLOOR_GAMES     = 1

; Daylight, in seconds, for games 1 to 3 (decision 73). The mark's pip for
; daylight needs MARK_DAY of the strip's 32 columns left: a quarter.
MARK_DAY        = 8
DAY_1           = 420           ; 7:00
DAY_2           = 330           ; 5:30
DAY_3           = 240           ; 4:00

; The sky's two hash constants: one for the stages, one for the bands.
; tools/find_sky.py chooses them.
HASH_STAGE      = $E5
HASH_BAND       = $C3
