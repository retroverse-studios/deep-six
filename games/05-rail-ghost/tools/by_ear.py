#!/usr/bin/env python3
"""The play-by-ear test for Rail Ghost (spec section 9, decisions 69 and 71).

    python3 tools/by_ear.py

Plays all three games on tools/railghost_model.py with the lamp forced to
empty (fuel = 0) every frame, and a listener that is given ONLY what
Channel 0 is sounding: volume, and tone and pitch while volume is non-zero.
It never sees the track, the position or the speed. Gate 8 proves the
cartridge drives AUDC0, AUDF0 and AUDV0 the same as the model on every
frame.

What the listener does:
  - on the onset of a high blip (gap or double gap): taps up after a short
    reaction delay (5 frames for a double gap, 2 for a single gap)
  - on the onset of a low blip (low hazard): holds down for 36 frames
  - on a low bat's squeak, which sounds as the bat comes onto the screen:
    taps up a little later, so the jump is at its height as the bat
    arrives. It knows which game it is playing and how long it has been
    riding, as a player does: bats fly at half speed for the first
    BAT_EARLY segments, so in games 1 and 2 it waits JUMP_BAT_EARLY frames
    until then and JUMP_BAT after, and in game 3, whose bats are faster,
    JUMP_BAT_FAST throughout
  - on a high bat's squeak: holds down from DUCK_FROM frames for DUCK_FOR

Spec section 9 asks for survival past 100 segments in the dark. Exit status
0 when all three games pass 100 segments.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import railghost_model as m  # noqa: E402

TARGET_SEG = 100
JUMP_BAT, JUMP_BAT_EARLY, JUMP_BAT_FAST = 10, 16, 9
DUCK_FROM, DUCK_FOR = 4, 50


def heard(g):
    """What a player can hear on Channel 0: volume, plus tone and pitch when audible."""
    return (g.audv0, g.audc0 if g.audv0 else None, g.audf0 if g.audv0 else None)


class Listener:
    def __init__(self, game=1):
        self.game = game
        self.early = frames_to(m.BAT_EARLY)             # how long the bats' slow stretch lasts
        self.prev = (0, None, None)
        self.up_at = []
        self.duck_at = []
        self.duck = 0
        self.cool = 0
        self.t = 0

    def __call__(self, sound):
        vol, tone, pitch = sound
        onset = vol > 0 and self.prev[0] == 0
        self.prev = sound
        if self.cool:
            self.cool -= 1
        if onset:
            if (tone, pitch) == (m.WARN_C[1], m.WARN_F[1]):        # single gap: high blip
                self.up_at.append(self.t + 2)
            elif (tone, pitch) == (m.WARN_C[2], m.WARN_F[2]):      # double gap: higher blip
                self.up_at.append(self.t + 5)
            elif (tone, pitch) == (m.WARN_C[3], m.WARN_F[3]):      # low hazard: low blip
                self.duck = 36
            elif not self.cool and (tone, pitch) == (m.WARN_C[4], m.WARN_F[4]):   # low bat
                wait = JUMP_BAT_FAST if self.game > 2 else JUMP_BAT_EARLY if self.t < self.early else JUMP_BAT
                self.up_at.append(self.t + wait)
                self.cool = 12                                     # its second squeak
            elif not self.cool and (tone, pitch) == (m.WARN_C[5], m.WARN_F[5]):   # high bat
                self.duck_at.append(self.t + DUCK_FROM)
                self.cool = 12
        up = self.t in self.up_at
        if up:
            self.up_at = [x for x in self.up_at if x != self.t]
        if self.t in self.duck_at:
            self.duck_at = [x for x in self.duck_at if x != self.t]
            self.duck = DUCK_FOR
        down = self.duck > 0
        if self.duck:
            self.duck -= 1
        self.t += 1
        return up, down


def frames_to(seg):
    """Frames a run takes to reach a segment: the speed's steps are the same in every game."""
    speed, pos, frames = m.T["SPEED_START"], 0, 0
    while pos >> 8 < seg * m.SEG:
        if (pos >> 8) // m.SEG != ((pos + speed) >> 8) // m.SEG and ((pos + speed) >> 8) // m.SEG % 16 == 0:
            speed = min(m.SPEED_TOP, speed + m.T["SPEED_STEP"])
        pos += speed
        frames += 1
    return frames


def ride_blind(game):
    g = m.Game(game - 1)
    g.new_run(m.PLAY)
    ear = Listener(game)
    up = down = False
    frames = 0
    while g.gState == m.PLAY and frames < 6000:
        g.fuel = 0                                      # lamp forced out every frame
        g.prepare()
        hit = g.touch()
        g.frame(hit, up=up, down=down)
        frames += 1
        if g.gState != m.PLAY:
            break
        up, down = ear(heard(g))
    seg = g.px >> 5
    return seg >= TARGET_SEG, seg, g.gState == m.OVER and seg >= m.LINE, frames, "pit" if g.grace > m.LATE_GRACE else m.NAMES[g.slotK[m.AIR]]


def main():
    bad = 0
    print("by ear: a listener given only Channel 0 with the lamp forced to empty")
    for game in range(1, m.GAMES + 1):
        ok, seg, won, frames, k = ride_blind(game)
        bad += not ok
        end = "daylight (400)" if won else f"stopped at segment {seg}, at a {k}"
        print(f"  {'ok  ' if ok else 'FAIL'}  game {game}: {end} in {frames} frames ({frames / 60:.1f} s)")
    print(f"by ear: {'all three pass' if not bad else str(bad) + ' FAILED'} (need >= {TARGET_SEG} segments)")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
