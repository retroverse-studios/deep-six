"""Cloudbase: fly the model, before any of it is in the cartridge.

    python3 tools/fly.py            game 1
    python3 tools/fly.py --game 3   game 3, the shortest day

The air, the wing, the gorge's rock, the birds and the variometer are the
model's own (tools/air_model.py), run 60 times a second. The picture is
drawn the 2600's size, four times as wide and twice as tall, as a guide to
what the cartridge will show. It is not the cartridge's picture.

Keys
    left, right    turn to fly that way. The wing never stops
    up             brake: slower, and sinks less
    down           speed bar: faster, and sinks more
    space          big ears: sink fast. Also starts a run
    1, 2, 3        choose the game: 7:00, 5:30 or 4:00 of daylight
    R              start again
    A              show the air: green lifts, red sinks
    P              pause
    Q or Esc       quit

The variometer plays through ffplay if it is installed. It beeps while you
climb, faster and higher as the climb gets stronger, is quiet when you hold
level, and drones while you sink.
"""
import argparse
import glob
import os
import shutil
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import air_model as m  # noqa: E402


def _find_tcl():
    """In a virtual environment made by uv, Tk looks for its own files in the
    wrong folder and will not start. Point it at the Python it came from."""
    for var, pattern, marker in (("TCL_LIBRARY", "tcl8*", "init.tcl"), ("TK_LIBRARY", "tk8*", "tk.tcl")):
        if var in os.environ:
            continue
        for folder in sorted(glob.glob(os.path.join(sys.base_prefix, "lib", pattern))):
            if os.path.exists(os.path.join(folder, marker)):
                os.environ[var] = folder
                break


_find_tcl()
import tkinter as tk  # noqa: E402

# Stella's NTSC colours, by hue (high nibble) and light (bits 1 to 3).
NTSC = [
    "000000 404040 6c6c6c 909090 b0b0b0 c8c8c8 dcdcdc ececec",
    "444400 646410 848424 a0a034 b8b840 d0d050 e8e85c fcfc68",
    "702800 844414 985c28 ac783c bc8c4c cca05c dcb468 ecc878",
    "841800 983418 ac5030 c06848 d0805c e09470 eca880 fcbc94",
    "880000 9c2020 b03c3c c05858 d07070 e08888 eca0a0 fcb4b4",
    "78005c 8c2074 a03c88 b0589c c070b0 d084c0 dc9cd0 ecb0e0",
    "480078 602090 783ca4 8c58b8 a070cc b484dc c49cec d4b0fc",
    "140084 302098 4c3cac 6858c0 7c70d0 9488e0 a8a0ec bcb4fc",
    "000088 1c209c 3840b0 505cc0 6874d0 7c8ce0 90a4ec a4b8fc",
    "00187c 1c3890 3854a8 5070bc 6888cc 7c9cdc 90b4ec a4c8fc",
    "002c5c 1c4c78 386890 5084ac 689cc0 7cb4d4 90cce8 a4e0fc",
    "003c2c 1c5c48 387c64 509c80 68b494 7cd0ac 90e4c0 a4fcd4",
    "003c00 205c20 407c40 5c9c5c 74b474 8cd08c a4e4a4 b8fcb8",
    "143800 345c1c 507c38 6c9850 84b468 9ccc7c b4e490 c8fca4",
    "2c3000 4c501c 687034 848c4c 9ca864 b4c078 ccd488 e0ec9c",
    "442800 644818 846830 a08444 b89c58 d0b46c e8cc7c fce08c",
]


def rgb(code):
    return "#" + NTSC[code >> 4].split()[(code >> 1) & 7]


# The sky by stage, and as the day runs out: four steps toward sunset.
SKY = [
    [0xF8, 0xF8, 0xF8, 0x9C, 0x9C, 0x9A, 0x9A, 0x98, 0x98, 0x96, 0x96, 0x94, 0x94, 0x92, 0x0C, 0x0C],
    [0xF6, 0xF6, 0xF6, 0x7C, 0x7C, 0x7A, 0x7A, 0x78, 0x78, 0x76, 0x76, 0x74, 0x74, 0x72, 0x5C, 0x5C],
    [0x26, 0x26, 0x26, 0x5A, 0x5A, 0x58, 0x58, 0x56, 0x56, 0x54, 0x54, 0x52, 0x52, 0x52, 0x4A, 0x4A],
    [0x34, 0x34, 0x34, 0x46, 0x46, 0x44, 0x44, 0x42, 0x42, 0x42, 0x42, 0x40, 0x40, 0x40, 0x38, 0x38],
]
SKY_TOP = [0x80, 0x70, 0x60, 0x40]
ROCK = 0xF2
WING = 0x46
FIGURE = 0x1C
LINES = 0x06
CLOUD = 0x0E

SX, SY = 4, 2                           # a 2600 pixel, in window pixels
ROWS = 180                              # 90 pairs of play
PILOT_ROW = 116                         # two thirds down
STRIP = 24


