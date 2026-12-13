#!/usr/bin/env python3
"""Generate assets/activity.svg from public GitHub contribution data.

Style: dark card, glowing cyan 90-day line, peak callout, year heatmap.
Stdlib only. Run by .github/workflows/activity.yml once a day.
"""
import datetime as dt
import html
import re
import sys
import urllib.request
from pathlib import Path

USERNAME = "ayushagnihotrii"
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "activity.svg"

W, H = 880, 592
FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI','Helvetica Neue',sans-serif"
CYAN = "#5ee1ff"
BLUE = "#1aa3ff"
MUTED = "#8193b2"
TEXT = "#e6edf3"
CELL = ["#101a2e", "#0e3a52", "#11608a", "#1d9fd8", "#5ee1ff"]


def fetch_rows():
    if len(sys.argv) > 1:  # local HTML file, for testing
        page = Path(sys.argv[1]).read_text(encoding="utf-8", errors="ignore")
    else:
        req = urllib.request.Request(
            f"https://github.com/users/{USERNAME}/contributions",
            headers={"User-Agent": "Mozilla/5.0 (profile-readme activity card)"},
        )
        page = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "ignore")
    tips = dict(re.findall(r'for="(contribution-day-component-[^"]+)"[^>]*>([^<]+)</tool-tip>', page))
    rows = []
    for date, cid, _level in re.findall(
        r'data-date="(\d{4}-\d{2}-\d{2})" id="(contribution-day-component-[^"]+)" data-level="(\d)"', page
    ):
        m = re.match(r"(\d+) contribution", tips.get(cid, ""))
        rows.append((dt.date.fromisoformat(date), int(m.group(1)) if m else 0))
    rows.sort()
    if len(rows) < 90:
        raise SystemExit(f"only {len(rows)} contribution days parsed; refusing to overwrite")
    return rows


def smooth_path(pts):
    """Catmull-Rom spline as cubic beziers."""
    if len(pts) < 3:
        return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    d = f"M{pts[0][0]:.1f},{pts[0][1]:.1f}"
    for i in range(len(pts) - 1):
        p0 = pts[max(i - 1, 0)]
        p1, p2 = pts[i], pts[i + 1]
        p3 = pts[min(i + 2, len(pts) - 1)]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, min(p1[1] + (p2[1] - p0[1]) / 6, 360))
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, min(p2[1] - (p3[1] - p1[1]) / 6, 360))
        d += f" C{c1[0]:.1f},{c1[1]:.1f} {c2[0]:.1f},{c2[1]:.1f} {p2[0]:.1f},{p2[1]:.1f}"
    return d


