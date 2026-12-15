"""Where the author got stuck: reads a Stella save state of Cloudbase and says
where the wing is, in the model's terms.

In Stella, press F9 (Fn+F9 on a Mac laptop) to save a state to slot 0. Then:

    python3 tools/where.py                 # the newest cloudbase state
    python3 tools/where.py path/to/state

Stella's state file holds the console's 128 bytes of RAM uncompressed. They
are found by the bytes the cartridge never changes after power-on: the high
bytes of the kernel's pointers. Nothing is added to the cartridge.
"""
import glob
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import air_model as m  # noqa: E402

STATES = [os.path.expanduser("~/.config/stella/state"),
          os.path.expanduser("~/Library/Application Support/Stella/state")]
LAYERS = ["the gorge", "the valley air", "the blue", "the eagles' layer", "the cloud"]
STATE_NAMES = {0: "waiting to start", 1: "flying", 3: "on top: the run is won", 4: "out of daylight"}


def symbols():
    sym = {}
    with open(os.path.join(HERE, "..", "build", "cloudbase.sym")) as f:
        for line in f:
            p = line.split()
            if len(p) >= 2:
                try:
                    sym[p[0]] = int(p[1], 16)
                except ValueError:
                    pass
    return sym


def find_ram(data, sym):
    """The offset of RAM $80 in the state file."""
    fixed = {sym["p0p"] + 1: sym["Pics"] >> 8, sym["g1p"] + 1: sym["Pics"] >> 8,
             sym["c0p"] + 1: sym["PilCol"] >> 8, sym["ev"] + 1: sym["PairsA"] >> 8}
    hits = []
    for i in range(len(data) - 128):
        if all(data[i + a - 0x80] == v for a, v in fixed.items()) \
                and data[i + sym["variation"] - 0x80] <= 2 and data[i + sym["gState"] - 0x80] in STATE_NAMES:
            hits.append(i)
    if len(hits) != 1:
        sys.exit(f"where: found the RAM {len(hits)} times in the state; is it a Cloudbase state?")
    return hits[0]


def main():
    if len(sys.argv) > 1:
        path = sys.argv[1]
    else:
        found = sorted((f for d in STATES for f in glob.glob(os.path.join(d, "cloudbase*.st*"))),
                       key=os.path.getmtime)
        if not found:
            sys.exit(f"where: no cloudbase state in {' or '.join(STATES)}. In Stella, press F9 (Fn+F9) while flying.")
        path = found[-1]
    data = open(path, "rb").read()
    sym = symbols()
    base = find_ram(data, sym)

    def at(name, k=0):
        return data[base + sym[name] - 0x80 + k]

    band, line, x = at("band"), at("line"), at("pilotX")
    g = m.Game(at("variation"))
    g.band, g.line = band, line
    day = at("dayP") | at("dayP", 1) << 8
    secs = day // m.DAYMUL[at("variation")] if m.DAYMUL[at("variation")] else 0
    print(f"state file: {path}")
    print(f"game {at('variation') + 1}, {STATE_NAMES.get(at('gState'), at('gState'))}")
    print(f"band {band} of {m.TOP_BAND} ({band - m.START_BAND} climbed, {m.TOP_BAND - band} to go), "
          f"in {LAYERS[m.layer(band)]}, about {g.feet():,} feet; best band {at('best')}")
    print(f"wing at x {x}, flying {'east' if at('heading') == 1 else 'west'}"
          + (", collapsed" if at("collapse") else ""))
    print(f"daylight left: about {secs} s")
    for b in (band, band + 1):
        for mid, prof, strength in m.columns(b):
            d = m.wrap_d(x, mid)
            side = "here" if d == 0 else f"{abs(d)} px {'east' if d > 0 else 'west'}"
            print(f"  band {b}: a column, middle at x {mid} ({side}), "
                  f"{['wide', 'medium', 'narrow'][prof]}, strength {strength}"
                  + (" (weak: its top)" if b >= 16 * (b // 16) + 12 and b // 16 >= 3 and strength < 3 else ""))
    sink = m.SINK[m.BRAKE] + m.T["SINK_TURN"]
    lift = (m.lift_at(band, (x - m.T["TIP"]) % 160) + m.lift_at(band, (x + m.T["TIP"]) % 160)) >> 1
    print(f"lift under the wing {lift}/256 a frame; braked and turning it "
          + ("climbs" if lift > sink else "sinks"))
    ok = [xx for xx in range(160) if ((m.lift_at(band, (xx - 6) % 160) + m.lift_at(band, (xx + 6) % 160)) >> 1) > sink]
    if ok:
        runs, start = [], None                  # the runs of x, round the wrapped screen
        for xx in range(160):
            if xx in ok and start is None:
                start = xx
            if xx in ok and (xx + 1) % 160 not in ok:
                runs.append([start, xx])
                start = None
        if start is not None:
            runs.append([start, 159])
        if len(runs) > 1 and runs[0][0] == 0 and runs[-1][1] == 159:
            runs[0][0] = runs.pop()[0]
        spans = ", ".join(f"x {a} to {b}" for a, b in runs)
        print(f"in this band the wing climbs, braked, at {spans} ({len(ok)} px)")
    else:
        print("in this band the wing climbs nowhere, braked: move up through it from a column below")


if __name__ == "__main__":
    main()
