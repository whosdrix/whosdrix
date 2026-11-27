"""Draws the profile images:
  assets/header.svg  pixel "drix." + a short terminal session (types once, then rests)
  (assets/top.svg, the language meters, is kept as drawn by the drix.sys v1 script:
   see branch backup/drix-sys-v1, assets/_build.py, top())
Run from the repo root:  python3 assets/_build.py
(assets/activity.svg is drawn by assets/_activity.py.)

Animation rules: everything plays once on load, only the cursor keeps blinking.
"""
import html, pathlib, random

OUT = pathlib.Path(__file__).resolve().parent
BG, EDGE = "#070b08", "#16231a"
GREEN, GREEN_DIM, WHITE, DIM, FAINT, PINK = "#5cff8a", "#2f8a4c", "#e8fff0", "#7d9a86", "#3b4f41", "#ff0055"
MONO = 'ui-monospace, "SFMono-Regular", "JetBrains Mono", Menlo, Consolas, "Liberation Mono", monospace'
CW = 7.8  # monospace advance at 13px
W = 830

# ── edit these ───────────────────────────────────────────────
SESSION = [  # (command, [output lines])
    ("whoami", ["martin (drix), czech republic"]),
    ("cat work.txt", ["websites for clients, front to back.",
                      "small tools when something annoys me."]),
    ("ls ~/public", ["nothing yet. most of it is client work."]),
]
# ─────────────────────────────────────────────────────────────

GLYPHS = {
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "I": ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
    "X": ["10001", "10001", "01010", "00100", "01010", "10001", "10001"],
}
BASE_CSS = f"""
    text {{ font-family: {MONO}; font-size: 13px; white-space: pre; }}
    .w {{ fill: {WHITE}; }} .d {{ fill: {DIM}; }} .f {{ fill: {FAINT}; }} .g {{ fill: {GREEN}; }} .p {{ fill: {PINK}; }}
    @keyframes on {{ from {{ opacity: 0; }} to {{ opacity: 1; }} }}
    @keyframes blink {{ 50% {{ opacity: 0; }} }}
    @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}"""


def esc(s):
    return html.escape(s, quote=False)


def frame(h, body, css):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" xml:space="preserve" viewBox="0 0 {W} {h}" width="{W}" height="{h}">
  <style>{BASE_CSS}
    {css}
  </style>
  <rect width="{W}" height="{h}" rx="8" fill="{BG}"/>
  {body}
</svg>
"""


def header():
    H = 220
    cell, gap = 12, 2
    ox, oy = 40, (H - 7 * cell) // 2 - 6
    rnd = random.Random(7)
    px = []
    for i, ch in enumerate("DRIX"):
        for r, row in enumerate(GLYPHS[ch]):
            for c, bit in enumerate(row):
                if bit == "1":
                    col = i * 6 + c
                    d = col * .025 + rnd.random() * .15
                    px.append(f'<rect x="{ox + col * cell}" y="{oy + r * cell}" width="{cell - gap}" '
                              f'height="{cell - gap}" style="animation-delay:{d:.2f}s"/>')
    dot = f'<rect x="{ox + 24 * cell}" y="{oy + 6 * cell}" width="{cell - gap}" height="{cell - gap}" class="dot"/>'

    # terminal: commands type out once, output appears after each
    tx, ty, lh = 400, 46, 21
    t, lines, css, y = 1.0, [], [], ty
    for n, (cmd, out) in enumerate(SESSION):
        tw = len(cmd) * CW
        start = 2 * CW + 4
        type_s = max(.35, len(cmd) * .06)
        lines.append(
            f'<g style="animation: on .01s {t:.2f}s both">'
            f'<text x="{tx}" y="{y}"><tspan class="p">$</tspan> <tspan class="w">{esc(cmd)}</tspan></text>'
            f'<rect x="{tx + start - 2:.1f}" y="{y - 13}" width="{tw + 4:.1f}" height="18" fill="{BG}" '
            f'style="animation: type{n} {type_s:.2f}s steps({len(cmd)}) {t:.2f}s both"/></g>')
        css.append(f"@keyframes type{n} {{ from {{ transform: translateX(0); }} to {{ transform: translateX({tw + 4:.1f}px); }} }}")
        t += type_s + .25
        y += lh
        for o in out:
            lines.append(f'<text x="{tx}" y="{y}" class="d" style="animation: on .01s {t:.2f}s both">{esc(o)}</text>')
            t += .12
            y += lh
        t += .35
        y += 6
    cursor = (f'<g style="animation: on .01s {t:.2f}s both"><text x="{tx}" y="{y}" class="p">$</text>'
              f'<rect x="{tx + 2 * CW:.1f}" y="{y - 12}" width="8" height="15" fill="{GREEN}" class="cur"/></g>')

    body = f"""
  <g class="px" fill="{GREEN}">{"".join(px)}</g>{dot}
  <line x1="{tx - 30}" x2="{tx - 30}" y1="28" y2="{H - 28}" stroke="{EDGE}"/>
  {"".join(lines)}
  {cursor}"""
    css = "\n    ".join(css) + f"""
    .px rect {{ animation: on .3s steps(2) both; }}
    .dot {{ fill: {PINK}; animation: on .2s steps(2) .8s both; }}
    .cur {{ animation: blink 1.1s steps(1) infinite; }}"""
    return frame(H, body, css)


if __name__ == "__main__":
    (OUT / "header.svg").write_text(header())
    print("wrote header.svg")
