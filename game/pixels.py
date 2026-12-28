"""Pixel drawing basics shared by every panel."""
import json
from pathlib import Path

GLYPHS = json.loads((Path(__file__).parent / "glyphs.json").read_text(encoding="utf-8"))
SCALE = 4
INK, NAVY, PANEL, LINE, TEXT, MUTED, GOLD = "#0E1030", "#181B4A", "#232766", "#F3EEDC", "#F3EEDC", "#C6CEF2", "#FFC94D"
SMALL_CAP = 6.6  # height of small capitals, in pixels
STYLE = """
.a,.b{animation:swap 1.1s step-end infinite}.b{animation-delay:-.55s}
.coin{animation-duration:.8s}.coin.b{animation-delay:-.4s}.sun{animation-duration:3s}.sun.b{animation-delay:-1.5s}
.fast{animation-duration:.5s}.fast.b{animation-delay:-.25s}.slow{animation-duration:2.4s}.slow.b{animation-delay:-1.2s}
@keyframes swap{0%{opacity:1}50%{opacity:0}}
.cloud{animation:drift 40s steps(24) infinite alternate}@keyframes drift{to{transform:translateX(-24px)}}
.bob{animation:bob 2.4s step-end infinite}@keyframes bob{50%{transform:translateY(1px)}}
.hop{animation:hop .9s step-end infinite}@keyframes hop{50%{transform:translateY(-2px)}}
.star{animation:star 9s linear infinite;opacity:0}@keyframes star{0%,86%{opacity:0;transform:translate(0,0)}87%{opacity:1}94%{opacity:1}96%,100%{opacity:0;transform:translate(-70px,35px)}}
@media (prefers-reduced-motion:reduce){.a,.b,.cloud,.bob,.hop,.star{animation:none}.b{opacity:0}}
"""


class Canvas:
    def __init__(self, width, height):
        self.w, self.h = width, height
        self.grid = [[None] * width for _ in range(height)]
        self.labels = []

    def dot(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.grid[y][x] = color

    def rect(self, x, y, w, h, color):
        for j in range(y, y + h):
            for i in range(x, x + w):
                self.dot(i, j, color)

    def sprite(self, rows, x, y, palette, scale=1):
        for j, row in enumerate(rows):
            for i, key in enumerate(row):
                if key in palette:
                    self.rect(x + i * scale, y + j * scale, scale, scale, palette[key])

    def text(self, value, x, y, color, font="small", anchor="start", scale=1, fit=None):
        """`y` is the baseline. `color` may be a function of the row, for gradients."""
        if font == "small":
            return self.label(value, x, y, color, anchor, fit)
        glyphs = GLYPHS[font]
        width = sum(glyphs[c][0] for c in value) * scale
        x -= {"start": 0, "middle": width // 2, "end": width}[anchor]
        for char in value:
            advance, rows = glyphs[char]
            for row, columns in rows:
                for column in columns:
                    for j in range(scale):
                        py = y + row * scale + j
                        self.rect(x + column * scale, py, scale, 1, color(py) if callable(color) else color)
            x += advance * scale
        return width

    def label(self, value, x, y, color, anchor, fit):
        """Small text is drawn as smooth outlines: single pixels are too coarse to read.

        Text wider than `fit` is shrunk to that width.
        """
        font, width = GLYPHS["small"], text_width(value)
        shrink = min(1, fit / width) if fit else 1
        unit, width = SMALL_CAP / font["cap"] * shrink, width * shrink
        x -= {"start": 0, "middle": width / 2, "end": width}[anchor]
        path = []
        for char in value:
            advance, contours = font["glyphs"][char]
            for points in contours:
                pairs = [f"{x + points[i] * unit:.2f} {y - points[i + 1] * unit:.2f}" for i in range(0, len(points), 2)]
                path.append("M" + "L".join(pairs) + "z")
            x += advance * unit
        self.labels.append(f'<path fill="{color}" shape-rendering="geometricPrecision" d="{"".join(path)}"/>')
        return width

    def paste(self, other, x, y):
        for j, row in enumerate(other.grid):
            for i, color in enumerate(row):
                if color:
                    self.dot(x + i, y + j, color)

    def svg(self):
        """Merges equal neighbours into rectangles, one path per colour."""
        paths, live = {}, {}
        for y in range(self.h + 1):
            runs = {}
            if y < self.h:
                x = 0
                while x < self.w:
                    color, start = self.grid[y][x], x
                    while x < self.w and self.grid[y][x] == color:
                        x += 1
                    if color:
                        runs[(start, x - start, color)] = y
            for key, top in list(live.items()):
                if key in runs:
                    runs[key] = top
                else:
                    x0, w, color = key
                    paths.setdefault(color, []).append(f"M{x0} {top}h{w}v{y - top}h-{w}z")
            live = runs
        return "".join(f'<path fill="{c}" d="{"".join(d)}"/>' for c, d in paths.items()) + "".join(self.labels)


def document(width, height, body, label, top=0, before=""):
    label = label.replace("&", "&amp;").replace('"', "&quot;")
    w, h = width * SCALE, height * SCALE + top
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{label}"><style>{STYLE}</style>{before}'
            f'<g transform="translate(0 {top}) scale({SCALE})" shape-rendering="crispEdges">{body}</g></svg>\n')


def text_width(value):
    font = GLYPHS["small"]
    return sum(font["glyphs"][char][0] for char in value) * SMALL_CAP / font["cap"]


def wrap(value, width):
    lines = [""]
    for word in value.split():
        joined = (lines[-1] + " " + word).strip()
        if text_width(joined) <= width:
            lines[-1] = joined
        else:
            lines.append(word)
    return lines


def window(c, x, y, w, h, title=None):
    c.rect(x + 1, y, w - 2, h, INK)
    c.rect(x, y + 1, w, h - 2, INK)
    c.rect(x + 2, y + 1, w - 4, h - 2, LINE)
    c.rect(x + 1, y + 2, w - 2, h - 4, LINE)
    c.rect(x + 2, y + 2, w - 4, h - 4, NAVY)
    c.rect(x + 3, y + 3, w - 6, h - 6, PANEL)
    if title:
        c.text(title, x + 8, y + 13, "#FFC94D")


def bar(c, x, y, w, share, color):
    c.rect(x, y, w, 4, INK)
    fill = max(1, round((w - 2) * min(1, share))) if share else 0
    c.rect(x + 1, y + 1, fill, 2, color)
