"""Draws assets/top.svg: language meters and repo stats from GitHub.

METRIC "repos": share of your repos where it is the main language.
METRIC "bytes": share of all code bytes, as GitHub's language detection
counts them (big vendored or generated code can dominate this one).
Bars are scaled to the top language; the number is the real share.
Forks and IGNORE_REPOS are left out. Private repos are included when
PROFILE_TOKEN can read them.

  PROFILE_TOKEN=... python3 assets/_langs.py whosdrix
"""
import datetime as dt
import html
import json
import os
import pathlib
import sys
import urllib.request

LOGIN = next((a for a in sys.argv[1:] if not a.startswith("-")), "whosdrix")
OUT = pathlib.Path(__file__).with_name("top.svg")
ROWS = 8
METRIC = "repos"
IGNORE_REPOS = {"whosdrix"}

PANEL, EDGE = "#070b08", "#16231a"
GREEN, CYAN, BLUE = "#5cff8a", "#3fd7e0", "#6b8cff"
WHITE, DIM, FAINT = "#e8fff0", "#7d9a86", "#3b4f41"
MONO = 'ui-monospace, "SFMono-Regular", "JetBrains Mono", Menlo, Consolas, "Liberation Mono", monospace'
W, CW = 830, 7.8

QUERY = """query($login: String!, $after: String) {
  user(login: $login) {
    createdAt
    repositories(first: 100, after: $after, ownerAffiliations: OWNER, isFork: false) {
      totalCount
      pageInfo { hasNextPage endCursor }
      nodes {
        name
        isPrivate
        primaryLanguage { name }
        pushedAt
        languages(first: 25, orderBy: {field: SIZE, direction: DESC}) { edges { size node { name } } }
      }
    }
  }
}"""


def gql(variables):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": variables}).encode(),
        headers={"Authorization": f"bearer {os.environ['PROFILE_TOKEN']}", "Content-Type": "application/json"},
    )
    data = json.load(urllib.request.urlopen(req))
    if "errors" in data:
        sys.exit(f"github: {data['errors']}")
    return data["data"]["user"]


def fetch():
    repos, after = [], None
    while True:
        user = gql({"login": LOGIN, "after": after})
        page = user["repositories"]
        repos += page["nodes"]
        if not page["pageInfo"]["hasNextPage"]:
            break
        after = page["pageInfo"]["endCursor"]
    return user["createdAt"], repos


def summarise(created, repos):
    repos = [r for r in repos if r["name"] not in IGNORE_REPOS]
    sizes = {}
    for r in repos:
        if METRIC == "repos":
            if r["primaryLanguage"]:
                name = r["primaryLanguage"]["name"]
                sizes[name] = sizes.get(name, 0) + 1
            continue
        for e in r["languages"]["edges"]:
            sizes[e["node"]["name"]] = sizes.get(e["node"]["name"], 0) + e["size"]
    total = sum(sizes.values()) or 1
    ranked = sorted(sizes.items(), key=lambda kv: -kv[1])
    langs = [(name, size / total * 100) for name, size in ranked[:ROWS]]
    if len(ranked) > ROWS:
        langs[-1] = ("other", sum(s for _, s in ranked[ROWS - 1:]) / total * 100)

    now = dt.datetime.now(dt.timezone.utc)
    pushed = [dt.datetime.fromisoformat(r["pushedAt"].replace("Z", "+00:00")) for r in repos if r["pushedAt"]]
    week = sum(1 for p in pushed if now - p < dt.timedelta(days=7))
    last = max(pushed) if pushed else None
    return {
        "langs": langs,
        "repos": len(repos),
        "private": sum(1 for r in repos if r["isPrivate"]),
        "week": week,
        "since": created[:4],
        "last": ago(now - last) if last else "never",
    }


