#!/usr/bin/env python3
"""Gate 8 for Soundings: the ROM against the model, byte for byte.

    python3 tools/gate8.py build/soundings.bin build/soundings.sym [--frames 4000] [--seeds 8]

Plays the same input on the ROM, in shared/tools/vcs.py, and on
tools/soundings_model.py, and after every frame compares every byte of
the game's state: the trench's 16 rows and 8 bands, the submarine, the
oxygen, the ping, the depth, the LFSR, the state of the run and its mark,
and the 16 bytes of light the frame was drawn in against the model's
light(). Any difference fails the gate, and the report shows the frame,
the input and both values.

Sound. The six sound registers as the frame left them are compared with
the model's: both volumes always, channel 0's tone and pitch while its
count runs, and channel 1's while it has a volume. A register nobody can
hear is not compared. Every sound the game makes is counted, with the side
it says a mine, an eel or the rock is on, and the gate fails if a run of it
had none of one kind.

Collisions. vcs.py draws nothing, so it has no collision latches. Before
each frame the model works out what the submarine's pixels touch in the
picture of the state as it stands, `touch()`, and the latches are set to
that. Rock is solid, so the wall's bit must never be set: if the model
ever draws the submarine in rock, the gate fails. tools/trench_sweep.py checks `touch()` against Gopher2600's latches,
300 random trenches at a time. After the frame the ROM's own `hit` byte
must be that value too.

RESET and SELECT are acted on here, as the ROM acts on them before
anything else: RESET makes a new game, SELECT the next game number,
waiting. A frame in which the model's step says fire has started a run
makes a new game the same way.

Three kinds of player:
  random   sticks and fire held for random lengths, now and then RESET
           or SELECT. Now and then it also sets the bottom row to any wall
           and pillar and the depth to any zone, in the model and the ROM
           alike, so that the generator is compared from states the real
           trench may never reach
  diver    reads the model's rows and steers for the middle of the widest
           gap ahead, at a rate it changes now and then. It dives until
           the oxygen runs out or the floor comes, and starts again
  survey   a diver whose tank is topped up every 16 frames, in the model
           and the ROM alike, so that it reaches all five zones, comes to
           rest on the floor and finds the hatch: 6,000 fathoms is 7,200
           frames at the double rate

    --mutate NAME=VALUE   changes one of the model's numbers first. The
                          gate must then fail: a check of the checker.
"""
import argparse
import multiprocessing as mp
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "shared", "tools"))
import soundings_model as sm  # noqa: E402
from vcs import Run, Stop, symbols  # noqa: E402
from timing import STACK_RESERVED  # noqa: E402

BYTES = ["mark", "variation", "frameCnt", "pgCnt", "randLo", "randHi", "scroll", "scrollAcc", "subX", "subLo", "vx",
         "oxygen", "ping", "tanks", "depthLo", "depthHi", "wrecks", "flags", "gState", "snd0", "firePrev"]
LISTS = [("rowByte", 16), ("bandX", 8), ("bandKind", 8)]
STICKS = ["", "", "L", "R", "U", "D", "UL", "UR", "DL", "DR", "LR"]
KINDS = ["nothing", "mine", "eel", "vent", "jellyfish", "wreck", "hatch"]
AUDC0, AUDC1, AUDF0, AUDF1, AUDV0, AUDV1 = 0x15, 0x16, 0x17, 0x18, 0x19, 0x1A
SOUNDS = {(sm.SND_PING, 15): "ping", (sm.SND_PING2, 15): "ping's second note", (sm.SND_PING2, 9): "echo from below",
          (sm.SND_HURT, 31): "hurt", (sm.SND_VENT, 15): "vent", (sm.SND_WRECK, 15): "wreck", (sm.SND_ROCK, 15): "rock",
          (sm.SND_ALARM, 4): "alarm", (sm.SND_LOST, 31): "lost", (sm.SND_FLOOR, 31): "floor"}
HEARD = [f"sound: {n}" for n in SOUNDS.values()] + [f"ticks for a mine {d} bands below" for d in range(4)] + [
    "ticks low, for a mine on the left", "ticks high, for one on the right", "ticks between an eel's throbs",
    "frames an eel throbs low", "frames an eel throbs high", "frames of drone, slow", "frames of drone", "frames of drone, fast",
    "frames quiet on rock", "knocks low, for rock on the left", "knocks high, for rock on the right",
    "knocks at the left edge", "knocks at the right edge", "presses that waited for a sound",
    "title pings run to their end", "Hadal eels that heard a ping", "of them, turned round by it"]


