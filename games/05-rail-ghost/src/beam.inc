; beam.inc: made by tools/make_tables.py from src/tune.inc. Do not edit.
BeamRowsData                    ; 255 less each row's step, or 0 for no beam: rows -8 to 20
        .byte 0, 0, 0, 0, 0, 0, 0, 0, 0, 252, 253, 254, 255, 255, 254, 253, 252, 251, 250, 249, 248, 247, 246, 245, 244, 243, 242, 241, 240
BeamRows         = BeamRowsData + 8
BEAM_TOP         = 11            ; the cart's height at the top of its jump
        SAME_PAGE BeamRows-27+11, BeamRows+20
