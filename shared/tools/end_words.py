"""Prints the six glyphs of an ending's words, for the series' card (decision 87).

    python3 shared/tools/end_words.py "TO THE DEEP"

The words are drawn in Cloudbase's narrow letters, 3 pixels wide with a
pixel between, at most 12 letters, whole across the card's 48 pixels so
that their middle is pixel 25, where Cloudbase's name has its middle. Each
glyph is five bytes, the bottom row first, as Text48 reads them. Paste the
lines under the cart's EndText label.
"""
import sys

LETTERS = {         # rows from the top
    "A": ".#. #.# ### #.# #.#", "B": "##. #.# ##. #.# ##.", "C": "### #.. #.. #.. ###",
    "D": "##. #.# #.# #.# ##.", "E": "### #.. ##. #.. ###", "F": "### #.. ##. #.. #..",
    "G": "### #.. #.# #.# ###", "H": "#.# #.# ### #.# #.#", "I": ".#. .#. .#. .#. .#.",
    "K": "#.# #.# ##. #.# #.#", "L": "#.. #.. #.. #.. ###", "M": "#.# ### ### #.# #.#",
    "N": "##. #.# #.# #.# #.#", "O": "### #.# #.# #.# ###", "P": "##. #.# ##. #.. #..",
    "R": "##. #.# ##. #.# #.#", "S": ".## #.. .#. ..# ##.", "T": "### .#. .#. .#. .#.",
    "U": "#.# #.# #.# #.# ###", "V": "#.# #.# #.# #.# .#.", "W": "#.# #.# ### ### #.#",
    "Y": "#.# #.# .#. .#. .#.", " ": "... ... ... ... ...",
}
MIDDLE = 25         # Cloudbase's name spans pixels 8 to 42


def glyphs(text):
    assert len(text) <= 12, f"{text!r} is more than 12 letters"
    width = len(text) * 4 - 1
    x0 = min(48 - width, max(0, MIDDLE - width // 2))
    rows = [[0] * 48 for _ in range(5)]
    for i, ch in enumerate(text):
        for r, row in enumerate(LETTERS[ch].split()):
            for c, b in enumerate(row):
                if b == "#":
                    rows[r][x0 + i * 4 + c] = 1
    out = []
    for g in range(6):
        out.append([sum(rows[r][g * 8 + k] << (7 - k) for k in range(8)) for r in range(4, -1, -1)])
    return out, rows


if __name__ == "__main__":
    text = sys.argv[1].upper()
    out, rows = glyphs(text)
    print(f"; {text}, in the series' narrow letters (shared/tools/end_words.py)")
    for g in out:
        print("        .byte " + ",".join(f"${v:02X}" for v in g))
    for r in rows:
        print("; " + "".join("#" if b else "." for b in r))
