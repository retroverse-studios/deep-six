# Downclimb. `make` builds the ROM and runs the gates that do not need a
# person. See docs/04-verification-spec.md.

ROM     := build/downclimb.bin
SYM     := build/downclimb.sym
LST     := build/downclimb.lst
SWEEP   := build/sweep.bin
SHARED  := ../../shared
DASM_INC := $(shell dirname $$(dirname $$(readlink -f $$(which dasm))))/machines/atari2600
SRC     := $(wildcard src/*.asm src/*.inc) $(wildcard $(SHARED)/*.inc) src/tables.inc src/cave.inc src/pages.inc
DASM    = dasm src/main.asm -Isrc -I$(SHARED) -I$(DASM_INC) -f3 -v0
PY      := python3
GATES   := $(PY) $(SHARED)/tools/gates.py --rom $(ROM) --sym $(SYM) --lst $(LST) --rules tools/timing.py

all: $(ROM) gates proof walk gate8

# The ROM's tables: the ledges' patterns, and the cave's numbers from the model.
# The pages the wait shows, and the ending: their words and letters.
src/pages.inc: tools/make_pages.py
	$(PY) tools/make_pages.py $@

src/tables.inc src/cave.inc: tools/make_tables.py tools/downclimb_model.py
	$(PY) tools/make_tables.py src/tables.inc

# Gate 1 is here: the ROM must be exactly 4,096 bytes, and its code and
# tables must end by $FFDF. The second check reads the symbol file.
$(ROM): $(SRC)
	@mkdir -p build
	$(DASM) -o$(ROM) -l$(LST) -s$(SYM)
	@size=$$(wc -c < $(ROM)); \
	if [ $$size -ne 4096 ]; then \
		echo "gate 1 FAIL: ROM is $$size bytes, not 4096"; mv $(ROM) build/downclimb-bad.bin; exit 1; \
	fi
	@end=$$(awk '$$1 == "CodeEnd" { print $$2 }' $(SYM)); \
	if [ $$((0x$$end)) -gt $$((0xFFE0)) ]; then \
		echo "gate 1 FAIL: the code ends at $$end, past ffe0, in bytes nothing may read"; \
		mv $(ROM) build/downclimb-over.bin; exit 1; \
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

# The kernel's test: random rooms drawn by Gopher2600 and compared, pixel by
# pixel, with what the RAM says the picture should be, and the collision
# latches with what the picture's pixels say.
sweep: $(SWEEP)
	$(PY) tools/cave_sweep.py $(SWEEP) build/sweep.sym --samples 300

# Gate 7: the shovel can be brought out of the model's cave, from both places,
proof:
	$(PY) tools/prove_cave.py

# and the proof's routes can be walked with a stick and a button, on the model.
walk:
	$(PY) tools/walk_route.py

# Gate 8: the ROM against the model, byte for byte, every frame.
gate8: $(ROM)
	$(PY) tools/gate8.py $(ROM) $(SYM)

# Pictures of the cave from the model (cave/): the map, the proof's two
# routes, and screens drawn by the test ROM's kernel from the model's bytes.
cave: $(SWEEP)
	$(PY) tools/cave_pictures.py $(SWEEP) build/sweep.sym cave

# The manual's pictures (manual/pictures): gate 6's approved frames and the
# cave's map.
manual: cave
	$(PY) tools/manual_pictures.py manual/pictures

run: $(ROM)
	@echo "Stella keys: left and right walk. Space jumps. Up and down climb a ladder or a rope."
	@echo "Down at the edge of a hole hangs a rope. F1 picks the game, F2 restarts"
	@echo "(Fn held on a Mac laptop)."
	stella $(ROM)

.PHONY: all gates quick pictures sweep proof walk gate8 cave manual run
