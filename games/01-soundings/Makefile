# Soundings. `make` builds the ROM and runs the gates that do not need a
# person. See docs/04-verification-spec.md.

ROM     := build/soundings.bin
SYM     := build/soundings.sym
LST     := build/soundings.lst
SWEEP   := build/sweep.bin
SHARED  := ../../shared
DASM_INC := $(shell dirname $$(dirname $$(readlink -f $$(which dasm))))/machines/atari2600
SRC     := $(wildcard src/*.asm src/*.inc) $(wildcard $(SHARED)/*.inc) src/tables.inc src/pages.inc
DASM    = dasm src/main.asm -Isrc -I$(SHARED) -I$(DASM_INC) -f3 -v0
PY      := python3
GATES   := $(PY) $(SHARED)/tools/gates.py --rom $(ROM) --sym $(SYM) --lst $(LST) --rules tools/timing.py

all: $(ROM) gates proof gate8 ear

# The pages the wait shows, and the ending: their words, their letters and
# the manual's QR code. The code is made by segno.
src/pages.inc: tools/make_pages.py
	$(PY) tools/make_pages.py $@

# The ROM's tables: src/tables.inc and src/subrow.inc.
src/tables.inc: tools/make_tables.py
	$(PY) tools/make_tables.py $@

# Gate 1 is here: the ROM must be exactly 4,096 bytes, and its code and
# tables must end by $FFDF. The second check reads the symbol file.
$(ROM): $(SRC)
	@mkdir -p build
	$(DASM) -o$(ROM) -l$(LST) -s$(SYM)
	@size=$$(wc -c < $(ROM)); \
	if [ $$size -ne 4096 ]; then \
		echo "gate 1 FAIL: ROM is $$size bytes, not 4096"; mv $(ROM) build/soundings-bad.bin; exit 1; \
	fi
	@end=$$(awk '$$1 == "CodeEnd" { print $$2 }' $(SYM)); \
	if [ $$((0x$$end)) -gt $$((0xFFE0)) ]; then \
		echo "gate 1 FAIL: the code ends at $$end, past ffe0, in bytes nothing may read"; \
		mv $(ROM) build/soundings-over.bin; exit 1; \
	fi

# The kernel test, built with SWEEP: no game, and everything at random
# every frame while fire is held.
$(SWEEP): $(SRC)
	@mkdir -p build
	$(DASM) -DSWEEP=1 -o$(SWEEP) -lbuild/sweep.lst -sbuild/sweep.sym

# Gates 1 to 5, full length: 100,000 frames over 20 seeds.
gates: $(ROM)
	$(GATES)

# The same gates over 20 seeds of 1,000 frames, for quick checks while working.
quick: $(ROM)
	$(GATES) --frames 1000

# Gate 6: render the named scenes with Gopher2600 and compare with the approved pictures.
pictures: $(ROM) $(SWEEP)
	$(PY) $(SHARED)/tools/scenes.py --rom $(ROM) --scenes tools/scenes.txt --out build/scenes
	$(PY) $(SHARED)/tools/scenes.py --rom $(SWEEP) --scenes tools/scenes-sweep.txt --out build/scenes

# The kernel's test: random trenches drawn by Gopher2600 and compared, pixel
# by pixel, with what the RAM says the picture should be, and the collision
# latches with what the picture's pixels say.
sweep: $(SWEEP)
	$(PY) tools/trench_sweep.py $(SWEEP) build/sweep.sym --samples 300

# Gate 7: the whole trench can be dived, on the model.
proof: $(ROM)
	$(PY) tools/prove_trench.py $(ROM) $(SYM)

# Gate 8: the ROM against the model, byte for byte, every frame.
gate8: $(ROM)
	$(PY) tools/gate8.py $(ROM) $(SYM)

# The play-by-ear test: a dive by a player given only the two sound channels.
ear: $(ROM)
	$(PY) tools/by_ear.py $(ROM) $(SYM)

# The manual's pictures (manual/pictures): gate 6's approved frames and a
# chart of the whole trench from the model. hub/build.py makes the site's
# copy of the manual, the pictures and the ROM.
manual: $(ROM)
	$(PY) tools/manual_pictures.py $(ROM) $(SYM) manual/pictures

run: $(ROM)
	@echo "Stella keys: Space starts a dive, and in a dive it pings. Left and right steer."
	@echo "Up slows the dive and Down doubles it. F1 picks the game, F2 restarts"
	@echo "(Fn held on a Mac laptop)."
	stella $(ROM)

.PHONY: all gates quick pictures sweep proof gate8 ear manual run
