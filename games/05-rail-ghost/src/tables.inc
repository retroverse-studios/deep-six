; tables.inc: made by tools/make_tables.py from src/tune.inc. Do not edit.
JumpArc                         ; pairs above the rail, by the jump's pixels left / 4
        .byte 0, 2, 3, 4, 5, 6, 6, 6, 5, 4, 3, 2, 0
SlideG                          ; pairs toward the next lane, by frames into a slide
        .byte 0, 2, 5, 7, 9, 12, 14, 16, 19, 21, 23, 26, 28
