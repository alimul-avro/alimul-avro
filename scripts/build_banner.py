#!/usr/bin/env python3
"""Draw assets/banner.svg: a pixel-art side-scroller on a 256 x 84 grid.

Usage: pip install fonttools && python scripts/build_banner.py
The fonts in assets/fonts are turned into outlines, so the SVG needs no font files.
"""
import math
import pathlib
import random

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

S, W, H = 5, 256, 84          # size of one pixel, then the grid
FONTS = pathlib.Path(__file__).resolve().parent.parent / "assets" / "fonts"
GROUND = 66                   # top row of the platforms
random.seed(7)


class Layer:
    def __init__(self):
        self.px = {}

    def dot(self, x, y, c):
        self.px[int(x), int(y)] = c

    def box(self, x, y, w, h, c):
        for j in range(h):
            for i in range(w):
                self.dot(x + i, y + j, c)

    def art(self, x, y, rows, pal):
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch in pal:
                    self.dot(x + i, y + j, pal[ch])

    def svg(self):
        """One path per colour, with neighbouring pixels joined into runs."""
        runs = {}
        for (x, y), c in sorted(self.px.items(), key=lambda p: (p[0][1], p[0][0])):
            row = runs.setdefault(c, [])
            if row and row[-1][1] == y and row[-1][0] + row[-1][2] == x:
                row[-1][2] += 1
            else:
                row.append([x, y, 1])
        return "".join(
            f'<path fill="{c}" d="' + "".join(f"M{x} {y}h{n}v1h-{n}z" for x, y, n in r) + '"/>'
            for c, r in runs.items())


def text(font, s, x, y, size, fill, anchor="start", track=0):
    f = TTFont(font)
    cmap, gs, k = f.getBestCmap(), f.getGlyphSet(), size / f["head"].unitsPerEm
    width = sum(gs[cmap[ord(c)]].width * k + track for c in s) - track
    x -= {"start": 0, "middle": width / 2, "end": width}[anchor]
    pen = SVGPathPen(gs, ntos=lambda v: f"{v:.2f}".rstrip("0").rstrip("."))
    for c in s:
        g = gs[cmap[ord(c)]]
        g.draw(TransformPen(pen, (k, 0, 0, -k, x, y)))
        x += g.width * k + track
    return f'<path fill="{fill}" d="{pen.getCommands()}"/>'


def sky():
    l = Layer()
    bands = ["#14122b", "#1a1636", "#211a45", "#2b1e57", "#38236b", "#482a80", "#5a3293"]
    for y in range(H):
        p = y / 66 * (len(bands) - 1)
        for x in range(W):
            i = min(int(p), len(bands) - 1)
            # Ordered dither where two bands meet
            edge = p - i
            if i + 1 < len(bands) and (edge > .8 and (x + y) % 2 == 0 or edge > .6 and x % 4 == 0 and y % 2 == 0):
                i += 1
            l.dot(x, y, bands[i])
    cx, cy, r = 212, 25, 13
    for y in range(cy - r, cy + r + 1):
        for x in range(cx - r, cx + r + 1):
            d = math.hypot(x - cx, y - cy)
            if d <= r - .3:
                l.dot(x, y, "#ffe98a" if math.hypot(x - cx + 4, y - cy + 4) < r - 1 else "#f2c744")
    for x, y, w, h in [(205, 20, 4, 3), (215, 27, 5, 4), (210, 31, 2, 2), (217, 17, 2, 2)]:
        l.box(x, y, w, h, "#f2c744" if x < 214 else "#d9a92c")
    return l.svg()


def stars(seed, n):
    random.seed(seed)
    l = Layer()
    for _ in range(n):
        x, y = random.randrange(W), random.randrange(2, 46)
        if math.hypot(x - 212, y - 25) > 17 and not (x < 184 and 4 < y < 38):
            l.dot(x, y, random.choice(["#ffffff", "#cbb8ff", "#ffe98a"]))
    return l.svg()


def hills(base, amp, colour, top, waves):
    l = Layer()
    for x in range(W):
        h = base - sum(a * math.sin(2 * math.pi * k * x / W + p) for k, a, p in waves) * amp
        h = int(round(h))
        l.box(x, h, 1, H - h, colour)
        l.dot(x, h, top)
    return l.svg()


PLATFORMS = [(10, "WEBSITES"), (95, "APPS"), (180, "WINDOWS")]
PW = 66


