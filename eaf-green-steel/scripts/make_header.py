"""
The animated header of the series README: a pixel-art electric arc furnace whose
shell wall spells "EAF".

The letters are windows into the furnace. One heat plays in four acts, then the
furnace empties and the next heat starts:
  1. charge: the bucket drops scrap, and the windows fill with grey;
  2. bore-in: the three graphite electrodes come down and the arcs strike;
  3. melt:   the scrap turns to liquid steel from the bottom row up, orange
             then yellow, with sparks leaving the roof;
  4. green:  the bath turns green, the steel this series is about; the power
             goes off and the electrodes rise.

Everything is drawn as 1x1 rects animated with CSS, because a README image
cannot run JavaScript. Readers with prefers-reduced-motion see the last frame,
still.

Usage:
    python scripts/make_header.py [--out assets/header.svg]
"""

import argparse
import random
from pathlib import Path

W, H, SCALE = 96, 46, 5
CYCLE = 10  # seconds per heat

# A bold pixel font, 8 rows with 2-pixel strokes, scaled 2x so each letter is a
# real window in the shell.
GLYPHS = {
    "E": ["XXXXXXX", "XXXXXXX", "XX.....", "XXXXXX.", "XXXXXX.", "XX.....", "XXXXXXX", "XXXXXXX"],
    "A": ["..XXX..", ".XXXXX.", "XX...XX", "XX...XX", "XXXXXXX", "XXXXXXX", "XX...XX", "XX...XX"],
    "F": ["XXXXXXX", "XXXXXXX", "XX.....", "XXXXXX.", "XXXXXX.", "XX.....", "XX.....", "XX....."],
}

INK = "#20252b"       # roof and shell steel
PANEL = "#39414b"     # water-cooled panels
PANEL_HI = "#4a5460"
BRICK = ("#8c4a2f", "#73392a")
GRAPHITE = ("#5d636b", "#787f88")
COLD = "#191311"

CSS = f"""
.m {{ animation: melt {CYCLE}s linear infinite; fill: {COLD}; }}
@keyframes melt {{
  0%   {{ fill: {COLD}; }}
  8%   {{ fill: #6d7279; }}
  34%  {{ fill: #6d7279; }}
  44%  {{ fill: #f77622; }}
  54%  {{ fill: #ffd36b; }}
  66%  {{ fill: #ffd36b; }}
  76%  {{ fill: #3fbf6f; }}
  92%  {{ fill: #3fbf6f; }}
  100% {{ fill: {COLD}; }}
}}
.el {{ animation: bore {CYCLE}s ease-in-out infinite; }}
@keyframes bore {{
  0%, 14% {{ transform: translateY(-6px); }}
  24%, 74% {{ transform: translateY(0px); }}
  86%, 100% {{ transform: translateY(-6px); }}
}}
.arcs {{ animation: power {CYCLE}s steps(1) infinite; opacity: 0; }}
@keyframes power {{ 0% {{ opacity: 0; }} 24% {{ opacity: 1; }} 74% {{ opacity: 0; }} }}
.fl {{ animation: flicker 0.27s steps(1) infinite; }}
@keyframes flicker {{ 0% {{ opacity: 1; }} 40% {{ opacity: 0.15; }} 60% {{ opacity: 0.9; }} 80% {{ opacity: 0.4; }} }}
.sp {{ animation: spark {CYCLE}s linear infinite; opacity: 0; }}
@keyframes spark {{
  0%, 36% {{ opacity: 0; transform: translateY(0px); }}
  38% {{ opacity: 1; transform: translateY(0px); }}
  48% {{ opacity: 0; transform: translateY(-12px); }}
  100% {{ opacity: 0; }}
}}
.sc {{ animation: scrap {CYCLE}s linear infinite; opacity: 0; }}
@keyframes scrap {{
  0% {{ opacity: 0; transform: translateY(-10px); }}
  2% {{ opacity: 1; }}
  9% {{ opacity: 1; transform: translateY(0px); }}
  11%, 100% {{ opacity: 0; transform: translateY(0px); }}
}}
@media (prefers-reduced-motion: reduce) {{
  .m, .el, .arcs, .fl, .sp, .sc {{ animation: none; }}
  .m {{ fill: #3fbf6f; }}
}}
"""


