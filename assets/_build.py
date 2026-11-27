"""Builds the SVGs for github.com/whosdrix's profile README.

Theme: the profile is a machine called drix.sys. It boots, then you're
looking at its process monitor. Everything is hand-rolled SVG + CSS
keyframes: no external services, no web fonts, no JS.

Run from the repo root:   python3 assets/_build.py
To feature a project, add it to PROJECTS below, rebuild, and add the
row to README.md (the build prints the exact snippet).
(assets/activity.svg is drawn separately by assets/_activity.py.)
"""
import html, pathlib, random

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"
(OUT / "proc").mkdir(parents=True, exist_ok=True)

# ── palette: classic htop on a phosphor screen, with drix pink as the accent
BG, PANEL, EDGE = "#050806", "#070b08", "#16231a"
GREEN, CYAN, AMBER, RED, BLUE = "#5cff8a", "#3fd7e0", "#ffb547", "#ff5c5c", "#6b8cff"
WHITE, DIM, FAINT, PINK = "#e8fff0", "#7d9a86", "#3b4f41", "#ff0055"
MONO = 'ui-monospace, "SFMono-Regular", "JetBrains Mono", Menlo, Consolas, "Liberation Mono", monospace'
W = 830
CW = 7.8   # monospace advance at 13px, used for column maths

# ── what the machine "runs" ─────────────────────────────────────
DAILY = [("ts", 92), ("next", 88), ("tailwind", 81), ("node", 74),
         ("postgres", 58), ("cloudflare", 52), ("vercel", 63)]
NICE = "java python mongodb"            # shown as low-priority work
UPTIME = "since 2023"
TASKS = "38 repos, 36 private"

JOBS = [  # pid, pri, ni, state, cpu, mem, time, command, comment
    (1, 20, 0, "R", 97.3, 41.2, "∞", "next build --client-sites", "websites for a living"),
    (7, 20, 0, "S", 14.8, 3.1, "212:07", "node ./tools --when-annoyed", "small tools when something annoys me"),
    (404, 39, 19, "D", 0.4, 0.2, "88:13", "css --argue", "currently losing"),
]

# Public projects. Each gets its own row image so the README can link it.
# name: shown as the command; url: where the row links; desc: one plain line;
# stack: short, comma separated. state "R" = live, "D" = waiting.
PROJECTS = [
    {"slug": "slot-01", "name": "[reserved] slot-01", "url": "https://github.com/whosdrix",
     "desc": "public projects land here as they ship", "stack": "", "state": "D"},
]


def esc(s):
    return html.escape(str(s), quote=False)


def style(extra=""):
    return f"""<style>
    text {{ font-family: {MONO}; font-size: 13px; white-space: pre; }}
    .w {{ fill: {WHITE}; }} .d {{ fill: {DIM}; }} .f {{ fill: {FAINT}; }}
    .g {{ fill: {GREEN}; }} .c {{ fill: {CYAN}; }} .a {{ fill: {AMBER}; }}
    .r {{ fill: {RED}; }} .b {{ fill: {BLUE}; }} .p {{ fill: {PINK}; }}
    .bd {{ font-weight: 700; }}
    {extra}
    @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; opacity: 1 !important; }} }}
  </style>"""


def crt_defs(w, h, rx=10):
    return f"""<defs>
    <pattern id="scan" width="4" height="3" patternUnits="userSpaceOnUse">
      <rect width="4" height="1" fill="#000" fill-opacity=".28"/>
    </pattern>
    <radialGradient id="vig" cx=".5" cy=".45" r=".75">
      <stop offset=".6" stop-color="#000" stop-opacity="0"/>
      <stop offset="1" stop-color="#000" stop-opacity=".55"/>
    </radialGradient>
    <filter id="glow" x="-10%" y="-30%" width="120%" height="160%">
      <feGaussianBlur stdDeviation="2.2" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <clipPath id="frame"><rect width="{w}" height="{h}" rx="{rx}"/></clipPath>
  </defs>"""


