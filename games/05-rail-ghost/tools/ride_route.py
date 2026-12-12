#!/usr/bin/env python3
"""Rides each game's line on the model with the inputs tools/prove_track.py
found, as gate 8 rides them on the cartridge.

    python3 tools/ride_route.py [build/routes]

A route file is one character a frame from the start of a run: "."
nothing, "U" up pressed, "D" down held. Each run must reach daylight. This
prints how long it took, the flames it took, the bats it dodged and the
frames it rode in the dark.

It rides each line twice more, to show that the presses section 0 and
decision 13 ask to count do count:
  early   every up that jumps a pit JUMP_EARLY - 2 frames before the frame
          whose move takes the front wheel to the hole, so JUMP_EARLY - 1
          moves early: the rule's window is JUMP_EARLY moves at the speed
          of the press, and the speed can rise a step inside it
  late    every up that jumps a pit LATE_GRACE - 1 frames after the front
          wheel has reached it

A jump is left where it is when a dip or a bat is near the pit, less than
96 pixels in front of the cart's back or behind it: there the jump is
timed for both, and the dip or the bat sets when it can be made.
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
    return m.line2_of(game), play(game, route)[1:]


def moved(game, route, late):
    """The route with each up that jumps a hole moved as the docstring says."""
    games = play(game, route)
    out = [(False, d, False) for _, d, _ in route]
    for i, (u, d, f) in enumerate(route):
        if not u:
            continue
        g = games[i]
        j = i
        pk, back = g.slotK[m.PIT], g.px + g.nudP
        alone = not (g.slotK[m.AIR] in m.DEADLY and -96 < g.slotX[m.AIR] - back < 96)
        if alone and pk in m.HOLES and back < g.slotX[m.PIT] + m.HOLE[pk][1] and g.edge() - back <= m.JUMP_PX + 16:
            e = g.edge()
            reach = next(k for k in range(max(0, i - 200), len(route))
                         if (((games[k].px << 8 | games[k].posF) + games[k].speed) >> 8) + games[k].nudP >= e)
            j = max(0, reach + 1 + (m.LATE_GRACE - 1) if late else reach - (m.JUMP_EARLY - 2))
        out[j] = (True, out[j][1], False)
    return out


def main():
    route_dir = sys.argv[1] if len(sys.argv) > 1 else "build/routes"
    bad = 0
    for game in range(1, m.GAMES + 1):
        line, games = ride(game, route_dir)
        end = games[-1]
        flames = sum(1 for a, b in zip(games, games[1:]) if b.fuel > a.fuel + 1 and b.wicks == a.wicks)
        bats = sum(1 for a, b in zip(games, games[1:]) if a.slotK[m.AIR] in m.BATS and b.slotK[m.AIR] == m.PLAIN)
        dark = sum(1 for g in games if g.fuel == 0)
        ok = end.gState == m.OVER and end.px >> 5 >= m.LINE
        bad += not ok
        print(f"  {'ok  ' if ok else 'FAIL'}  game {game}: {'daylight' if ok else 'stopped'} after {len(games)} frames, "
              f"{len(games) / 60:.1f} seconds; {flames} flames taken, {bats} bats dodged, {dark} frames dark, "
              f"lamp fuel {end.fuel} and {end.wicks} wicks at the finish")
        route = read_route(os.path.join(route_dir, f"game{game}.txt"))
        for late in (False, True):
            r2 = moved(game, route, late)
            end2 = play(game, r2)[-1]
            ok2 = end2.gState == m.OVER and end2.px >> 5 >= m.LINE
            bad += not ok2
            n = sum(1 for a, b in zip(route, r2) if a != b)
            print(f"  {'ok  ' if ok2 else 'FAIL'}  game {game} with every jump over a pit {'late' if late else 'early'}, "
                  f"{n} frames changed: " + ("daylight" if ok2 else f"crashed at segment {end2.px >> 5}"))
    print(f"ride: {'all reach daylight' if not bad else str(bad) + ' FAILED'}")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