def rect(x, y, fill=None, cls=None, delay=None):
    a = f'<rect x="{x}" y="{y}" width="1.02" height="1.02"'
    if fill:
        a += f' fill="{fill}"'
    if cls:
        a += f' class="{cls}"'
    if delay is not None:
        a += f' style="animation-delay:{delay:.2f}s"'
    return a + "/>"


def letter_pixels(word, x0, y0, gap):
    """Pixels of the word at 2x scale, as a set of (x, y)."""
    px, x = set(), x0
    for ch in word:
        g = GLYPHS[ch]
        for r, row in enumerate(g):
            for c, v in enumerate(row):
                if v == "X":
                    for dy in (0, 1):
                        for dx in (0, 1):
                            px.add((x + 2 * c + dx, y0 + 2 * r + dy))
        x += 2 * len(g[0]) + gap
    return px


def build(seed=7):
    rnd = random.Random(seed)
    out = []

    # Shell: a bowl, wider at the top, with a brick hearth at the bottom.
    shell_top, shell_bot = 18, 42
    letters = letter_pixels("EAF", 26, 21, 3)
    for y in range(shell_top, shell_bot + 1):
        inset = max(0, y - 37) * 2
        for x in range(14 + inset, 82 - inset):
            if (x, y) in letters:
                continue
            if y >= 38:
                out.append(rect(x, y, BRICK[(x // 3 + y) % 2]))
            elif x in (14, 81) or y == shell_top:
                out.append(rect(x, y, INK))
            else:
                out.append(rect(x, y, PANEL_HI if (y - shell_top) % 4 == 0 else PANEL))

    # Letters: every pixel melts with a delay set by its row, bottom row first.
    top, bot = min(y for _, y in letters), max(y for _, y in letters)
    for x, y in sorted(letters):
        out.append(rect(x, y, cls="m", delay=(bot - y) * 0.06))

    # Scrap falling into the windows.
    out.append("<g>")
    for _ in range(40):
        x, y = rnd.choice(sorted(letters))
        out.append(rect(x, y, "#9aa0a7", "sc", delay=rnd.uniform(0, 0.5)))
    out.append("</g>")

    # Roof with the delta, and the three electrodes passing through it.
    for y in (14, 15, 16, 17):
        inset = (17 - y) * 3
        for x in range(16 + inset, 80 - inset):
            out.append(rect(x, y, "#2c333b" if 38 <= x <= 57 else INK))
    out.append('<g class="el">')
    for cx in (37, 46, 55):
        for y in range(0, 18):
            for dx in range(3):
                out.append(rect(cx + dx, y, GRAPHITE[dx == 1]))
    out.append("</g>")

    # Arcs below the tips, inside the shell.
    out.append('<g class="arcs">')
    for cx in (37, 46, 55):
        for y in (18, 19):
            for dx in range(-1, 4):
                if rnd.random() < 0.7:
                    col = rnd.choice(["#ffffff", "#d9f1ff", "#8fd3ff"])
                    out.append(rect(cx + dx, y, col, "fl", delay=rnd.uniform(0, 0.27)))
    out.append("</g>")

    # Sparks leaving the roof gap during the melt.
    for _ in range(14):
        x = rnd.choice([35, 36, 40, 41, 44, 45, 49, 50, 53, 54, 58, 59])
        out.append(rect(x, rnd.randint(9, 13), rnd.choice(["#ffb347", "#f77622"]), "sp",
                        delay=rnd.uniform(0, 2.5)))

    body = "\n".join(out)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" '
            f'width="{W * SCALE}" height="{H * SCALE}" shape-rendering="crispEdges">\n'
            f"<title>EAF: Digital Metallurgy Lab, EAF and green steel series</title>\n"
            f"<style>{CSS}</style>\n{body}\n</svg>\n")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(Path(__file__).resolve().parent.parent / "assets" / "header.svg"))
    a = ap.parse_args()
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(build())
    print("wrote", a.out)
