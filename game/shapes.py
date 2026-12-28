"""Shapes that the attacks are drawn with."""
import math
import random

from pixels import INK, Canvas

WIDTH, HEIGHT = 250, 144


def picture(rows, power, x=0, y=0):
    c = Canvas(WIDTH, HEIGHT)
    c.sprite(rows, x, y, dict(zip("wmd", power)) | {"k": INK})
    return c.svg()


def polygon(c, points, color):
    """Fills a shape row by row."""
    for y in range(max(0, math.floor(min(p[1] for p in points))), min(c.h, math.ceil(max(p[1] for p in points)) + 1)):
        cross = []
        for (x0, y0), (x1, y1) in zip(points, points[1:] + points[:1]):
            if (y0 <= y + .5) != (y1 <= y + .5):
                cross.append(x0 + (y + .5 - y0) * (x1 - x0) / (y1 - y0))
        cross.sort()
        for left, right in zip(cross[::2], cross[1::2]):
            c.rect(round(left), y, max(1, round(right) - round(left)), 1, color(y) if callable(color) else color)


def disc(c, cx, cy, radius, color):
    for dy in range(-radius, radius + 1):
        half = round(math.sqrt(radius * (radius + .8) - dy * dy))  # a little wider, so the poles are not single dots
        c.rect(cx - half, cy + dy, 2 * half + 1, 1, color)


def stroke(c, points, thick, color, end=None):
    """A line through the points; it thins out towards `end`."""
    total = sum(math.dist(a, b) for a, b in zip(points, points[1:])) or 1
    done = 0
    for a, b in zip(points, points[1:]):
        length = math.dist(a, b)
        for i in range(math.ceil(length * 1.5) + 1):
            share = i / math.ceil(length * 1.5) if length else 0
            size = max(1, round(thick + ((thick if end is None else end) - thick) * (done + length * share) / total))
            c.rect(round(a[0] + (b[0] - a[0]) * share - size / 2), round(a[1] + (b[1] - a[1]) * share - size / 2), size, size, color)
        done += length


def crescent(c, cx, cy, half, bulge, power, trail):
    """A blade of light travelling to the left."""
    for dy in range(-half, half + 1):
        curve = math.sqrt(max(0, 1 - (dy / half) ** 2))
        left, thick = round(cx - bulge * curve), max(1, round(bulge * .62 * curve))
        for i in range(thick + trail):
            if i < thick:
                color = "#FFFFFF" if i < max(1, thick // 3) else power[0] if i < thick * .6 else power[1]
            elif (i + dy) % 2 == 0 and i - thick < trail * curve and (dy * 7 + i * 3) % 5 < 3:
                color = power[2]
            else:
                continue
            c.dot(left + i, cy + dy, color)


def cut(x0, y0, x1, y1, width, power):
    """A slash: a long thin diamond with a bright core."""
    c, length = Canvas(WIDTH, HEIGHT), math.hypot(x1 - x0, y1 - y0)
    nx, ny, mx, my = (y0 - y1) / length, (x1 - x0) / length, (x0 + x1) / 2, (y0 + y1) / 2
    for size, color in ((width + 1.5, power[1]), (width * .6, "#FFFFFF")):
        polygon(c, [(x0, y0), (mx + nx * size, my + ny * size), (x1, y1), (mx - nx * size, my - ny * size)], color)
    return c.svg()


def burst(cx, cy, radius, colors, seed):
    c, rng = Canvas(WIDTH, HEIGHT), random.Random(seed)
    for i in range(14):
        angle = i * math.tau / 14 + rng.random() * .3
        for reach in (radius, radius * .6):
            c.rect(round(cx + math.cos(angle) * reach), round(cy + math.sin(angle) * reach * .8), 2 if reach == radius < 8 else 1, 1 if radius > 8 else 2, colors[i % len(colors)])
    return c.svg()
