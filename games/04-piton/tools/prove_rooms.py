#!/usr/bin/env python3
"""Gate 7 for Piton: every room can be crossed, both ways, from a standing
start. SPEC.md, section 5.

    python3 tools/prove_rooms.py build/proof.json [--rooms 1,2,3] [--budget 6000]

For each of the 255 room bytes and each direction, the climber starts
standing on the entry ledge, facing in, and must leave by the far side
alive. The search is best-first over the moves a player makes, each a
short closed loop of frames run on the physics model:

  on the ground   walk on, walk back, throw straight up, throw ahead
  tied on         climb, walk on (off the ledge: a swing), walk back, let go
  on the rope     pump with the swing, pump and climb at the bottom,
                  climb, slide, let go when swinging ahead past an angle
  in the air      wait to land, throw ahead or up after a moment

A state is remembered coarsely (mode, position to 2 pixels, speeds, rope)
so the search does not repeat itself. The most promising state, the one
nearest the far side, is tried first.

Each search starts as the ROM does on entering a room: one room back with
the change pending, so the first frame builds the room. The winning input,
frame by frame, is written to the JSON file with the model's hash, and
gate 8 replays a sample of them on the ROM. A room that cannot be crossed
fails the gate; the fix is to the generator, never to one room.
"""
import argparse
import dataclasses
import hashlib
import heapq
import json
import multiprocessing as mp
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import piton_model as pm  # noqa: E402


def start(seed, d):
    """The state on entering room `seed` heading `d` (+1 right, -1 left)."""
    x = 8 if d > 0 else 151
    s = pm.State(seed=pm.prev_room(seed), change=1, x=x << 8, facing=d)
    return s, pm.Room.empty()


def clone(s, room):
    return dataclasses.replace(s), pm.Room(roof=[r[:] for r in room.roof], floor=room.floor[:])


def key(s, room):
    broken = sum(map(sum, room.roof))
    return (s.mode, s.x >> 9, s.y >> 9, s.vx >> 6, s.vy >> 6, s.angle >> 9, s.w >> 5,
            s.L >> 1, s.piton is not None, broken)


class Run:
    """Runs a move: per-frame inputs from a controller, until it stops."""
    def __init__(self, s, room, d):
        self.s, self.room, self.d = s, room, d
        self.inputs = []
        self.won = False
        self.lost = False

    def frame(self, stick="", fire=False):
        pm.step(self.s, self.room, stick, fire)
        self.inputs.append((stick, fire))
        s = self.s
        if s.change == self.d and s.mode != pm.DEAD:
            self.won = True
        elif s.mode == pm.DEAD or s.change == -self.d:
            self.lost = True
        return self.won or self.lost


def moves(s, d):
    """The moves open to the climber now: (name, controller). A controller
    is called with the Run and returns when the move is over."""
    fwd, back = ("R", "L") if d > 0 else ("L", "R")

    def walk(stick, n):
        def go(r):
            m0 = r.s.mode
            for _ in range(n):
                if r.frame(stick) or r.s.mode != m0:
                    return
        return go

    def settle(r, limit=40):
        for _ in range(limit):
            if r.frame() or r.s.piton is None:
                return

    def throw(up):
        def go(r):
            if not up and r.s.facing != d:
                if r.frame(fwd):
                    return
            if r.frame("U" if up else "", True):
                return
            settle(r)
        return go

    def hold(stick, n):
        def go(r):
            for _ in range(n):
                if r.frame(stick):
                    return
        return go

    def pump(n, reel):
        def go(r):
            for _ in range(n):
                s = r.s
                if s.mode != pm.ROPE:
                    return
                st = "R" if s.w >= 0 else "L"
                if reel:
                    a = abs(s.angle >> 8)
                    st += "U" if a < 8 else "D" if abs(s.w) < 0x80 else ""
                if r.frame(st):
                    return
        return go

    def let_go_at(a):
        def go(r):
            for _ in range(240):
                s = r.s
                if s.mode != pm.ROPE:
                    return
                ahead = s.w * d > 0
                if ahead and (s.angle >> 8) * d >= a:
                    r.frame("", True)
                    return
                if r.frame("R" if s.w >= 0 else "L"):
                    return
        return go

    def fall_then_throw(n, up):
        def go(r):
            for _ in range(n):
                if r.frame() or r.s.mode != pm.AIR:
                    return
            if r.frame("U" if up else "", True):
                return
            settle(r)
        return go

    def let_go(r):
        r.frame("", True)

    def fall(r):
        for _ in range(120):
            if r.frame() or r.s.mode != pm.AIR:
                return

    if s.mode == pm.GROUND:
        return [("walk on", walk(fwd, 4)), ("walk on far", walk(fwd, 16)), ("walk back", walk(back, 6)),
                ("throw up", throw(True)), ("throw ahead", throw(False))]
    if s.mode == pm.TIED:
        return [("climb", hold("U", 6)), ("climb far", hold("U", 16)), ("walk on", walk(fwd, 4)),
                ("walk on far", walk(fwd, 16)), ("walk back", walk(back, 6)), ("let go", let_go)]
    if s.mode == pm.ROPE:
        out = [("pump", pump(30, False)), ("pump long", pump(90, False)), ("pump and climb", pump(60, True)),
               ("climb", hold("U", 8)), ("slide", hold("D", 8)), ("wait", hold("", 20))]
        out += [(f"let go at {a}", let_go_at(a)) for a in (-30, -10, 10, 30, 50)]
        return out
    if s.mode == pm.AIR:
        return [("fall", fall)] + [(f"throw {'up' if up else 'ahead'} after {n}", fall_then_throw(n, up))
                                   for n in (0, 6, 14) for up in (False, True)]
    return []


