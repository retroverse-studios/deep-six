"""Writes src/pages.inc: the pages Undercut shows while it waits, and its ending.

    python3 tools/make_pages.py src/pages.inc

HOW TO PLAY and the manual's QR code take turns with the title while the
cartridge waits; the ending shows after a game that breaks through into
the Hollow. Made as Soundings' are (decision 84). All
of it is drawn by Text48, six characters across, so the pages cost words,
letters and the code's squares, and one small routine (Page, in main.asm).

Glyphs, in one page of the ROM, which Text48 reads with (zp),y. They need
not start it: PageData holds their addresses' low bytes, which the
assembler works out.
  a column of 25 zero bytes: the code's empty side columns, and the blank
  the code: four columns of 25 rows, the bottom row first, as Text48 counts
  the letters: 3 blocks by 5 rows in the font's style (shared/font.inc)

PageData is read backwards by Page: for each page, from its offset down,
its top margin in lines, then each line's height (9 for words, 49 for the
code) and its six glyphs' low bytes, the last first, then 0.

The code is version 2, 25 by 25, correction level M, made by the segno
library. Its address is a signpost on the site, so the manual can move
without a new cartridge: hub/3/index.html sends the phone on.
"""
import sys

import segno

ADDRESS = "HTTPS://DEEP-SIX.RETROVERSE.STUDIO/3"

LETTERS = {         # rows from the top, 3 blocks each
    "A": ".#. #.# ### #.# #.#", "C": ".## #.. #.. #.. .##", "D": "##. #.# #.# #.# ##.",
    "E": "### #.. ##. #.. ###", "F": "### #.. ##. #.. #..", "G": ".## #.. #.# #.# .##",
    "H": "#.# #.# ### #.# #.#", "I": "### .#. .#. .#. ###", "K": "#.# #.# ##. #.# #.#",
    "L": "#.. #.. #.. #.. ###", "M": "#.# ### ### #.# #.#", "N": "##. #.# #.# #.# #.#",
    "O": ".#. #.# #.# #.# .#.", "P": "##. #.# ##. #.. #..", "R": "##. #.# ##. #.# #.#",
    "S": ".## #.. .#. ..# ##.", "T": "### .#. .#. .#. .#.", "U": "#.# #.# #.# #.# ###",
    "W": "#.# #.# ### ### #.#", "B": "##. #.# ##. #.# ##.", "V": "#.# #.# #.# #.# .#.",
}

# Each page: its lines, six characters or fewer, centred. "@" is the code.
PAGES = {
    "HOW": ["STICK", "DIGS", "FIRE", "PUSHES"],
    "CODE": ["@", "MANUAL"],
    "END": ["INTO", "THE", "HOLLOW"],
}
TEXT_LINES = 16     # a line of words: Text48's 12, its return, the next line's set-up and a gap
CODE_LINES = 71     # the code: set-up, 8 light lines each side and its 25 rows of two lines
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


def qr_columns():
    """The code as four columns of 25 bytes, the bottom row first, at dots 12 to 36 of 48."""
    q = segno.make(ADDRESS, error="m", micro=False, boost_error=False)
    assert q.version == 2, q.version
    rows = [list(r) for r in q.matrix]
    n = len(rows)
    left = 12
    cols = [[0] * n for _ in range(4)]
    for r in range(n):
        for c in range(n):
            if rows[r][c]:
                dot = left + c
                k = dot // 8 - 1
                assert 0 <= k < 4
                cols[k][n - 1 - r] |= 0x80 >> (dot % 8)
    return cols, rows


def main(out):
    used = sorted({ch for lines in PAGES.values() for line in lines for ch in line if ch not in " @"})
    missing = [ch for ch in used if ch not in LETTERS]
    assert not missing, f"no glyph for {missing}"
    glyphs = [0] * 25                       # the zero column, whose first five are the blank
    at = {" ": 0}
    cols, rows = qr_columns()
    col_at = []
    for col in cols:
        col_at.append(len(glyphs))
        glyphs += col
    for ch in used:
        at[ch] = len(glyphs)
        glyphs += glyph(LETTERS[ch])
    assert len(glyphs) <= 224, f"the glyphs are {len(glyphs)} bytes, more than their page holds"

    data = []                               # forwards; written reversed
    offsets = {}
    for name, lines in PAGES.items():
        height = sum(CODE_LINES if line == "@" else TEXT_LINES for line in lines)
        room = LAST_LINE - FIRST_LINE
        assert height <= room, f"{name} is {height} lines, more than {room}"
        page = [max(1, (room - height) // 2)]  # Wait takes 0 as 256
        for line in lines:
            if line == "@":
                page += [49] + [f"<(Glyphs+{v})" for v in ([0] + col_at + [0])[::-1]]   # Page fills the last character first
            else:
                text = line.center(6)
                assert len(text) == 6, line
                page += [9] + [f"<(Glyphs+{at[ch]})" for ch in text][::-1]
        page.append(0)
        rev = page[::-1]                    # Page reads down from the top margin
        offsets[name] = len(data) + len(rev) - 1
        data += rev
    assert all(2 <= v <= 128 for v in offsets.values()), "a page's offset must be 2 to 128: 0 and 1 mean the shaft and the title, and Choose's caller tests it with bpl"

    with open(out, "w") as f:
        f.write("; pages.inc: made by tools/make_pages.py. Do not edit.\n")
        f.write(f"; The code says {ADDRESS}\n")
        for name, off in offsets.items():
            f.write(f"PAGE_{name:<12}= {off}\n")
        f.write("\n        MAC PAGEDATA\n")
        f.write("PageData\n")
        for i in range(0, len(data), 16):
            f.write("        .byte " + ", ".join(str(v) for v in data[i:i + 16]) + "\n")
        f.write("PageDataEnd\n")
        f.write("        ENDM\n")
        f.write("\n; Glyphs: in one page, in the room the kernel's page leaves\n")
        f.write("        MAC GLYPHS\n")
        f.write("Glyphs\n")
        for i in range(0, len(glyphs), 16):
            f.write("        .byte " + ", ".join(f"${v:02X}" for v in glyphs[i:i + 16]) + "\n")
        f.write("GlyphsEnd\n")
        f.write("        ENDM\n")
    print(f"pages.inc: {len(used)} letters, glyphs {len(glyphs)} bytes, pages {len(data)} bytes")
    return rows


if __name__ == "__main__":
    main(sys.argv[1])
