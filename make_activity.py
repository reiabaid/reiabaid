"""Draw assets/activity.svg: contributions per month over the last 12 months."""
import datetime as dt
import pathlib
import re
import urllib.request

USER = 'reiabaid'
W, H = 900, 300
LEFT, RIGHT, TOP, BASE = 62, 874, 66, 244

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
months = []
y, m = end.year, end.month
for _ in range(12):
    months.insert(0, (y, m))
    y, m = (y, m - 1) if m > 1 else (y - 1, 12)
values = [sum(n for d, n in days.items() if (d.year, d.month) == k) for k in months]

step = max(1, -(-max(values) // 4))
step = next((s for s in (1, 2, 5, 10, 20, 25, 50, 100, 200, 250) if s >= step), step)
top = step * max(1, -(-max(values) // step))


def y_of(v):
    return BASE - v / top * (BASE - TOP)


def text(x, y, s, anchor='middle', size=13, color='#a9bacd'):
    return f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" font-size="{size}" fill="{color}">{s}</text>'


pts = [(LEFT + 24 + i * (RIGHT - LEFT - 48) / 11, y_of(v)) for i, v in enumerate(values)]
line = f'M{pts[0][0]:.1f},{pts[0][1]:.1f}'
for a, b in zip(pts, pts[1:]):
    mid = (a[0] + b[0]) / 2  # flat at every point, so the curve never overshoots
    line += f' C{mid:.1f},{a[1]:.1f} {mid:.1f},{b[1]:.1f} {b[0]:.1f},{b[1]:.1f}'

grid = ''.join(
    f'<line x1="{LEFT}" x2="{RIGHT}" y1="{y_of(v):.1f}" y2="{y_of(v):.1f}" stroke="#25374f" stroke-dasharray="2 4"/>'
    + text(LEFT - 10, y_of(v) + 4, v, 'end') for v in range(0, top + 1, step))
marks = ''
for (x, y), (yr, mo), v in zip(pts, months, values):
    marks += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.5" fill="#f4f7fa"/>'
    marks += text(x, BASE + 22, f'{dt.date(yr, mo, 1):%b}')
    if v:
        marks += text(x, y - 10, v, color='#f4f7fa')

title = f'contributions per month, last 12 months ({sum(values)} total)'
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{title}" '
       f'font-family="Segoe UI,Helvetica,Arial,sans-serif"><rect width="{W}" height="{H}" rx="6" fill="#0b1420"/>'
       + text(W / 2, 32, title, size=17, color='#f4f7fa') + grid
       + f'<path d="{line} L{pts[-1][0]:.1f},{BASE} L{pts[0][0]:.1f},{BASE}Z" fill="#f4abb8" fill-opacity=".10"/>'
       + f'<path d="{line}" fill="none" stroke="#f4abb8" stroke-width="3"/>' + marks + '</svg>')

out = pathlib.Path(__file__).parent / 'assets'
out.mkdir(exist_ok=True)
(out / 'activity.svg').write_text(svg, encoding='utf-8')
print(list(zip(months, values)))
