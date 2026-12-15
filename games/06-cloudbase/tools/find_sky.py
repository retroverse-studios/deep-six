"""Choose the sky: the two hash constants in src/tune.inc.

    python3 tools/find_sky.py           try every HASH_STAGE, then every HASH_BAND

Different constants give different skies. Each candidate must pass gate 7,
tools/prove_air.py, and is then scored by the spec's section 5, "Finding a
good sky":

- the crossings should differ: some short, some most of the screen;
- the wind should change direction several times on the way up;
- two eagle columns should not be next to each other.

HASH_STAGE is chosen first, with tune.inc's HASH_BAND, then HASH_BAND with
the chosen HASH_STAGE. HASH_BAND sets each band's wobble, its birds and the
gorge's spurs: it is scored by birds marking about half the bands with birds.
The tool prints the best few; copy the chosen pair into tune.inc by hand.
"""
import air_model as m
import prove_air as P


def passes():
    fails = []
    P.check_climb(fails)
    if not fails:
        P.check_crossings(fails)
    if not fails:
        shortest = min(m.DAY) * 60
        for v in range(m.GAMES):
            f = P.full_flight(v)
            if f is None or f * 3 > shortest * 2:
                fails.append(v)
                break
    if not fails:
        P.check_gorge(fails)
    return not fails


def stage_score():
    """Variety in the crossings and the wind, and eagles apart."""
    gaps = []
    for s in range(3, m.STAGES - 1):
        a = m.column(s, 16 * s + 15)[0]
        b = m.column(s + 1, 16 * (s + 1) - 6)[0]
        gaps.append(abs(P.wrap_d(a, b)))
    short = sum(g < 24 for g in gaps)
    long_ = sum(g >= 56 for g in gaps)
    mid = len(gaps) - short - long_
    winds = [m.stage_wind(s) for s in range(3, m.STAGES)]
    turns = sum((a > 0) != (b > 0) for a, b in zip(winds, winds[1:]))
    eagles = [s for s in range(m.STAGES) if m.layer(16 * s) == m.EAGLES
              and (m.hash8(s, m.T["HASH_STAGE"]) >> 7) & 1]
    apart = all(b - a > 1 for a, b in zip(eagles, eagles[1:]))
    if not apart or not eagles or min(short, mid, long_) == 0:
        return None
    return min(short, mid, long_) * 10 + turns, f"crossings {short} short, {mid} middling, {long_} long; " \
        f"the wind turns {turns} times; eagles in stages {eagles}"


def band_score():
    """Birds in about half the bands that can have them."""
    bands = [b for b in range(m.TOP_BAND) if m.layer(b) in (m.VALLEY, m.EAGLES)]
    birds = sum(m.bird_x(b, 0) is not None for b in bands)
    share = birds * 100 // len(bands)
    spurs = sum(m.spurs(b) != (0, 0) for b in range(16, m.GORGE_TOP))
    return -abs(share - 50) + min(spurs, 16), f"birds in {share}% of their bands, spurs in {spurs} gorge bands"


def search(name, score):
    keep = m.T[name]
    found = []
    for k in range(256):
        m.T[name] = k
        s = score()
        if s is None:
            continue
        if passes():
            found.append((s[0], k, s[1]))
    m.T[name] = keep
    found.sort(reverse=True)
    return found


def main():
    print(f"tune.inc now: HASH_STAGE ${m.T['HASH_STAGE']:02X}, HASH_BAND ${m.T['HASH_BAND']:02X}")
    stages = search("HASH_STAGE", stage_score)
    print(f"HASH_STAGE: {len(stages)} of 256 pass and score")
    for sc, k, why in stages[:5]:
        print(f"  ${k:02X}  score {sc}: {why}")
    if not stages:
        return
    m.T["HASH_STAGE"] = stages[0][1]
    bands = search("HASH_BAND", band_score)
    print(f"HASH_BAND, with HASH_STAGE ${stages[0][1]:02X}: {len(bands)} of 256 pass")
    for sc, k, why in bands[:5]:
        print(f"  ${k:02X}  score {sc}: {why}")


if __name__ == "__main__":
    main()
