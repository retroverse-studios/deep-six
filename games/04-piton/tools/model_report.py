#!/usr/bin/env python3
"""M2: pictures and numbers from the physics model, for the author.

    python3 tools/model_report.py build/model

Writes:
  swing.png       how a free swing keeps its size over a minute, and its period
  pump.png        how long pumping takes to build a swing from a dead hang
  reel.png        reeling in during a swing: the rope shortens, the swing speeds up
  release.png     where you fly when you let go at each moment of one swing
  reelpump.png    pumping by reeling in at the bottom and out at the ends
  crossing.png    one way across the M1 room from the floor, found by search
  report.txt      the numbers behind them
"""
import math
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import piton_model as pm  # noqa: E402

LINES = []


def note(text):
    print(text)
    LINES.append(text)


def swing(L, amp, frames, room, pump=None, stick=lambda s: ""):
    """A swing on its own: the M1 room's roof, no floor to touch down on."""
    room = pm.Room(roof=room.roof, floor=[False] * 160)
    s = pm.State(mode=pm.ROPE, ax=80, ay=8, L=L, angle=amp << 8)
    pm.place_on_rope(s)
    out = []
    for _ in range(frames):
        pm.step(s, room, stick(s))
        out.append((s.angle / 256, s.L, s.w / 256, s.x / 256, s.y / 256))
    return out


def peaks(trace):
    p, prev = [], 0
    for i, (a, _, w, _, _) in enumerate(trace):
        if (prev > 0 >= w) or (prev < 0 <= w):
            p.append((i, abs(a)))
        prev = w
    return p