def platforms(label_font):
    l, labels = Layer(), ""
    for x, name in PLATFORMS:
        l.box(x, GROUND, PW, 18, "#3b1a78")
        l.box(x, GROUND, PW, 2, "#ffd700")
        l.box(x, GROUND + 2, PW, 1, "#b8860b")
        for i in range(PW):
            if i % 7 in (0, 1, 4):
                l.dot(x + i, GROUND + 3, "#b8860b")
        l.box(x, GROUND, 1, 18, "#1d0c42")
        l.box(x + PW - 1, GROUND, 1, 18, "#1d0c42")
        for i in range(3, PW - 4, 12):
            l.box(x + i, GROUND + 16, 5, 1, "#522a9c")
        labels += text(label_font, name, x + PW / 2, GROUND + 12.5, 10, "#ffffff", "middle")
    return l.svg() + labels


def things():
    l = Layer()
    # 1. A browser window showing a globe
    x, y = 32, GROUND - 22
    l.box(x, y, 34, 22, "#ffffff"); l.box(x, y, 34, 5, "#7b2bcf")
    for i, c in enumerate(["#ff6b6b", "#ffd700", "#4ade80"]):
        l.box(x + 2 + i * 3, y + 2, 2, 1, c)
    l.box(x + 13, y + 1, 19, 3, "#e0d2ff")
    for j in range(-7, 8):
        for i in range(-7, 8):
            d = math.hypot(i, j)
            if d <= 7.2:
                land = (i + 2) ** 2 + (j + 2) ** 2 < 9 or (i - 3) ** 2 + (j - 3) ** 2 < 7
                l.dot(x + 11 + i, y + 13 + j, "#4ade80" if land else "#38bdf8")
    for j, w in enumerate([9, 11, 7, 10]):
        l.box(x + 21, y + 8 + j * 3, w, 1, "#8a7bb0")
    # 2. A tablet with a chart and a phone with a tick
    x, y = 110, GROUND - 24
    l.box(x, y, 24, 24, "#1d0c42"); l.box(x + 2, y + 2, 20, 19, "#ffffff")
    l.box(x + 2, y + 2, 20, 4, "#0ea5e9")
    for i, h in enumerate([4, 7, 5, 10]):
        l.box(x + 4 + i * 4, y + 19 - h, 3, h, ["#a78bfa", "#7b2bcf", "#a78bfa", "#ffd700"][i])
    l.box(x + 11, y + 22, 2, 1, "#8a7bb0")
    x = 138
    l.box(x, y + 6, 12, 18, "#1d0c42"); l.box(x + 1, y + 8, 10, 13, "#4ade80")
    for i, j in [(3, 14), (4, 15), (5, 16), (6, 15), (7, 14), (8, 13)]:
        l.box(x + i, y + j - 1, 1, 2, "#ffffff")
    l.box(x + 5, y + 22, 2, 1, "#8a7bb0")
    # 3. A monitor with a live graph, and a gamepad
    x, y = 188, GROUND - 24
    l.box(x, y, 30, 19, "#1d0c42"); l.box(x + 1, y + 1, 28, 17, "#0b1030")
    graph = [12, 12, 11, 12, 10, 8, 9, 12, 13, 11, 6, 4, 7, 12, 13, 12, 11, 12, 9, 7, 9, 12, 12, 11, 12, 12]
    for i, g in enumerate(graph):
        a, b = sorted((g, graph[max(i - 1, 0)]))
        l.box(x + 2 + i, y + a, 1, b - a + 1, "#4ade80")
    for i in range(4):
        l.box(x + 3 + i * 6, y + 15, 4, 1, ["#38bdf8", "#ffd700", "#ff6b6b", "#a78bfa"][i])
    l.box(x + 12, y + 19, 6, 3, "#8a7bb0"); l.box(x + 8, y + 22, 14, 2, "#8a7bb0")
    l.art(222, GROUND - 11, [
        "...ww.......ww...",
        ".wwwwwwwwwwwwwww.",
        "wwwwwwwwwwwwwwwww",
        "wwwdwwwwwwwwwrwww",
        "wwdddwwppwwwbwgww",
        "wwwdwwwwwwwwwywww",
        "wwwwwwwwwwwwwwwww",
        "wwwww.......wwwww",
        "wwww.........wwww",
        "www...........www",
        ".w.............w."],
        {"w": "#e0d2ff", "d": "#1d0c42", "p": "#7b2bcf", "r": "#ff6b6b", "b": "#38bdf8", "g": "#4ade80", "y": "#ffd700"})
    return l.svg()


HERO_PAL = {"k": "#1d0c42", "h": "#2a1408", "s": "#f0b98a", "r": "#ffd700", "o": "#b8860b", "b": "#38bdf8", "w": "#ffffff", "n": "#ffffff"}
HEAD = [
    "...kkkkkkk...",
    "..khhhhhhhk..",
    ".khhhhhhhhhk.",
    ".khhhsssssk..",
    ".kbbhswkswk..",
    ".kbbhssssssk.",
    "..khsssssk...",
    "...kkkkkk....",
    "..krrrrrrk...",
    ".krrrwwrrrk..",
    ".ksrrrrrrsk..",
    "..krooorrk..."]
