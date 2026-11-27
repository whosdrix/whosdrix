"""Draws assets/header.svg: "drix." in a 5x7 pixel font.
Run from the repo root:  python3 assets/_build.py
(assets/activity.svg is drawn by assets/_activity.py.)"""
import pathlib, random

OUT = pathlib.Path(__file__).resolve().parent / "header.svg"
BG, GREEN, PINK, DIM = "#070b08", "#5cff8a", "#ff0055", "#16231a"

GLYPHS = {
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "I": ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
    "X": ["10001", "10001", "01010", "00100", "01010", "10001", "10001"],
}

W, H = 830, 168
CELL, GAP = 14, 2
cols = 4 * 6 + 1                      # four letters + spacing + the dot
ox = (W - cols * CELL) // 2
oy = (H - 7 * CELL) // 2

rnd = random.Random(7)
px = []
for i, ch in enumerate("DRIX"):
    for r, row in enumerate(GLYPHS[ch]):
        for c, bit in enumerate(row):
            if bit == "1":
                col = i * 6 + c
                d = col * .03 + rnd.random() * .2
                px.append(f'<rect x="{ox + col * CELL}" y="{oy + r * CELL}" width="{CELL - GAP}" '
                          f'height="{CELL - GAP}" style="animation-delay:{d:.2f}s"/>')
dot_x = ox + 24 * CELL

OUT.write_text(f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">
  <style>
    .px rect {{ animation: on .3s steps(2) both; }}
    .dot {{ animation: on .2s steps(2) 1s both, blink 1.1s steps(1) 1.6s infinite; }}
    @keyframes on {{ from {{ opacity: 0; }} to {{ opacity: 1; }} }}
    @keyframes blink {{ 50% {{ opacity: 0; }} }}
    @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
  </style>
  <rect width="{W}" height="{H}" rx="8" fill="{BG}"/>
  <g class="px" fill="{GREEN}">{"".join(px)}</g>
  <rect class="dot" x="{dot_x}" y="{oy + 6 * CELL}" width="{CELL - GAP}" height="{CELL - GAP}" fill="{PINK}"/>
</svg>
""")
print("wrote", OUT)