def rom_state(run, sym):
    ram = run.m.ram
    out = {n: ram[sym[n] & 0x7F] for n in BYTES}
    for n, k in LISTS:
        a = sym[n] & 0x7F
        out[n] = list(ram[a:a + k])
    return out


def model_state(s):
    out = {n: getattr(s, n) & 0xFF for n in BYTES}
    for n, _ in LISTS:
        out[n] = list(getattr(s, n))
    return out


class Player:
    """Random: runs of a stick and fire, now and then a switch."""
    def __init__(self, seed):
        self.q, self.left, self.inputs = random.Random(seed), 0, {}

    def __call__(self, s):
        if self.left == 0:
            q, r = self.q, self.q.random()
            if q.random() < 0.05:
                self.hard = not getattr(self, "hard", False)       # the left difficulty switch
            if r < 0.02:
                self.inputs, self.left = {"reset": True}, q.randint(1, 3)
            elif r < 0.03:
                self.inputs, self.left = {"select": True}, q.randint(1, 3)
            else:
                self.inputs, self.left = {"stick": q.choice(STICKS), "fire": q.random() < 0.3}, q.randint(1, 90)
        self.left -= 1
        return dict(self.inputs, left_a=getattr(self, "hard", False))


class Diver:
    """Steers for the middle of the widest gap in the rows the submarine is
    in and coming to, from the model's rows."""
    def __init__(self, seed, rate=None):
        self.q, self.rate, self.t, self.fixed = random.Random(seed), rate or "", 0, rate

    def __call__(self, s):
        if s.gState != sm.PLAY:
            return {"fire": self.q.random() < 0.5}      # press, let go, press: fire needs a new press
        self.t += 1
        if self.fixed is None and self.t % 200 == 0:
            self.rate = self.q.choice(["", "", "U", "D", "D"])
        row = (sm.SUB_TOP + 8 + s.scroll) // 6 + 1      # the row below the submarine
        b = s.rowByte[min(15, row)]
        w, p = b >> 3, b & 7
        target = (4 * w + 80 - 4 * p) // 2 - 4 if p else 76
        if s.subX > 80 and p:
            target = 152 - target
        stick = "R" if s.subX < target - 2 else "L" if s.subX > target + 2 else ""
        ping = self.q.random() < 0.03                   # a ping now and then, and over and over just above
        if s.depthHi >= sm.ECHO_FROM and not s.ping:    # the floor, where one is answered from below
            ping = self.t % 2 == 0
        if not stick and sm.solid(s, s.subX, s.scroll + 1):     # resting on rock with nowhere it meant
            stick = "L" if s.subX > 76 else "R"                 # to go: off toward the middle
            if p:
                stick = "R" if s.subX >= 76 else "L"            # or away from a pillar
        return {"stick": stick + self.rate, "fire": ping}