class Sound:
    """The 2600's channel 1, played from its three registers through ffplay."""
    RATE = 22050

    def __init__(self):
        self.p = None
        self.phase = 0.0
        if shutil.which("ffplay"):
            self.p = subprocess.Popen(
                ["ffplay", "-nodisp", "-loglevel", "quiet", "-f", "s16le", "-ar", str(self.RATE),
                 "-ch_layout", "mono", "-fflags", "nobuffer", "-probesize", "32", "-analyzeduration", "0",
                 "-i", "-"], stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
        self.t0 = time.perf_counter()
        self.sent = 0

    def play(self, audc, audf, audv):
        if not self.p:
            return
        want = int((time.perf_counter() - self.t0 + 0.06) * self.RATE)
        n = max(0, min(want - self.sent, self.RATE // 10))
        if not n:
            return
        div = 6 if audc in (12, 13, 14, 15) else 2
        freq = 31440 / (div * (audf + 1))
        amp = int(audv * 600)
        step = freq / self.RATE
        out = bytearray()
        ph = self.phase
        hi = amp.to_bytes(2, "little", signed=True)
        lo = (-amp).to_bytes(2, "little", signed=True)
        for _ in range(n):
            out += hi if ph < 0.5 else lo
            ph += step
            if ph >= 1.0:
                ph -= 1.0
        self.phase = ph
        self.sent += n
        try:
            self.p.stdin.write(out)
            self.p.stdin.flush()
        except (BrokenPipeError, OSError):
            self.p = None

    def close(self):
        if self.p:
            try:
                self.p.stdin.close()
            except OSError:
                pass
            self.p.terminate()


class Window:
    def __init__(self, game):
        self.root = tk.Tk()
        self.root.title("Cloudbase: fly the air (the model)")
        self.root.configure(bg="black")
        self.c = tk.Canvas(self.root, width=160 * SX, height=(ROWS + STRIP) * SY, bg="black",
                           highlightthickness=0)
        self.c.pack()
        self.info = tk.Label(self.root, fg="#c8c8c8", bg="black", font=("Menlo", 13), anchor="w",
                             justify="left")
        self.info.pack(fill="x", padx=8, pady=4)
        self.keys = set()
        self.root.bind("<KeyPress>", self.down)
        self.root.bind("<KeyRelease>", lambda e: self.keys.discard(e.keysym))
        self.root.protocol("WM_DELETE_WINDOW", self.quit)
        self.game = m.Game(game - 1)
        self.show_air = False
        self.paused = False
        self.sound = Sound()
        self.next = time.perf_counter()
        self.root.after(10, self.tick)

    def down(self, e):
        k = e.keysym
        self.keys.add(k)
        g = self.game
        if k in ("q", "Q", "Escape"):
            self.quit()
        elif k in ("1", "2", "3"):
            self.game = m.Game(int(k) - 1)
        elif k in ("r", "R"):
            g.new_run(m.WAIT)
        elif k in ("a", "A"):
            self.show_air = not self.show_air
        elif k in ("p", "P"):
            self.paused = not self.paused
        elif k in ("space", "Return") and g.gState in (m.WAIT, m.TOP, m.OVER):
            g.new_run(m.PLAY)

    def quit(self):
        self.sound.close()
        self.root.destroy()

    def tick(self):
        now = time.perf_counter()
        steps = 0
        while self.next <= now and steps < 4:
            if not self.paused:
                k = self.keys
                self.game.frame(left="Left" in k, right="Right" in k, up="Up" in k, down="Down" in k,
                                fire="space" in k and self.game.gState == m.PLAY)
            self.next += 1 / 60
            steps += 1
        if steps == 4:
            self.next = now + 1 / 60
        g = self.game
        self.sound.play(g.audc1, g.audf1, 0 if self.paused else g.audv1)
        self.draw()
        self.root.after(max(1, int((self.next - time.perf_counter()) * 1000)), self.tick)

    # ---- the picture ----
    def rect(self, x0, r0, x1, r1, code, tag=""):
        if x1 > x0 and r1 > r0:
            self.c.create_rectangle(x0 * SX, r0 * SY, x1 * SX, r1 * SY, fill=rgb(code), width=0)

    def draw(self):
        g = self.game
        c = self.c
        c.delete("all")
        phase = min(3, ((256 - g.day_left()) * 4) >> 8)
        top = g.band * m.BAND_LINES + g.line + PILOT_ROW   # the world line at row 0
        front = []
        r = 0
        while r < ROWS:
            w = top - r
            band, line = divmod(w, m.BAND_LINES)
            r1 = min(ROWS, r + line + 1)                     # this band's rows on the screen
            if band >= m.TOP_BAND:
                sky = SKY_TOP[phase]
            elif band < m.START_BAND:
                sky = ROCK
            else:
                sky = SKY[phase][band // 16]
            self.rect(0, r, 160, r1, sky)
            if m.START_BAND <= band < m.GORGE_TOP:
                sl, sr = m.spurs(band)
                rock = 0x46 if g.bump & 4 else ROCK   # pushed off the rock: it flashes
                self.rect(0, r, m.WALL + sl, r1, rock)
                self.rect(160 - m.WALL - sr, r, 160, r1, rock)
            if band == m.START_BAND and r1 - r > 8:          # the mine mouth, in the left wall
                self.rect(4, r1 - 8, 16, r1, 0x00)
            mid = r1 - m.BAND_LINES // 2
            if self.show_air and m.START_BAND <= band < m.TOP_BAND:
                for x in range(0, 160, 4):
                    v = m.lift_at(band, x)
                    if v:
                        code = 0xC8 if v > 0 else 0x44
                        self.rect(x, mid - 1, x + 2, mid + 1, code)
            if band == g.floor > m.START_BAND:            # game 1: the cloud floor, a faint line
                for x in range(0, 160, 8):
                    self.rect(x, r1 - 1, x + 4, r1, 0x00)
            if 0 <= band < m.TOP_BAND:
                bx = m.bird_x(band, g.frameCnt)
                if bx is not None:
                    front.append(("bird", bx, mid))
                for s in (band // 16,):
                    if band == 16 * s + 15 and s >= 3:
                        col = m.column(s, band)
                        if col:
                            front.append(("cap", col[0], r1 - m.BAND_LINES + 2))
                if band >= m.EAGLES_TOP:
                    h = m.hash8(band, m.T["HASH_BAND"])
                    front.append(("wisp", (h * 7) % 160, r1 - 6 - (h & 7)))
                    front.append(("wisp", (h * 13 + 80) % 160, r1 - 16 + (h >> 5)))
            r = r1
        self.pilot()
        for kind, x, row in front:
            for dx in (-160, 0, 160):
                xx = x + dx
                if kind == "bird":
                    self.rect(xx - 2, row - 1, xx - 1, row, 0x00)
                    self.rect(xx - 1, row, xx + 1, row + 1, 0x00)
                    self.rect(xx + 1, row - 1, xx + 2, row, 0x00)
                elif kind == "cap":
                    self.rect(xx - 10, row + 2, xx + 10, row + 6, CLOUD)
                    self.rect(xx - 6, row, xx + 6, row + 2, CLOUD)
                else:
                    self.rect(xx - 12, row, xx + 12, row + 4, 0x0C)
        self.strip(phase)
        self.text()

    def pilot(self):
        g = self.game
        r = PILOT_ROW
        for dx in (-160, 0, 160):
            x = g.x + dx
            if g.collapse:
                self.rect(x - 3, r - 4, x + 4, r, WING)
            else:
                lt = 2 if g.pose == 1 else 0                # the high tip
                rt = 2 if g.pose == 2 else 0
                self.rect(x - 5, r - 6, x + 6, r - 4, WING)
                self.rect(x - 7, r - 4 - lt, x, r - 2 - lt, WING)
                self.rect(x, r - 4 - rt, x + 9, r - 2 - rt, WING)
                self.rect(x - 7, r - 2 - lt, x - 5, r - lt, WING)
                self.rect(x + 7, r - 2 - rt, x + 9, r - rt, WING)
                self.rect(x - 5, r, x - 4, r + 4, LINES)
                self.rect(x + 5, r, x + 6, r + 4, LINES)
            self.rect(x - 1, r + 4, x + 2, r + 10, FIGURE)

    def strip(self, phase):
        g = self.game
        r = ROWS + 6
        self.rect(16, r, 144, r + 1, 0x1A)
        self.rect(16, r + 6, 144, r + 7, 0x1A)
        fill = 128 * max(0, min(g.band, m.TOP_BAND) - m.START_BAND) // (m.TOP_BAND - m.START_BAND)
        self.rect(16, r + 1, 16 + fill, r + 6, 0x1A)
        self.rect(16, r + 10, 16 + 128 * g.day_left() // 256, r + 12, [0x2A, 0x38, 0x46, 0x44][phase])

    def text(self):
        g = self.game
        s, f = g.dayS, g.dayF
        state = {m.WAIT: "space to fly", m.PLAY: "", m.CRASH: "rock! 15 seconds lost",
                 m.TOP: "out on top of the cloud", m.OVER: "the sun is down"}[g.gState]
        mode = ["", "brake", "speed bar", "big ears"][g.mode] if g.gState == m.PLAY else ""
        climb = g.vy / 256 * 60 * 2
        self.info.config(text=f"game {g.variation + 1}   {g.feet():6,} ft   {s // 60}:{s % 60:02d} left   "
                              f"{m.LAYER_NAMES[m.layer(min(g.band, 250))]}   {climb:+5.0f} ft/s   "
                              f"{'collapsed  ' if g.collapse else ''}{mode}  {state}")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--game", type=int, default=1, choices=(1, 2, 3))
    args = ap.parse_args()
    w = Window(args.game)
    w.root.mainloop()


if __name__ == "__main__":
    main()
