#!/usr/bin/env python3
"""Rides each game's line on the model with the inputs tools/prove_track.py
found, as gate 8 will ride them on the cartridge.

    python3 tools/ride_route.py [build/routes]

A route file is one character a frame: "." nothing, "U" up pressed, "D"
down held, "F" fire pressed. Each run must reach daylight. This prints
how long it took, how many junctions it passed and took, the gems and
lanterns it rode through, and what the lantern's stub says at the end.

It rides each line again with every up pressed JUMP_EARLY - 1 frames
before the cart reaches the hole's edge, and every fire FIRE_EARLY - 1
frames before it reaches the ramp, to show that presses a little early
still count, as section 0 of the spec asks.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import railghost_model as m  # noqa: E402

KEYS = {".": (False, False, False), "U": (True, False, False), "D": (False, True, False), "F": (False, False, True)}


def read_route(path):
    return [KEYS[ch] for ch in open(path).read().strip()]


def ride(game, route_dir):
    line = m.make_line(m.SEEDS[game - 1])
    frames = m.play(line, read_route(os.path.join(route_dir, f"game{game}.txt")))
    return line, frames


def early(line, route):
    """The route with each up moved to JUMP_EARLY - 1 frames before the frame
    the cart's middle reaches the hole's edge, and each fire to FIRE_EARLY - 1
    frames before the frame it crosses the ramp point."""
    carts = [m.Cart()] + m.play(line, route)
    mids = [(c.pos >> 8) + m.MID for c in carts]        # before each step
    out = [(False, d, False) for _, d, _ in route]
    for i, (u, d, f) in enumerate(route):
        if not (u or f):
            continue
        c = carts[i]
        if u:
            h = m.next_hole(line, c.lane, mids[i]) or (mids[i] + 1, 0)
            edge = next(k for k in range(i, len(route)) if mids[k + 1] >= h[0])
            j = edge - (m.JUMP_EARLY - 1)
        else:
            j = i - (m.FIRE_EARLY - 1)
        out[max(0, min(i, j))] = (u, out[max(0, min(i, j))][1], f)
    return out


def main():
    route_dir = sys.argv[1] if len(sys.argv) > 1 else "build/routes"
    bad = 0
    for game in range(1, 5):
        line, frames = ride(game, route_dir)
        end = frames[-1]
        taken = sum(1 for a, b in zip(frames, frames[1:]) if b.slide == m.LANE_CHANGE)
        lanes = sorted({c.lane for c in frames})
        ok = end.over == "daylight"
        bad += not ok
        print(f"  {'ok  ' if ok else 'FAIL'}  game {game}: {end.over or 'still riding'} after {end.frames} frames, "
              f"{end.frames / 60:.1f} seconds; {end.junctions} junctions passed and {taken} taken, in lanes {lanes}; "
              f"{end.gems} gems and {end.lanterns} lanterns ridden through; the lantern's stub ends at level {end.light}")
        route = read_route(os.path.join(route_dir, f"game{game}.txt"))
        moved_route = early(line, route)
        end2 = m.play(line, moved_route)[-1]
        moved = sum(1 for a, b in zip(route, moved_route) if a != b)
        ok2 = end2.over == "daylight"
        bad += not ok2
        print(f"  {'ok  ' if ok2 else 'FAIL'}  game {game} with every press early, {moved} frames changed: "
              f"{end2.over or 'still riding'}" + ("" if ok2 else f" at segment {(end2.pos >> 8) // m.SEG}"))
    print(f"ride: {'all reach daylight' if not bad else str(bad) + ' FAILED'}")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