def play(args):
    rom, sym_path, kind, seed, frames, mutate = args
    for name, value in mutate:
        setattr(sm, name, value)
    sym = symbols(sym_path)
    rom_bytes = open(rom, "rb").read()
    tab = sm.Tables(rom_bytes, sym)
    run = Run(rom_bytes, sym)
    s = sm.State()
    sm.power_on(s)
    player = Player(seed) if kind == "random" else Diver(seed, "D" if kind == "survey" else None)
    ev = {"frames in a run": 0, "frames stopped by a wall": 0, "frames resting on rock": 0, "bands made": 0, "tanks used": 0, "runs lost": 0,
          "floor reached": 0, "started by fire": 0, "resets": 0, "selects": 0, "eel turns": 0,
          "trench states set at random": 0, "pillars held to the gap": 0, "pings at half reach": 0,
          "frames lit by a ping": 0, **{f"pings in zone {z}": 0 for z in range(5)}, **{k: 0 for k in HEARD},
          **{f"touched: {k}": 0 for k in KINDS[1:]}, **{f"bands made in zone {z}": 0 for z in range(5)}}
    reset_prev = select_prev = False
    names = {(v, c): n for (v, c), n in SOUNDS.items()}     # the model's numbers before any mutation
    played, plain_snd = [], sm.snd

    def snd(s, v, count=15):
        played.append((v, count))
        plain_snd(s, v, count)
    sm.snd = snd
    poker = random.Random(seed + 1000)
    for f in range(frames):
        inp = player(s)
        stick, fire = inp.get("stick", ""), inp.get("fire", False)
        reset, select, left_a = inp.get("reset", False), inp.get("select", False), inp.get("left_a", False)
        if kind == "survey" and f % 16 == 0 and s.gState == sm.PLAY:
            s.oxygen = sm.O2_FULL                       # topped up, in both
            run.m.ram[sym["oxygen"] & 0x7F] = sm.O2_FULL
        if kind == "random" and poker.random() < 0.03:  # the generator, from states the real trench may
            b = poker.randint(2, 12) << 3 | poker.randint(0, 4)     # never reach: any wall and pillar
            d = poker.choice([0x00, 0x15, 0x25, 0x35, 0x45, 0x55])  # in the bottom row, at any depth
            if poker.random() < 0.4:                    # and often the tightest: the widest wall of the
                b, d = poker.randint(11, 12) << 3 | poker.randint(2, 4), 0x55   # deepest zone, a wide pillar
            s.rowByte[15], s.depthHi = b, d
            run.m.ram[(sym["rowByte"] & 0x7F) + 15], run.m.ram[sym["depthHi"] & 0x7F] = b, d
            ev["trench states set at random"] += 1
            if poker.random() < 0.3 and s.gState == sm.PLAY:    # and the tank nearly dry, so that spare tanks
                o = poker.randint(1, 3)                         # are used and runs are lost: with solid rock
                s.oxygen = o                                    # a tank lasts longer than these runs do
                run.m.ram[sym["oxygen"] & 0x7F] = o
        glow = sm.light(s, left_a)                      # the light the frame is drawn in
        hit = sm.touch(s, tab)
        if hit & 0x40:                                  # rock is solid: no pixel of it is ever in rock
            return {"kind": kind, "seed": seed, "fail": f"frame {f}: the submarine is drawn in rock, at x {s.subX} "
                    f"with {s.scroll} scrolled"}
        run.m.cx[2], run.m.cx[7] = (0x80 if hit & 0x40 else 0), (0x80 if hit & 0x80 else 0)
        before = (s.gState, s.oxygen, s.tanks, list(s.bandKind), s.scroll, s.wrecks, sm.zone(s))
        ping0 = s.ping
        making = s.flags & 0x40
        x0, lo0 = s.subX, s.subLo
        rest0, press0, bx0 = s.flags & 0x20, fire and not s.firePrev and s.snd0 > 1, list(s.bandX)
        del played[:]
        new_sel, new_res = select and not select_prev, reset and not reset_prev
        select_prev, reset_prev = select, reset
        fresh = True
        if new_sel:
            sm.select(s)
            ev["selects"] += 1
        elif new_res:
            sm.new_game(s, s.variation)
            ev["resets"] += 1
        elif sm.step(s, hit, stick, fire, left_a):
            sm.new_game(s, s.variation)
            ev["started by fire"] += 1
        else:
            fresh = False
        try:
            run.frame(stick=stick, fire=fire, reset=reset, select=select, left_a=left_a)
        except Stop as e:
            return {"kind": kind, "seed": seed, "fail": f"frame {f}: the ROM stopped: {e}"}
        want, got = model_state(s), rom_state(run, sym)
        diff = [k for k in want if want[k] != got[k]]
        if not fresh and run.m.ram[sym["hit"] & 0x7F] != hit:
            diff.append("hit")
            want["hit"], got["hit"] = hit, run.m.ram[sym["hit"] & 0x7F]
        a = sym["rowCol"] & 0x7F
        if not fresh and list(run.m.ram[a:a + 16]) != glow:
            diff.append("rowCol")
            want["rowCol"], got["rowCol"] = glow, list(run.m.ram[a:a + 16])
        if not fresh:                                   # the sound chip, where it can be heard
            tia = run.m.tia
            pairs = [("AUDV0", tia[AUDV0] & 15, s.vol0), ("AUDV1", tia[AUDV1] & 15, s.vol1)]
            if s.snd0:
                pairs += [("AUDC0", tia[AUDC0] & 15, s.audc0), ("AUDF0", tia[AUDF0] & 31, s.audf0)]
            if s.vol1:
                pairs += [("AUDC1", tia[AUDC1] & 15, s.audc1), ("AUDF1", tia[AUDF1] & 31, s.audf1)]
            for name, rom_v, model_v in pairs:
                if rom_v != model_v:
                    diff.append(name)
                    want[name], got[name] = model_v, rom_v
        if diff:
            lines = [f"frame {f}, stick '{stick}' fire {fire} reset {reset} select {select}, hit ${hit:02X}"]
            lines += [f"  {k}: model {want[k]!r}, ROM {got[k]!r}" for k in diff[:6]]
            return {"kind": kind, "seed": seed, "fail": "\n".join(lines)}
        if fresh:
            continue
        g0, o0, t0, kinds0, sc0, w0, z0 = before
        if g0 != sm.PLAY and press0:
            ev["presses that waited for a sound"] += 1
        if g0 == sm.WAIT and ping0 and not s.ping:
            ev["title pings run to their end"] += 1
        if g0 == sm.PLAY and s.ping == 1 and s.depthHi >= 0x50:
            for k0, k1 in zip(kinds0, s.bandKind):
                if k0 & 7 == sm.EEL and k1 & 7 == sm.EEL:
                    ev["Hadal eels that heard a ping"] += 1
                    if (k0 ^ k1) & 0x80:
                        ev["of them, turned round by it"] += 1
        if g0 == sm.PLAY:
            ev["frames in a run"] += 1
            for vc in played:
                ev[f"sound: {names.get(vc, 'ping')}"] += 1
            if (sm.SND_ROCK, 15) in played and s.snd0 == 15:
                high = s.audf0 == sm.ROCK_HIGH
                ev["knocks high, for rock on the right" if high else "knocks low, for rock on the left"] += 1
                if s.subX in (sm.SUB_MIN, sm.SUB_MAX) and (s.subX == sm.SUB_MAX) == high and not sm.solid(s, s.subX + (1 if high else -1), s.scroll):
                    ev["knocks at the right edge" if high else "knocks at the left edge"] += 1
            if s.vol1 and s.audc1 == sm.TICK[0]:
                b0 = 2 if sc0 <= 4 else 3
                d = next(d for d in range(4) if kinds0[b0 + d] & 7 == sm.MINE and abs(bx0[b0 + d] - x0) < sm.EAR_REACH)
                ev[f"ticks for a mine {d} bands below"] += 1
                ev["ticks low, for a mine on the left" if s.audf1 == sm.TICK_LEFT else "ticks high, for one on the right"] += 1
                if any(k & 7 == sm.EEL for k in kinds0[b0 - 1:b0 + 3]):
                    ev["ticks between an eel's throbs"] += 1
            elif s.vol1 and s.audc1 == sm.THROB[0]:
                ev["frames an eel throbs low" if s.audf1 == sm.THROB_LEFT else "frames an eel throbs high"] += 1
            elif s.vol1:
                ev["frames of drone" + {sm.DRONE_SLOW: ", slow", sm.DRONE_FAST: ", fast"}.get(s.audf1, "")] += 1
            elif rest0 and s.audc1 == sm.DRONE[0]:
                ev["frames quiet on rock"] += 1
            if "L" in stick or "R" in stick:
                if (s.subX, s.subLo) == (x0, lo0) and sm.SUB_MIN < s.subX < sm.SUB_MAX:
                    ev["frames stopped by a wall"] += 1
            if s.scroll == sc0 and s.scrollAcc == 3 and s.gState == sm.PLAY and sm.solid(s, s.subX, s.scroll + 1):
                ev["frames resting on rock"] += 1
            for k0, k1 in zip(kinds0, s.bandKind):
                if k0 & 7 and not k1 and s.scroll >= sc0:
                    ev[f"touched: {KINDS[k0 & 7]}"] += 1
                if k0 & 7 == sm.EEL and k1 & 7 == sm.EEL and (k0 ^ k1) & 0x80 and s.scroll >= sc0:
                    ev["eel turns"] += 1
            if hit & 0x80 and any(k & 7 == sm.JELLY for k in kinds0):
                ev["touched: jellyfish"] += 1
            if s.tanks < t0:
                ev["tanks used"] += 1
            if s.ping and not ping0:
                ev[f"pings in zone {z0}"] += 1
                if left_a:
                    ev["pings at half reach"] += 1
            if s.ping and any(c & 0xF0 == sm.COL_PING and c not in (sm.COL_AMB, sm.COL_FULL) for c in glow):
                ev["frames lit by a ping"] += 1
            if making:
                ev["bands made"] += 1
                ev[f"bands made in zone {z0}"] += 1
                for b in s.rowByte[14:16]:              # a pillar at the widest its wall allows
                    if b & 7 and (b >> 3) + (b & 7) == 20 - sm.GAP_MIN:
                        ev["pillars held to the gap"] += 1
            if s.gState == sm.OVER:
                ev["floor reached" if s.depthHi >= 0x60 else "runs lost"] += 1
    m = run.m
    if m.timer_overruns or len(set(b - a for a, b in zip(m.vsync_lines, m.vsync_lines[1:]))) > 1:
        return {"kind": kind, "seed": seed, "fail": f"timing: overruns {m.timer_overruns[:3]}, or a frame not 262 lines"}
    if 0xFF - m.sp_low > STACK_RESERVED:
        return {"kind": kind, "seed": seed, "fail": f"the stack went to ${m.sp_low:02X}"}
    head = {}
    for pc, h in m.timer_headroom:
        head[pc] = min(h, head.get(pc, h))
    return {"kind": kind, "seed": seed, "fail": None, "events": ev, "frames": frames,
            "head": sorted(head.values()), "stack": 0xFF - m.sp_low}