STEP = [["..kbbkkbbk...", "..kbbkkbbk...", "..kwwkkwwk...", "..kkkkkkkk..."],
        [".kbbbkkbbbk..", "kbbbk..kbbbk.", "kwwk....kwwk.", "kkkk....kkkk."]]


def hero(frame):
    l = Layer()
    l.art(0, 0, HEAD + STEP[frame], HERO_PAL)
    return l.svg()


def coin():
    l = Layer()
    l.art(0, 0, [".ooo.", "oyyyo", "oywyo", "oywyo", "oywyo", "oyyyo", ".ooo."],
          {"o": "#b8860b", "y": "#ffd700", "w": "#fff6c2"})
    return l.svg()


def journey():
    """Walk across each platform, jump each gap, then come round again."""
    top, points, t = GROUND - 16, [], 0.0
    stops = [(-18, 8), (10, 64), (95, 149), (180, 234)]
    x = -18
    points.append((t, x, top - 4))
    for start, end in stops[1:]:
        gap = start - x
        for i in range(1, 9):                       # jump
            p = i / 8
            points.append((t + 1.0 * p, x + gap * p, top - 4 * 16 * p * (1 - p) * .95 + (0 if t else -4 * (1 - p))))
        t += 1.0
        t += (end - start) / 22                     # walk
        x = end
        points.append((t, x, top))
    for i in range(1, 9):
        p = i / 8
        points.append((t + p, x + 30 * p, top - 4 * 14 * p * (1 - p)))
    t += 1.0
    frames = "".join(f"{100 * a / t:.2f}%{{transform:translate({b:.1f}px,{c:.1f}px)}}" for a, b, c in points)
    return t, frames


def main():
    title, label = FONTS / "PixelifySans-Bold.ttf", FONTS / "Silkscreen-Regular.ttf"
    total, frames = journey()
    css = f"""
.tw{{animation:tw 3.2s steps(2) infinite}}.t2{{animation-delay:-1.6s}}
.far{{animation:pan 90s linear infinite}}.near{{animation:pan 45s linear infinite}}
.hero{{transform:translate(18px,{GROUND - 16}px);animation:go {total:.1f}s linear -3s infinite}}
.a{{animation:fa .36s step-end infinite}}.b{{opacity:0;animation:fb .36s step-end infinite}}
.bob{{animation:bob 1.6s ease-in-out infinite}}
@keyframes tw{{50%{{opacity:.25}}}}
@keyframes pan{{to{{transform:translateX(-{W}px)}}}}
@keyframes fa{{50%{{opacity:0}}}}@keyframes fb{{50%{{opacity:1}}}}
@keyframes bob{{50%{{transform:translateY(-2px)}}}}
@keyframes go{{{frames}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}"""
    far = hills(51, 1, "#3a2170", "#4b2c8c", [(2, 5, 0), (5, 2, 1)])
    near = hills(59, 1, "#26124f", "#3b1f74", [(3, 3, 2), (7, 1.5, 0)])
    coins = "".join(f'<g transform="translate({x} {y})"><g class="bob" style="animation-delay:-{d}s">{coin()}</g></g>'
                    for x, y, d in [(79, 48, 0), (87, 48, .4), (164, 48, .8), (172, 48, 1.2)])
    out = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W * S} {H * S}" role="img" aria-labelledby="t">
<title id="t">Alimul Avro. Websites, apps and Windows tools, drawn as three platforms in a pixel-art game</title>
<style>{css}</style>
<clipPath id="c"><rect width="{W}" height="{H}" rx="3"/></clipPath>
<g transform="scale({S})" clip-path="url(#c)" shape-rendering="crispEdges">
{sky()}
<g class="tw">{stars(3, 26)}</g><g class="tw t2">{stars(11, 26)}</g>
<g class="far">{far}<g transform="translate({W})">{far}</g></g>
<g class="near">{near}<g transform="translate({W})">{near}</g></g>
{platforms(label)}
{things()}
{coins}
<g shape-rendering="auto">
{text(title, "Alimul Avro", 11.2, 25.2, 27, "#1d0c42")}
{text(title, "Alimul Avro", 10, 24, 27, "#ffffff")}
{text(title, "I build websites, apps and Windows tools", 10.5, 34.5, 8.4, "#ffd700")}
</g>
<g class="hero"><g class="a">{hero(0)}</g><g class="b">{hero(1)}</g></g>
</g>
</svg>
"""
    path = pathlib.Path(__file__).resolve().parent.parent / "assets" / "banner.svg"
    path.write_text(out, encoding="utf-8", newline="\n")
    print(path, len(out), "bytes")


if __name__ == "__main__":
    main()
