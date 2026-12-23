"""Draws the last year of contributions as a 3D field of digits.

Each day is a column built from the digits of its own count.

In GitHub Actions it asks the GraphQL API; locally: python contributions.py days.json
where days.json is [["2026-01-31", 12], ...].
"""
import datetime as dt
import sys
import urllib.request
from vox import *
from vox import _fonts


def fetch(user, token):
    q = "query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}"
    r = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": q, "variables": {"u": user}}).encode(),
                               {"Authorization": "bearer " + token, "User-Agent": user})
    d = json.load(urllib.request.urlopen(r, timeout=30))
    weeks = d["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    return [(x["date"], x["contributionCount"]) for w in weeks for x in w["contributionDays"]]


RAMP = ["#30394a", "#4a7fc0", "#5ca8ff", "#a5c3eb", "#ffd6a0", "#ff8c54"]


def level(n):
    return sum(n >= k for k in (1, 3, 8, 16, 36))


def draw(days):
    W, H = 1200, 520
    lead = (dt.date.fromisoformat(days[0][0]).weekday() + 1) % 7
    cells = {divmod(i + lead, 7): (n, d) for i, (d, n) in enumerate(days)}
    weeks = max(w for w, _ in cells) + 1
    P = lambda x, y: (92 + x * 19.4 - y * 10, 128 + x * 5.0 + y * 10.5)
    sz = 13
    k = sz / _fonts["bold"]["upm"]
    defs = "".join(f'<path id="d{c}" transform="scale({k:.5f} {-k:.5f})" d="{_fonts["bold"]["g"][c][1]}"/>' for c in "0123456789.")
    css = ("@keyframes w{0%,14%,to{transform:none;opacity:1}5%{transform:translateY(-16px);opacity:1}30%,80%{opacity:.82}}"
           ".k{animation:w 7s ease-in-out infinite}")
    out, months, seen = "", "", None
    for w in range(weeks):
        g = ""
        for y in range(7):
            if (w, y) not in cells:
                continue
            n, _ = cells[w, y]
            x0, y0 = P(w, y)
            s = str(n) if n else "."
            tall = 1 if n < 3 else round(1.15 * n ** .5)
            for h in range(tall):
                c = RAMP[level(n)] if h == tall - 1 else shade(RAMP[level(n)], .45 + .45 * h / tall)
                g += f'<use href="#d{s[(tall - 1 - h) % len(s)]}" x="{x0:.0f}" y="{y0 - h * 10:.0f}" fill="{c}"/>'
        out += f'<g class="k" style="animation-delay:{w * .075 - 7:.2f}s">{g}</g>'
        d0 = next(cells[w, y][1] for y in range(7) if (w, y) in cells)
        if d0[:7] != seen and w < weeks - 1 and (w == 0 or int(d0[8:]) <= 7):
            seen = d0[:7]
            if w == 0 and int(d0[8:]) > 12:
                continue
            q = P(w, 7)
            months += text(dt.date.fromisoformat(d0).strftime("%b"), q[0] - 4, q[1] + 16, 13, "#8b949e", "mono")
    total = sum(n for _, n in days)
    bd, bn = max(days, key=lambda q: q[1])
    bd = dt.date.fromisoformat(bd)
    body = f'<defs>{defs}</defs><rect width="{W}" height="{H}" fill="#0d1117"/>' + out + months
    body += text(f"{total:,}", 1160, 84, 60, "#f0f6fc", "bold", "end") + text("contributions in the last year", 1160, 116, 16, "#aab4c0", "mono", "end")
    body += text(f"Busiest day: {bn} on {bd.day} {bd:%B}", 1160, 141, 16, "#aab4c0", "mono", "end")
    open("assets/contributions.svg", "w").write(svg(W, H, body, css, f"{total} contributions in the last year. Each day is a column of digits; the busiest day had {bn}."))


if __name__ == "__main__":
    draw(json.load(open(sys.argv[1])) if len(sys.argv) > 1 else fetch(os.environ["GH_USER"], os.environ["GITHUB_TOKEN"]))