def crt_overlay(w, h, rx=10):
    return (f'<rect width="{w}" height="{h}" fill="url(#scan)"/>'
            f'<rect width="{w}" height="{h}" fill="url(#vig)"/>'
            f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="{rx}" fill="none" stroke="{EDGE}"/>')


def svg(w, h, body, extra_css="", rx=10):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" xml:space="preserve" viewBox="0 0 {w} {h}" width="{w}" height="{h}">
  {crt_defs(w, h, rx)}
  {style(extra_css)}
  <g clip-path="url(#frame)">
    <rect width="{w}" height="{h}" fill="{PANEL}"/>
    {body}
    {crt_overlay(w, h, rx)}
  </g>
</svg>
"""


# ───────────────────────── boot ─────────────────────────
GLYPHS = {
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "I": ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
    "X": ["10001", "10001", "01010", "00100", "01010", "10001", "10001"],
}


def boot():
    H = 252
    rnd = random.Random(7)
    cell, gap = 12, 2
    ox, oy = 34, 58

    # pixel logo "DRIX." – pixels land in a sweep, left to right
    px = []
    col = 0
    for ch in "DRIX":
        for r, row in enumerate(GLYPHS[ch]):
            for c, bit in enumerate(row):
                if bit == "1":
                    x, y = ox + (col + c) * cell, oy + r * cell
                    delay = .15 + (col + c) * .035 + rnd.random() * .25
                    px.append(f'<rect x="{x}" y="{y}" width="{cell - gap}" height="{cell - gap}" '
                              f'style="animation-delay:{delay:.2f}s"/>')
        col += 6
    dot_x = ox + (col - 0) * cell
    logo = "".join(px)
    dot = (f'<rect x="{dot_x}" y="{oy + 6 * cell}" width="{cell - gap}" height="{cell - gap}" '
           f'class="dot" />')
    logo_w = (col + 1) * cell

    # boot log, right column
    lx, ly, lh = 380, 50, 21
    log = [
        ("t", "[    0.000] ", "drix.sys 3.1-cz  (martin@cz)  tty1"),
        ("ok", "[  OK  ] ", "Mounted /home/martin"),
        ("ok", "[  OK  ] ", "Started frontend.service, the fast kind"),
        ("ok", "[  OK  ] ", "Reached target pixels-pushed-with-care"),
        ("ok", "[  OK  ] ", "Started tools@annoyance.service"),
        ("wn", "[ WARN ] ", "css: argument still in progress"),
        ("ok", "[  OK  ] ", "Listening on instagram, discord, mail"),
        ("wt", "[  ..  ] ", "Starting public-projects.target"),
    ]
    lines, css = [], []
    for i, (kind, tag, msg) in enumerate(log):
        t = 1.1 + i * .32
        tag_cls = {"t": "d", "ok": "g", "wn": "a", "wt": "c"}[kind]
        blink = " bl" if kind == "wt" else ""
        lines.append(
            f'<g class="ln" style="animation-delay:{t:.2f}s">'
            f'<text x="{lx}" y="{ly + i * lh}"><tspan class="{tag_cls} bd{blink}">{esc(tag)}</tspan>'
            f'<tspan class="{"d" if kind == "t" else "w"}">{esc(msg)}</tspan></text></g>')
    prompt_t = 1.1 + len(log) * .32 + .3

    body = f"""
    <text x="20" y="26" class="f">drix.sys</text>
    <text x="{W - 20}" y="26" class="f" text-anchor="end">tty1 · 80x24 · cz</text>
    <line x1="20" x2="{W - 20}" y1="36" y2="36" stroke="{EDGE}"/>

    <g class="ghost-p" fill="{PINK}" opacity="0"><g class="logo">{logo}</g></g>
    <g class="ghost-c" fill="{CYAN}" opacity="0"><g class="logo">{logo}</g></g>
    <g fill="{WHITE}" filter="url(#glow)"><g class="logo">{logo}</g>{dot}</g>

    <text x="{ox}" y="{oy + 7 * cell + 36}" class="d">martin <tspan class="f">·</tspan> czech republic</text>
    <text x="{ox}" y="{oy + 7 * cell + 58}" class="g">builds things for the web.</text>

    <line x1="{lx - 24}" x2="{lx - 24}" y1="52" y2="{H - 30}" stroke="{EDGE}"/>
    {''.join(lines)}

    <g class="ln" style="animation-delay:{prompt_t:.2f}s">
      <text x="{lx}" y="{ly + len(log) * lh + 14}"><tspan class="p bd">drix</tspan><tspan class="d">@sys</tspan><tspan class="w"> ~ $ </tspan><tspan class="w">htop</tspan></text>
      <rect x="{lx + 21 * CW}" y="{ly + len(log) * lh + 2}" width="8" height="15" class="cur" fill="{GREEN}"/>
    </g>
    """
    css = f"""
    .logo rect {{ animation: land .45s steps(3) both; }}
    .dot {{ fill: {PINK}; animation: land .3s steps(2) 1.4s both, pulse 2.4s ease-in-out 2s infinite; }}
    .ghost-p {{ animation: gp 7s steps(1) 3s infinite; }}
    .ghost-c {{ animation: gc 7s steps(1) 3s infinite; }}
    .ln {{ animation: on .01s linear both; }}
    .bl {{ animation: blink 1s steps(1) infinite; }}
    .cur {{ animation: blink 1.06s steps(1) infinite; }}
    @keyframes land {{ 0% {{ opacity: 0; fill: {GREEN}; }} 50% {{ opacity: 1; fill: {GREEN}; }} 100% {{ opacity: 1; }} }}
    @keyframes on {{ from {{ opacity: 0; }} to {{ opacity: 1; }} }}
    @keyframes blink {{ 50% {{ opacity: 0; }} }}
    @keyframes pulse {{ 0%,100% {{ opacity: 1; }} 50% {{ opacity: .35; }} }}
    @keyframes gp {{ 0%, 3% {{ opacity: 0; transform: none; }} 1% {{ opacity: .7; transform: translate(-4px, 1px); }} 2% {{ opacity: .5; transform: translate(3px, 0); }} }}
    @keyframes gc {{ 0%, 3% {{ opacity: 0; transform: none; }} 1% {{ opacity: .7; transform: translate(4px, -1px); }} 2% {{ opacity: .5; transform: translate(-3px, 0); }} }}
    """
    return svg(W, H, body, css), logo_w


# ───────────────────────── top: meters + summary ─────────────────────────
def meter(x, y, label, pct, idx, width=34, color=GREEN):
    rnd = random.Random(idx * 31 + 3)
    lab_w = 11 * CW
    bx = x + lab_w + CW            # after "label["
    slot = CW * .62
    n_full = width
    bars = "".join(f'<rect x="{bx + k * slot:.1f}" y="{y - 11}" width="2" height="13"/>' for k in range(n_full))
    full_w = n_full * slot
    # jitter: clip width wanders around pct
    frames = []
    steps = 8
    for s in range(steps + 1):
        v = pct if s in (0, steps) else max(8, min(100, pct + rnd.uniform(-14, 9)))
        frames.append(f"{s / steps * 100:.1f}% {{ transform: translateX({full_w * v / 100:.1f}px); }}")
    dur = 3.2 + rnd.random() * 2.4
    cls = f"mc{idx}"
    # an eraser in panel colour slides over the bar: reliable in every SVG renderer
    css = (f"@keyframes m{idx} {{ {' '.join(frames)} }}"
           f" .{cls} {{ animation: grow{idx} 1s cubic-bezier(.2,.8,.2,1) {.2 + idx * .08:.2f}s both, "
           f"m{idx} {dur:.2f}s steps(4) {1.3 + idx * .08:.2f}s infinite; }}"
           f" @keyframes grow{idx} {{ from {{ transform: translateX(0); }} to {{ transform: translateX({full_w * pct / 100:.1f}px); }} }}")
    out = (f'<text x="{x + lab_w}" y="{y}" class="c bd" text-anchor="end">{esc(label)}</text>'
           f'<text x="{x + lab_w + 2}" y="{y}" class="w bd">[</text>'
           f'<g fill="{color}">{bars}</g>'
           f'<rect class="{cls}" x="{bx - 1}" y="{y - 12}" width="{full_w + 2:.1f}" height="15" fill="{PANEL}"/>'
           f'<g fill="{FAINT}" opacity=".5">{bars}</g>'
           f'<text x="{bx + full_w + 4}" y="{y}" class="d">{pct:>3}%</text>'
           f'<text x="{bx + full_w + 4 + 5 * CW}" y="{y}" class="w bd">]</text>')
    return out, css


def top():
    H = 150
    y0, lh = 34, 22
    left, right = 18, 430
    parts, css = [], []
    for i, (lab, pct) in enumerate(DAILY[:4]):
        o, c = meter(left, y0 + i * lh, lab, pct, i)
        parts.append(o); css.append(c)
    for i, (lab, pct) in enumerate(DAILY[4:]):
        o, c = meter(right, y0 + i * lh, lab, pct, 4 + i)
        parts.append(o); css.append(c)
    # nice'd row (low priority, blue)
    o, c = meter(right, y0 + 3 * lh, "nice+19", 27, 9, color=BLUE)
    parts.append(o); css.append(c)

    sy = y0 + 4 * lh + 8
    summary = (
        f'<text x="{left + 11 * CW}" y="{sy}" class="c bd" text-anchor="end">Tasks:</text>'
        f'<text x="{left + 12 * CW}" y="{sy}" class="w">{esc(TASKS)}<tspan class="d">; </tspan><tspan class="g bd">1 running</tspan></text>'
        f'<text x="{right + 11 * CW}" y="{sy}" class="c bd" text-anchor="end">Uptime:</text>'
        f'<text x="{right + 12 * CW}" y="{sy}" class="w">{esc(UPTIME)}<tspan class="d">, still shipping</tspan></text>'
    )
    return svg(W, H, "".join(parts) + summary, " ".join(css))


# ───────────────────────── process table ─────────────────────────
COLS = [  # header, x, anchor
    ("PID", 58, "end"), ("USER", 70, "start"), ("PRI", 140, "end"), ("NI", 168, "end"),
    ("S", 186, "start"), ("CPU%", 240, "end"), ("MEM%", 290, "end"), ("TIME+", 356, "end"),
    ("Command", 372, "start"),
]


def proc_cells(pid, pri, ni, state, cpu, mem, tm, cmd, comment, y):
    scls = {"R": "g bd", "S": "d", "D": "a bd"}[state]
    cpucls = "r" if cpu > 80 else ("w" if cpu > 5 else "d")
    vals = [(pid, "w"), ("drix", "w"), (pri, "d"), (ni, "b" if ni else "d"), (state, scls),
            (f"{cpu:.1f}", cpucls), (f"{mem:.1f}", "d"), (tm, "d")]
    out = "".join(f'<text x="{x}" y="{y}" class="{cls}" text-anchor="{a}">{esc(v)}</text>'
                  for (v, cls), (_, x, a) in zip(vals, COLS))
    room = int((W - COLS[-1][1] - 16) / CW) - len(cmd) - 4
    if len(comment) > room:
        comment = comment[:max(room - 1, 0)].rstrip() + "…"
    out += (f'<text x="{COLS[-1][1]}" y="{y}"><tspan class="w bd">{esc(cmd)}</tspan>'
            f'<tspan class="f">  # {esc(comment)}</tspan></text>')
    return out


def procs():
    rh = 24
    H = 34 + rh * len(JOBS) + 6
    head = (f'<rect x="0" y="8" width="{W}" height="22" fill="{GREEN}"/>' +
            "".join(f'<text x="{x}" y="24" fill="{BG}" class="bd" text-anchor="{a}">{h}</text>'
                    for h, x, a in COLS))
    rows = "".join(proc_cells(*j, y=34 + rh * (i + 1) - 6) for i, j in enumerate(JOBS))
    # the selection bar walks down the rows
    n = len(JOBS)
    kf = " ".join(f"{k / n * 100:.1f}%, {((k + 1) / n * 100) - .1:.1f}% {{ transform: translateY({k * rh}px); }}"
                  for k in range(n))
    css = (f".sel {{ animation: walk {n * 2.2:.1f}s steps(1) 1s infinite; }} @keyframes walk {{ {kf} }}"
           f"")
    sel = f'<rect class="sel" x="0" y="{34 + 2}" width="{W}" height="{rh - 2}" fill="{CYAN}" fill-opacity=".14"/>'
    return svg(W, H, head + sel + rows, css, rx=0)


def proc_row(p, i):
    H = 30
    pid = 1000 + i + 1
    cpu = 0.0 if p["state"] == "D" else 3.2
    stack = f'[{p["stack"]}]' if p["stack"] else ""
    y = 20
    body = proc_cells(pid, 20, 0, p["state"], cpu, 0.0, "0:00", p["name"], p["desc"], y)
    if stack:
        body += f'<text x="{W - 16}" y="{y}" class="c" text-anchor="end">{esc(stack)}</text>'
    if p["state"] == "D":
        body = f'<g class="wait">{body}</g>'
    css = f".wait {{ animation: breathe 2.6s ease-in-out infinite; }} @keyframes breathe {{ 50% {{ opacity: .45; }} }}"
    return svg(W, H, f'<line x1="0" x2="{W}" y1="{H - .5}" y2="{H - .5}" stroke="{EDGE}"/>' + body, css, rx=0)


# ───────────────────────── F-key bar (links) ─────────────────────────
FKEYS = [("F1", "instagram"), ("F2", "discord"), ("F3", "mail"), ("F5", "star"), ("F10", "quit")]


def fkey(key, label):
    kw = len(key) * CW + 6
    lw = (max(len(label), 6) + 1) * CW + 4
    w, h = int(kw + lw), 24
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">
  <style>text {{ font-family: {MONO}; font-size: 13px; }}</style>
  <rect width="{w}" height="{h}" fill="{BG}"/>
  <text x="3" y="17" fill="{WHITE}" font-weight="700">{key}</text>
  <rect x="{kw:.1f}" width="{lw:.1f}" height="{h}" fill="{CYAN}"/>
  <text x="{kw + 4:.1f}" y="17" fill="{BG}">{esc(label)}</text>
</svg>
"""


def write(name, text):
    (OUT / name).write_text(text)


if __name__ == "__main__":
    b, _ = boot()
    write("boot.svg", b)
    write("top.svg", top())
    write("procs.svg", procs())
    for i, p in enumerate(PROJECTS):
        write(f"proc/{p['slug']}.svg", proc_row(p, i))
    for k, lab in FKEYS:
        write(f"fkey-{k.lower()}.svg", fkey(k, lab))
    print("built:", ", ".join(sorted(str(p.relative_to(OUT)) for p in OUT.rglob("*.svg"))))
    print("\nproject rows for README.md:")
    for p in PROJECTS:
        print(f'<a href="{p["url"]}"><img src="./assets/proc/{p["slug"]}.svg" width="100%" alt="{esc(p["name"])}: {esc(p["desc"])}" /></a>')