def main():
    ap = argparse.ArgumentParser(description="Gate 8: Soundings' ROM against its model")
    ap.add_argument("rom")
    ap.add_argument("sym")
    ap.add_argument("--frames", type=int, default=4000)
    ap.add_argument("--seeds", type=int, default=8, help="seeds of each of the random player and the diver")
    ap.add_argument("--surveys", type=int, default=2, help="dives to the floor, 7,400 frames each")
    ap.add_argument("--mutate", action="append", default=[], help="NAME=VALUE, for checking the gate")
    args = ap.parse_args()
    mutate = [(m.split("=")[0], int(m.split("=")[1], 0)) for m in args.mutate]
    rom, sym = os.path.abspath(args.rom), os.path.abspath(args.sym)
    jobs = [(rom, sym, kind, seed, args.frames, mutate) for kind in ("random", "diver") for seed in range(1, args.seeds + 1)]
    jobs += [(rom, sym, "survey", seed, 7400, mutate) for seed in range(1, args.surveys + 1)]
    with mp.Pool(min(len(jobs), os.cpu_count() or 1)) as pool:
        results = pool.map(play, jobs)
    fails = [r for r in results if r["fail"]]
    for r in fails[:4]:
        print(f"  FAIL  {r['kind']} seed {r['seed']}: {r['fail']}")
    ok = [r for r in results if not r["fail"]]
    total = sum(r["frames"] for r in ok)
    print(f"gate 8: {len(results)} runs ({2 * args.seeds} of {args.frames:,} frames and {args.surveys} dives to the floor), "
          f"{len(fails)} failed. Frames compared, every byte of the game's state: {total:,}")
    if ok:
        ev = {}
        for r in ok:
            for k, n in r["events"].items():
                ev[k] = ev.get(k, 0) + n
        print(f"  stack: at most {max(r['stack'] for r in ok)} of {STACK_RESERVED} bytes")
        print("  timer headroom, least in any frame: " + ", ".join(
            f"{min(r['head'][i] for r in ok if len(r['head']) > i)} cycles" for i in range(2)) + " (the two waits)")
        print("  " + ", ".join(f"{k} {n:,}" for k, n in ev.items()))
        need = ["frames stopped by a wall", "frames resting on rock", "tanks used", "runs lost", "floor reached", "started by fire", "eel turns",
                "pillars held to the gap", "pings at half reach", "frames lit by a ping",
                *[f"pings in zone {z}" for z in range(5)],
                "touched: mine", "touched: eel", "touched: vent", "touched: wreck", "touched: jellyfish", *HEARD] \
            + [f"bands made in zone {z}" for z in range(5)]
        missing = [k for k in need if not ev.get(k)]
        if not mutate and not fails and missing:
            print(f"  FAIL  no run had these, so they were not compared: {missing}")
            sys.exit(1)
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
