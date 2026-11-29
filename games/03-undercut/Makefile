# Undercut. `make` builds the spike's ROM and runs the gates that do not
# need a person. See docs/04-verification-spec.md and SPEC.md, section 11.

ROM     := build/undercut.bin
SYM     := build/undercut.sym
LST     := build/undercut.lst
SHARED  := ../../shared
DASM_INC := $(shell dirname $$(dirname $$(readlink -f $$(which dasm))))/machines/atari2600
SRC     := $(wildcard src/*.asm src/*.inc) $(wildcard $(SHARED)/*.inc) src/tables.inc
DASM    = dasm src/main.asm -Isrc -I$(SHARED) -I$(DASM_INC) -f3 -v0
PY      := python3
GATES   := $(PY) $(SHARED)/tools/gates.py --rom $(ROM) --sym $(SYM) --lst $(LST) --rules tools/timing.py

all: $(ROM) gates

src/tables.inc: tools/make_tables.py
	$(PY) tools/make_tables.py $@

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

# Gates 1 to 5, full length: 100,000 frames over 20 seeds.
gates: $(ROM)
	$(GATES)

# The same gates over 20 seeds of 1,000 frames, for quick checks while working.
quick: $(ROM)
	$(GATES) --frames 1000

# Gate 6: render the named scenes with Gopher2600 and compare with the approved pictures.
pictures: $(ROM)
	$(PY) $(SHARED)/tools/scenes.py --rom $(ROM) --scenes tools/scenes.txt --out build/scenes

# The spike's own test: random grids drawn by Gopher2600 and compared, pixel
# by pixel, with what the RAM says the picture should be.
sweep: $(ROM)
	$(PY) tools/grid_sweep.py $(ROM) $(SYM) --samples 200

run: $(ROM)
	@echo "Stella keys: arrows move the digger a cell. Hold Space for a new random grid"
	@echo "every frame. F2 makes new rows. The picture scrolls by itself."
	stella $(ROM)

.PHONY: all gates quick pictures sweep run
