# Rail Ghost. `make` builds the ROM and runs the gates that do not need a
# person. See docs/04-verification-spec.md.

ROM     := build/railghost.bin
SYM     := build/railghost.sym
LST     := build/railghost.lst
SWEEP   := build/sweep.bin
SHARED  := ../../shared
DASM_INC := $(shell dirname $$(dirname $$(readlink -f $$(which dasm))))/machines/atari2600
SRC     := $(wildcard src/*.asm src/*.inc) $(wildcard $(SHARED)/*.inc) src/objects.inc src/tables.inc
DASM    = dasm src/main.asm -Isrc -I$(SHARED) -I$(DASM_INC) -f3 -v0
PY      := python3
GATES   := $(PY) $(SHARED)/tools/gates.py --rules tools/timing.py
ON_ROM  := --rom $(ROM) --sym $(SYM) --lst $(LST)
ON_SWEEP := --rom $(SWEEP) --sym build/sweep.sym --lst build/sweep.lst

all: $(ROM) $(SWEEP) gates proof ride gate8

# The lane objects' pictures, and the jump's arc and the slide from tune.inc.
src/objects.inc src/tables.inc: tools/make_tables.py src/tune.inc
	$(PY) tools/make_tables.py src/objects.inc src/tables.inc

# Gate 1 is here: the ROM must be exactly 4,096 bytes, and its code and
# tables must end by $FFDF. The second check reads the symbol file.
$(ROM): $(SRC)
	@mkdir -p build
	$(DASM) -o$(ROM) -l$(LST) -s$(SYM)
	@size=$$(wc -c < $(ROM)); \
	if [ $$size -ne 4096 ]; then \
		echo "gate 1 FAIL: ROM is $$size bytes, not 4096"; mv $(ROM) build/railghost-bad.bin; exit 1; \
	fi
	@end=$$(awk '$$1 == "CodeEnd" { print $$2 }' $(SYM)); \
	if [ $$((0x$$end)) -gt $$((0xFFE0)) ]; then \
		echo "gate 1 FAIL: the code ends at $$end, past ffe0, in bytes nothing may read"; \
		mv $(ROM) build/railghost-over.bin; exit 1; \
	fi

# The kernel test, built with SWEEP: everything at random every frame while
# fire is held.
$(SWEEP): $(SRC)
	@mkdir -p build
	$(DASM) -DSWEEP=1 -o$(SWEEP) -lbuild/sweep.lst -sbuild/sweep.sym

# Gates 1 to 5, full length: 100,000 frames over 20 seeds. On the ROM, and on
# the SWEEP build, whose random states reach every kind, copy count, place,
# light and height every frame fire is held.
gates: $(ROM) $(SWEEP)
	$(GATES) $(ON_ROM)
	$(GATES) $(ON_SWEEP)

# The same gates over 20 seeds of 1,000 frames, for quick checks while working.
quick: $(ROM) $(SWEEP)
	$(GATES) $(ON_ROM) --frames 1000
	$(GATES) $(ON_SWEEP) --frames 1000

# Gate 6: render the named scenes with Gopher2600 and compare with the approved pictures.
pictures: $(ROM) $(SWEEP)
	$(PY) $(SHARED)/tools/scenes.py --rom $(ROM) --scenes tools/scenes.txt --out build/scenes
	$(PY) $(SHARED)/tools/scenes.py --rom $(SWEEP) --scenes tools/scenes-sweep.txt --out build/scenes

# The kernel's test: random lanes drawn by Gopher2600 and compared, pixel by
# pixel, with what the RAM says the picture should be, and the collision
# latches with what the picture's pixels say.
sweep: $(SWEEP)
	$(PY) tools/lane_sweep.py $(SWEEP) build/sweep.sym --samples 300

# Gate 7, on the model: each game's line can be ridden, from every lane the
# cart can be in, with no barricade reached without its junction and no
# lane needing two objects on the screen. It keeps a way through each line.
proof:
	$(PY) tools/prove_track.py --route build/routes

# The same, and the LFSR's whole period of 65,535 segments: about a minute.
walk:
	$(PY) tools/prove_track.py --route build/routes --walk

# Each way through ridden on the model, and again with every press early.
ride: proof
	$(PY) tools/ride_route.py build/routes

# Gate 8: the ROM against the model, byte for byte, every frame.
gate8: $(ROM) proof
	$(PY) tools/gate8.py $(ROM) $(SYM)

# Charts of the four lines (track/), for the author.
track: proof
	$(PY) tools/track_pictures.py track build/routes

run: $(ROM)
	@echo "Stella keys: Space starts a run and takes a junction, up jumps, down ducks."
	@echo "F1 picks the game, F2 starts again (Fn held on a Mac laptop)."
	stella $(ROM)

.PHONY: all gates quick pictures sweep proof walk ride gate8 track run