def draw_room(ax, room, title):
    for r in range(4):
        for x in range(160):
            if room.roof[r][x]:
                ax.add_patch(plt.Rectangle((x, 4 * r), 1, 4, color="#888" if r < 2 else "#7a5a2a", lw=0))
    for x in range(160):
        if room.floor[x]:
            ax.add_patch(plt.Rectangle((x, pm.FLOOR_TOP), 1, 8, color="#7a5a2a", lw=0))
    ax.add_patch(plt.Rectangle((0, pm.PIT_TOP), 160, 5, color="#c33", lw=0))
    ax.set_xlim(0, 160)
    ax.set_ylim(89, 0)
    ax.set_aspect(1.2)            # a pair is a fifth wider than a pixel is tall, on screen
    ax.set_title(title, fontsize=10)
    ax.set_xlabel("pixels")
    ax.set_ylabel("pairs")


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "build/model"
    os.makedirs(out, exist_ok=True)
    room = pm.Room.m1()

    # ---- 1. a free swing over a minute ---------------------------------
    fig, axs = plt.subplots(1, 2, figsize=(11, 4))
    note("Free swing, one minute, no input. Change in swing size, and period:")
    for L in (12, 24, 40, 56, 64):
        for amp in (16, 40, 56):
            tr = swing(L, amp, 3600, room)
            pk = peaks(tr)
            a, b = sum(v for _, v in pk[:6]) / 6, sum(v for _, v in pk[-6:]) / 6
            per = 2 * (pk[-1][0] - pk[0][0]) / (len(pk) - 1)
            note(f"  rope {L:2d} pairs, swing {amp:2d} units: {100 * (b - a) / a:+.1f}% in a minute, "
                 f"period {per:.0f} frames ({per / 60:.2f} s)")
            if amp == 40:
                axs[0].plot([i / 60 for i, _ in pk], [v for _, v in pk], label=f"rope {L}")
        theory = 2 * math.pi * math.sqrt(L / (pm.G / 256))
    Ls = list(range(12, pm.L_MAX + 1, 4))
    for amp in (16, 40):
        pers = []
        for L in Ls:
            pk = peaks(swing(L, amp, 900, room))
            pers.append(2 * (pk[-1][0] - pk[0][0]) / (len(pk) - 1) / 60)
        axs[1].plot(Ls, pers, "o-", label=f"swing {amp} units")
    axs[1].plot(Ls, [2 * math.pi * math.sqrt(L / (pm.G / 256)) / 60 for L in Ls], "k--", label="small swings, exact")
    axs[0].set(title="Size of a free swing over a minute, from 40 units", xlabel="seconds",
               ylabel="angle at the end of each half swing (units)", ylim=(0, 56))
    axs[1].set(title="Time for one full swing", xlabel="rope length (pairs)", ylabel="seconds")
    for a in axs:
        a.legend(fontsize=8)
        a.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(f"{out}/swing.png", dpi=110)

    # ---- 2. pumping from a dead hang -----------------------------------
    fig, ax = plt.subplots(figsize=(7, 4))
    note("\nPumping from a dead hang, pushing the way the swing is going:")
    with_motion = lambda s: ("R" if s.w > 0 else "L") if s.w != 0 else "R"   # noqa: E731
    for L in (24, 40, 56, 64):
        tr = swing(L, 0, 900, room, stick=with_motion)
        ax.plot([i / 60 for i in range(len(tr))], [abs(a) for a, *_ in tr], label=f"rope {L}", lw=0.8)
        t40 = next((i for i, (a, *_) in enumerate(tr) if abs(a) >= 40), None)
        tmax = next((i for i, (a, *_) in enumerate(tr) if abs(a) >= pm.ANGLE_MAX), None)
        note(f"  rope {L}: 40 units after {t40 / 60 if t40 else float('nan'):.1f} s, "
             f"the limit of {pm.ANGLE_MAX} after {tmax / 60 if tmax else float('nan'):.1f} s")
    ax.axhline(pm.ANGLE_MAX, color="k", ls="--", lw=0.8)
    ax.set(title="Pumping from a dead hang", xlabel="seconds", ylabel="angle (units, 64 = level)")
    ax.legend(fontsize=8)
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(f"{out}/pump.png", dpi=110)

    # ---- 3. reeling in mid-swing ---------------------------------------
    fig, ax = plt.subplots(figsize=(7, 4))
    tr = swing(56, 30, 240, room, stick=lambda s: "U")
    ax.plot([i / 60 for i in range(len(tr))], [a for a, *_ in tr], label="angle (units)")
    ax.plot([i / 60 for i in range(len(tr))], [L for _, L, *_ in tr], label="rope (pairs)")
    ax.plot([i / 60 for i in range(len(tr))], [10 * w for *_, w, _, _ in [(t[0], t[1], t[2], 0, 0) for t in tr]],
            label="angular speed x 10")
    ax.set(title="Holding up from a 56-pair rope swinging 30 units", xlabel="seconds")
    ax.legend(fontsize=8)
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(f"{out}/reel.png", dpi=110)
    pk = peaks(tr)
    note(f"\nReeling in from 56 pairs at 30 units: the rope is {tr[-1][1]} pairs after 4 s; "
         f"the swing's turning points go {', '.join(f'{v:.0f}' for _, v in pk[:6])} units")

    # ---- 3b. pumping by reeling, the way a child pumps a swing ---------
    # Reel in near the bottom, pay out at the turning points. Timing is the
    # whole of it: reel at the wrong moments and the swing does not grow.
    fig, ax = plt.subplots(figsize=(7, 4))
    note("\nPumping by reeling: up within 8 units of the bottom, down while the swing turns "
         "(angular speed under 0.5), from a swing of 8 units:")
    def reel_pump(s):
        return "U" if abs(s.angle >> 8) < 8 else "D" if abs(s.w) < 0x80 else ""
    def both(s):
        return reel_pump(s) + with_motion(s)
    for L in (40, 56):
        for name, rule, ls in (("reeling", reel_pump, "-"), ("left and right", with_motion, ":"),
                               ("both", both, "--")):
            tr = swing(L, 8, 900, room, stick=rule)
            if L == 56:
                ax.plot([i / 60 for i in range(len(tr))], [abs(a) for a, *_ in tr], ls=ls, lw=1,
                        label=name)
            t40 = next((i for i, (a, *_) in enumerate(tr) if abs(a) >= 40), None)
            note(f"  rope {L}, {name}: 40 units after {t40 / 60 if t40 else float('nan'):.1f} s")
    ax.axhline(pm.ANGLE_MAX, color="k", ls="--", lw=0.8)
    ax.set(title="Building a swing on a 56-pair rope, three ways", xlabel="seconds",
           ylabel="angle (units, 64 = level)", xlim=(0, 8))
    ax.legend(fontsize=8)
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(f"{out}/reelpump.png", dpi=110)

    # ---- 4. letting go at each moment of a swing -----------------------
    fig, ax = plt.subplots(figsize=(7, 4.6))
    draw_room(ax, room, "Letting go every 4 frames of one swing. Green: stood. Blue: out of\nthe side, to the next chamber. Grey: the pit. Red: landed too hard")
    base = pm.State(mode=pm.ROPE, ax=80, ay=8, L=40, angle=48 << 8)
    pm.place_on_rope(base)
    outcomes = {"stood": 0, "splat": 0, "out of the side, to the next chamber": 0, "pit": 0}
    for k in range(0, 110, 4):
        s = pm.State(**vars(base))
        for _ in range(k):
            pm.step(s, pm.Room.m1())
        r2 = pm.Room.m1()
        pm.step(s, r2, fire=True)
        path = [(s.x / 256, s.y / 256)]
        for _ in range(240):
            pm.step(s, r2)
            path.append((s.x / 256, s.y / 256))
            if s.mode in (pm.GROUND, pm.DEAD) or not 0 <= s.x >> 8 < 160:
                break
        how = ("stood" if s.mode == pm.GROUND else "splat" if "landed" in s.died
               else "out of the side, to the next chamber" if not -8 < s.x / 256 < 168 or not 0 <= s.x >> 8 < 160
               else "pit")
        outcomes[how] += 1
        col = {"stood": "#2a2", "splat": "#d22", "out of the side, to the next chamber": "#36c", "pit": "#999"}[how]
        ax.plot([p[0] for p in path], [p[1] for p in path], color=col, lw=0.8)
    ax.plot([80], [8], "ko", ms=3)
    note(f"\nLetting go from a 40-pair rope swinging 48 units, at 28 moments: " +
         ", ".join(f"{v} {k}" for k, v in outcomes.items()))
    fig.tight_layout()
    fig.savefig(f"{out}/release.png", dpi=110)

    # ---- 5. a crossing from the floor, found by search ------------------
    # Stand on the left ledge, throw straight up, hold up to climb for a
    # while, then pump the way the swing is going and let go on a forward
    # swing. The search tries where to stand, how long to climb, how long to
    # pump and when to let go.
    def run(x0, climb, pump, rel, keep=False):
        r = pm.Room.m1()
        s = pm.State(x=x0 << 8)
        pm.step(s, r, "U", True)
        path, t, let_go, f = [], None, False, 0
        while f < 1500:
            f += 1
            if s.mode == pm.GROUND and t is None:
                pm.step(s, r, "")
            else:
                if t is None:
                    t = f
                k = f - t
                if k < climb:
                    stick, fire = "U", False
                elif k < climb + pump or let_go:
                    stick, fire = ("" if let_go else ("R" if s.w >= 0 else "L")), False
                else:
                    if s.mode == pm.ROPE and s.w > 0 and s.angle >= rel << 8:
                        stick, fire, let_go = "", True, True
                    else:
                        stick, fire = ("R" if s.w >= 0 else "L"), False
                pm.step(s, r, stick, fire)
            if keep:
                path.append((s.x / 256, s.y / 256, s.mode))
            if let_go and (s.mode in (pm.DEAD, pm.GROUND) or not 0 <= s.x >> 8 < 160):
                break
            if s.mode == pm.DEAD:
                break
        how = ("out right" if s.x >> 8 >= 160 else "splat" if "landed" in s.died else "pit"
               if s.mode == pm.DEAD else "stood right" if s.x >> 8 >= 104 and s.mode == pm.GROUND
               else "never let go" if not let_go else "stood left")
        return how, f, path

    best, tally = None, {}
    for x0 in range(20, 56, 5):
        for climb in (0, 10, 20, 30):
            for pump in (0, 60, 120, 240):
                for rel in range(0, 57, 4):
                    how, f, _ = run(x0, climb, pump, rel)
                    tally[how] = tally.get(how, 0) + 1
                    if how in ("out right", "stood right") and (best is None or f < best[0]):
                        best = (f, x0, climb, pump, rel, how)
    note("\nFrom standing on the left ledge: throw straight up, climb, pump with the swing, let go on a "
         "forward swing. " + ", ".join(f"{v} {k}" for k, v in sorted(tally.items())))
    fig, ax = plt.subplots(figsize=(7, 4.6))
    draw_room(ax, pm.Room.m1(), "The quickest way across from the floor, found by search.\n"
              "Green: standing. Blue: on the rope. Orange: in the air")
    if best:
        f, x0, climb, pump, rel, how = best
        _, _, path = run(x0, climb, pump, rel, keep=True)
        cols = {pm.GROUND: "#2a2", pm.TIED: "#2a2", pm.AIR: "#d80", pm.ROPE: "#36c", pm.DEAD: "#d22"}
        for (x0_, y0, m0), (x1, y1, _) in zip(path, path[1:]):
            ax.plot([x0_, x1], [y0, y1], color=cols[m0], lw=1.2)
        note(f"  quickest: stand at x {x0}, climb {climb} frames, pump {pump}, let go at {rel} units: "
             f"{how}, {f} frames ({f / 60:.1f} s) from the throw")
    fig.tight_layout()
    fig.savefig(f"{out}/crossing.png", dpi=110)

    open(f"{out}/report.txt", "w").write("\n".join(LINES) + "\n")


if __name__ == "__main__":
    main()
