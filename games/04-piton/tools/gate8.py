#!/usr/bin/env python3
"""Gate 8 for Piton: the ROM against the physics model, frame by frame.

    python3 tools/gate8.py build/piton.bin build/piton.sym [--frames 3000] [--seeds 12]

Plays the same input on the ROM, in shared/tools/vcs.py, and on
tools/piton_model.py, and after every frame compares the climber's whole
state and the roof's rock. Any difference fails the gate, and the report
shows the frame, the input and both states.

The frame RESET is pressed builds the room and the climber afresh, and the
climber does not move in it. So does a frame with fire held while no run is
on and channel 0 is silent: the model's step says so, and the new game is
made here as RESET's is. In every other frame the model takes one step.

Each value is compared only in the modes that use it: the angle and its
speed on the rope, the anchor and rope length on the rope or tied on, the
speed across everywhere but on the rope, the speed down in the air. The
ROM uses those bytes as scratch when they are dead.

Two kinds of player:
  random    sticks and fire held for random lengths, and now and then RESET
  climber   plays the game: walks to a spot, throws, climbs, pumps with the
            swing (sometimes by climbing at the bottom too), lets go at a
            random point, and starts again. It reads the model's state to
            decide, which is fair while the two agree, and they must.
  swing     starts on the rope and swings as hard as the game allows, to
            reach the speed limit
  proof     replays a sample of gate 7's winning crossings, the longest
            first, from the state each starts in
  hazard    walks into each hazard: stands under a drip, breaks rock
            overhead and stands still, hangs at the bat's height
Both count what they did, so a pass shows what was covered. The players
reach the costliest frames, such as a piton holding in mid-air, more often
than gates 4 and 5's random input does, so this gate also fails on any
frame whose logic outlasts its timer or that is not 262 lines, and on
the stack going past its reserved bytes.

    --mutate NAME=VALUE   changes one of the model's constants first. The
                          gate must then fail: a check of the checker.
"""
import argparse
import json
import multiprocessing as mp
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "shared", "tools"))
import piton_model as pm  # noqa: E402
from vcs import Run, Stop, symbols  # noqa: E402
from timing import STACK_RESERVED  # noqa: E402

MODES = [pm.GROUND, pm.AIR, pm.ROPE, pm.TIED, pm.DEAD]
STICKS = ["", "", "L", "R", "U", "D", "UL", "UR", "DL", "DR", "LR"]


def s16(lo, hi):
    v = hi << 8 | lo
    return v - 0x10000 if v & 0x8000 else v


def rom_state(run, sym):
    """The ROM's state, in the model's terms."""
    def b(n):
        return run.m.ram[sym[n] & 0x7F]

    def u(n):
        return b(n + "Hi") << 8 | b(n + "Lo")

    def s(n):
        return s16(b(n + "Lo"), b(n + "Hi"))

    mode = b("pMode")
    out = {
        "mode": MODES[mode] if mode < len(MODES) else f"bad mode {mode}",
        "x": u("cx"), "y": u("cy"), "vx": s("vx"), "vy": s("vy"),
        "facing": 1 if b("facing") == 1 else -1 if b("facing") == 0xFF else f"bad {b('facing')}",
        "ax": b("ancX"), "ay": b("ancY"), "L": b("ropeL"),
        "angle": s("ang"), "w": s("w"),
        "piton": None if b("pDir") == 0 else (u("px"), u("py"), b("pDir") - 2),
        "last_fire": not b("firePrev") & 0x80,        # last frame's INPT4: bit 7 clear is held
        "dead_time": b("deadTime"),
        "parity": b("tick") & 1,
    }
    def bcd(v):
        return (v >> 4) * 10 + (v & 15)

    out["state"] = {0: pm.PLAY, 1: pm.WAIT, 0x80: pm.OVER}.get(b("gState"), f"bad {b('gState')}")
    out["variation"] = b("variation")
    out["lives"] = b("lives")
    out["secs"] = b("secHi") * 60 + bcd(b("secLo"))
    out["cf"] = b("frameCnt")
    out["index"] = b("roomIndex")
    out["echo"] = b("echoIndex")
    out["entry"] = 1 if b("entry") == 1 else -1 if b("entry") == 0xFF else f"bad {b('entry')}"
    out["relics"] = bcd(b("relics"))
    rb = sym["relicBits"] & 0x7F
    out["relic_bits"] = int.from_bytes(bytes(run.m.ram[rb:rb + 4]), "little")
    out["mark"] = b("mark")
    out["hazard"] = b("hazard")
    out["rock"] = None if b("m1y") == 0xFF else (b("m1x"), 88 - b("m1y"))
    roof = sym["roofPF0"] & 0x7F
    out["roof"] = [pm.pf_bits(run.m.ram[roof + r], run.m.ram[roof + 4 + r], run.m.ram[roof + 8 + r])
                   for r in range(4)]
    out["floor"] = pm.pf_bits(b("floorPF0"), b("floorPF1"), b("floorPF2"))
    out["seed"] = b("roomSeed")
    out["change"] = s16(b("roomChange"), 0xFF if b("roomChange") & 0x80 else 0)
    t = run.m.tia                                       # sound: the counts, and what the chip was last sent
    out["snd"] = (b("snd0"), b("snd1"))
    out["tone0"] = (t[0x15] & 15, t[0x17] & 31)
    out["tone1"] = (t[0x16] & 15, t[0x18] & 31)
    out["vol"] = (t[0x19] & 15, t[0x1A] & 15)
    return out