def prove(seed, d, budget):
    """-> (inputs or None, nodes expanded)."""
    s, room = start(seed, d)
    pm.step(s, room)                                  # the build frame
    first = [("", False)]
    goal_x = 160 if d > 0 else -1

    def score(st, frames):
        hx = st.x >> 8
        return abs(goal_x - hx) * 4 + frames / 30

    heap = [(score(s, 1), 0, s, room, first)]
    seen = {key(s, room)}
    tick = 0
    expanded = 0
    while heap and expanded < budget:
        _, _, s0, r0, path = heapq.heappop(heap)
        expanded += 1
        for _name, go in moves(s0, d):
            s, room = clone(s0, r0)
            run = Run(s, room, d)
            go(run)
            if run.won:
                return path + run.inputs, expanded
            if run.lost or not run.inputs:
                continue
            k = key(s, room)
            if k in seen:
                continue
            seen.add(k)
            tick += 1
            p = path + run.inputs
            heapq.heappush(heap, (score(s, len(p)), tick, s, room, p))
    return None, expanded


def replay(seed, d, inputs):
    """Plays the inputs from the start on a fresh model. -> True if they
    cross: out of the far side, alive, on the last frame."""
    s, room = start(seed, d)
    for i, (st, fi) in enumerate(inputs):
        pm.step(s, room, st, fi)
        if s.mode == pm.DEAD or s.change == -d:
            return False
        if s.change == d:
            return i == len(inputs) - 1
    return False


def job(args):
    seed, budget = args
    out = {}
    for d, name in ((1, "right"), (-1, "left")):
        t = time.time()
        inputs, n = prove(seed, d, budget)
        if inputs and not replay(seed, d, inputs):
            raise RuntimeError(f"room ${seed:02X} {name}: the found input does not replay")
        out[name] = {"inputs": runs(inputs) if inputs else None, "nodes": n, "seconds": round(time.time() - t, 1),
                     "frames": len(inputs) if inputs else None}
    return seed, out


def runs(inputs):
    """[(stick, fire), ...] -> [[stick, fire, count], ...]."""
    out = []
    for st, fi in inputs:
        if out and out[-1][0] == st and out[-1][1] == fi:
            out[-1][2] += 1
        else:
            out.append([st, fi, 1])
    return out


def unruns(rs):
    return [(st, fi) for st, fi, n in rs for _ in range(n)]


def model_hash():
    h = hashlib.sha256()
    for f in ("piton_model.py", "prove_rooms.py"):
        h.update(open(os.path.join(HERE, f), "rb").read())
    return h.hexdigest()[:16]


def main():
    ap = argparse.ArgumentParser(description="Gate 7: every Piton room can be crossed both ways")
    ap.add_argument("out")
    ap.add_argument("--rooms", help="comma-separated room bytes, for trying the search")
    ap.add_argument("--budget", type=int, default=6000, help="states expanded per room and direction")
    args = ap.parse_args()
    seeds = [int(x, 0) for x in args.rooms.split(",")] if args.rooms else list(range(1, 256))
    t = time.time()
    with mp.Pool(os.cpu_count() or 1) as pool:
        results = dict(pool.map(job, [(sd, args.budget) for sd in seeds], chunksize=1))
    fails = [(sd, d) for sd, r in results.items() for d in ("right", "left") if not r[d]["inputs"]]
    frames = [r[d]["frames"] for r in results.values() for d in ("right", "left") if r[d]["frames"]]
    nodes = [r[d]["nodes"] for r in results.values() for d in ("right", "left")]
    print(f"gate 7: {len(seeds)} rooms, both ways, in {time.time() - t:.0f} s: "
          f"{2 * len(seeds) - len(fails)} crossings found, {len(fails)} not")
    if frames:
        print(f"  frames to cross: median {sorted(frames)[len(frames) // 2]}, most {max(frames)}; "
              f"states searched: median {sorted(nodes)[len(nodes) // 2]}, most {max(nodes)}")
    for sd, d in fails[:20]:
        print(f"  FAIL  room ${sd:02X} going {d}: floor type {sd >> 1 & 3}, roof {pm.roof_heights(sd)}")
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    json.dump({"model": model_hash(), "rooms": {f"{sd:02X}": r for sd, r in sorted(results.items())}},
              open(args.out, "w"))
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
