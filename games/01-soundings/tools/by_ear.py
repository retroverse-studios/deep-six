#!/usr/bin/env python3
"""The play-by-ear test for Soundings (spec section 9).

    python3 tools/by_ear.py build/soundings.bin build/soundings.sym

The claim to earn is a descent that can be played by ear. This plays whole
dives on the model, tools/soundings_model.py, with a player that is given
only what the two sound channels are doing: for each channel its volume,
and its tone and pitch while the volume is not zero. A register nobody can
hear is hidden from it. It never sees the trench, the submarine, the
oxygen or the depth. Gate 8 shows the cartridge makes these sounds on the
same frames as the model does.

What the listener does, all of it. Low sounds are on the left and high
ones on the right, and it steers away from what it hears:
  - it holds the stick down, to dive at the double rate
  - a knock is rock, low if the rock is on the left and high if on the
    right: it steers away from it until the hull drones again
  - a tick is a mine ahead, low or high the same way: it stops diving
    fast and steers away until the ticking stops, unless that is into
    rock, where it holds still
  - a throb is an eel, low or high the same way: it steers away, still
    diving fast
It does nothing about vents, wrecks or the alarm, and it never pings.

The claim is not earned yet. Six listeners dive: the one above, the same
with half and with a third of the drift, and those three again ignoring
eels. The test passes if every one of them in game 4, which has four spare
tanks, gets through the first three zones to 4,000 fathoms, and it says
how many reached the hatch. Which of them does, if any, turns on small
things: when sound first went in one did, and after an eel's timing moved
by a frame none did. Eels are what stop them. A mine ticks in time to be
steered round and rock says which way is clear, but an eel crosses its
whole band, and by ear it is only known to be near and on which side.
LEDGER.md and decisions 42 and 43 have the numbers. Games 1 to 3 are
reported and not required.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "shared", "tools"))
import soundings_model as sm  # noqa: E402
from vcs import symbols  # noqa: E402

LIMIT = 40000           # frames: a dive at the slow rate with no stops is 28,800


def heard(s):
    """What a person could hear: a channel's tone and pitch only while it has a volume."""
    return (s.vol0, s.audc0 if s.vol0 else None, s.audf0 if s.vol0 else None,
            s.vol1, s.audc1 if s.vol1 else None, s.audf1 if s.vol1 else None)


class Listener:
    def __init__(self, eels=True, cap=24):
        self.eels, self.cap = eels, cap
        self.since_knock = self.since_tick = self.since_throb = 999
        self.off = self.away = self.eel = ""
        self.resting = False
        self.gap = 32                                   # frames between a mine's last two ticks
        self.v = 0                                      # what it takes its own drift to be

    def push(self, way, rate, cap=None):
        """Steer that way, but gently: it lets go while it takes its drift to be at the cap."""
        want = {"L": -1, "R": 1, "": 0}[way]
        hold = way if want and self.v * want < (cap or self.cap) else ""
        self.v += 2 * {"L": -1, "R": 1, "": 0}[hold] or (-1 if self.v > 0 else 1 if self.v < 0 else 0)
        return hold + rate

    def __call__(self, sound):
        vol0, tone0, pitch0, vol1, tone1, pitch1 = sound
        self.since_knock += 1
        self.since_tick += 1
        self.since_throb += 1
        if vol0 == 14 and tone0 == sm.SND_ROCK & 15:    # a knock's first frame: the way off the rock
            self.since_knock, self.off, self.v = 0, "L" if pitch0 == sm.ROCK_HIGH else "R", 0
            self.resting = True                         # unless the hull is heard again
        if vol1 and tone1 == sm.DRONE[0] or self.since_knock > 17:
            self.resting = False                        # the hull drones: it is diving
        if vol1 and tone1 == sm.TICK[0]:                # a mine ahead: away from its side
            if self.since_tick > self.gap + 4:
                self.gap = 32                           # a new mine
            elif self.since_tick > 1:
                self.gap = self.since_tick
            self.since_tick, self.away = 0, "R" if pitch1 == sm.TICK_LEFT else "L"
        elif vol1 and tone1 == sm.THROB[0]:
            self.since_throb, self.eel = 0, "R" if pitch1 == sm.THROB_LEFT else "L"
        if self.resting:                                # on rock: off it, whatever else is about
            return self.push(self.off, "D")
        if self.since_tick <= self.gap + 4:             # a mine still ahead: away from it, unless that
            if self.since_knock <= 17 and self.off != self.away:    # is into rock, where it holds still
                return self.push("", "")
            return self.push(self.away, "")
        if self.eels and self.since_throb <= 20:        # an eel: away from it, at full tilt, and down
            return self.push(self.eel, "D", 24)
        return self.push("", "D")


def dive(tab, game, eels, cap):
    s = sm.State()
    sm.new_game(s, game - 1)
    ear = Listener(eels, cap)
    stick, hurts = "", 0
    for f in range(LIMIT):
        hit = sm.touch(s, tab)
        sm.step(s, hit, stick, False)
        if s.snd0 == 31 and s.audc0 == sm.SND_HURT & 15 and s.gState == sm.PLAY:
            hurts += 1
        if s.gState != sm.PLAY:
            return s.depthHi >= sm.FLOOR >> 8, f, s, hurts
        stick = ear(heard(s))
    return False, LIMIT, s, hurts


BAR = 0x4000            # BCD fathoms every listener must pass in game 4: the Abyss


def main():
    rom, sym_path = sys.argv[1], sys.argv[2]
    tab = sm.Tables(open(rom, "rb").read(), symbols(sym_path))
    short, floors = [], 0
    print("by ear: a player given only the two sound channels")
    for game in (4, 3, 2, 1):
        for eels in (True, False):
            for cap in (24, 12, 8):
                reached, frames, s, hurts = dive(tab, game, eels, cap)
                depth = f"{s.depthHi:02X}{s.depthLo:02X}".lstrip("0") or "0"
                bad = game == 4 and (s.depthHi << 8 | s.depthLo) < BAR
                floors += game == 4 and reached
                hand = {24: "a full hand on the stick", 12: "half the drift", 8: "a third of the drift"}[cap]
                print(f"  game {game}, {'steering from eels' if eels else 'ignoring eels'}, {hand}: "
                      f"{'the hatch' if reached else depth + ' fathoms'} in {frames / 60:.0f} s, "
                      f"{hurts} mines and eels touched, {s.tanks} spare tanks left" + ("  FAIL" if bad else ""))
                if bad:
                    short.append(depth)
    print(f"by ear: in game 4, {'all six listeners pass 4,000 fathoms' if not short else 'FAIL, ' + str(len(short)) + ' stopped short of 4,000 fathoms'}, "
          f"and {floors} of the six reached the hatch"
          + ("" if floors else ". The dive cannot yet be made by ear to the floor"))
    sys.exit(1 if short else 0)


if __name__ == "__main__":
    main()
