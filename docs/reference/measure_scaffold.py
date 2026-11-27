import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "stellas-evolution", "games", "01-stella-was-alone", "tools"))
from headless import Machine, symbols
rom = open(sys.argv[1], "rb").read()
sym = symbols(sys.argv[2])
print("rom bytes", len(rom), "code+data end", hex(sym["P1Gfx"] + 8), "used", sym["P1Gfx"] + 8 - 0xF000 + 4)
class M(Machine):
    def __init__(s, rom):
        super().__init__(rom); s.log = []
    def write(s, addr, v):
        if addr in (0x1B, 0x1C, 0x0D, 0x0E, 0x0F, 0x01, 0x00, 0x2A):
            s.log.append((addr, s.linepos + 3, v))   # sta zp: lands at end of 3rd cycle
        super().write(addr, v)
m = M(rom)
loop = sym["MainLoop"]
while m.pc != loop: m.step()
names = {0x1B:"GRP0",0x1C:"GRP1",0x0D:"PF0",0x0E:"PF1",0x0F:"PF2",0x01:"VBLANK",0x00:"VSYNC",0x2A:"HMOVE"}
for frame in range(6):
    m.wsyncs.clear(); m.log.clear()
    m.m[0x84] = 20; m.m[0x86] = 20      # p0X, p1X irrelevant to timing
    first = True
    while True:
        if m.pc == loop and not first: break
        first = False
        m.step()
    lines = sum(idx // 76 + 1 for _, idx, _ in m.wsyncs)
    worst = max(idx for _, idx, w in m.wsyncs if not w and idx < 200)
    g0 = sorted({c for a, c, v in m.log if a == 0x1B}); g1 = sorted({c for a, c, v in m.log if a == 0x1C})
    pf = {names[a]: sorted({c for aa, c, v in m.log if aa == a}) for a in (0x0D, 0x0E, 0x0F)}
    over = [idx for _, idx, w in m.wsyncs if idx >= 76]
    print(f"frame {frame}: scanlines={lines} wsyncs={len(m.wsyncs)} GRP0@{g0} GRP1@{g1} PF={pf} long-segments={over[:6]}")
