"""Draws assets/activity.svg from the last 30 days of GitHub contributions.
Run by .github/workflows/activity.yml once a day. Locally:
  GITHUB_TOKEN=... python3 assets/_activity.py whosdrix
  python3 assets/_activity.py --demo        (fake data, for tweaking the look)"""
import json, os, sys, math, random, pathlib, urllib.request, datetime as dt

LOGIN = next((a for a in sys.argv[1:] if not a.startswith("-")), "whosdrix")
DAYS = 30
PANEL, EDGE, FAINT = "#070b08", "#16231a", "#3b4f41"
GREEN, CYAN, AMBER, RED = "#5cff8a", "#3fd7e0", "#ffb547", "#ff5c5c"
WHITE, DIM = "#e8fff0", "#7d9a86"
MONO = 'ui-monospace, "SFMono-Regular", "JetBrains Mono", Menlo, Consolas, "Liberation Mono", monospace'
OUT = pathlib.Path(__file__).with_name("activity.svg")


def fetch():
    q = """query($login:String!){ user(login:$login){ contributionsCollection{
      contributionCalendar{ weeks{ contributionDays{ date contributionCount }}}}}}"""
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": q, "variables": {"login": LOGIN}}).encode(),
        headers={"Authorization": f"bearer {os.environ['GITHUB_TOKEN']}", "Content-Type": "application/json"},
    )
    data = json.load(urllib.request.urlopen(req))
    weeks = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    days = [(d["date"], d["contributionCount"]) for w in weeks for d in w["contributionDays"]]
    return days[-DAYS:]


def demo():
    today = dt.date.today()
    random.seed(4)
    return [((today - dt.timedelta(days=DAYS - 1 - i)).isoformat(),
             max(0, int(random.gauss(4, 4)) if random.random() > .25 else 0)) for i in range(DAYS)]


def draw(days):
    """htop-style load history: one column of stacked blocks per day."""
    W, H = 830, 230
    L, R, T, B = 52, 22, 64, 40
    pw, ph = W - L - R, H - T - B
    counts = [c for _, c in days]
    total, peak = sum(counts), max(counts)
    top = max(4, math.ceil(peak / 4) * 4)
    n = len(days)
    colw = pw / n
    block, gap = 6, 2                      # block height + gap
    rows = int(ph // (block + gap))
    cells, labels = [], []
    for i, (day, c) in enumerate(days):
        x = L + i * colw + 2
        filled = round(c / top * rows) if c else 0
        for r in range(rows):
            y = T + ph - (r + 1) * (block + gap) + gap
            if r < filled:
                frac = r / max(rows - 1, 1)
                col = GREEN if frac < .55 else (AMBER if frac < .8 else RED)
                d = .3 + i * .03 + r * .012
                cells.append(f'<rect x="{x:.1f}" y="{y}" width="{colw - 4:.1f}" height="{block}" fill="{col}" '
                             f'class="on" style="animation-delay:{d:.2f}s"/>')
            else:
                cells.append(f'<rect x="{x:.1f}" y="{y}" width="{colw - 4:.1f}" height="{block}" fill="{FAINT}" opacity=".18"/>')
        if i % 7 == 0 or (i == n - 1 and i % 7 > 3):
            labels.append(f'<text x="{x + (colw - 4) / 2:.1f}" y="{H - 16}" class="d" text-anchor="middle">'
                          f'{dt.date.fromisoformat(day).strftime("%b %-d").lower()}</text>')
    ticks = "".join(f'<text x="{L - 10}" y="{T + ph - k / 2 * ph + 4:.1f}" class="d" text-anchor="end">{top * k // 2}</text>'
                    for k in range(3))
    streak = 0
    for c in reversed(counts):
        if not c:
            break
        streak += 1
    active = sum(1 for c in counts if c)
    if total:
        stats = (f'<tspan class="w bd">{total}</tspan> commits'
                 f'<tspan class="f">  ·  </tspan><tspan class="w bd">{active}/{n}</tspan> days active'
                 f'<tspan class="f">  ·  </tspan><tspan class="g bd">{streak}d</tspan> streak'
                 f'<tspan class="f">  ·  </tspan>peak <tspan class="a bd">{peak}</tspan>')
    else:
        stats = "quiet month. something is compiling offline."
    updated = dt.date.today().strftime("%b %-d").lower()
    sx = W - R - 7.8 * len(f"synced {updated}")
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">
  <defs>
    <pattern id="scan" width="4" height="3" patternUnits="userSpaceOnUse"><rect width="4" height="1" fill="#000" fill-opacity=".28"/></pattern>
    <clipPath id="frame"><rect width="{W}" height="{H}" rx="10"/></clipPath>
  </defs>
  <style>
    text {{ font-family: {MONO}; font-size: 13px; fill: {DIM}; }}
    .w {{ fill: {WHITE}; }} .d {{ fill: {DIM}; }} .f {{ fill: {FAINT}; }} .g {{ fill: {GREEN}; }}
    .c {{ fill: {CYAN}; }} .a {{ fill: {AMBER}; }} .bd {{ font-weight: 700; }}
    .on {{ animation: on .05s linear both; }}
    .live {{ fill: {GREEN}; animation: blink 1.6s steps(1) infinite; }}
    @keyframes on {{ from {{ opacity: 0; }} to {{ opacity: 1; }} }}
    @keyframes blink {{ 50% {{ opacity: .2; }} }}
    @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; opacity: 1 !important; }} }}
  </style>
  <g clip-path="url(#frame)">
    <rect width="{W}" height="{H}" fill="{PANEL}"/>
    <text x="18" y="28"><tspan class="c bd">Load history</tspan><tspan class="d">  last {n} days, @{LOGIN}</tspan></text>
    <text x="18" y="48">{stats}</text>
    <circle cx="{sx - 10:.1f}" cy="24" r="3.5" class="live"/>
    <text x="{W - R}" y="28" text-anchor="end">synced {updated}</text>
    {ticks}
    {"".join(cells)}
    {"".join(labels)}
    <rect width="{W}" height="{H}" fill="url(#scan)"/>
  </g>
  <rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="10" fill="none" stroke="{EDGE}"/>
</svg>'''


days = demo() if "--demo" in sys.argv else fetch()
OUT.write_text(draw(days))
print(f"wrote {OUT} ({sum(c for _, c in days)} contributions)")
