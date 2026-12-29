#!/usr/bin/env python3
"""Buat dist/contribution-airstrike.svg dari kalender kontribusi GitHub."""
import json, math, os, urllib.request

USER = os.environ.get("GITHUB_USER", "thevandal14")
TOKEN = os.environ.get("GITHUB_TOKEN")
LEVELS = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2,
          "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}
COLORS = {1: "#1f4e9e", 2: "#367bf0", 3: "#367bf0", 4: "#00f5d4"}
RADIUS = {1: 9, 2: 13, 3: 13, 4: 19}
CYCLE = 14  # detik
X0, Y0, STEP = 42, 68, 15


def fetch():
    """Kembalikan (daftar minggu berisi (hari, level), total commit)."""
    if not TOKEN:  # data dummy untuk uji lokal
        weeks = []
        for w in range(53):
            days = []
            for d in range(7):
                v = math.sin(w * 12.9898 + d * 78.233) * 43758.5453 % 1
                days.append((d, 0 if v < .55 else min(4, int((v - .55) * 10) + 1)))
            weeks.append(days)
        return weeks, sum(l for w in weeks for _, l in w)
    query = """query($u:String!){user(login:$u){contributionsCollection{
      totalCommitContributions contributionCalendar{weeks{
      contributionDays{weekday contributionLevel}}}}}}"""
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        json.dumps({"query": query, "variables": {"u": USER}}).encode(),
        {"Authorization": f"Bearer {TOKEN}", "User-Agent": "airstrike"})
    with urllib.request.urlopen(req, timeout=30) as res:
        body = json.load(res)
    if body.get("errors"):  # gagal keras, jangan terbitkan data palsu
        raise SystemExit(f"GraphQL error: {body['errors']}")
    col = body["data"]["user"]["contributionsCollection"]
    weeks = [[(d["weekday"], LEVELS[d["contributionLevel"]]) for d in w["contributionDays"]]
             for w in col["contributionCalendar"]["weeks"]]
    return weeks, col["totalCommitContributions"]


def build(weeks, total):
    css, grid, fx = [], [], []
    for c, week in enumerate(weeks[-53:]):
        x = X0 + c * STEP
        drop = 5 + (x + 46) / 966 * 70  # % siklus saat jet di atas kolom
        hit = drop + 2.5
        active = [d for d, l in week if l]
        for d, level in week:
            y = Y0 + d * STEP
            grid.append(f'<rect x="{x}" y="{y}" width="12" height="12" rx="2" fill="#161b22"/>')
            if not level:
                continue
            color = COLORS[level]
            halo = ' stroke="#2ecc71" stroke-width="2" stroke-opacity=".6"' if level == 4 else ""
            grid.append(f'<rect class="e{c}" x="{x}" y="{y}" width="12" height="12" rx="2" fill="{color}"{halo}/>')
            fx.append(f'<circle class="r r{c}" cx="{x+6}" cy="{y+6}" r="{RADIUS[level]}" stroke="{color}" stroke-width="{3 if level == 4 else 1.5}"/>')
        if not active:
            continue
        fall = Y0 + max(active) * STEP + 6 - 50
        fx.append(f'<rect class="m m{c}" x="{x+5}" y="46" width="2" height="8" fill="#00f5d4"/>')
        css.append(
            f"@keyframes e{c}{{0%,{hit:.2f}%{{opacity:0}}{hit+.5:.2f}%,95%{{opacity:1}}99%,100%{{opacity:0}}}}"
            f".e{c}{{animation:e{c} {CYCLE}s linear infinite}}"
            f"@keyframes r{c}{{0%,{hit:.2f}%{{opacity:0;transform:scale(.2)}}{hit+.3:.2f}%{{opacity:1}}"
            f"{hit+7:.2f}%,100%{{opacity:0;transform:scale(1)}}}}.r{c}{{animation:r{c} {CYCLE}s ease-out infinite}}"
            f"@keyframes m{c}{{0%,{drop:.2f}%{{opacity:0;transform:translateY(0)}}{drop+.1:.2f}%{{opacity:1}}"
            f"{hit:.2f}%{{opacity:1;transform:translateY({fall}px)}}{hit+.1:.2f}%,100%{{opacity:0}}}}"
            f".m{c}{{animation:m{c} {CYCLE}s linear infinite}}")
    name = USER.replace("&", "").replace("<", "")
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 240" width="880" height="240" role="img" aria-label="Peta kontribusi {name}">
<style>text{{font:12px 'JetBrains Mono','Fira Code',Consolas,monospace;fill:#e6edf3}}
.r{{fill:none;opacity:0;transform-box:fill-box;transform-origin:center}}.m{{opacity:0}}
@keyframes jet{{0%,5%{{transform:translateX(-40px)}}75%,100%{{transform:translateX(926px)}}}}
.jet{{transform:translateX(-40px);animation:jet {CYCLE}s linear infinite}}
@keyframes scan{{from{{transform:translateX(0)}}to{{transform:translateX(794px)}}}}.scan{{animation:scan 7s linear infinite}}
@keyframes blink{{50%{{opacity:0}}}}.cur{{fill:#2ecc71;animation:blink 1s step-end infinite}}
{"".join(css)}
@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>
<rect x="1" y="1" width="878" height="238" rx="10" fill="#0d1117" stroke="#2d333b"/>
<text x="20" y="26">[AIRSTRIKE LOG // TARGET: {name}]</text>
<text x="860" y="26" text-anchor="end">[TOTAL IMPACTS: {total} COMMITS]</text>
<text x="20" y="218">[RADAR: ACTIVE] <tspan class="cur">_</tspan></text>
{"".join(grid)}
<g class="scan"><rect x="{X0}" y="{Y0-4}" width="2" height="110" fill="#00f5d4" opacity=".4"/></g>
{"".join(fx)}
<g class="jet"><path d="M26 46L8 41L-2 30H-9L-5 42L-18 43L-24 37H-28L-26 46L-28 55H-24L-18 49L-5 50L-9 62H-2L8 51Z" fill="#8b949e"/>
<path d="M-27 43L-46 46L-27 49Z" fill="#367bf0"/></g>
</svg>'''


if __name__ == "__main__":
    os.makedirs("dist", exist_ok=True)
    with open("dist/contribution-airstrike.svg", "w", encoding="utf-8") as f:
        f.write(build(*fetch()))
    print("OK: dist/contribution-airstrike.svg")
