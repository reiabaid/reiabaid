"""Draw assets/activity.svg: weekly contributions over the last 6 months."""
import datetime as dt
import pathlib
import re
import urllib.request

USER = 'reiabaid'
WEEKS = 26
W, H = 900, 260
LEFT, RIGHT, TOP, BASE = 56, 872, 56, 180

req = urllib.request.Request(f'https://github.com/users/{USER}/contributions', headers={'User-Agent': 'profile-readme'})
page = urllib.request.urlopen(req, timeout=30).read().decode()

dates = {m[2]: m[1] for m in re.finditer(r'data-date="([\d-]+)" id="([\w-]+)"', page)}
days = {}
for cell, text in re.findall(r'<tool-tip[^>]*for="([\w-]+)"[^>]*>([^<]*)</tool-tip>', page):
    if cell in dates:
        n = re.match(r'[\d,]+', text.strip())
        days[dt.date.fromisoformat(dates[cell])] = int(n[0].replace(',', '')) if n else 0
if not days:
    raise SystemExit('no contribution data found, keeping the old graph')

end = max(days)
start = end - dt.timedelta(days=WEEKS * 7 - 1)
weeks = [sum(days.get(start + dt.timedelta(days=i * 7 + d), 0) for d in range(7)) for i in range(WEEKS)]
peak = max(max(weeks), 1)

pts = [(LEFT + i * (RIGHT - LEFT) / (WEEKS - 1), BASE - v / peak * (BASE - TOP)) for i, v in enumerate(weeks)]
line = f'M{pts[0][0]:.1f},{pts[0][1]:.1f}'
for i in range(WEEKS - 1):
    a, b, c, d = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, WEEKS - 1)]
    # smooth curve, clamped so it never dips below zero
    c1 = (b[0] + (c[0] - a[0]) / 6, min(b[1] + (c[1] - a[1]) / 6, BASE))
    c2 = (c[0] - (d[0] - b[0]) / 6, min(c[1] - (d[1] - b[1]) / 6, BASE))
    line += f' C{c1[0]:.1f},{c1[1]:.1f} {c2[0]:.1f},{c2[1]:.1f} {c[0]:.1f},{c[1]:.1f}'

mid = start + dt.timedelta(days=WEEKS * 7 // 2)
grid = ''.join(
    f'<line x1="{LEFT}" y1="{y}" x2="{RIGHT}" y2="{y}" stroke="#1b2a3d"/><text x="{LEFT - 10}" y="{y + 4}" text-anchor="end">{v}</text>'
    for v, y in ((peak, TOP), (round(peak / 2), (TOP + BASE) / 2), (0, BASE)))

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{sum(weeks)} contributions over 6 months">
<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f4abb8" stop-opacity=".35"/><stop offset="1" stop-color="#f4abb8" stop-opacity="0"/></linearGradient></defs>
<style>text{{font-family:'Segoe UI',Helvetica,Arial,sans-serif;font-size:12px;fill:#8497ad}}</style>
<rect width="{W}" height="{H}" rx="6" fill="#0b1420"/>
<text x="24" y="30" style="font-size:14px;letter-spacing:1px">IMPACT TIMELINE</text>
{grid}
<path d="{line} L{RIGHT},{BASE} L{LEFT},{BASE} Z" fill="url(#g)"/>
<path d="{line}" fill="none" stroke="#f4abb8" stroke-width="2.5" stroke-linecap="round"/>
<text x="{LEFT}" y="200">{start:%Y-%m}</text>
<text x="{(LEFT + RIGHT) / 2}" y="200" text-anchor="middle">{mid:%Y-%m}</text>
<text x="{RIGHT}" y="200" text-anchor="end">{end:%Y-%m}</text>
<text x="24" y="230" style="font-size:18px;font-weight:bold;fill:#f4f7fa">{sum(weeks)}</text>
<text x="24" y="247">contributions over 6mo</text>
</svg>'''

out = pathlib.Path(__file__).parent / 'assets'
out.mkdir(exist_ok=True)
(out / 'activity.svg').write_text(svg, encoding='utf-8')
print(sum(weeks), peak, start, end)