def ago(d):
    h = int(d.total_seconds() // 3600)
    if h < 1:
        return "just now"
    if h < 48:
        return f"{h}h ago"
    return f"{h // 24}d ago"


def esc(s):
    return html.escape(str(s), quote=False)


def meter(x, y, label, pct, idx, color, top):
    lab_w = 11 * CW
    bx = x + lab_w + CW
    slot, n = CW * .62, 34
    full = n * slot
    shown = max(pct / top * 100, 2) if pct > 0 else 0
    bars = "".join(f'<rect x="{bx + k * slot:.1f}" y="{y - 11}" width="2" height="13"/>' for k in range(n))
    css = (f".e{idx} {{ animation: g{idx} 1s cubic-bezier(.2,.8,.2,1) {.2 + idx * .08:.2f}s both; }}"
           f" @keyframes g{idx} {{ from {{ transform: translateX(0); }} to {{ transform: translateX({full * shown / 100:.1f}px); }} }}")
    pct_s = f"{pct:.1f}%" if pct < 10 else f"{pct:.0f}%"
    out = (f'<text x="{x + lab_w}" y="{y}" class="c bd" text-anchor="end">{esc(label.lower())}</text>'
           f'<text x="{x + lab_w + 2}" y="{y}" class="w bd">[</text>'
           f'<g fill="{color}">{bars}</g>'
           f'<rect class="e{idx}" x="{bx - 1}" y="{y - 12}" width="{full + 2:.1f}" height="15" fill="{PANEL}"/>'
           f'<g fill="{FAINT}" opacity=".5">{bars}</g>'
           f'<text x="{bx + full + 4 + 5 * CW}" y="{y}" class="d" text-anchor="end">{pct_s}</text>'
           f'<text x="{bx + full + 10 + 5 * CW}" y="{y}" class="w bd">]</text>')
    return out, css


def draw(s):
    H, y0, lh = 150, 34, 22
    cols = (18, 430)
    half = (len(s["langs"]) + 1) // 2
    parts, css = [], []
    for i, (name, pct) in enumerate(s["langs"]):
        col, row = divmod(i, half)
        o, c = meter(cols[col], y0 + row * lh, name, pct, i, BLUE if name == "other" else GREEN, s["langs"][0][1])
        parts.append(o)
        css.append(c)
    sy = y0 + half * lh + 8
    left, right = cols
    parts.append(
        f'<text x="{left + 11 * CW}" y="{sy}" class="c bd" text-anchor="end">Tasks:</text>'
        f'<text x="{left + 12 * CW}" y="{sy}" class="w">{s["repos"]} repos, {s["private"]} private<tspan class="d">; </tspan>'
        f'<tspan class="g bd">{s["week"]} running</tspan><tspan class="d"> this week</tspan></text>'
        f'<text x="{right + 11 * CW}" y="{sy}" class="c bd" text-anchor="end">Uptime:</text>'
        f'<text x="{right + 12 * CW}" y="{sy}" class="w">since {s["since"]}<tspan class="d">, last push {s["last"]}</tspan></text>')
    return f"""<svg xmlns="http://www.w3.org/2000/svg" xml:space="preserve" viewBox="0 0 {W} {H}" width="{W}" height="{H}">
  <defs>
    <pattern id="scan" width="4" height="3" patternUnits="userSpaceOnUse"><rect width="4" height="1" fill="#000" fill-opacity=".28"/></pattern>
    <clipPath id="frame"><rect width="{W}" height="{H}" rx="10"/></clipPath>
  </defs>
  <style>
    text {{ font-family: {MONO}; font-size: 13px; white-space: pre; }}
    .w {{ fill: {WHITE}; }} .d {{ fill: {DIM}; }} .g {{ fill: {GREEN}; }} .c {{ fill: {CYAN}; }} .bd {{ font-weight: 700; }}
    {" ".join(css)}
    @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
  </style>
  <g clip-path="url(#frame)">
    <rect width="{W}" height="{H}" fill="{PANEL}"/>
    {"".join(parts)}
    <rect width="{W}" height="{H}" fill="url(#scan)"/>
  </g>
  <rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="10" fill="none" stroke="{EDGE}"/>
</svg>
"""


if __name__ == "__main__":
    if not os.environ.get("PROFILE_TOKEN"):
        sys.exit("PROFILE_TOKEN is not set; leaving top.svg as it is")
    stats = summarise(*fetch())
    OUT.write_text(draw(stats))
    print("wrote", OUT, stats)
