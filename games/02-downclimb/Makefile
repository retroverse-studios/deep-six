# Downclimb. `make` builds the ROM and runs the gates that do not need a
# person. See docs/04-verification-spec.md.

ROM     := build/downclimb.bin
SYM     := build/downclimb.sym
LST     := build/downclimb.lst
SHARED  := ../../shared
DASM_INC := $(shell dirname $$(dirname $$(readlink -f $$(which dasm))))/machines/atari2600
SRC     := $(wildcard src/*.asm src/*.inc) $(wildcard $(SHARED)/*.inc) src/tables.inc
DASM    = dasm src/main.asm -Isrc -I$(SHARED) -I$(DASM_INC) -f3 -v0
PY      := python3
GATES   := $(PY) $(SHARED)/tools/gates.py --rom $(ROM) --sym $(SYM) --lst $(LST) --rules tools/timing.py

all: $(ROM) gates proof

# The ROM's tables: src/tables.inc.
src/tables.inc: tools/make_tables.py
	$(PY) tools/make_tables.py $@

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

# Gates 1 to 5, full length: 100,000 frames over 20 seeds.
gates: $(ROM)
	$(GATES)

# The same gates over 20 seeds of 1,000 frames, for quick checks while working.
quick: $(ROM)
	$(GATES) --frames 1000

# Gate 6: render the named scenes with Gopher2600 and compare with the approved pictures.
pictures: $(ROM)
	$(PY) $(SHARED)/tools/scenes.py --rom $(ROM) --scenes tools/scenes.txt --out build/scenes

# The kernel's test: random rooms drawn by Gopher2600 and compared, pixel by
# pixel, with what the RAM says the picture should be, and the collision
# latches with what the picture's pixels say.
sweep: $(ROM)
	$(PY) tools/cave_sweep.py $(ROM) $(SYM) --samples 300

# Gate 7: the shovel can be brought out of the model's cave, from both places.
proof:
	$(PY) tools/prove_cave.py

# Pictures of the cave from the model (cave/): the map, the proof's two
# routes, and screens drawn by this ROM's kernel from the model's bytes.
cave: $(ROM)
	$(PY) tools/cave_pictures.py $(ROM) $(SYM) cave

run: $(ROM)
	@echo "Stella keys: the arrows move the climber anywhere. Hold Space for random rooms."
	@echo "F2 brings back the first room (Fn held on a Mac laptop)."
	stella $(ROM)

.PHONY: all gates quick pictures sweep proof cave run