def model_state(s, room):
    return {
        "mode": s.mode, "x": s.x & 0xFFFF, "y": s.y, "vx": s.vx, "vy": s.vy, "facing": s.facing,
        "ax": s.ax, "ay": s.ay, "L": s.L, "angle": s.angle, "w": s.w,
        "piton": s.piton, "last_fire": s.last_fire, "dead_time": s.dead_time,
        "parity": s.frame & 1, "roof": room.roof, "floor": room.floor,
        "seed": s.seed, "change": s.change,
        "state": s.state, "variation": s.variation, "lives": s.lives, "secs": s.secs, "cf": s.cf,
        "index": s.index, "echo": s.echo, "entry": s.entry, "relics": s.relics,
        "relic_bits": s.relic_bits, "mark": s.mark, "hazard": s.hazard, "rock": s.rock,
        "snd": (s.snd0, s.snd1), "tone0": (s.audc0, s.audf0), "tone1": (s.audc1, s.audf1),
        "vol": (s.vol0, s.vol1),
    }


def poke(run, sym, s):
    """Writes the model's state into the ROM's RAM, between frames."""
    ram = run.m.ram

    def b(n, v):
        ram[sym[n] & 0x7F] = v & 0xFF

    def w(n, v):
        b(n + "Lo", v)
        b(n + "Hi", v >> 8)

    b("pMode", MODES.index(s.mode))
    w("cx", s.x)
    w("cy", s.y)
    w("vx", s.vx)
    w("vy", s.vy)
    b("facing", s.facing)
    b("ancX", s.ax)
    b("ancY", s.ay)
    b("ropeL", s.L)
    w("ang", s.angle)
    w("w", s.w)
    b("pDir", 0 if s.piton is None else s.piton[2] + 2)
    b("tick", s.frame)
    b("firePrev", 0 if s.last_fire else 0x80)
    b("deadTime", s.dead_time)
    b("roomSeed", s.seed)
    b("roomChange", s.change)
    b("sinM", abs(pm.sin_u(s.angle)))
    b("gState", {pm.PLAY: 0, pm.WAIT: 1, pm.OVER: 0x80}[s.state])
    b("variation", s.variation)
    b("lives", s.lives)
    b("secHi", s.secs // 60)
    b("secLo", (s.secs % 60 // 10) << 4 | s.secs % 10)
    b("frameCnt", s.cf)
    b("roomIndex", s.index)
    b("echoIndex", s.echo)
    b("entry", s.entry)
    b("relics", (s.relics // 10) << 4 | s.relics % 10)
    rb = sym["relicBits"] & 0x7F
    for k in range(4):
        ram[rb + k] = s.relic_bits >> (8 * k) & 0xFF
    b("mark", s.mark)
    b("hazard", s.hazard)
    b("m1x", s.rock[0] if s.rock else 0)
    b("m1y", 88 - s.rock[1] if s.rock else 0xFF)
    b("snd0", s.snd0)
    b("snd1", s.snd1)


def in_range(st):
    """The model's numbers must fit the ROM's bytes."""
    bad = []
    for k in ("vx", "vy", "angle", "w"):
        if not -0x8000 <= st[k] < 0x8000:
            bad.append(k)
    if not 0 <= st["y"] < 0x10000:
        bad.append("y")
    return bad


class Player:
    """Random: runs of a stick and fire, now and then RESET."""
    def __init__(self, seed):
        self.q = random.Random(seed)
        self.left = 0
        self.inputs = {}

    def __call__(self, s):
        if self.left == 0:
            q = self.q
            if q.random() < 0.05:
                self.far = not getattr(self, "far", False)
            r = q.random()
            if r < 0.03:
                self.inputs, self.left = {"reset": True}, q.randint(1, 3)
            elif r < 0.04:
                self.inputs, self.left = {"select": True}, q.randint(1, 3)
            else:
                self.inputs = {"stick": q.choice(STICKS), "fire": q.random() < 0.4}
                self.left = q.randint(1, 90)
        self.left -= 1
        return dict(self.inputs, left_a=getattr(self, "far", False))


class Climber:
    """Plays: walk, throw, climb, pump, let go."""
    def __init__(self, seed):
        self.q = random.Random(seed)
        self.plan = None
        self.t = 0

    def new_plan(self):
        q = self.q
        self.plan = {
            "spot": q.randint(4, 154), "up": q.random() < 0.7,
            "climb": q.choice([0, 0, 6, 16, 30]), "pump": q.choice([0, 30, 90, 180, 400]),
            "reel": q.choice(["", "", "timed", "hard"]), "let_go": q.randint(-56, 56),
        }
        if self.plan["reel"] == "hard":                      # long enough to reach W_MAX
            self.plan["pump"] = max(self.plan["pump"], 300)
        self.t = 0

    def __call__(self, s):
        if s.state != pm.PLAY:                               # start the next run: RESET, or fire
            self.plan = None
            self.t = 0
            return {"fire": True} if self.q.random() < 0.5 else {"reset": True}
        p = self.plan
        self.t += 1
        if p is None or self.t > 1500:
            self.new_plan()
            p = self.plan
        if s.mode == pm.DEAD:
            self.plan = None
            return {}
        if s.mode == pm.GROUND:
            hx = s.x >> 8
            if abs(hx - p["spot"]) > 1 and self.t < 400:
                return {"stick": "R" if hx < p["spot"] else "L"}
            if s.piton:
                return {}
            return {"stick": "U" if p["up"] else "", "fire": self.t % 2 == 0}   # up, either way
        if s.mode == pm.TIED:
            if self.t % 97 == 0 and self.q.random() < 0.3:
                return {"fire": True}                        # let go of the rope
            if p["climb"] > 0:
                p["climb"] -= 1
                return {"stick": "U"}
            return {"stick": "R" if p["spot"] < 80 else "L"}  # walk off toward the pit
        if s.mode == pm.ROPE:
            if p["pump"] > 0:
                p["pump"] -= 1
                stick = "R" if s.w >= 0 else "L"
                if p["reel"] == "timed":                     # climb at the bottom, slide at the ends
                    a = abs(s.angle >> 8)
                    stick += "U" if a < 8 else "D" if abs(s.w) < 0x80 else ""
                elif p["reel"] == "hard":                    # climb all the way: the fastest swing
                    stick += "U"
                return {"stick": stick}
            if (s.angle >> 8) * (1 if s.w >= 0 else -1) >= p["let_go"]:
                self.plan = None
                return {"fire": True}
            return {"stick": "R" if s.w >= 0 else "L"}
        # in the air: often throw again, straight up or with the stick aiming it
        if self.q.random() < 0.15 and not s.piton:
            return {"fire": True, "stick": self.q.choice(["", "U", "L", "R", "R" if s.vx >= 0 else "L"])}
        return {}


class Swing:
    """Starts on the rope and swings as hard as the game allows: pumps with
    the swing and climbs all the way, then pumps on, then slides down. It
    is what reaches the speed limit, W_MAX."""
    def __init__(self):
        self.t = 0

    def __call__(self, s):
        self.t += 1
        if s.mode != pm.ROPE:
            return {}
        st = "R" if s.w >= 0 else "L"
        return {"stick": st + ("U" if self.t < 400 else "" if self.t < 800 else "D")}


def hazard_cases():
    """Start states that walk into each hazard: (name, State, inputs).
    Under a drip, standing; under rotten rock, throwing straight up into
    it and standing still; on a short rope at the bat's height; and falling
    past the bat as a piton holds overhead."""
    out = []
    drips = rots = bats = holds = 0
    for sd in range(1, 256):
        if sd >> 5 == 0b101:
            continue
        hz = (sd << 3) & 0xFF
        hs = pm.roof_heights(sd)
        cols = hs + hs[::-1]
        base = dict(seed=pm.prev_room(sd), change=1)
        dx = (sd & 0x7C) + 16
        if hz & pm.DRIP and sd >> 1 & 3 == 0 and drips < 4:
            drips += 1
            out.append((f"under the drip in room ${sd:02X}", pm.State(x=dx << 8, **base), []))
        if sd >> 1 & 3 == 0 and cols[10] >= 3 and not hz & pm.DRIP and rots < 4:
            rots += 1
            out.append((f"under broken rock in room ${sd:02X}", pm.State(x=42 << 8, **base),
                        [("", False), ("U", True)]))
        if hz & pm.BAT and not hz & pm.DRIP and bats < 4:
            bats += 1
            st = pm.State(mode=pm.ROPE, ax=80, ay=8, L=24, **base)
            pm.place_on_rope(st)
            out.append((f"at the bat's height in room ${sd:02X}", st, []))
        if hz & pm.BAT and not hz & pm.DRIP and cols[10] == 2 and holds < 4:
            # Falling past the bat's height with the bat there, a piton thrown
            # straight up holds in bare rock: the bat's knock must wait a frame.
            # The two in one frame once outlasted overscan (decision 28).
            st = pm.State(mode=pm.AIR, x=84 << 8, y=24 << 8, frame=52, **base)
            inputs = [("", False), ("U", True)]
            s2, r2 = pm.State(**vars(st)), pm.Room.empty()
            seen = []
            for k in range(20):
                k0 = s2.knocks
                pm.step(s2, r2, *(inputs[k] if k < len(inputs) else ("", False)))
                seen.append(("holds" if "piton holds" in s2.heard else "") + ("knock" if s2.knocks > k0 else ""))
            if "holds" in seen and seen[seen.index("holds") + 1] == "knock":
                holds += 1
                out.append((f"a piton holds beside the bat in room ${sd:02X}", st, inputs))
    assert holds, "no case of a piton holding in mid-air with the bat there"
    return out


class Script:
    """A winning input from the room proof, from its start state."""
    def __init__(self, inputs):
        self.inputs = iter(inputs)

    def __call__(self, s):
        st, fi = next(self.inputs, ("", False))
        return {"stick": st, "fire": fi}


def play(args):
    rom, sym_path, kind, seed, frames, mutate = args
    for name, value in mutate:
        setattr(pm, name, value)
    sym = symbols(sym_path)
    run = Run(open(rom, "rb").read(), sym)
    s, room = pm.power_on()
    if kind == "swing":                                 # seed picks the rope's length and swing
        L, amp = [(64, 10), (56, 30), (40, 50), (24, 20)][seed % 4]
        s, room = pm.State(seed=pm.prev_room(pm.START_ROOM), change=1, mode=pm.ROPE, ax=80, ay=8,
                           L=L, angle=amp << 8), pm.Room.empty()
        pm.place_on_rope(s)
        poke(run, sym, s)
        player = Swing()
    elif kind == "hazard":                              # seed is (name, State, inputs)
        name, s, inputs = seed
        room = pm.Room.empty()
        poke(run, sym, s)
        player, seed = Script(inputs), name
    elif kind == "proof":                               # seed is (room, direction, inputs)
        import prove_rooms
        room_seed, d, inputs, goal = seed
        s, room = prove_rooms.start(room_seed, d, goal)
        poke(run, sym, s)
        player, frames = Script(prove_rooms.unruns(inputs)), sum(n for _, _, n in inputs)
        seed = (f"room ${room_seed:02X}", d, goal)
    elif kind not in ("swing", "hazard"):
        player = (Player if kind == "random" else Climber)(seed)
    seen = {m: 0 for m in MODES}
    events = {"rocks and drips": 0, "lives lost to them": 0, "knocked off by a bat": 0, "rooms entered": 0, "w at its limit": 0, "landings over 4.0": 0, "throws": 0, "attaches standing": 0, "attaches in the air": 0, "releases": 0,
              "side exits": 0, "rock broken": 0, "landings": 0, "deaths": 0, "respawns": 0, "resets": 0,
              "started by fire": 0, "fire held off by a sound": 0,
              "air throws up": 0, "air throws left": 0, "air throws right": 0}
    reset_prev = select_prev = False
    hold = False
    for f in range(frames):
        inp = player(s)
        stick, fire, reset = inp.get("stick", ""), inp.get("fire", False), inp.get("reset", False)
        select, left_a = inp.get("select", False), inp.get("left_a", False)
        if kind == "climber":                               # a press needs a release between
            fire, hold = fire and not hold, fire and not hold
        before = (s.mode, s.piton is not None, sum(map(sum, room.roof)), s.exits, s.change)
        fall0, knocks0 = s.rock, s.knocks
        vy0 = s.vy + pm.G
        new_sel, new_res = select and not select_prev, reset and not reset_prev
        select_prev, reset_prev = select, reset
        started = False
        if new_sel or new_res:                              # a new game, and nothing moves this frame:
            v = (s.variation + 1) & 3 if new_sel else s.variation   # SELECT steps the game number
            if new_sel:                                     # and waits, even with RESET on the same
                s, room = pm.power_on(v, far=left_a)        # frame; RESET starts the run
            else:
                s, room = pm.new_game(v, far=left_a)
                events["resets"] += 1
        else:
            if fire and s.state != pm.PLAY and s.snd0 > 1:  # the count the driver will leave is not 0
                events["fire held off by a sound"] += 1
            started = pm.step(s, room, stick, fire)
            if started:                                     # fire, with no run on: as RESET
                s, room = pm.new_game(s.variation, far=left_a)
                events["started by fire"] += 1
        try:
            run.frame(stick=stick, fire=fire, reset=reset, select=select, left_a=left_a)
        except Stop as e:
            return {"kind": kind, "seed": seed, "fail": f"frame {f}: the ROM stopped: {e}"}
        want, got = model_state(s, room), rom_state(run, sym)
        oob = in_range(want)
        dead = set()                                        # values the mode does not use
        if s.mode != pm.ROPE:
            dead |= {"angle", "w"}
        if s.mode not in (pm.ROPE, pm.TIED):
            dead |= {"ax", "ay", "L"}
        if s.mode in (pm.ROPE, pm.DEAD):
            dead |= {"vx"}
        if s.mode != pm.AIR:
            dead |= {"vy"}
        if not s.snd0:                                      # a silent channel's tone is whatever
            dead |= {"tone0"}                               # was last played on it
        if not s.snd1:
            dead |= {"tone1"}
        if new_sel or new_res or started:                   # the driver ran before the switches were
            dead |= {"vol"}                                 # acted on: the volume is one frame behind
        diff = [k for k in want if want[k] != got[k] and k not in dead]
        if oob or diff:
            lines = [f"frame {f}, input stick '{stick}' fire {fire} reset {reset}"]
            if oob:
                lines.append(f"  the model's {', '.join(oob)} do not fit the ROM's bytes")
            for k in diff:
                if k in ("roof", "floor"):
                    lines.append(f"  {k} differs")
                else:
                    lines.append(f"  {k}: model {want[k]!r}, ROM {got[k]!r}")
            return {"kind": kind, "seed": seed, "fail": "\n".join(lines)}
        if kind == "proof" and f == frames - 1 and not prove_rooms.won(s, seed[1], seed[2]):
            return {"kind": kind, "seed": seed, "fail": "the proof's input did not reach its goal"}
        seen[s.mode] += 1
        for name in s.heard:
            events["sound: " + name] = events.get("sound: " + name, 0) + 1
        if abs(s.w) >= pm.W_MAX and s.mode == pm.ROPE:
            events["w at its limit"] += 1
        if before[0] == pm.AIR and vy0 > 0x400 and s.mode == pm.GROUND:
            events["landings over 4.0"] += 1
        m0, flying0, rock0, exits0, _ = before
        if not flying0 and s.piton and s.mode in (pm.GROUND, pm.AIR):
            events["throws"] += 1
            if m0 != pm.GROUND:
                events["air throws " + ("left", "up", "right")[s.piton[2] + 1]] += 1
        if m0 == pm.GROUND and s.mode == pm.TIED:
            events["attaches standing"] += 1
        if m0 == pm.AIR and s.mode == pm.ROPE:
            events["attaches in the air"] += 1
        if m0 == pm.ROPE and s.mode == pm.AIR:
            events["releases"] += 1
        if s.exits > exits0:
            events["side exits"] += 1
        if before[4] and not s.change:
            events["rooms entered"] += 1
        if s.rock and (fall0 is None or s.rock[1] < fall0[1]):
            events["rocks and drips"] += 1
        if m0 != pm.DEAD and s.mode == pm.DEAD and "rock" in s.died:
            events["lives lost to them"] += 1
        events["knocked off by a bat"] += max(0, s.knocks - knocks0)
        if sum(map(sum, room.roof)) < rock0:
            events["rock broken"] += 1
        if m0 == pm.AIR and s.mode == pm.GROUND:
            events["landings"] += 1
        if m0 != pm.DEAD and s.mode == pm.DEAD:
            events["deaths"] += 1
        if m0 == pm.DEAD and s.mode == pm.GROUND:
            events["respawns"] += 1
    m = run.m
    if m.timer_overruns or len(set(m.vsync_lines[i + 1] - m.vsync_lines[i]
                                   for i in range(len(m.vsync_lines) - 1))) > 1:
        return {"kind": kind, "seed": seed,
                "fail": f"timing: overruns {m.timer_overruns[:3]}, a frame not 262 lines"}
    if 0xFF - m.sp_low > STACK_RESERVED:
        return {"kind": kind, "seed": seed,
                "fail": f"the stack went to ${m.sp_low:02X}, more than {STACK_RESERVED} bytes"}
    head = {"stack": 0xFF - m.sp_low}
    for pc, h in m.timer_headroom:
        head[pc] = min(h, head.get(pc, h))
    return {"kind": kind, "seed": seed, "fail": None, "seen": seen, "events": events, "head": head}


def main():
    ap = argparse.ArgumentParser(description="Gate 8: Piton's ROM against its physics model")
    ap.add_argument("rom")
    ap.add_argument("sym")
    ap.add_argument("--frames", type=int, default=3000)
    ap.add_argument("--seeds", type=int, default=12, help="seeds of each player")
    ap.add_argument("--mutate", action="append", default=[], help="NAME=VALUE, for checking the gate")
    ap.add_argument("--proof", default="build/proof.json", help="gate 7's crossings, to replay a sample")
    ap.add_argument("--crossings", type=int, default=48, help="how many of them to replay")
    args = ap.parse_args()
    mutate = [(m.split("=")[0], int(m.split("=")[1], 0)) for m in args.mutate]
    rom, sym = os.path.abspath(args.rom), os.path.abspath(args.sym)
    jobs = [(rom, sym, kind, seed, args.frames, mutate)
            for kind in ("random", "climber") for seed in range(1, args.seeds + 1)]
    jobs += [(rom, sym, "swing", k, 1200, mutate) for k in range(4)]
    jobs += [(rom, sym, "hazard", case, 400, mutate) for case in hazard_cases()]
    if os.path.exists(args.proof):                      # the longest crossings, then a spread
        proof = json.load(open(args.proof))

        def found(part, goal):
            out = [(int(k, 16), d, v[name]["inputs"], goal) for k, v in proof[part].items()
                   for d, name in ((1, "right"), (-1, "left")) if v[name]["inputs"]]
            out.sort(key=lambda t: -sum(n for _, _, n in t[2]))
            return out
        cross = found("rooms", "cross")
        half = max(1, args.crossings // 2)
        pick = cross[:half] + cross[half::max(1, len(cross) // half)]
        pick = pick[:args.crossings] + found("rails", "rail") + found("relics", "relic")[::4]
        jobs += [(rom, sym, "proof", p, 0, mutate) for p in pick]
    else:
        print(f"  (no {args.proof}: run make proof to replay its crossings too)")
    with mp.Pool(min(len(jobs), os.cpu_count() or 1)) as pool:
        results = pool.map(play, jobs)
    fails = [r for r in results if r["fail"]]
    for r in fails[:4]:
        print(f"  FAIL  {r['kind']} seed {r['seed']}: {r['fail']}")
    ok = [r for r in results if not r["fail"]]
    seen = {m: sum(r["seen"][m] for r in ok) for m in MODES}
    events = {}
    for r in ok:
        for k, n in r["events"].items():
            events[k] = events.get(k, 0) + n
    total = sum(seen.values())
    nproof = sum(1 for r in results if r["kind"] == "proof")
    import collections
    goals = collections.Counter(j[3][3] for j in jobs if j[2] == "proof")
    nswing = sum(1 for r in results if r["kind"] == "swing")
    nhaz = sum(1 for r in results if r["kind"] == "hazard")
    print(f"gate 8: {len(results) - nproof - nswing - nhaz} runs of {args.frames:,} frames, {nswing} hard swings, "
          f"{nhaz} walks into a hazard and "
          f"{nproof} of gate 7's runs replayed ({goals['cross']} crossings, {goals['relic']} relics, "
          f"{goals['rail']} rail ends), {len(fails)} failed. Frames compared: {total:,}")
    if ok:
        head = {}
        stack = max(r["head"].pop("stack") for r in ok)
        for r in ok:
            for pc, h in r["head"].items():
                head[pc] = min(h, head.get(pc, h))
        print(f"  stack: at most {stack} of {STACK_RESERVED} bytes")
        sym = symbols(args.sym)
        where = {v: k for k, v in sym.items()}
        print("  timer headroom: " + ", ".join(
            f"{'overscan' if pc > sym['KernelDone'] else 'vertical blank'} at least {h} cycles ({h / 76:.1f} lines)"
            for pc, h in sorted(head.items())))
        print("  frames by mode: " + ", ".join(f"{m} {n:,}" for m, n in seen.items()))
        print("  events: " + ", ".join(f"{k} {n:,}" for k, n in events.items() if not k.startswith("sound")))
        heard = {k[7:]: n for k, n in sorted(events.items()) if k.startswith("sound")}
        print("  sounds: " + ", ".join(f"{k} {n:,}" for k, n in heard.items()))
        want = {"throw", "piton holds", "rock broken", "landing", "life lost", "relic", "creak", "ping",
                "ping, answered", "the echo reached", "the run lost"}
        if not mutate and want - set(heard):
            print(f"  FAIL  no run made these sounds, so they were not compared: {sorted(want - set(heard))}")
            sys.exit(1)
        for k in ("started by fire", "fire held off by a sound", "landings over 4.0",
                  "air throws up", "air throws left", "air throws right"):
            if not mutate and not events.get(k):
                print(f"  FAIL  no run had this, so it was not compared: {k}")
                sys.exit(1)
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
