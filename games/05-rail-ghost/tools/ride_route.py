#!/usr/bin/env python3
"""Rides each game's line on the model with the inputs tools/prove_track.py
found, as gate 8 rides them on the cartridge.

    python3 tools/ride_route.py [build/routes]

A route file is one character a frame from the start of a run: "."
nothing, "U" up pressed, "D" down held, "F" fire pressed. Each run must
reach daylight. This prints how long it took, how many junctions it passed
and took, and the gems and lanterns it rode through.

It rides each line twice more, to show that the presses section 0 and
decision 13 ask to count do count:
  early   every up JUMP_EARLY - 2 frames before the frame whose move takes
          the front wheel to the hole, so JUMP_EARLY - 1 moves early: the
          rule's window is JUMP_EARLY moves at the speed of the press, and
          the speed can rise a step inside it. Every fire FIRE_EARLY - 1
          frames before the frame the cart crosses the ramp
  late    every up that jumps a hole LATE_GRACE - 1 frames after the front
          wheel has reached it
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import railghost_model as m  # noqa: E402

KEYS = {".": (False, False, False), "U": (True, False, False), "D": (False, True, False), "F": (False, False, True)}


def read_route(path):
    return [KEYS[ch] for ch in open(path).read().strip()]


def start(game):
    g = m.Game(game - 1)
    g.new_run(m.PLAY)
    return g


def play(game, route):
    """-> the Game before the route and after each frame of it."""
    g = start(game)
    out = [g]
    for inp in route:
        g = g.copy()
        g.frame(g.touch(), *inp)
        out.append(g)
    return out


def ride(game, route_dir):
    route = read_route(os.path.join(route_dir, f"game{game}.txt"))
    return m.make_line(m.SEEDS[game - 1]), play(game, route)[1:]


def moved(game, route, late):
    """The route with each up, and each fire if not late, moved as the docstring says."""
    games = play(game, route)
    out = [(False, d, False) for _, d, _ in route]
    for i, (u, d, f) in enumerate(route):
        if not (u or f):
            continue
        g = games[i]
        if u and g.slotK[g.lane] in m.HOLES:
            e = g.edge()
            reach = next(k for k in range(max(0, i - 200), len(route))
                         if ((games[k].px << 8 | games[k].posF) + games[k].speed) >> 8 >= e)
            j = reach + 1 + (m.LATE_GRACE - 1) if late else reach - (m.JUMP_EARLY - 2)
        elif f and not late:
            j = i - (m.FIRE_EARLY - 1)
        else:
            j = i
        j = max(0, j)
        out[j] = (u or out[j][0], out[j][1], f or out[j][2])
    return out


def main():
    route_dir = sys.argv[1] if len(sys.argv) > 1 else "build/routes"
    bad = 0
    for game in range(1, 5):
        line, games = ride(game, route_dir)
        end = games[-1]
        taken = sum(1 for g in games if g.slide == m.LANE_CHANGE)
        ok = end.gState == m.OVER and end.px >> 5 >= m.LINE
        bad += not ok
        print(f"  {'ok  ' if ok else 'FAIL'}  game {game}: {'daylight' if ok else 'stopped'} after {len(games)} frames, "
              f"{len(games) / 60:.1f} seconds; {end.junctions} junctions passed and {taken} taken; "
              f"{end.gems} gems and {end.lanterns} lanterns ridden through")
        route = read_route(os.path.join(route_dir, f"game{game}.txt"))
        for late in (False, True):
            r2 = moved(game, route, late)
            end2 = play(game, r2)[-1]
            ok2 = end2.gState == m.OVER and end2.px >> 5 >= m.LINE
            bad += not ok2
            n = sum(1 for a, b in zip(route, r2) if a != b)
            print(f"  {'ok  ' if ok2 else 'FAIL'}  game {game} with every press {'late' if late else 'early'}, "
                  f"{n} frames changed: " + ("daylight" if ok2 else f"crashed at segment {end2.px >> 5}"))
    print(f"ride: {'all reach daylight' if not bad else str(bad) + ' FAILED'}")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
