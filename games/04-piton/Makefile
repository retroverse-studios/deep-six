# Piton. `make` builds the ROM and runs the gates that do not need a
# person. See docs/04-verification-spec.md.

ROM     := build/piton.bin
SYM     := build/piton.sym
LST     := build/piton.lst
SHARED  := ../../shared
DASM_INC := $(shell dirname $$(dirname $$(readlink -f $$(which dasm))))/machines/atari2600
SRC     := $(wildcard src/*.asm src/*.inc) $(wildcard $(SHARED)/*.inc) src/tables.inc
DASM    = dasm src/main.asm -Isrc -I$(SHARED) -I$(DASM_INC) -f3 -v0
PY      := python3
GATES   := $(PY) $(SHARED)/tools/gates.py --rom $(ROM) --sym $(SYM) --lst $(LST) --rules tools/timing.py

all: $(ROM) gates proof gate8

# The ROM's constants and tables come from the physics model.
src/tables.inc: tools/piton_model.py tools/make_tables.py
	$(PY) tools/make_tables.py $@

# M1's rope test, built with ROPETEST: no physics, the test pattern instead.
build/ropetest.bin: $(SRC)
	@mkdir -p build
	$(DASM) -DROPETEST=1 -obuild/ropetest.bin -lbuild/ropetest.lst -sbuild/ropetest.sym

# Gate 1 is here: the ROM must be exactly 4,096 bytes, and its code and
# tables must end by $FFDF. The second check reads the symbol file: inside
# the assembler it fired on an early pass, when the sizes are not yet final.
$(ROM): $(SRC)
	@mkdir -p build
	$(DASM) -o$(ROM) -l$(LST) -s$(SYM)
	@size=$$(wc -c < $(ROM)); \
	if [ $$size -ne 4096 ]; then \
		echo "gate 1 FAIL: ROM is $$size bytes, not 4096"; rm -f $(ROM); exit 1; \
	fi
	@end=$$(awk '$$1 == "CodeEnd" { print $$2 }' $(SYM)); \
	if [ $$((0x$$end)) -gt $$((0xFFE0)) ]; then \
		echo "gate 1 FAIL: the code ends at $$end, past ffe0, in bytes nothing may read"; \
		mv $(ROM) build/piton-over.bin; exit 1; \
	fi

# Gates 1 to 5, full length: 100,000 frames over 20 seeds.
gates: $(ROM)
	$(GATES)

# The same gates over 20 seeds of 1,000 frames, for quick checks while working.
quick: $(ROM)
	$(GATES) --frames 1000

# Checks the checkers: each gate must catch a ROM broken on purpose.
selftest:
	$(PY) $(SHARED)/tools/selftest.py

# Gate 6: render the named scenes with Gopher2600 and compare with the approved pictures.
pictures: $(ROM) build/ropetest.bin
	$(PY) $(SHARED)/tools/scenes.py --rom $(ROM) --scenes tools/scenes.txt --out build/scenes
	$(PY) $(SHARED)/tools/scenes.py --rom build/ropetest.bin --scenes tools/scenes-ropetest.txt --out build/scenes

# M1's test: 200 ropes drawn by Gopher2600 and measured against the true line.
sweep: build/ropetest.bin
	$(PY) tools/rope_sweep.py build/ropetest.bin build/ropetest.sym --samples 200

# Gate 7: every room crossed both ways on the model. Its crossings are
# replayed on the ROM by gate 8.
proof: build/proof.json
build/proof.json: tools/piton_model.py tools/prove_rooms.py
	@mkdir -p build
	$(PY) tools/prove_rooms.py $@ || (mv $@ build/proof-failed.json; exit 1)

# Gate 8: the ROM against the physics model, frame by frame, and gate 7's
# crossings replayed on the ROM.
gate8: $(ROM) build/proof.json
	$(PY) tools/gate8.py $(ROM) $(SYM)

# The manual's pictures (manual/pictures): gate 6's approved frames, drawn
# by the ROM, and the map of the Hollow from the model. Then the site's copy
# of the manual, the pictures and the ROM (hub/build.py).
manual: $(ROM)
	$(PY) tools/manual_pictures.py manual/pictures
	$(PY) ../../hub/build.py

# M2: the physics model's pictures and numbers, for the author (build/model).
model:
	$(PY) tools/model_report.py build/model

run: $(ROM)
	@echo "Stella keys: Space is fire, and starts a game. Arrows move. F1 picks the game,"
	@echo "F2 restarts at any time (Fn+F1 and Fn+F2 on a Mac laptop)."
	stella $(ROM)

clean:
	rm -rf build

.PHONY: all gates proof gate8 quick selftest pictures sweep model manual run clean
