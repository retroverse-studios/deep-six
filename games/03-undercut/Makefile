# Undercut. `make` builds the ROM and runs the gates that do not need a
# person. See docs/04-verification-spec.md.

ROM     := build/undercut.bin
SYM     := build/undercut.sym
LST     := build/undercut.lst
SWEEP   := build/sweep.bin
SHARED  := ../../shared
DASM_INC := $(shell dirname $$(dirname $$(readlink -f $$(which dasm))))/machines/atari2600
SRC     := $(wildcard src/*.asm src/*.inc) $(wildcard $(SHARED)/*.inc) src/tables.inc src/rules.inc src/pages.inc
DASM    = dasm src/main.asm -Isrc -I$(SHARED) -I$(DASM_INC) -f3 -v0
PY      := python3
GATES   := $(PY) $(SHARED)/tools/gates.py --rom $(ROM) --sym $(SYM) --lst $(LST) --rules tools/timing.py

all: $(ROM) gates proof dig gate8

# The kernel's tables, and the rules' numbers from the model.
# The pages the wait shows, and the ending: their words, their letters and
# the manual's QR code. The code is made by segno.
src/pages.inc: tools/make_pages.py
	$(PY) tools/make_pages.py $@

src/tables.inc src/rules.inc: tools/make_tables.py tools/undercut_model.py
	$(PY) tools/make_tables.py src/tables.inc

# Gate 1 is here: the ROM must be exactly 4,096 bytes, and its code and
# tables must end by $FFDF. The second check reads the symbol file.
$(ROM): $(SRC)
	@mkdir -p build
	$(DASM) -o$(ROM) -l$(LST) -s$(SYM)
	@size=$$(wc -c < $(ROM)); \
	if [ $$size -ne 4096 ]; then \
		echo "gate 1 FAIL: ROM is $$size bytes, not 4096"; mv $(ROM) build/undercut-bad.bin; exit 1; \
	fi
	@end=$$(awk '$$1 == "CodeEnd" { print $$2 }' $(SYM)); \
	if [ $$((0x$$end)) -gt $$((0xFFE0)) ]; then \
		echo "gate 1 FAIL: the code ends at $$end, past ffe0, in bytes nothing may read"; \
		mv $(ROM) build/undercut-over.bin; exit 1; \
	fi

# The kernel test, built with SWEEP: the spike's logic, no game.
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

# The game's scenes for gate 6, found by playing the model. Run it after a
# rule changes, then look at the pictures and approve them again.
scenes:
	$(PY) tools/manual_scenes.py > tools/scenes.txt

# The kernel's test: random grids drawn by Gopher2600 and compared, pixel
# by pixel, with what the RAM says the picture should be.
sweep: $(SWEEP)
	$(PY) tools/grid_sweep.py $(SWEEP) build/sweep.sym --samples 200

# Gate 7: the shaft can be dug through, and the model keeps its rules.
proof:
	$(PY) tools/prove_rows.py

# A careful digger breaks through, on the model.
dig:
	$(PY) tools/dig_route.py

# Gate 8: the ROM against the model, byte for byte, every frame.
gate8: $(ROM)
	$(PY) tools/gate8.py $(ROM) $(SYM)

# Pictures of the model for the author: the whole shaft and a minute of digging.
shaft-pictures:
	$(PY) tools/model_pictures.py shaft

# The manual's pictures: gate 6's approved frames, and the map of the shaft.
manual:
	$(PY) tools/manual_pictures.py manual/pictures

run: $(ROM)
	@echo "Stella keys: the arrow keys dig and move a cell at a time. Space starts a game,"
	@echo "and held with left or right pushes a boulder."
	@echo "F1 picks the game, F2 restarts (Fn held on a Mac laptop)."
	stella $(ROM)

.PHONY: all gates quick pictures scenes sweep proof dig gate8 shaft-pictures manual run
