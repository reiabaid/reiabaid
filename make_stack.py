"""Draw assets/stack.svg: tool tags in pixel lettering. Edit STACK, then run: python make_stack.py"""
import pathlib
import re

STACK = [
    ('languages', ['python', 'java', 'javascript', 'go']),
    ('ml / vision', ['opencv', 'yolo', 'rag']),
    ('web / data', ['fastapi', 'react', 'postgresql', 'mysql', 'mongodb']),
    ('tools', ['docker', 'cloudflare', 'git', 'github actions']),
]

# 5x7 pixel letters, rows separated by spaces
FONT = {k: v.split() for k, v in {
    'a': '.###. #...# #...# ##### #...# #...# #...#',
    'b': '####. #...# #...# ####. #...# #...# ####.',
    'c': '.#### #.... #.... #.... #.... #.... .####',
    'd': '####. #...# #...# #...# #...# #...# ####.',
    'e': '##### #.... #.... ####. #.... #.... #####',
    'f': '##### #.... #.... ####. #.... #.... #....',
    'g': '.#### #.... #.... #.### #...# #...# .###.',
    'h': '#...# #...# #...# ##### #...# #...# #...#',
    'i': '##### ..#.. ..#.. ..#.. ..#.. ..#.. #####',
    'j': '..### ...#. ...#. ...#. ...#. #..#. .##..',
    'k': '#...# #..#. #.#.. ##... #.#.. #..#. #...#',
    'l': '#.... #.... #.... #.... #.... #.... #####',
    'm': '#...# ##.## #.#.# #.#.# #...# #...# #...#',
    'n': '#...# ##..# #.#.# #..## #...# #...# #...#',
    'o': '.###. #...# #...# #...# #...# #...# .###.',
    'p': '####. #...# #...# ####. #.... #.... #....',
    'q': '.###. #...# #...# #...# #.#.# #..#. .##.#',
    'r': '####. #...# #...# ####. #.#.. #..#. #...#',
    's': '.#### #.... #.... .###. ....# ....# ####.',
    't': '##### ..#.. ..#.. ..#.. ..#.. ..#.. ..#..',
    'u': '#...# #...# #...# #...# #...# #...# .###.',
    'v': '#...# #...# #...# #...# #...# .#.#. ..#..',
    'w': '#...# #...# #...# #.#.# #.#.# ##.## #...#',
    'y': '#...# #...# .#.#. ..#.. ..#.. ..#.. ..#..',
    '+': '..... ..#.. ..#.. ##### ..#.. ..#.. .....',
    '/': '....# ....# ...#. ..#.. .#... #.... #....',
    ' ': '... ... ... ... ... ... ...',
}.items()}

PX, GAP, PAD, W = 2, 2, 12, 900
TAGS_X = 190


def width(text):
    return sum(len(FONT[c][0]) * PX + GAP for c in text) - GAP


def write(text, x, y, color):
    out = []
    for c in text:
        for row, line in enumerate(FONT[c]):
            for run in re.finditer('#+', line):
                out.append(f'<rect x="{x + run.start() * PX}" y="{y + row * PX}" width="{len(run.group()) * PX}" height="{PX}" fill="{color}"/>')
        x += len(FONT[c][0]) * PX + GAP
    return ''.join(out)


body, y, right = [], 20, 0
for label, tools in STACK:
    body.append(write(label, 28, y + 9, '#f4abb8'))
    x = TAGS_X
    for tool in tools:
        w = width(tool) + PAD * 2
        if x + w > W - 20:
            x, y = TAGS_X, y + 42
        # border with the corner pixels cut off
        body.append(f'<path d="M{x + 2},{y}h{w - 4}v2h2v28h-2v2h-{w - 4}v-2h-2v-28h2z" fill="#132236" stroke="#2f5672" stroke-width="1"/>')
        body.append(write(tool, x + PAD, y + 9, '#e6edf5'))
        x += w + 10
        right = max(right, x - 10)
    y += 46

names = ', '.join(t for _, tools in STACK for t in tools)
H = y + 6
W = right + 28  # crop to the longest row
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" shape-rendering="crispEdges" role="img" aria-label="{names}">'
       f'<rect width="{W}" height="{H}" rx="6" fill="#0b1420"/>{"".join(body)}</svg>')
out = pathlib.Path(__file__).parent / 'assets'
out.mkdir(exist_ok=True)
(out / 'stack.svg').write_text(svg, encoding='utf-8')
