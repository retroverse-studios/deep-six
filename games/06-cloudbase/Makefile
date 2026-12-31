# Cloudbase. `make` builds the ROM and runs the gates that do not need a
# person. See docs/04-verification-spec.md.

ROM     := build/cloudbase.bin
SYM     := build/cloudbase.sym
LST     := build/cloudbase.lst
SHARED  := ../../shared
DASM_INC := $(shell dirname $$(dirname $$(readlink -f $$(which dasm))))/machines/atari2600
SRC     := $(wildcard src/*.asm src/*.inc) $(wildcard $(SHARED)/*.inc) src/gfx.inc src/lift.inc
DASM    = dasm src/main.asm -Isrc -I$(SHARED) -I$(DASM_INC) -f3 -v0
PY      := python3
GATES   := $(PY) $(SHARED)/tools/gates.py --rules tools/timing.py --rom $(ROM) --sym $(SYM) --lst $(LST)

all: $(ROM) gates proof gate8

# The page of pictures the kernel reads.
src/gfx.inc: tools/make_gfx.py
	$(PY) tools/make_gfx.py src/gfx.inc

# The lift under a wingtip, from the model, so the two cannot differ.
src/lift.inc: tools/make_lift.py tools/air_model.py src/tune.inc
	$(PY) tools/make_lift.py src/lift.inc

# Gate 1 is here: the ROM must be exactly 4,096 bytes, and its code and
# tables must end by $FFDF. The second check reads the symbol file.
$(ROM): $(SRC)
	@mkdir -p build
	$(DASM) -o$(ROM) -l$(LST) -s$(SYM)
	@size=$$(wc -c < $(ROM)); \
	if [ $$size -ne 4096 ]; then \
		echo "gate 1 FAIL: ROM is $$size bytes, not 4096"; mv $(ROM) build/cloudbase-bad.bin; exit 1; \
	fi
	@end=$$(awk '$$1 == "CodeEnd" { print $$2 }' $(SYM)); \
	if [ $$((0x$$end)) -gt $$((0xFFE0)) ]; then \
		echo "gate 1 FAIL: the code ends at $$end, past ffe0, in bytes nothing may read"; \
		mv $(ROM) build/cloudbase-over.bin; exit 1; \
	fi

# Gates 1 to 5, full length: 100,000 frames over 20 seeds.
gates: $(ROM)
	$(GATES)

# The same gates over 20 seeds of 1,000 frames, for quick checks while working.
quick: $(ROM)
	$(GATES) --frames 1000

# Gate 6: render the named scenes with Gopher2600 and compare with the approved pictures.
pictures: $(ROM)
	$(PY) $(SHARED)/tools/scenes.py --rom $(ROM) --scenes tools/scenes.txt --out build/scenes

# Gate 7, on the model: every column climbs, every crossing can be made,
# the day is long enough, in every game.
proof:
	$(PY) tools/prove_air.py

# Gate 8: the ROM against the model, byte for byte, by every kind of player.
gate8: $(ROM)
	$(PY) tools/gate8.py $(ROM) $(SYM)

# The manual's pictures (manual/pictures): gate 6's approved frames, drawn
# by the ROM, scaled 5 across and 3 down.
manual:
	$(PY) tools/manual_pictures.py manual/pictures

# The sky's two constants, chosen from all 256 of each.
sky:
	$(PY) tools/find_sky.py

# The air, flown in a window on the Mac, from the model.
fly:
	$(PY) tools/fly.py

run: $(ROM)
	@echo "Stella keys: left and right steer, up brakes, down is the speed bar, fire is big ears."
	@echo "Space (fire) starts a run. F1 picks the game; F2 starts again (Fn held on a Mac laptop)."
	@echo "F5 sets the left difficulty to A, which narrows the columns above the gorge; F6 sets it back to B."
	stella $(ROM)

.PHONY: all gates quick pictures proof sky fly run gate8 manual
