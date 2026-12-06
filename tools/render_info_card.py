#!/usr/bin/env python3
"""Render assets/info-card.svg - a neofetch-style card for the profile README.

Live numbers come from the public contribution calendar at
https://github.com/users/<user>/contributions, so no API token is needed.
Run with no args.
"""

import base64
import os
import re
import urllib.request
import xml.etree.ElementTree as ET

USER = os.environ.get("PROFILE_USER", "MAqilNaufal")
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets")

# tokyo-night, matching the shields.io badges in the README
BG = "#1a1b27"
FG = "#a9b1d6"
DIM = "#565f89"
BLUE = "#7aa2f7"
PURPLE = "#bb9af7"
GREEN = "#9ece6a"
YELLOW = "#e0af68"


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def fetch_stats():
    req = urllib.request.Request(f"https://github.com/users/{USER}/contributions",
                                 headers={"User-Agent": "profile-art/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        html = r.read().decode("utf-8", "replace")

    days = {}
    for td in re.findall(r"<td\b[^>]*class=\"[^\"]*ContributionCalendar-day[^\"]*\"[^>]*>", html):
        cid = re.search(r'id="contribution-day-component-(\d+)-(\d+)"', td)
        lvl = re.search(r'data-level="(\d+)"', td)
        if cid and lvl:
            days[(int(cid.group(2)), int(cid.group(1)))] = int(lvl.group(1))  # (week, weekday)

    if not days:
        raise SystemExit("no contribution cells parsed - GitHub markup changed")

    counts = [int(m) for m in re.findall(r">(\d+) contributions? on", html)]
    total = re.search(r"([\d,]+)\s+contributions?\s+in the last year", html)

    # longest run of consecutive active days, walked in calendar order
    best = run = 0
    for key in sorted(days, key=lambda k: (k[0], k[1])):
        run = run + 1 if days[key] > 0 else 0
        best = max(best, run)

    return {
        "total": total.group(1) if total else str(sum(counts)),
        "active": sum(1 for v in days.values() if v > 0),
        "streak": best,
        "busiest": max(counts) if counts else 0,
    }


def render(stats, width=520):
    rows = [
        ("name", "Muhamad Aqil Naufal", BLUE),
        ("role", "Web & Data Developer", FG),
        ("focus", "Marketing sites · SEO · analytics", FG),
        ("stack", "Python · TypeScript · SQL · Next.js", FG),
        ("data", "BigQuery · Power BI · Supabase", FG),
        ("infra", "Docker · n8n · GitHub Actions", FG),
        ("", "", None),
        ("commits", f"{stats['total']} in the last year", GREEN),
        ("active", f"{stats['active']} days · {stats['streak']} day streak", GREEN),
        ("busiest", f"{stats['busiest']} contributions in one day", GREEN),
        ("", "", None),
        ("web", "maqilnaufal.my.id", PURPLE),
        ("linkedin", "in/maqilnaufal", PURPLE),
        ("", "", None),  # spacer before the trailing prompt
    ]

    pad, top, line_h = 24, 62, 41
    height = round(top + len(rows) * line_h + pad)

    body = [
        f'<text class="p" x="{pad}" y="30">{USER}@github <tspan fill="{DIM}">~ $</tspan> '
        f'<tspan fill="{YELLOW}">neofetch</tspan></text>',
        f'<line x1="{pad}" y1="40" x2="{width - pad}" y2="40" stroke="{DIM}" stroke-opacity=".35"/>',
    ]
    for i, (k, v, color) in enumerate(rows):
        if not k:
            continue
        y = top + i * line_h
        body.append(
            f'<g class="r" style="animation-delay:{0.3 + i * 0.07:.2f}s">'
            f'<text class="k" x="{pad}" y="{y}">{esc(k)}</text>'
            f'<text x="{width - pad}" y="{y}" text-anchor="end" fill="{color}">{esc(v)}</text></g>')

    # trailing prompt, so the card ends on a live terminal rather than dead space.
    # The cursor is a tspan in the text flow, which sidesteps guessing glyph widths.
    body.append(
        f'<g class="r" style="animation-delay:{0.3 + len(rows) * 0.07:.2f}s">'
        f'<text class="p" x="{pad}" y="{top + len(rows) * line_h}">{USER}@github '
        f'<tspan fill="{DIM}">~ $</tspan> <tspan class="cur" fill="{FG}">█</tspan></text></g>')

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="Profile summary for {USER}">
<style>
text{{font-family:ui-monospace,"SF Mono",Menlo,Consolas,monospace;font-size:14px}}
.p{{fill:{GREEN}}}
.k{{fill:{DIM}}}
.r{{opacity:0;animation:in .5s ease-out forwards}}
.cur{{animation:blink 1.1s steps(1) infinite}}
@keyframes in{{from{{opacity:0;transform:translateX(-10px)}}to{{opacity:1;transform:translateX(0)}}}}
@keyframes blink{{0%,50%{{opacity:1}}50.01%,100%{{opacity:0}}}}
</style>
<rect width="100%" height="100%" rx="8" fill="{BG}"/>
{chr(10).join(body)}
</svg>'''



def render_activity(width=520, height=660):
    """Combine the three stats cards into one self-contained wrapping image."""
    urls = [
        "https://github-readme-stats-inky-rho-57.vercel.app/api?username=MAqilNaufal&show_icons=true&hide_border=true&count_private=true&include_all_commits=true&theme=tokyonight&disable_animations=true&card_width=495",
        "https://streak-stats.demolab.com?user=MAqilNaufal&hide_border=true&theme=tokyonight&disable_animations=true",
        "https://github-readme-stats-inky-rho-57.vercel.app/api/top-langs/?username=MAqilNaufal&hide_border=true&count_private=true&layout=compact&langs_count=8&theme=tokyonight&disable_animations=true&card_width=460",
    ]
    sources = []
    for url in urls:
        req = urllib.request.Request(url, headers={"User-Agent": "profile-art/1.0"})
        with urllib.request.urlopen(req, timeout=30) as response:
            data = response.read(2_000_001)
        if len(data) > 2_000_000:
            raise ValueError("Stats SVG is unexpectedly large")
        root = ET.fromstring(data)
        if root.tag != "{http://www.w3.org/2000/svg}svg":
            raise ValueError("Stats endpoint did not return SVG")
        if re.search(rb"something went wrong|rate limit exceeded|could not fetch", data, re.I):
            raise ValueError("Stats service returned an error card")
        _, _, w, h = map(float, root.attrib["viewBox"].split())
        if w <= 0 or h <= 0:
            raise ValueError("Invalid stats SVG dimensions")
        sources.append((base64.b64encode(data).decode("ascii"), h / w))

    gap = 5
    available = height - gap * (len(sources) - 1)
    total_ratio = sum(ratio for _, ratio in sources)
    y = 0.0
    images = []
    for encoded, ratio in sources:
        h = available * ratio / total_ratio
        images.append(
            f'<image x="0" y="{y:.3f}" width="{width}" height="{h:.3f}" '
            f'preserveAspectRatio="none" href="data:image/svg+xml;base64,{encoded}"/>'
        )
        y += h + gap
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-label="GitHub stats, streak and top languages">'
        + "".join(images) + "</svg>"
    )


def main():
    os.makedirs(OUT, exist_ok=True)
    stats = fetch_stats()
    svg = render(stats)
    activity = render_activity()
    with open(os.path.join(OUT, "activity-card.svg"), "w") as f:
        f.write(activity)
    with open(os.path.join(OUT, "info-card.svg"), "w") as f:
        f.write(svg)
    print(f"wrote info-card.svg ({len(svg)} bytes) {stats}")


if __name__ == "__main__":
    main()
