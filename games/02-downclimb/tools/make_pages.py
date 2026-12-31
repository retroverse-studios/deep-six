"""Writes src/pages.inc: the pages Downclimb shows while it waits, and its ending.

    python3 tools/make_pages.py src/pages.inc

HOW TO PLAY takes turns with the title and the first screen while the
cartridge waits; the ending shows after a game won with the shovel. Both are
lines of six characters drawn by Text48, so they cost words, letters and one
small routine (Page, in main.asm). Soundings has a QR code as well; Downclimb
has no room for one (decision 83).

Letters, in a block that must lie in one page, as Text48 reads it with
(zp),y: 3 blocks by 5 rows each in the font's style, the bottom row first,
then the blank's five zero bytes.

PageData holds glyphs' addresses' low bytes, which the assembler works
out, since Letters need not start a page. It is read backwards by Page: for each page, from its offset down, its
top margin in lines, then for each line its six glyphs' low bytes, the last
first, then 0. A line's last character is read first, so 0 ends the page
only if no line ends in a glyph whose low byte is 0. Only the first letter
can have one, if Letters starts a page: the letters are ordered so that no
line ends in it, and the blank is last.
"""
import sys

LETTERS = {         # rows from the top, 3 blocks each
    "A": ".#. #.# ### #.# #.#", "B": "##. #.# ##. #.# ##.", "C": ".## #.. #.. #.. .##",
    "D": "##. #.# #.# #.# ##.", "E": "### #.. ##. #.. ###", "F": "### #.. ##. #.. #..",
    "G": ".## #.. #.# #.# .##", "H": "#.# #.# ### #.# #.#", "I": "### .#. .#. .#. ###",
    "J": "..# ..# ..# #.# .#.", "K": "#.# #.# ##. #.# #.#", "L": "#.. #.. #.. #.. ###",
    "M": "#.# ### ### #.# #.#", "N": "##. #.# #.# #.# #.#", "O": ".#. #.# #.# #.# .#.",
    "P": "##. #.# ##. #.. #..", "R": "##. #.# ##. #.# #.#", "S": ".## #.. .#. ..# ##.",
    "T": "### .#. .#. .#. .#.", "U": "#.# #.# #.# #.# ###", "V": "#.# #.# #.# #.# .#.",
    "W": "#.# #.# ### ### #.#",
}

# Each page: its lines, six characters or fewer, centred.
PAGES = {
    "HOW": ["STICK", "MOVES", "FIRE", "JUMPS"],
    "END": ["OUT", "WITH", "SHOVEL"],
}
TEXT_LINES = 16     # a line: Text48's 12, its return, the next line's set-up and a gap
FIRST_LINE = 41     # Page starts early in line 40; the first line's set-up takes one more
LAST_LINE = 228     # the timer ends the page in line 230: all of it must be drawn before


def glyph(rows):
    """3 blocks by 5 rows -> 5 bytes, the bottom row first. A block is 2 pixels."""
    out = []
    for row in rows.split():
        b = 0
        for i, ch in enumerate(row):
            if ch == "#":
                b |= 0b11 << (6 - 2 * i)
        out.append(b)
    return out[::-1]


def main(out):
    lines = [line.center(6) for page in PAGES.values() for line in page]
    assert all(len(t) == 6 for t in lines), lines
    used = sorted({ch for t in lines for ch in t if ch != " "})
    missing = [ch for ch in used if ch not in LETTERS]
    assert not missing, f"no glyph for {missing}"
    enders = {t[-1] for t in lines}
    first = next(ch for ch in used if ch not in enders)   # never read first, so never taken for the end
    order = [first] + [ch for ch in used if ch != first]
    glyphs, at = [], {}
    for ch in order:
        at[ch] = len(glyphs)
        glyphs += glyph(LETTERS[ch])
    at[" "] = len(glyphs)
    glyphs += [0] * 5
    assert all(at[t[-1]] != 0 for t in lines)

    data, offsets = [], {}                  # forwards; written reversed
    for name, page_lines in PAGES.items():
        height = len(page_lines) * TEXT_LINES
        room = LAST_LINE - FIRST_LINE
        assert height <= room, f"{name} is {height} lines, more than {room}"
        page = [str(max(1, (room - height) // 2))]   # Wait takes 0 as 256
        for line in page_lines:
            page += [f"<(Letters+{at[ch]})" for ch in line.center(6)][::-1]   # Page fills the last character first
        page.append("0")
        rev = page[::-1]                    # Page reads down from the top margin
        offsets[name] = len(data) + len(rev) - 1
        data += rev
    assert all(v >= 2 for v in offsets.values()), "a page's offset must not be 0 or 1: they mean the cave and the title"

    with open(out, "w") as f:
        f.write("; pages.inc: made by tools/make_pages.py. Do not edit.\n")
        for name, off in offsets.items():
            f.write(f"PAGE_{name:<12}= {off}\n")
        f.write("\n        MAC PAGEDATA\n")
        f.write("PageData\n")
        for i in range(0, len(data), 16):
            f.write("        .byte " + ", ".join(data[i:i + 16]) + "\n")
        f.write("PageDataEnd\n")
        f.write("        ENDM\n")
        f.write("\n        MAC LETTERS\n")
        f.write("Letters\n")
        for i in range(0, len(glyphs), 16):
            f.write("        .byte " + ", ".join(f"${v:02X}" for v in glyphs[i:i + 16]) + "\n")
        f.write("LettersEnd\n")
        f.write("        ENDM\n")
    print(f"pages.inc: {len(used)} letters, {len(glyphs)} bytes, pages {len(data)} bytes")


if __name__ == "__main__":
    main(sys.argv[1])
