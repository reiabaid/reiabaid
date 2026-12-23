import math
import pathlib
import random
import re
from html import escape

random.seed(7)
# edit this list, then run: python make_banner.py
PROJECTS = [
    ('cuda-vision-pipeline', 'fast image kernels, written by hand'),
    ('lora-check', 'did the fine-tune actually work?'),
    ('scope', 'spots risky npm packages'),
    ('lock-in', 'a planner with an ai partner'),
    ('falter', 'finding where vision models really fail'),
    ('temporal-engine', 'a reliable clock for ai agents'),
]

W, H = 900, 370
LOOP = 4 * len(PROJECTS)  # 4 seconds each
SLOT = 100 / len(PROJECTS)

# thin pixel letters for the name, 13 rows tall
FONT = {
    'R': ('######..', '#.....#.', '#......#', '#......#', '#......#', '#.....#.', '######..', '#...#...', '#....#..', '#....#..', '#.....#.', '#.....#.', '#......#'),
    'E': ('#######', '#......', '#......', '#......', '#......', '#......', '#####..', '#......', '#......', '#......', '#......', '#......', '#######'),
    'I': ('#####', '..#..', '..#..', '..#..', '..#..', '..#..', '..#..', '..#..', '..#..', '..#..', '..#..', '..#..', '#####'),
    'A': ('...##...', '..#..#..', '.#....#.', '.#....#.', '#......#', '#......#', '#......#', '########', '#......#', '#......#', '#......#', '#......#', '#......#'),
    'B': ('######..', '#.....#.', '#......#', '#......#', '#......#', '#.....#.', '######..', '#.....#.', '#......#', '#......#', '#......#', '#.....#.', '######..'),
    'D': ('#####...', '#....#..', '#.....#.', '#......#', '#......#', '#......#', '#......#', '#......#', '#......#', '#......#', '#.....#.', '#....#..', '#####...'),
    ' ': ('...',) * 13,
}


def name(text, px=5, top=60, gap=3):
    cols = sum(len(FONT[c][0]) + gap for c in text) - gap
    x = (W - cols * px) // 2
    out = []
    for c in text:
        for row, line in enumerate(FONT[c]):
            # one rect per run of pixels, so strokes are solid with no seams
            for run in re.finditer('#+', line):
                out.append(f'<rect x="{x + run.start() * px}" y="{top + row * px}" width="{len(run.group()) * px}" height="{px}" fill="#e6edf5"/>')
        x += (len(FONT[c][0]) + gap) * px
    return ''.join(out)


def stars(n, chars, size, color, seconds):
    rows = [*range(20, 30, 10), *range(140, 150, 10), *range(200, 220, 10), *range(310, 330, 10)]
    spots = [(random.randrange(W // 10) * 10, random.choice(rows), random.choice(chars), random.uniform(0, 4)) for _ in range(n)]
    # drawn twice, one width apart, so the drift loops without a seam; steps() makes it move pixel by pixel
    body = ''.join(f'<text class="tw" x="{x + dx}" y="{y}" style="animation-delay:-{d:.1f}s">{c}</text>'
                   for dx in (0, W) for x, y, c, d in spots)
    return f'<g font-size="{size}" fill="{color}" style="animation:drift {seconds}s steps({W // 6}) infinite">{body}</g>'


def hills(base, height, phase, chars, color, step=10):
    out = []
    for x in range(0, W, step):
        crest = base - height * (math.sin(x / 95 + phase) + .5 * math.sin(x / 37 + phase * 2))
        y = math.ceil(crest / step) * step
        for i, yy in enumerate(range(y, H + step, step)):
            out.append(f'<text x="{x + step / 2}" y="{yy}">{chars[min(i, len(chars) - 1)]}</text>')
    return f'<g font-size="12" fill="{color}">{"".join(out)}</g>'


MOON = ('  .##.', ' ###', '###', '###', ' ###', "  '##'")
moon = ''.join(f'<text x="838" y="{40 + i * 12}" xml:space="preserve" text-anchor="start">{escape(l)}</text>' for i, l in enumerate(MOON))

slides = ''.join(
    f'<g class="slide" style="animation-delay:{i * LOOP / len(PROJECTS) - 1.5}s{";opacity:1" if i == 0 else ""}">'
    f'<text x="450" y="268" font-size="20" font-weight="bold" fill="#f4abb8">&gt; {escape(title)}</text>'
    f'<text x="450" y="296" font-size="14" fill="#8497ad">{escape(line)}</text></g>'
    for i, (title, line) in enumerate(PROJECTS))

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" shape-rendering="crispEdges" role="img" aria-label="reia baid. i like to build things">
<style>
text{{font-family:'Courier New',Consolas,monospace;text-anchor:middle}}
.tw{{animation:twinkle 3s steps(3) infinite}}
.slide{{opacity:0;animation:slide {LOOP}s steps(4) infinite}}
.cur{{animation:blink 1s steps(1) infinite}}
@keyframes drift{{to{{transform:translateX(-{W}px)}}}}
@keyframes twinkle{{50%{{opacity:.15}}}}
@keyframes blink{{50%{{opacity:0}}}}
@keyframes slide{{0%{{opacity:0}}{SLOT * .12:.2f}%,{SLOT * .88:.2f}%{{opacity:1}}{SLOT:.2f}%,100%{{opacity:0}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
<rect width="{W}" height="{H}" fill="#0b1420"/>
{stars(70, '.·', 14, '#5d7088', 120)}
{stars(26, '+*', 14, '#b4c6d8', 80)}
{stars(8, '*+', 20, '#f4abb8', 50)}
<g font-size="13" font-weight="bold" fill="#f4abb8">{moon}</g>
{name('REIA BAID')}
<text x="450" y="176" font-size="18" font-weight="bold" fill="#d3dde8">i like to build things :)<tspan class="cur"> _</tspan></text>
<text x="450" y="232" font-size="12" fill="#5d7088">--------[ now showing ]--------</text>
{slides}
{hills(342, 12, 0.6, ":-.", '#1f3a52')}
{hills(358, 9, 2.4, "=+:.", '#2f5672')}
</svg>'''

out = pathlib.Path(__file__).parent / 'assets'
out.mkdir(exist_ok=True)
(out / 'banner.svg').write_text(svg, encoding='utf-8')