def main():
    rows = fetch_rows()
    last90 = rows[-90:]
    total90 = sum(c for _, c in last90)
    active90 = sum(1 for _, c in last90 if c > 0)
    peak_date, peak = max(last90, key=lambda r: r[1])
    total_year = sum(c for _, c in rows)
    active_year = sum(1 for _, c in rows if c > 0)

    streak = 0
    for _, c in reversed(rows[:-1] if rows[-1][1] == 0 else rows):
        if c == 0:
            break
        streak += 1
    longest = cur = 0
    for _, c in rows:
        cur = cur + 1 if c > 0 else 0
        longest = max(longest, cur)

    # chart geometry
    x0, x1, y_top, y_base = 72, 840, 150, 360
    ymax = max(4, peak)
    pts = [
        (x0 + i * (x1 - x0) / (len(last90) - 1), y_base - c / ymax * (y_base - y_top))
        for i, (_, c) in enumerate(last90)
    ]
    line = smooth_path(pts)
    area = line + f" L{x1},{y_base} L{x0},{y_base} Z"
    peak_i = last90.index((peak_date, peak))
    px, py = pts[peak_i]
    pill_w = 150
    pill_x = min(max(px - pill_w / 2, x0), x1 - pill_w)
    peak_label = f"Peak · {peak_date.strftime('%b')} {peak_date.day} · {peak}"

    def stat(x, value, label, color=TEXT):
        return (
            f'<text x="{x}" y="88" font-family="{FONT}" font-size="30" font-weight="800" fill="{color}">{value}</text>'
            f'<text x="{x}" y="110" font-family="{FONT}" font-size="12.5" fill="{MUTED}">{html.escape(label)}</text>'
        )

    grid = ""
    for frac in (0, 0.25, 0.5, 0.75, 1.0):
        gy = y_base - frac * (y_base - y_top)
        val = round(ymax * frac)
        grid += (
            f'<line x1="{x0}" y1="{gy:.0f}" x2="{x1}" y2="{gy:.0f}" stroke="#1c2740" '
            f'stroke-width="1" stroke-dasharray="2 5" opacity="0.7"/>'
            f'<text x="{x0 - 12}" y="{gy + 4:.0f}" text-anchor="end" font-family="{FONT}" '
            f'font-size="11" fill="{MUTED}">{val}</text>'
        )
    months = ""
    seen = set()
    for i, (d, _) in enumerate(last90):
        key = (d.year, d.month)
        if d.day <= 7 and key not in seen:
            seen.add(key)
            months += (
                f'<text x="{pts[i][0]:.0f}" y="{y_base + 24}" text-anchor="middle" '
                f'font-family="{FONT}" font-size="11.5" fill="{MUTED}">{d.strftime("%b")}</text>'
            )

    # year heatmap: columns = weeks, rows = weekday
    cell, gap = 11.4, 3.4
    hx, hy = 40, 456
    max_c = max(c for _, c in rows) or 1
    cells = ""
    first = rows[0][0] - dt.timedelta(days=(rows[0][0].weekday() + 1) % 7)  # Sunday
    for d, c in rows:
        col = (d - first).days // 7
        row = (d.weekday() + 1) % 7
        lvl = 0 if c == 0 else min(4, 1 + int(3.99 * c / max_c))
        cells += (
            f'<rect class="cl" x="{hx + col * (cell + gap):.1f}" y="{hy + row * (cell + gap):.1f}" '
            f'width="{cell}" height="{cell}" rx="2.6" fill="{CELL[lvl]}"/>'
        )
    legend_x = hx + 53 * (cell + gap) - 118
    legend = "".join(
        f'<rect x="{legend_x + 34 + i * 15}" y="{hy + 7 * (cell + gap) + 4}" width="11" height="11" rx="2.6" fill="{CELL[i]}"/>'
        for i in range(5)
    )

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Contribution activity for {USERNAME}: {total90} contributions in the last 90 days, {active90} active days, best day {peak_date.strftime('%b')} {peak_date.day} with {peak}, {total_year} in the last year.">
<style>.ln{{stroke-dasharray:1;animation:draw 2.2s cubic-bezier(.3,.7,.2,1) both}}@keyframes draw{{from{{stroke-dashoffset:1}}to{{stroke-dashoffset:0}}}}
.ar{{animation:fade 1.6s .6s ease-out both}}.pk{{animation:fade .6s 1.9s ease-out both}}
@keyframes fade{{from{{opacity:0}}}}@media (prefers-reduced-motion: reduce){{*{{animation:none!important}}}}</style>
<defs>
<linearGradient id="area" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{CYAN}" stop-opacity=".45"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0"/></linearGradient>
<linearGradient id="line" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{BLUE}"/><stop offset="1" stop-color="{CYAN}"/></linearGradient>
<filter id="glow" x="-10%" y="-40%" width="120%" height="180%"><feGaussianBlur stdDeviation="5"/></filter>
<radialGradient id="bg" cx=".85" cy="0" r="1"><stop offset="0" stop-color="{BLUE}" stop-opacity=".22"/><stop offset=".6" stop-color="{BLUE}" stop-opacity="0"/></radialGradient>
</defs>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="18" fill="#070b14" stroke="#1c2740"/>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="18" fill="url(#bg)"/>
<text x="40" y="44" font-family="{FONT}" font-size="11.5" font-weight="700" letter-spacing="3" fill="{MUTED}">CONTRIBUTION ACTIVITY · @{USERNAME.upper()}</text>
{stat(40, f"{total90:,}", "contributions · last 90 days", CYAN)}
{stat(300, active90, "active days")}
{stat(520, peak, f"best day · {peak_date.strftime('%b')} {peak_date.day}")}
{stat(720, f"{streak}d", "current streak")}
{grid}
<path class="ar" d="{area}" fill="url(#area)"/>
<path d="{line}" fill="none" stroke="{BLUE}" stroke-width="5" stroke-linecap="round" opacity=".55" filter="url(#glow)"/>
<path class="ln" pathLength="1" d="{line}" fill="none" stroke="url(#line)" stroke-width="2.6" stroke-linecap="round"/>
{months}
<g class="pk"><rect x="{pill_x:.0f}" y="{max(py - 46, 122):.0f}" width="{pill_w}" height="27" rx="13.5" fill="#0a1424" stroke="{BLUE}"/>
<text x="{pill_x + pill_w / 2:.0f}" y="{max(py - 46, 122) + 18:.0f}" text-anchor="middle" font-family="{FONT}" font-size="12.5" font-weight="700" fill="{TEXT}">{peak_label}</text>
<circle cx="{px:.1f}" cy="{py:.1f}" r="5" fill="#070b14" stroke="{CYAN}" stroke-width="2.6"/></g>
<text x="40" y="434" font-family="{FONT}" font-size="14.5" fill="{MUTED}"><tspan font-weight="800" fill="{TEXT}">{total_year:,} contributions in the last year</tspan> · {active_year} active days · longest streak {longest} days</text>
{cells}
<text x="{legend_x}" y="{hy + 7 * (cell + gap) + 14}" font-family="{FONT}" font-size="10.5" fill="{MUTED}">Less</text>
{legend}
<text x="{legend_x + 34 + 5 * 15 + 4}" y="{hy + 7 * (cell + gap) + 14}" font-family="{FONT}" font-size="10.5" fill="{MUTED}">More</text>
</svg>
'''
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(svg, encoding="utf-8")
    print(f"wrote {OUT}: 90d={total90} active={active90} peak={peak}@{peak_date} year={total_year}")


if __name__ == "__main__":
    main()
