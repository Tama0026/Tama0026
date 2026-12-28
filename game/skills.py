"""The three skills of every title. Each one does something to the whole picture, and each does it in its own way."""
import math
import random

from book import DRAGON, KNIGHT, ROCK, SKULL, STEPS
from pixels import INK, Canvas
from shapes import HEIGHT, WIDTH, burst, crescent, cut, disc, picture, polygon, stroke


class Skills:
    """Everything an attack needs. Each attack adds layers and returns when and where every slime is hit."""

    def __init__(self, time, power, look, x0, y0, ground, slimes, level, tier):
        self.tier, self.rocks, self.ring = tier, False, False
        self.time, self.power, self.look, self.x0, self.y0 = time, power, look, x0, y0
        self.ground, self.slimes, self.level = ground, sorted(slimes, reverse=True), level
        self.vanish = None
        self.jolts = []  # blows that shake the frame itself: (second, pixels)
        self.outside, self.length = [], 2.1  # layers above the panels, as (order, layer); seconds until the scene is calm again
        self.layers, self.away, self.shakes = [], [], []

    def add(self, body, *spans):
        self.layers.append(self.time.show(body, *spans))

    def boom(self, cx, cy, at, size, color="#FFFFFF"):
        """A blocky disc of light that swells and goes."""
        t = self.time
        self.layers.append(t.grow(f'<use href="#disc" fill="{self.power[1]}"/>', at, at + .35, cx, cy, .3, size, 7))
        self.layers.append(t.grow(f'<use href="#disc" fill="{color}"/>', at, at + .25, cx, cy, .2, size * .75, 5))
        self.shakes.append(at)

    def floor(self, x):
        """About where the ground is: a line from slime to slime, up to the hero."""
        known = sorted((sx + 4, sy + 8) for sx, sy in self.slimes) + [(self.x0, self.ground)]
        if x <= known[0][0]:
            return known[0][1]
        for (ax, ay), (bx, by) in zip(known, known[1:]):
            if x <= bx:
                return ay + (by - ay) * (x - ax) / (bx - ax)
        return self.ground

    def passing(self, at, seconds, start, end, reach=0):
        """When something that crosses the map at a steady speed touches every slime. `reach` is how far its front is ahead."""
        return [(at + seconds * max(0, start - reach - x - 6) / (start - end), x, y) for x, y in self.slimes]

    # ------------------------------------------------------------ the whole picture

    def everyone(self, at, gap=.05):
        return [(at + i * gap, x, y) for i, (x, y) in enumerate(self.slimes)]

    def outward(self, at, cx, speed=260):
        """Hits that spread from one spot along the ground."""
        return [(at + abs(x + 4 - cx) / speed, x, y) for x, y in self.slimes]

    def view(self, dark=.25, slimes=True):
        """A copy of the picture, to be cut, turned or swallowed."""
        return (f'<use href="#land"/><use href="#sign"/>{"".join(f"""<use href="#prey" x="{x}" y="{y}"/>""" for x, y in self.slimes if slimes)}<use href="#hero"/>'
                f'<rect width="{WIDTH}" height="{HEIGHT}" fill="#05051A" opacity="{dark}"/>')

    def screen(self, color, opacity, *spans, blend=""):
        layer = self.time.show(f'<rect x="-20" y="-20" width="{WIDTH + 40}" height="{HEIGHT + 40}" fill="{color}" fill-opacity="{opacity}"/>', *spans)
        self.layers.append(layer.replace('style="', f'style="mix-blend-mode:{blend};', 1) if blend else layer)

    def quake(self, start, end):
        while start < end:
            self.shakes.append(start)
            start += .26

    # ------------------------------------------------------------ what every title adds in its own colours

    def mood(self, start, end, count=18):
        """Light around the edges and the title's own drifting things: petals, leaves, embers, souls."""
        self.add(f'<rect width="{WIDTH}" height="{HEIGHT}" fill="url(#edge)"/>', (start, end))
        rng, up = random.Random(self.tier * 31 + int(start * 10)), self.tier in (0, 4, 5, 7)
        for n in range(count):
            t = start + rng.random() * max(.1, end - start - .8)
            x, y, drop, sway = rng.randint(4, 236), rng.randint(70, 150) if up else rng.randint(-14, 60), rng.randint(60, 100) * (-1 if up else 1), rng.choice((-1, 1)) * rng.randint(8, 20)
            big, turn = 1 + n % 3 * .5, 0 if self.tier in (3, 4) else rng.choice((-1, 1)) * 60
            self.layers.append(self.time.zoom('<use href="#mote"/>', [(t + 1.1 * k / 4, x + round(sway * math.sin(k * 1.6)), y + drop * k // 4, big, turn * k) for k in range(5)]))

    def shock(self, at, cx, cy, big=4.5, flat=1):
        """Two rings run outwards."""
        if not self.ring:
            c = Canvas(100, 100)
            for thick, color in ((5, self.power[2]), (3, self.power[1]), (1, "#FFFFFF")):
                stroke(c, [(50 + 42 * math.cos(a * math.tau / 48), 50 + 42 * math.sin(a * math.tau / 48)) for a in range(49)], thick, color)
            self.ring = True
            self.layers.append(f'<defs><g id="shock"><g transform="translate(-50 -50)">{c.svg()}</g></g></defs>')
        for late, size in ((0, big), (.1, big * .7)):
            self.layers.append(self.time.grow(f'<g transform="scale(1 {flat})"><use href="#shock"/></g>', at + late, at + late + .4, cx, cy, .15, size, 10))

    def quarry(self):
        """The pieces are drawn once and used many times."""
        if not self.rocks:
            self.rocks = True
            self.layers.append("<defs>" + "".join(f'<g id="rock{i}">{self.piece(random.Random(self.tier * 9 + i), size)}</g>' for i, size in enumerate((22, 16, 11, 8, 6))) + "</defs>")

    def scatter(self, at, cx, cy, count=14, far=230, near=1):
        """Debris that flies apart in every direction, some of it straight at the viewer. Nothing falls."""
        self.quarry()
        rng = random.Random(int(at * 100) + 5)
        for n in range(count):
            i, angle, reach, spin = (1, 3, 2, 4, 0, 3, 4, 2)[n % 8], n * 2.4 + rng.uniform(-.3, .3), far * rng.uniform(.75, 1.25), rng.choice((-1, 1)) * rng.randint(80, 320)
            grow, keys = rng.choice((.3, .8, 1.6, 2.6)) * near, []
            for k in range(8):
                late = k * .1
                out = .82 * (1 - math.exp(-late * 7)) + .3 * late
                keys.append((at + late, round(cx + math.cos(angle) * (8 + reach * out)), round(cy + math.sin(angle) * (6 + reach * .8 * out)), round(.6 + grow * out, 2), round(spin * out)))
            self.layers.append(self.time.zoom(f'<use href="#rock{i}"/>', keys))

    def rubble(self, at, cx, cy, count=10, push=80):
        """The title's own debris. It is thrown up and comes down heavily; feathers take their time."""
        rng = random.Random(int(at * 100))
        self.quarry()
        for n in range(count):
            i = (0, 2, 3, 1, 4, 3, 2, 4)[n % 8]
            t, angle, far = at + rng.random() * .05, rng.uniform(-math.pi * .95, -math.pi * .05), push * rng.uniform(.5, 1.2)
            spin, keys = rng.choice((-1, 1)) * (50 + i * 60), []
            sx, sy = cx + (n - count / 2) * 70 / count + 12 * math.cos(angle), cy + rng.randint(-10, 10) + 10 * math.sin(angle)  # not all from one spot
            for k in range(9):
                late = k * .1
                out = 1 - math.exp(-late * 8)
                keys.append((t + late, round(sx + math.cos(angle) * far * out), round(sy + math.sin(angle) * far * .8 * out + (240 if self.tier == 1 else 520) * max(0, late - .08) ** 2), 1, round(spin * (out * .5 + late))))
            self.layers.append(self.time.zoom(f'<use href="#rock{i}"/>', keys))

    def impact(self, at, cx, cy, hard=5, count=10, flat=1):
        """The moment something lands: rays, rings, rubble, and the whole frame jumps."""
        for n in range(2):
            c, rng = Canvas(WIDTH, HEIGHT), random.Random(n + int(at * 10))
            for k in range(18):
                angle, wide, near = (k + rng.random() * .7) * math.tau / 18, rng.uniform(.012, .04), rng.randint(24, 52) + n * 26
                polygon(c, [(cx + math.cos(angle) * near, cy + math.sin(angle) * near), (cx + math.cos(angle - wide) * 260, cy + math.sin(angle - wide) * 260), (cx + math.cos(angle + wide) * 260, cy + math.sin(angle + wide) * 260)], ("#FFFFFF", self.power[0], self.power[1])[k % 3])
            self.add(f'<g opacity="{(.85, .5)[n]}">{c.svg()}</g>', (at + n * .07, at + .07 + n * .07))
        self.shock(at, cx, cy, 3 + hard * .35, flat)
        self.rubble(at, cx, cy, count, 60 + hard * 8)
        self.jolts.append((at, hard))

    def piece(self, rng, size):
        """What flies when this title hits something: stone, crow feathers, bones, ice, shards of night, fire, broken swords."""
        if self.tier in (0, 7):
            return self.slab(rng, size)
        wide = size * 4 + 12
        c, m = Canvas(wide, wide), wide // 2
        light, dark, deep = self.power
        tones = ROCK[self.tier]
        if self.tier == 1:  # a feather
            spine = [(m - size * 1.5 + size * 3 * k / 12, m + size * .35 * math.sin(k / 12 * math.pi)) for k in range(13)]
            for grow, color in ((1.6, dark), (0, "#1A0B30")):
                top = [(x, y - (size * .42 * math.sin(k / 12 * math.pi) ** .7 + grow)) for k, (x, y) in enumerate(spine)]
                low = [(x, y + (size * .3 * math.sin(k / 12 * math.pi) ** .7 + grow)) for k, (x, y) in enumerate(spine)]
                polygon(c, top + low[::-1], color)
            for k in range(2, 11, 2):
                x, y = spine[k]
                stroke(c, [(x, y), (x + size * .22, y - size * .3)], 1, deep)
                stroke(c, [(x, y), (x + size * .22, y + size * .2)], 1, deep)
            stroke(c, [(spine[0][0] - size * .4, spine[0][1] - 1)] + spine, 1, light)
        elif self.tier == 2:  # a bone
            half, knob, thick = size * 1.05, max(2, round(size * .34)), max(2, round(size * .36))
            for grow, color, shift in ((2, INK, 0), (0, "#B9AE92", 0), (-1, "#F4EED8", -1)):
                stroke(c, [(m - half, m + shift), (m + half, m + shift)], thick + grow * 2, color)
                for side in (-1, 1):
                    for up in (-1, 1):
                        disc(c, round(m + side * half), round(m + up * knob * .75 + shift), max(1, knob + grow), color)
        elif self.tier == 3:  # a crystal
            long, half = size * 1.55, size * .48
            shape = [(m - long, m), (m - long * .5, m - half), (m + long * .55, m - half * .8), (m + long, m + half * .1), (m + long * .5, m + half), (m - long * .55, m + half * .8)]
            polygon(c, [(m + (x - m) * 1.1, m + (y - m) * 1.35) for x, y in shape], tones[4])
            polygon(c, shape, tones[2])
            polygon(c, [shape[0], shape[1], shape[2], (m + long * .45, m - half * .1), (m - long * .45, m)], tones[0])
            polygon(c, [(m - long * .45, m), (m + long * .45, m - half * .1), shape[2], shape[3]], tones[1])
            polygon(c, [shape[0], (m - long * .45, m), (m + long * .45, m), shape[4], shape[5]], tones[3])
        elif self.tier == 4:  # a shard of night, stars and all
            shape = [(m - size * 1.5, m + size * .2), (m - size * .1, m - size * .75), (m + size * 1.4, m - size * .3), (m + size * .5, m + size * .65)]
            polygon(c, shape, "#0C0722")
            polygon(c, [shape[0], shape[1], (m + size * .1, m)], "#241650")
            for _ in range(size // 2):
                c.dot(m + round(rng.uniform(-.6, .8) * size), m + round(rng.uniform(-.35, .3) * size), rng.choice(("#FFFFFF", light, dark)))
            for a, b in zip(shape, shape[1:] + shape[:1]):
                stroke(c, [a, b], 1, dark)
            stroke(c, shape[:3], 2 if size > 9 else 1, light)
        elif self.tier == 5:  # a ball of fire
            for share, color in ((1, deep), (.74, dark), (.48, "#FFD873"), (.26, "#FFFFFF")):
                disc(c, m, m, max(1, round(size * .85 * share)), color)
                polygon(c, [(m - size * .8 * share, m - size * .2), (m + size * .3 * share, m - size * (1.9 * share + .1)), (m + size * .8 * share, m)], color)
                polygon(c, [(m, m - size * .3), (m + size * 1.1 * share, m - size * (1.4 * share + .1)), (m + size * .8 * share, m + size * .2)], color)
        else:  # part of a sword
            half, long = max(1.5, size * .26), size * 1.6
            shape = [(m - long, m), (m - long * .7, m - half), (m + long * .4, m - half), (m + long * .55, m + half * .2), (m + long * .35, m + half), (m - long * .7, m + half)]
            polygon(c, [(m + (x - m) * 1.08, m + (y - m) * 1.7) for x, y in shape], INK)
            polygon(c, shape, "#FFE3C4")
            polygon(c, [shape[0], (m + long * .5, m), shape[3], shape[4], shape[5]], dark)
            if rng.random() < .6:
                c.rect(round(m + long * .36), round(m - half * 2.4), max(2, size // 5), round(half * 4.8), "#F5BC45")
                c.rect(round(m + long * .36), round(m - half * .6), round(size * .7), max(2, round(half * 1.2)), "#5A2230")
        return f'<g transform="translate({-m} {-m})">{c.svg()}</g>'

    def slab(self, rng, size):
        """A broken piece with a thick side, facets and one edge still glowing."""
        c, middle, deep = Canvas(size * 2 + 26, size * 2 + 26), size + 9, max(2, size // 4)
        light1, light2, dark1, dark2, side, rim = ROCK[self.tier]
        count = 7 if size > 12 else 5
        corners = [(middle + math.cos(a) * r, middle + math.sin(a) * r * .8) for a, r in ((k * math.tau / count + rng.uniform(-.25, .25), size * rng.uniform(.62, 1)) for k in range(count))]
        for step in range(deep, 0, -1):
            polygon(c, [(x + step * .7, y + step) for x, y in corners], side)
        for a, b in zip(corners, corners[1:] + corners[:1]):
            stroke(c, [(a[0] + deep * .7, a[1] + deep), (b[0] + deep * .7, b[1] + deep)], 1, self.power[2])
        ridge = middle + size * rng.uniform(-.2, .2), middle - size * rng.uniform(.05, .25)
        for a, b in zip(corners, corners[1:] + corners[:1]):
            light = -((a[0] + b[0]) / 2 - middle) - 1.4 * ((a[1] + b[1]) / 2 - middle)  # lit from the upper left
            polygon(c, [ridge, a, b], light1 if light > size * .7 else light2 if light > 0 else dark1 if light > -size * .7 else dark2)
        for a, b in zip(corners, corners[1:] + corners[:1]):
            stroke(c, [a, b], 1, self.power[1])
        glow = corners[count // 2:count // 2 + 3]
        for thick, color in ((max(2, size // 8), self.power[1]), (max(1, size // 16), rim)):
            stroke(c, glow, thick, color)
        if size > 12:
            stroke(c, [ridge, ((ridge[0] + corners[0][0]) / 2 + 3, (ridge[1] + corners[0][1]) / 2 - 2), corners[0]], 1, side)
        return f'<g transform="translate({-middle} {-middle})">{c.svg()}</g>'

    # ------------------------------------------------------------ Nameless

    def wave(self, at):
        """One cut, and the picture slides apart."""
        c = Canvas(WIDTH, HEIGHT)
        crescent(c, 200, 72, 64, 44, self.power, 26)
        self.layers.append(self.time.move(f'<g transform="translate(40 0)">{c.svg()}</g>', at, at + .28, -330, 0, 9))
        left, right = (-20, 112), (270, 34)
        for n, width in enumerate((6, 3, 1)):
            self.add(cut(*left, *right, width, self.power), (at + .2 + n * .07, at + .27 + n * .07))
        self.screen("#07060F", 1, (at + .41, at + 1.3))
        for name, edge, side in (("above", -40, 1), ("below", 190, -1)):
            half = (f'<clipPath id="{name}"><path d="M{left[0]} {left[1]}L{right[0]} {right[1]}V{edge}H{left[0]}z"/></clipPath><g clip-path="url(#{name})">{self.view()}</g>'
                    f'<path d="M{left[0]} {left[1]}L{right[0]} {right[1]}" stroke="#FFFFFF" stroke-width="2"/>')
            dx, dy = 25 * side, -13 * side
            self.layers.append(self.time.path(half, [(at + .41, 0, 0), (at + .5, dx * .8, dy * .8), (at + 1.15, dx, dy), (at + 1.24, 0, 0)], .06))
        self.screen("#FFFFFF", .8, (at + 1.26, at + 1.32))
        self.shakes += [at + .2, at + 1.26]
        self.mood(at, at + 1.6)
        self.rubble(at + .41, 70, 90, 6)
        self.rubble(at + .43, 180, 60, 6)
        self.impact(at + 1.26, 125, 74, 5, 8)
        return self.everyone(at + 1.28)

    def boulder(self, at):
        """A rock as tall as the picture."""
        c, seconds, start, end = Canvas(130, 130), 1.75, 330, -90
        for radius, dx, dy, color in ((58, 0, 0, INK), (55, 0, 0, "#4A4460"), (50, -3, -3, self.power[2]), (42, -8, -8, "#A39CB4"), (26, -16, -17, self.power[1])):
            disc(c, 64 + dx, 64 + dy, radius, color)
        for crack in ([(12, 60), (34, 70), (44, 96), (70, 108), (78, 118)], [(84, 12), (76, 38), (100, 58), (112, 84)], [(34, 70), (62, 62), (76, 38)], [(62, 62), (78, 84), (100, 92)]):
            stroke(c, crack, 4, "#332E48", 2)
        for x, y, size in ((40, 34, 6), (90, 72, 7), (54, 88, 5), (28, 52, 4), (72, 24, 4)):
            disc(c, x, y, size, "#5F5878")
            disc(c, x + 1, y + 1, size - 2, "#4A4460")
        rolling = self.time.turn(c.svg(), at, at + seconds, 0, -430, 64, 64, 44)
        keys = [(at + seconds * i / 24, start + (end - start) * i / 24 - 64, self.ground - 48 - 64 - 16 * abs(math.sin(i * math.pi / 6))) for i in range(25)]
        for i in range(2, 24, 2):  # dust behind it
            t, x = at + seconds * i / 24 + .1, round(start + (end - start) * i / 24)
            puff = Canvas(WIDTH, HEIGHT)
            for dx, dy, size, color in ((0, 0, 13, "#8C6A5A"), (15, 4, 10, "#8C6A5A"), (0, -2, 10, "#C9A98C"), (15, 3, 7, "#C9A98C"), (-3, -5, 5, "#E8D2B0")):
                disc(puff, x + 20 + dx, round(self.floor(x)) - 6 + dy, size, color)
            self.layers.append(self.time.move(puff.svg(), t, t + .45, 14, -16, 8))
        self.layers.append(self.time.path(rolling, keys))
        self.quake(at + .1, at + seconds - .2)
        self.mood(at, at + seconds + .3)
        for t, x, y in self.passing(at, seconds, start, end, 40):
            self.shock(t, x + 4, y + 6, 2.4, .4)
            self.rubble(t, x + 4, y + 4, 7, 75)
            self.jolts.append((t, 5))
        return self.passing(at, seconds, start, end, 40)

    def bomb(self, at):
        """One small bomb, one very large cloud."""
        c, cx, foot = Canvas(30, 30), 112, 122
        disc(c, 12, 17, 10, "#F3EEDC")
        disc(c, 12, 17, 9, "#262238")
        c.rect(7, 12, 5, 3, "#FFFFFF")
        c.rect(7, 15, 2, 3, "#8F88A8")
        stroke(c, [(15, 8), (18, 4), (22, 4)], 2, "#D9A441")
        c.rect(21, 1, 5, 5, "#FFC94D")
        c.rect(22, 2, 3, 3, "#FFFFFF")
        sx, sy = self.x0, self.y0 + 4
        self.layers.append(self.time.fly(f'<g transform="translate({sx} {sy})">{c.svg()}</g>', at, at + .62, (-40, -40), (cx - sx - 12, foot - sy - 22), lift=.28))
        hit = at + .62
        self.screen("#FFFFFF", 1, (hit, hit + .1))
        self.screen("#1A0A14", .75, (hit + .1, hit + 1.35))
        for n, size in enumerate((.35, .6, .8, .92, 1, 1.05, 1.08)):
            c, top = Canvas(WIDTH, HEIGHT), foot - 74 * size
            for shrink, color in ((0, "#7A2A22"), (4, "#E8502C"), (9, "#FFB03C"), (14, "#FFF1B8")):
                for dx, dy, r in ((-44, 6, 19), (44, 6, 19), (-24, -8, 25), (24, -8, 25), (0, -13, 29), (0, 8, 24)):
                    if r * size > shrink:
                        disc(c, round(cx + dx * size), round(top + dy * size + shrink * .7), round(r * size - shrink * .9), color)
                wide = 17 * size - shrink
                if wide > 1:
                    polygon(c, [(cx - wide * .75, top + 14 * size), (cx + wide * .75, top + 14 * size), (cx + wide, foot - 10), (cx + wide * 2, foot + 4), (cx - wide * 2, foot + 4), (cx - wide, foot - 10)], color)
                for dx in range(-72, 73, 18):
                    if abs(dx) < 80 * size and 11 - abs(dx) / 14 > shrink * .7:
                        disc(c, round(cx + dx * size), foot, round(11 - abs(dx) / 14 - shrink * .6), color)
            for dx in range(-62, 63):  # the ring around the stem
                if abs(dx) > 12:
                    dy = round(9 * math.sqrt(1 - (dx / 62.5) ** 2))
                    c.rect(round(cx + dx * size), round(top + 34 * size + dy * size), 1, 3, "#FFE59A" if dx % 3 else "#FFB03C")
            self.add(c.svg(), (hit + .1 + n * .1, hit + .2 + n * .1 + (.55 if n == 6 else 0)))
        self.quake(hit, hit + 1)
        self.mood(hit + .1, hit + 1.7, 24)
        self.impact(hit + .1, cx, foot - 10, 8, 16)
        self.shock(hit + .4, cx, foot, 6, .25)
        return self.outward(hit + .15, cx)

    # ------------------------------------------------------------ Shadowborn

    def dash(self, at):
        """The world turns into its own negative; the cuts only land when it turns back."""
        end, spots = at + 1.25, [(x + 4, y + 4) for x, y in self.slimes]
        self.screen("#F4E6FF", 1, (at, end), blend="difference")
        self.away.append((at, end + .1))
        line = [(self.x0 + 14, self.y0 + 18)]
        for (x, y), corner in zip(spots, ((150, 14), (64, 20), (8, 60))):
            line += [(x, y), corner]
        line += [(125, 134), (238, 40)]
        for n, (a, b) in enumerate(zip(line, line[1:])):
            t = at + .06 + n * .13
            self.add(cut(*a, *b, 1.6, self.power), (t, end))
            self.add(f'<use href="#hero" x="{round(b[0]) - self.x0 - 16}" y="{round(b[1]) - self.y0 - 22}"/>', (t, t + .13))
        for n, width in enumerate((5, 3)):
            self.add("".join(cut(*a, *b, width, self.power) for a, b in zip(line, line[1:])), (end + n * .08, end + .08 + n * .08))
        self.shakes.append(end)
        self.mood(at, end + .9)
        self.impact(end, 125, 74, 6, 10)
        return self.everyone(end + .02, .03)

    def rain(self, at):
        """Time stops and the colours drain; a sky full of daggers waits, then drops."""
        rng, fall = random.Random(7), at + 1.05
        self.screen("#808080", 1, (at, fall), blend="saturation")
        self.screen("#0B0618", .35, (at, fall))
        spots = [(x + 1, 40 - 9 * i) for i, (x, _) in enumerate(self.slimes)] + [(8 + (n % 12) * 17 + rng.randint(-4, 4), 10 + n // 12 * 22 + rng.randint(-5, 5)) for n in range(48)]
        rng.shuffle(spots)
        for n, (x, y) in enumerate(spots):
            born, land = at + .02 + (n / len(spots)) ** .7 * .75, self.floor(x) - 15
            late = rng.random() * .05
            self.layers.append(self.time.path('<use href="#knife" transform="scale(2)"/>', [(born, x, y - 7), (born + .06, x, y), (fall + late, x, y), (fall + .13 + late, x, land)], .55 + late * 3))
        self.shakes += [fall + .12, fall + .4]
        self.mood(fall - .9, fall + .9)
        for n, (x, y) in enumerate(self.slimes):
            self.shock(fall + .13 + n * .03, x + 4, y + 6, 2.2, .4)
            self.rubble(fall + .13 + n * .03, x + 4, y + 4, 5, 60)
        self.jolts.append((fall + .13, 6))
        return self.everyone(fall + .13, .02)

    def hands(self, at):
        """Two hands as big as the valley close over it."""
        c, clap = Canvas(150, 140), at + 1
        for size, color in ((5, self.power[2]), (3, self.power[1]), (0, "#3B1D68")):
            stroke(c, [(-10, 78), (34, 74)], 58 + size, color)
            disc(c, 42, 74, 33 + size // 2, color)
            for (x, y), knee, tip in (((40, 50), (62, 20), (96, 16)), ((58, 56), (92, 36), (126, 48)), ((64, 70), (102, 60), (136, 72)), ((62, 84), (98, 84), (130, 95)), ((52, 98), (82, 106), (110, 118))):
                stroke(c, [(x, y), knee, tip], 17 + size, color, 7 + size)
        for x, y in ((96, 16), (126, 48), (136, 72), (130, 95), (110, 118)):
            polygon(c, [(x - 4, y - 4), (x + 12, y + 3), (x - 3, y + 5)], "#FFFFFF")
        for points in ([(30, 60), (44, 72), (40, 90)], [(48, 56), (56, 72), (52, 92)], [(70, 40), (76, 44)], [(80, 62), (82, 68)], [(78, 84), (80, 90)]):
            stroke(c, points, 2, "#1E0C3C")
        self.screen("#0A0416", .55, (at, clap + .5))
        palm = c.svg()
        for mirror in ("", "translate(250 0) scale(-1 1)"):
            keys = [(at, -150, 0), (at + .5, -62, 0), (at + .62, -70, 0), (clap - .1, -78, 0), (clap, -8, 0), (clap + .3, -8, 0), (clap + .55, -150, 10)]
            self.layers.append(f'<g transform="{mirror or "translate(0 0)"}">{self.time.path(palm, keys)}</g>')
        self.screen(self.power[0], .85, (clap, clap + .06))
        for n in range(3):
            self.add(burst(125, 74, 30 + n * 26, self.power, n), (clap + n * .07, clap + .07 + n * .07))
        self.quake(clap, clap + .5)
        self.mood(at, clap + 1)
        self.impact(clap + .02, 125, 74, 8, 14)
        return self.everyone(clap + .03, .03)

    # ------------------------------------------------------------ Night Hunter

    def claws(self, at):
        """Three rips go right through the picture. Something looks back."""
        rng, gashes = random.Random(9), []
        for n in range(3):
            top = 104 + n * 48
            gashes.append([(top - 82 * i / 12 + (rng.randint(-4, 4) if 0 < i < 12 else 0), -8 + 160 * i / 12) for i in range(13)])
        for n, gash in enumerate(gashes):
            t = at + n * .07
            for start, end, wide in ((0, .07, 2), (.07, .14, 9), (.14, .24, 15), (.24, 1.12, 13), (1.12, 1.2, 7), (1.2, 1.27, 2)):
                c = Canvas(WIDTH, HEIGHT)
                for extra, color in ((4, self.power[2]), (2, self.power[1]), (.8, "#FFFFFF"), (0, "#02100A")):
                    sides = [[(x + side * (wide * math.sin(math.pi * i / 12) + extra) * (1 + .22 * (-1) ** i), y) for i, (x, y) in enumerate(gash)] for side in (-1, 1)]
                    polygon(c, sides[0] + sides[1][::-1], color)
                self.add(c.svg(), (t + start, t + end))
            for k, i in enumerate((4, 6, 9)):
                eye, (x, y) = Canvas(WIDTH, HEIGHT), gash[i]
                for side in (-1, 1):
                    polygon(eye, [(x + side * 8, y - 3), (x + side * 2, y + 1), (x + side * 3, y + 3), (x + side * 7, y + 1)], "#FFE59A" if k % 2 else self.power[1])
                self.add(eye.svg(), (t + .3 + k * .12, t + .62 + k * .1), (t + .68 + k * .1, t + 1.1))
        self.shakes += [at + .1, at + .36]
        self.mood(at, at + 1.6)
        self.impact(at + .15, 116, 72, 5, 6)
        for n in range(3):
            self.rubble(at + .24 + n * .08, 64 + n * 48, 78, 5, 60)
        return self.everyone(at + .2, .1)

    def arrow(self, at):
        """Everything goes dark but the scope. It marks every slime; one arrow finds them all."""
        c, hole, shot = Canvas(100, 100), 25, at + .3 + len(self.slimes) * .28
        for y in range(100):
            for x in range(100):
                if math.hypot(x - 49.5, y - 49.5) > hole:
                    c.dot(x, y, "#010D08")
        mask = c.svg() + '<path fill="#010D08" d="M-300-300h700v300h-700zM-300 100h700v300h-700zM-300 0h300v100h-300zM100 0h300v100h-300z"/>'
        rim = Canvas(100, 100)
        for reach, thick, color in ((hole + 1, 3, self.power[1]), (hole - 5, 1, self.power[2])):
            stroke(rim, [(50 + reach * math.cos(a * math.tau / 48), 50 + reach * math.sin(a * math.tau / 48)) for a in range(49)], thick, color)
        for x, y, w, h in ((49, 14, 2, 24), (49, 62, 2, 24), (14, 49, 24, 2), (62, 49, 24, 2)):
            rim.rect(x, y, w, h, self.power[0])
        rim.rect(49, 49, 2, 2, "#FF5A4A")
        keys = [(at - .15, 150, 10)]
        for i, (x, y) in enumerate(self.slimes):
            keys += [(at + .12 + i * .28, x - 46, y - 46), (at + .28 + i * .28, x - 46, y - 46)]
            mark = Canvas(WIDTH, HEIGHT)
            for sx in (-1, 1):
                for sy in (-1, 1):
                    mark.rect(x + 4 + sx * 11 - (sx > 0) * 5, y + 4 + sy * 11, 6, 2, "#FF5A4A")
                    mark.rect(x + 4 + sx * 11, y + 4 + sy * 11 - (sy > 0) * 5, 2, 6, "#FF5A4A")
            self.marks = getattr(self, "marks", []) + [(mark.svg(), at + .16 + i * .28)]
        keys.append((shot, *keys[-1][1:]))
        self.layers.append(self.time.path(f'<g opacity=".93">{mask}</g>{rim.svg()}', keys))
        for body, t in self.marks:
            self.add(body, (t, shot + .1))
        line = [(self.x0 + 6, self.y0 + 18)] + [(x + 4, y + 4) for x, y in self.slimes] + [(-20, 40)]
        for n, wide in enumerate((13, 8, 4, 2)):
            c = Canvas(WIDTH, HEIGHT)
            for thick, color in ((wide, self.power[2]), (wide * .7, self.power[1]), (wide * .35, "#FFFFFF")):
                stroke(c, line, max(1, thick), color)
            self.add(c.svg(), (shot + n * .09, shot + .09 + n * .09))
        for x, y in self.slimes:
            self.boom(x + 4, y + 4, shot + .05, 2.6)
        self.screen(self.power[0], .6, (shot, shot + .05))
        self.mood(shot - .1, shot + 1.1)
        self.jolts.append((shot, 6))
        for x, y in self.slimes:
            self.shock(shot + .06, x + 4, y + 4, 2.6)
            self.rubble(shot + .06, x + 4, y + 4, 5, 60)
        return self.everyone(shot + .05, .04)

    def trap(self, at):
        """An iron mouth bites the whole screen."""
        bite, half = at + .85, HEIGHT // 2
        for side in (1, -1):
            c = Canvas(270, 130)
            c.rect(0, 0, 270, 78, "#0E1A1C")
            c.rect(0, 62, 270, 20, INK)
            c.rect(0, 64, 270, 16, "#6B7F86")
            c.rect(0, 64, 270, 3, "#C9D8DA")
            c.rect(0, 77, 270, 3, "#3A4A50")
            for x in range(8, 270, 27):
                disc(c, x, 72, 4, INK)
                disc(c, x, 72, 3, self.power[1])
                c.rect(x - 1, 70, 2, 2, "#FFFFFF")
            for n in range(-1, 11):
                x, tall = n * 27 + (13 if side < 0 else 0), 40 + (n * 7) % 3 * 3
                polygon(c, [(x - 1, 80), (x + 28, 80), (x + 13.5, 80 + tall)], INK)
                polygon(c, [(x + 1, 80), (x + 26, 80), (x + 13.5, 78 + tall)], "#8FA3A8")
                polygon(c, [(x + 1, 80), (x + 14, 80), (x + 13.5, 78 + tall)], "#F1FAF6")
            place = f"translate(-10 {half - 98})" if side > 0 else f"translate(-10 {half + 98}) scale(1 -1)"
            keys = [(at - .2, 0, -110 * side), (at + .3, 0, -66 * side), (at + .5, 0, -72 * side), (bite - .08, 0, -80 * side), (bite, 0, 0), (bite + .4, 0, 0), (bite + .62, 0, -115 * side)]
            self.layers.append(self.time.path(f'<g transform="{place}">{c.svg()}</g>', keys))
        for n in range(3):
            self.add("".join(burst(x, half, 10 + n * 9, ("#FFFFFF", self.power[1], "#FFE59A"), x) for x in (20, 75, 130, 185, 235)), (bite + n * .06, bite + .06 + n * .06))
        self.quake(bite, bite + .3)
        self.mood(bite + .2, bite + 1.4)
        self.impact(bite, 125, half, 9, 16)
        return self.everyone(bite + .05, .03)

    # ------------------------------------------------------------ Moonblade

    def boomerang(self, at):
        """Two crescents draw an endless knot, which then blooms."""
        seconds, spot = 1.25, lambda turn: (118 + 98 * math.sin(turn), 76 + 50 * math.sin(2 * turn))
        end, blade = at + seconds, Canvas(64, 64)
        for y in range(64):
            for x in range(64):
                outer, inner = math.hypot(x - 32, y - 32), math.hypot(x - 41, y - 32)
                if outer <= 25 and inner > 20:
                    blade.dot(x, y, "#FFFFFF" if outer > 21 else self.power[1] if inner > 22 else self.power[2])
        self.screen("#050B22", .5, (at, end + .35))
        steps = 14
        for n in range(steps):
            c = Canvas(WIDTH, HEIGHT)
            for thick, color in ((6, self.power[2]), (4, self.power[1]), (1, "#FFFFFF")):
                for shift in (0, math.pi):
                    stroke(c, [spot(shift + (n + k / 5) * math.pi / steps) for k in range(6)], thick, color)
            self.add(c.svg(), (at + seconds * (n + 1) / steps, end + .05))
        for shift in (0, math.pi):
            spinning = self.time.turn(blade.svg(), at, end, 0, -1440, 32, 32, 50)
            self.layers.append(self.time.path(spinning, [(at + seconds * i / 20, spot(shift + i * math.pi / 20)[0] - 32, spot(shift + i * math.pi / 20)[1] - 32) for i in range(21)]))
        for n, wide in enumerate((14, 22, 12, 4)):
            c = Canvas(WIDTH, HEIGHT)
            for thick, color in ((wide, self.power[1]), (wide * .6, "#FFFFFF")):
                stroke(c, [spot(k * math.pi / 40) for k in range(81)], max(1, thick), color)
            self.add(c.svg(), (end + .05 + n * .07, end + .12 + n * .07))
        self.shakes.append(end + .05)
        self.mood(at, end + .9)
        self.impact(end + .05, 118, 76, 6, 10)
        return self.everyone(end + .08, .04)

    def pillar(self, at):
        """Winter takes the valley: frost on the glass, spires of ice from end to end."""
        rng, end, hits = random.Random(11), at + 1.55, []
        self.screen("#9FDCFF", .22, (at - .2, end))
        for n, (start, stop, size) in enumerate(((-.3, 0, .4), (0, .25, .7), (.25, 1.55, 1))):  # frost creeps in from the edges
            c, frost = Canvas(WIDTH, HEIGHT), random.Random(3)
            for k in range(46):
                along, deep, lean = frost.random(), frost.randint(12, 34) * size, frost.randint(-12, 12)
                if k % 3 == 0:
                    x = along * WIDTH; shape = [(x - 6, -1), (x + 6, -1), (x + lean, deep)]
                elif k % 3 == 1:
                    y = along * HEIGHT; shape = [(-1, y - 6), (-1, y + 6), (deep, y + lean)]
                else:
                    y = along * HEIGHT; shape = [(WIDTH, y - 6), (WIDTH, y + 6), (WIDTH - deep, y + lean)]
                polygon(c, shape, ("#FFFFFF", "#D8F3FF", "#A9DFFA")[k % 4 % 3])
            self.add(f'<g opacity=".8">{c.svg()}</g>', (at + start, at + stop))
        for n in range(10):
            x, t = 206 - n * 22, at + .1 + n * .07
            foot, tall, lean = round(self.floor(x)) + 6, rng.randint(58, 98), rng.randint(-10, 6)
            c = Canvas(WIDTH, HEIGHT)
            for dx, share, wide in ((-10, .5, 8), (11, .6, 8), (0, 1, 13)):
                px, high = x + dx, tall * share
                tip = (px + lean * share, foot - high)
                polygon(c, [(px - wide - 1, foot), (px - wide * .8 - 1, foot - high * .55), (tip[0], tip[1] - 2), (px + wide * .8 + 1, foot - high * .5), (px + wide + 1, foot)], "#1D4A86")
                polygon(c, [(px - wide, foot), (px - wide * .8, foot - high * .55), tip, (px + wide * .8, foot - high * .5), (px + wide, foot)], self.power[1])
                polygon(c, [(px - wide, foot), (px - wide * .8, foot - high * .55), tip, (px - wide * .1, foot - high * .4), (px, foot)], "#D8F3FF")
                polygon(c, [(px - wide * .8, foot - high * .55), tip, (px - wide * .35, foot - high * .5)], "#FFFFFF")
            clip = f'<clipPath id="ice{n}"><rect x="{x - 40}" y="-20" width="80" height="{foot + 20}"/></clipPath>'
            self.layers.append(f'{clip}<g clip-path="url(#ice{n})">{self.time.path(c.svg(), [(t, 0, tall), (t + .1, 0, -5), (t + .15, 0, 0), (end + n * .02, 0, 0), (end + .22 + n * .02, 0, tall)])}</g>')
        for n in range(26):  # snow
            x, y, t = rng.randint(20, 270), rng.randint(-10, 60), at + rng.random() * .8
            self.layers.append(self.time.move(f'<rect x="{x}" y="{y}" width="{1 + n % 3}" height="{1 + n % 3}" fill="#FFFFFF"/>', t, t + .9, -60, 80, 20))
        self.quake(at + .1, at + .8)
        self.mood(at, end + .6)
        self.jolts += [(at + .15, 3), (at + .5, 4)]
        for n in range(4):
            self.rubble(end + n * .05, 196 - n * 52, 92, 5, 70)
        self.shock(end, 112, 100, 5, .5)
        return [(at + .16 + (206 - x) / 22 * .07, x, y) for x, y in self.slimes]

    def shafts(self, at):
        """Five rays meet, and the moon answers with one."""
        cx, foot, fire = 112, 126, at + .8
        self.screen("#030818", .7, (at, fire + .75))
        for n, x in enumerate((-60, 40, 180, 270, 330)):
            top, ray = 118 + (n - 2) * 26, []
            self.layers.append(self.time.path(f'<path d="M0 -20V170" stroke="{self.power[1]}" stroke-width="5" opacity=".6"/><path d="M0 -20V170" stroke="#FFFFFF" stroke-width="1"/>',
                                              [(at + n * .04, x, 0), (at + .5, cx + (n - 2) * 17, 0), (at + .66, cx + (n - 2) * 17, 0), (fire, cx, 0)]))
        rune = Canvas(WIDTH, HEIGHT)
        for reach, thick, color in ((92, 3, self.power[1]), (84, 1, "#FFFFFF"), (52, 2, self.power[2])):
            stroke(rune, [(cx + reach * math.cos(a * math.tau / 60), foot + reach * .19 * math.sin(a * math.tau / 60)) for a in range(61)], thick, color)
        for a in range(8):
            angle = a * math.tau / 8
            stroke(rune, [(cx + r * math.cos(angle), foot + r * .19 * math.sin(angle)) for r in (52, 84)], 2, self.power[1])
        self.add(rune.svg(), (at + .25, fire + .7))
        for start, stop, half in ((0, .06, 8), (.06, .12, 30), (.12, .2, 52), (.2, .28, 46), (.28, .36, 52), (.36, .44, 46), (.44, .52, 50), (.52, .58, 32), (.58, .64, 14), (.64, .7, 3)):
            bars = "".join(f'<rect x="{cx - round(half * size)}" y="-10" width="{2 * round(half * size) + 1}" height="{foot + 10}" fill="{color}" opacity="{opacity}"/>'
                           for size, color, opacity in ((1.18, self.power[2], .5), (1, self.power[1], .85), (.78, "#D8F3FF", 1), (.55, "#FFFFFF", 1)))
            c = Canvas(WIDTH, HEIGHT)
            for reach, color in ((half * 1.5, self.power[1]), (half * 1.25, "#FFFFFF")):
                polygon(c, [(cx + reach * math.cos(a * math.tau / 40), foot + reach * .2 * math.sin(a * math.tau / 40)) for a in range(40)], color)
            self.add(bars + c.svg(), (fire + start, fire + stop))
        for n in range(4):  # rings race down the pillar
            c = Canvas(WIDTH, 40)
            for thick, color in ((4, self.power[1]), (2, "#FFFFFF")):
                stroke(c, [(cx + 66 * math.cos(a * math.tau / 40), 20 + 12 * math.sin(a * math.tau / 40)) for a in range(41)], thick, color)
            self.layers.append(self.time.move(f'<g transform="translate(0 -40)">{c.svg()}</g>', fire + .1 + n * .1, fire + .32 + n * .1, 0, foot + 20, 8))
        self.quake(fire, fire + .6)
        self.mood(at, fire + 1.3)
        self.impact(fire + .06, cx, foot - 8, 8, 14)
        self.shock(fire + .4, cx, foot, 6, .25)
        return self.outward(fire + .1, cx, 330)

    # ------------------------------------------------------------ Void Reaper

    def chains(self, at):
        """The world is chained and locked. When the lock turns, the souls come out."""
        snap, cx, cy = at + 1.15, 118, 74
        self.screen("#0A0618", .55, (at, snap + .3))
        lines = (((-14, 12), (264, 118)), ((-14, 130), (264, 24)), ((52, -14), (150, 158)), ((206, -14), (70, 158)), ((-14, 66), (264, 78)), ((120, -14), (112, 158)))
        for i, (a, b) in enumerate(lines):
            count, c = round(math.dist(a, b) / 11), Canvas(WIDTH, HEIGHT)
            angle = math.atan2(b[1] - a[1], b[0] - a[0])
            for n in range(count + 1):
                x, y = a[0] + (b[0] - a[0]) * n / count, a[1] + (b[1] - a[1]) * n / count
                ring = lambda along, across: [(x + along * math.cos(k * math.tau / 12) * math.cos(angle) - across * math.sin(k * math.tau / 12) * math.sin(angle),
                                               y + along * math.cos(k * math.tau / 12) * math.sin(angle) + across * math.sin(k * math.tau / 12) * math.cos(angle)) for k in range(13)]
                if n % 2:
                    tips = [(x - 8 * math.cos(angle), y - 8 * math.sin(angle)), (x + 8 * math.cos(angle), y + 8 * math.sin(angle))]
                    for thick, color in ((5, INK), (3, self.power[1]), (1, "#FFFFFF")):
                        stroke(c, tips, thick, color)
                else:
                    for thick, color in ((5, INK), (3, self.power[1] if i % 2 else self.power[0])):
                        stroke(c, ring(8, 4.5), thick, color)
            t, body = at + i * .08, c.svg()
            dx, dy = (a[0] - b[0]) * .9, (a[1] - b[1]) * .9
            self.layers.append(self.time.path(body, [(t, dx, dy), (t + .16, 0, 0), (snap - .12, 0, 0), (snap - .06, 1, -1), (snap, -1, 1), (snap + .4, (-1) ** i * 24, 170)]))
            self.shakes.append(t + .16)
        lock = Canvas(60, 70)
        for thick, color in ((13, INK), (9, "#A7A2C8"), (3, "#FFFFFF")):
            stroke(lock, [(16, 34), (16, 20), (20, 11), (29, 7), (38, 11), (42, 20), (42, 34)], thick, color)
        for x, y, w, h, color in ((5, 29, 49, 38, INK), (7, 31, 45, 34, self.power[2]), (7, 31, 45, 4, self.power[1]), (7, 31, 4, 34, self.power[1]), (48, 31, 4, 34, "#3A2A6E")):
            lock.rect(x, y, w, h, color)
        disc(lock, 29, 45, 6, INK)
        polygon(lock, [(27, 46), (32, 46), (35, 60), (24, 60)], INK)
        glow = Canvas(60, 70)
        disc(glow, 29, 45, 5, "#FFE59A")
        polygon(glow, [(28, 46), (31, 46), (34, 59), (25, 59)], "#FFE59A")
        place = lambda c: f'<g transform="translate({-29} {-40})">{c.svg()}</g>'
        self.layers.append(self.time.grow(place(lock), at + .5, at + .64, cx, cy, 3.2, 1, 5, hold=snap - at - .64))
        self.add(f'<g transform="translate({cx} {cy})">{place(glow)}</g>', (at + .85, at + .95), (at + 1, snap))
        self.shakes.append(at + .66)
        self.boom(cx, cy, snap, 8)
        wisp = Canvas(24, 24)
        for size, color in ((8, self.power[2]), (6, self.power[1]), (4, "#FFFFFF")):
            disc(wisp, 9, 9, size, color)
        for x in (6, 11):
            wisp.rect(x, 7, 2, 4, INK)
        for i, (x, y) in enumerate(self.slimes):
            self.layers.append(self.time.fly(f'<g transform="translate({x - 5} {y - 6})">{wisp.svg()}</g>', snap + .15, snap + 1.1 + i * .1, (0, -26), (self.x0 + 8 - x, self.y0 + 12 - y), lift=.35))
        self.mood(at, snap + 1.2, 24)
        self.jolts.append((at + .64, 5))
        self.impact(snap, cx, cy, 8, 18)
        return self.everyone(snap + .08, .05)

    def vortex(self, at):
        """A hole opens and the picture itself is pulled in, ring by ring."""
        cx, cy, end = 112, 72, at + 1.35
        void = Canvas(WIDTH, HEIGHT)
        void.rect(0, 0, WIDTH, HEIGHT, "#04030C")
        rng = random.Random(2)
        for _ in range(90):
            void.dot(rng.randrange(WIDTH), rng.randrange(HEIGHT), rng.choice(self.power))
        self.add(void.svg(), (at, end + .08))
        for n, (inner, outer) in enumerate(((104, 400), (68, 104), (34, 68), (0, 34))):
            circle = lambda r: f"M{cx - r} {cy}a{r} {r} 0 1 0 {2 * r} 0a{r} {r} 0 1 0 {-2 * r} 0z"
            piece = f'<clipPath id="ring{n}"><path clip-rule="evenodd" d="{circle(outer)}{circle(inner) if inner else ""}"/></clipPath><g clip-path="url(#ring{n})">{self.view(.1)}</g>'
            late = (3 - n) * .13
            self.add(piece, (at, at + .02 + late))
            pulled = self.time.tween(f'<g transform="translate({-cx} {-cy})">{piece}</g>', at + .02 + late, at + .85 + late, "scale(1) rotate(0deg)", f"scale(.04) rotate({-190 - n * 60}deg)", 22)
            self.layers.append(f'<g transform="translate({cx} {cy})">{pulled}</g>')
        for frame in range(2):
            c = Canvas(WIDTH, HEIGHT)
            for arm in range(4):
                for i in range(60):
                    angle, reach = arm * math.tau / 4 + i * .1 + frame * .4, 60 - i * .7
                    c.rect(round(cx + math.cos(angle) * reach), round(cy + math.sin(angle) * reach * .42), 2, 2, self.power[i % 3])
            for size, color in ((21, self.power[1]), (19, "#FFFFFF"), (17, "#000000")):
                disc(c, cx, cy, size, color)
            stroke(c, [(cx - 44, cy + 1), (cx, cy + 5), (cx + 44, cy + 1)], 3, self.power[0], 3)
            self.add(f'<g class="{"ab"[frame]} fast">{c.svg()}</g>', (at + .1, end))
        self.screen("#FFFFFF", 1, (end + .08, end + .14))
        self.boom(cx, cy, end + .12, 14)
        self.quake(at + .3, end + .5)
        self.vanish = at
        for n in range(18):  # shards spiral in
            t, angle, far = at + .1 + n * .045, n * 2.4, 175
            self.layers.append(self.time.zoom(f'<use href="#rock{n % 5}"/>', [(t + .55 * k / 7, round(cx + far * (1 - k / 7) ** 1.3 * math.cos(angle + k * .42)), round(cy + far * .7 * (1 - k / 7) ** 1.3 * math.sin(angle + k * .42)), round(1.2 - k * .16, 2), k * 50) for k in range(8)]))
        for start, stop, wide in ((-.4, -.3, 1), (-.3, -.2, 3), (-.2, -.1, 6), (-.1, .04, 11)):  # and two jets of light burst out
            self.add("".join(f'<path d="M{cx - size} -10H{cx + size}L{cx + 1} {cy}L{cx + size} 160H{cx - size}L{cx - 1} {cy}z" fill="{color}"/>' for size, color in ((wide * 3, self.power[2]), (wide * 2, self.power[1]), (wide, "#FFFFFF"))), (end + start, end + stop))
        self.impact(end + .12, cx, cy, 9, 16)
        self.mood(end + .1, end + 1.4, 20)
        return [(end + .16, cx - 4 + (i - (len(self.slimes) - 1) / 2) * 40, cy + (i % 2) * 12) for i in range(len(self.slimes))]

    def souls(self, at):
        """A skull fills the sky and screams."""
        cx, cry, bone, shade = 116, at + .6, "#FFF1C8", self.power[1]
        self.screen("#07040F", .62, (at - .1, at + 1.75))
        head, jaw = Canvas(WIDTH, HEIGHT), Canvas(WIDTH, HEIGHT)
        for grow, color in ((3, INK), (0, bone)):
            disc(head, cx, 48, 46 + grow, color)
            polygon(head, [(cx - 34 - grow, 74), (cx + 34 + grow, 74), (cx + 25 + grow, 101 + grow), (cx - 25 - grow, 101 + grow)], color)
            polygon(jaw, [(cx - 31 - grow, 92 - grow), (cx - 24 + grow, 92 - grow), (cx - 20, 104 - grow), (cx + 20, 104 - grow), (cx + 24 - grow, 92 - grow), (cx + 31 + grow, 92 - grow), (cx + 22 + grow, 118 + grow), (cx - 22 - grow, 118 + grow)], color)
        polygon(head, [(cx + 14, 6), (cx + 34, 20), (cx + 45, 48), (cx + 38, 72), (cx + 26, 99), (cx + 18, 99), (cx + 30, 62), (cx + 28, 26)], shade)
        for side in (-1, 1):
            polygon(head, [(cx + side * 6, 58), (cx + side * 10, 42), (cx + side * 34, 32), (cx + side * 37, 50), (cx + side * 28, 65), (cx + side * 13, 66)], INK)
            polygon(head, [(cx + side * 3, 38), (cx + side * 36, 22), (cx + side * 40, 28), (cx + side * 6, 46)], "#B9A27E" if side < 0 else self.power[2])
        polygon(head, [(cx, 66), (cx + 7, 81), (cx, 78), (cx - 7, 81)], INK)
        stroke(head, [(cx - 22, 4), (cx - 15, 16), (cx - 20, 24), (cx - 13, 32)], 2, INK, 1)
        for n in range(-3, 4):
            head.rect(cx + n * 7 - 3, 91, 6, 11, "#FFFFFF" if n < 2 else shade)
            head.rect(cx + n * 7 + 3, 91, 1, 12, INK)
            jaw.rect(cx + n * 6 - 2, 99, 5, 8, "#FFFFFF" if n < 2 else shade)
            jaw.rect(cx + n * 6 + 3, 99, 1, 8, INK)
        for opacity, start, stop in ((.3, 0, .15), (.65, .15, .3), (1, .3, 1.5)):
            self.add(f'<g opacity="{opacity}">{head.svg()}</g>', (at + start, at + stop))
        self.layers.append(self.time.path(jaw.svg(), [(at + .3, 0, -10), (cry - .08, 0, -12), (cry, 0, 12), (cry + .7, 0, 14), (at + 1.5, 0, -6)]))
        for frame in range(2):
            eyes = Canvas(WIDTH, HEIGHT)
            for side in (-1, 1):
                x = cx + side * 22
                disc(eyes, x, 51, 7 - frame, self.power[1])
                polygon(eyes, [(x - 6, 50), (x + 6, 50), (x + side * (3 + frame * 3), 32 - frame * 5)], self.power[1])
                disc(eyes, x, 51, 4, "#FFFFFF")
            self.add(f'<g class="{"ab"[frame]} fast">{eyes.svg()}</g>', (at + .34, at + 1.5))
        ring = Canvas(120, 120)
        for thick, color in ((4, self.power[2]), (2, self.power[0])):
            stroke(ring, [(60 + 40 * math.cos(a * math.tau / 48), 60 + 40 * math.sin(a * math.tau / 48)) for a in range(49)], thick, color)
        for n in range(6):
            self.layers.append(self.time.grow(f'<g transform="translate(-60 -60)">{ring.svg()}</g>', cry + n * .12, cry + .5 + n * .12, cx, 106, .2, 4.6, 11))
        rng, face = random.Random(6), picture(SKULL, self.power)
        for n in range(12):
            t, angle = cry + .04 + n * .06, rng.uniform(0, math.tau)
            body = f'<g transform="translate({cx - 5} 102)">{self.time.path(f"""<g transform="scale({1 + n % 3 * .7:.1f})">{face}</g>""", [(t, 0, 0), (t + .3, math.cos(angle) * 46, math.sin(angle) * 32 + 8), (t + .75, math.cos(angle + .5) * 190, math.sin(angle + .5) * 140)])}</g>'
            self.layers.append(body)
        self.quake(cry, cry + .9)
        # then it lunges
        whole = f'<g transform="translate({-cx} -60)">{head.svg()}<g transform="translate(0 10)">{jaw.svg()}</g></g>'
        self.layers.append(self.time.zoom(whole, [(at + 1.5, cx, 60, 1, 0), (at + 1.56, cx, 58, .94, 0), (at + 1.74, cx, 40, 4.4, 0)]))
        self.mood(at, at + 2.4, 24)
        self.impact(cry, cx, 100, 5, 0)
        self.impact(at + 1.74, cx, 74, 8, 14)
        return self.outward(cry + .15, cx, 300)

    # ------------------------------------------------------------ Sunslayer

    def serpent(self, at):
        """A dragon of embers coils around the valley and squeezes it into a star."""
        seconds, length, cx, cy = 1.55, 24, 114, 76

        def spot(s):
            turn, wide = -.35 + s * math.tau * 1.55, 1.5 - 1.2 * s ** 1.3
            return cx + 104 * wide * math.cos(turn), cy + 52 * wide * math.sin(turn)
        self.screen("#2A0A08", .5, (at, at + seconds + .2))
        self.screen("#FF7A2C", .16, (at + .3, at + seconds))
        for n in reversed(range(length)):
            c, size = Canvas(40, 40), round(14 - n * .5)
            if n:
                if n % 2:
                    polygon(c, [(19 - size // 2, 19), (22, 19 - size - 6), (20 + size // 2, 19)], self.power[0])
                for radius, color in ((size + 1, self.power[2]), (size - 1, self.power[1]), (size - 6, self.power[0])):
                    if radius > 0:
                        disc(c, 19, 19, radius, color)
                body, late = f'<g transform="translate(-19 -19)">{c.svg()}</g>', (n + 1.2) * .024
            else:
                body, late = f'<g transform="translate(-26 -19) scale(2.5)">{picture(DRAGON, self.power)}</g>', 0
            places = [spot(max(0, i / 28 * (1 + length * .024 / seconds) - late / seconds)) for i in range(29)]
            if n == 0:  # the head looks where it goes: a mirrored copy for the way back
                forward, back = [], []
                for i in range(28):
                    (forward if spot(i / 28 + .02)[0] <= spot(i / 28)[0] else back).append((at + seconds * i / 28, at + seconds * (i + 1) / 28))
                body = "".join(self.time.show(f'<g transform="{flip}">{body}</g>', *spans) for flip, spans in (("scale(1 1)", forward), ("scale(-1 1)", back)))
                places = [spot(i / 28) for i in range(29)]
            self.layers.append(self.time.path(body, [(at + seconds * i / 28, *place) for i, place in enumerate(places)]))
        end = at + seconds
        self.screen("#FFF6CF", 1, (end, end + .06))
        for n in range(3):
            self.boom(cx + (0, -46, 48)[n], cy + (0, 22, 16)[n], end + n * .09, (13, 6, 6)[n], "#FFF6CF")
        self.quake(at + .4, end + .5)
        self.mood(at, end + .9, 28)
        self.impact(end, cx, cy, 9, 20)
        return self.outward(end + .05, cx, 400)

    def tornado(self, at):
        """A firestorm tears the ground up and carries it off."""
        frames, seconds, start, end, rng = [], 1.9, 290, -70, random.Random(4)
        self.screen("#3A0E08", .5, (at, at + seconds))
        for n in range(34):  # burning wind
            t, y, long = at + rng.random() * 1.5, rng.randint(4, 140), rng.randint(30, 90)
            self.layers.append(self.time.move(f'<rect x="{WIDTH}" y="{y}" width="{long}" height="{1 + n % 3}" fill="{self.power[n % 3]}" opacity=".7"/>', t, t + .28, -WIDTH - long, 0, 9))
        for frame in range(2):
            c, tall = Canvas(150, 160), 148
            for h in range(tall):
                half, cx = 9 + 52 * (h / tall) ** 1.25, 74 + 8 * math.sin(h * .08 + frame * 2.4)
                for x in range(round(cx - half), round(cx + half) + 1):
                    side = (x - cx) / half
                    band = (h * 2 + 12 * math.sqrt(1 - min(1, side * side)) + side * 9 + frame * 13) % 26
                    if abs(side) > .88 and (x + h) % 2:
                        continue
                    c.dot(x, 156 - h, "#FFFFFF" if band < 3 and abs(side) < .75 else self.power[0] if band < 8 else self.power[1] if band < 17 else self.power[2])
            frames.append(f'<g class="{"ab"[frame]} fast">{c.svg()}</g>')
        middle = lambda s: start + (end - start) * s
        self.layers.append(self.time.path("".join(frames), [(at, start - 74, -20), (at + seconds, end - 74, -20)]))
        for n in range(16):  # lumps of ground circle upwards
            c, size, t = Canvas(24, 24), rng.randint(6, 13), at + .15 + n * .09
            c.rect(1, 1, size + 2, size + 2, INK)
            c.rect(2, 2, size, size, "#8C4A3A")
            c.rect(2, 2, size, 3, "#6CCB62")
            c.rect(3, 7, 3, 1, "#B56A48")
            keys = [(t + .8 * i / 8, middle((t + .8 * i / 8 - at) / seconds) - 6 + (24 + i * 7) * math.cos(n + i * .95), 122 - i * 17 + 6 * math.sin(n + i * .95)) for i in range(9)]
            self.layers.append(self.time.path(c.svg(), keys))
        self.quake(at + .2, at + seconds - .2)
        self.mood(at, at + seconds + .2, 28)
        for t, x, y in self.passing(at, seconds, start, end, 20):
            self.shock(t, x + 4, y + 6, 2.4, .4)
            self.jolts.append((t, 4))
        return self.passing(at, seconds, start, end, 20)

    def beam(self, at):
        """The light goes out, then all of it comes back at once."""
        y, fire, edge = self.ground - 19, at + .42, self.x0 + 5
        self.screen("#060204", .93, (at, fire))
        for n, (start, stop, size) in enumerate(((0, .14, 1), (.14, .28, 3), (.28, .42, 1))):
            c = Canvas(WIDTH, HEIGHT)
            disc(c, edge, y, 5 + n * 4, self.power[1])
            disc(c, edge, y, 3 + n * 3, "#FFFFFF")
            self.add(f'<rect x="0" y="{y - size // 2}" width="{edge}" height="{size}" fill="{self.power[n % 2]}"/>{c.svg()}', (at + start, at + stop))
        shadows = "".join(f'<use href="#prey" x="{x}" y="{sy}"/>' for x, sy in self.slimes)
        for start, stop, half in ((0, .05, 14), (.05, .1, 46), (.1, .2, 96), (.2, .28, 88), (.28, .38, 100), (.38, .46, 90), (.46, .56, 100), (.56, .64, 90), (.64, .7, 44), (.7, .76, 16), (.76, .84, 4), (.84, .9, 1)):
            bars = "".join(f'<rect x="-10" y="{y - round(half * size)}" width="{WIDTH + 20}" height="{2 * round(half * size) + 1}" fill="{color}"/>'
                           for size, color in ((1, self.power[2]), (.88, self.power[1]), (.74, "#FFD873"), (.6, "#FFF6CF"), (.4, "#FFFFFF")))
            if half > 80:
                bars += f'<g style="filter:brightness(0)">{shadows}<use href="#hero"/></g>'
            self.add(bars, (fire + start, fire + stop))
        rng = random.Random(8)
        for n in range(18):
            t, line = fire + .1 + rng.random() * .4, rng.randint(10, 134)
            self.layers.append(self.time.move(f'<rect x="{WIDTH}" y="{line}" width="70" height="2" fill="{self.power[1 + n % 2]}"/>', t, t + .14, -330, 0, 6))
        self.quake(fire, fire + .7)
        self.jolts += [(fire, 8), (fire + .35, 6)]
        self.rubble(fire + .62, 60, 120, 7)
        self.rubble(fire + .66, 160, 120, 7)
        self.mood(fire + .6, fire + 1.9, 28)
        return self.everyone(fire + .5, .05)

    # ------------------------------------------------------------ Eclipse Monarch

    def hammer(self, at):
        """The court has decided."""
        c, gold, slam, cx = Canvas(80, 50), "#F5BC45", at + .5, 112
        c.rect(30, 16, 46, 9, INK)
        c.rect(30, 17, 45, 7, "#7C2A34")
        c.rect(30, 18, 45, 2, "#B4505A")
        c.rect(68, 15, 9, 11, INK)
        c.rect(69, 16, 7, 9, gold)
        for x, y, w, h, color in ((2, 0, 32, 44, INK), (4, 2, 28, 40, self.power[2]), (4, 2, 9, 40, self.power[1]), (6, 2, 3, 40, self.power[0]), (1, 5, 34, 7, INK), (2, 6, 32, 5, gold), (2, 6, 32, 1, "#FFF1B8"),
                                  (1, 32, 34, 7, INK), (2, 33, 32, 5, gold), (2, 33, 32, 1, "#FFF1B8"), (16, 17, 5, 10, gold), (13, 19, 11, 5, gold)):
            c.rect(x, y, w, h, color)
        self.screen("#14040A", .5, (at, slam + 1.25))
        left, low = cx - 18 * 2.6, 124 - 43 * 2.6
        cracks = Canvas(WIDTH, HEIGHT)
        rng = random.Random(3)
        for side in (-1, 1):
            for drop in (2, 10, 18):
                line = [(cx + side * 30, 124)]
                while 0 < line[-1][0] < WIDTH:
                    line.append((line[-1][0] + side * rng.randint(9, 18), 124 + drop + rng.randint(-9, 5)))
                for thick, color in ((6, "#2A0810"), (4, self.power[1]), (2, "#FFE59A")):
                    stroke(cracks, line, thick, color, 1)
        self.add(cracks.svg(), (slam, slam + 1.2))
        for n in range(14):  # stones jump
            x = 14 + n * 15
            self.layers.append(self.time.path(f'<rect width="{4 + n % 3 * 2}" height="{4 + n % 2 * 2}" fill="{("#8C4A3A", "#B56A48", "#6CCB62")[n % 3]}"/>', [(slam, x, 118), (slam + .16, x + (x - cx) * .12, 78 - n * 7 % 30), (slam + .3, x + (x - cx) * .2, 72 - n * 7 % 30), (slam + .62, x + (x - cx) * .3, 126)]))
        self.layers.append(self.time.path(f'<g transform="scale(2.6)">{c.svg()}</g>', [(at - .1, left, -150), (at + .22, left, low - 78), (slam - .08, left, low - 86), (slam, left, low), (slam + .4, left, low), (slam + .62, left, -150)]))
        self.screen("#FFFFFF", .8, (slam, slam + .05))
        stamp = Canvas(WIDTH, HEIGHT)
        wide = 170
        for grow, color in ((4, INK), (2, self.power[1]), (-2, "#3A0A14")):
            stamp.rect(125 - wide // 2 - grow, 50 - grow, wide + 2 * grow, 44 + 2 * grow, color)
        stamp.rect(125 - wide // 2 + 4, 54, wide - 8, 1, self.power[1])
        stamp.rect(125 - wide // 2 + 4, 89, wide - 8, 1, self.power[1])
        stamp.text("GUILTY", 126, 84, lambda py: "#FFE3C4" if py < 72 else self.power[1], "big", "middle", 3)
        self.layers.append(self.time.grow(f'<g transform="rotate(-9) translate(-125 -72)">{stamp.svg()}</g>', slam + .6, slam + .72, cx + 4, 74, 3, 1, 4, hold=.55))
        self.quake(slam, slam + .4)
        self.shakes.append(slam + .74)
        self.mood(slam, slam + 1.6)
        self.impact(slam, cx, 118, 10, 16)
        self.shock(slam + .12, cx, 122, 6, .25)
        self.jolts.append((slam + .72, 5))
        return self.outward(slam + .06, cx, 420)

    def march(self, at):
        """A red sun, the king's shadow, and his army in front of it."""
        seconds, end, sun = 1.9, at + 1.95, Canvas(WIDTH, HEIGHT)
        self.screen("#6E0A1C", .78, (at - .1, end))
        for size, color in ((63, "#A3162A"), (58, self.power[1]), (50, "#FF7A5A")):
            disc(sun, 118, 66, size, color)
        self.layers.append(self.time.path(sun.svg(), [(at - .1, 0, 60), (at + .35, 0, 0), (end, 0, 0)]))
        king = f'<g style="filter:brightness(.34)"><g transform="translate(118 122) scale(2.7) translate({-self.x0 - 16} {-self.ground})"><use href="#hero"/></g></g>'
        eyes = Canvas(WIDTH, HEIGHT)
        for x in (118 - 10, 118 + 9):
            eyes.rect(x - 4, round(122 - 27 * 2.7) + 2, 9, 4, "#FFE59A")
            eyes.rect(x - 2, round(122 - 27 * 2.7) + 3, 5, 2, "#FFFFFF")
        self.layers.append(self.time.path(king, [(at, 0, 120), (at + .45, 0, 0), (end, 0, 0)]))
        self.add(eyes.svg(), (at + .6, at + .7), (at + .78, end))
        palette = {"k": "#080206", "d": "#1C060E", "m": "#3A0C18", "w": "#FF4A4A", "g": "#F5BC45"}
        hills = "".join(f'<rect x="{x}" y="{round(self.floor(x)) + 6}" width="6" height="60" fill="#12040A"/>' for x in range(0, WIDTH, 6))
        frames = []
        for frame in range(2):
            c = Canvas(70, 64)
            c.sprite(KNIGHT + STEPS[frame], 26, 28 - frame, palette, 2)
            stroke(c, [(24, 50 - frame), (40, 4 - frame)], 3, "#080206")
            polygon(c, [(38, 9 - frame), (43, -2 - frame), (45, 10 - frame)], "#FFFFFF")
            if frame:
                polygon(c, [(41, 10), (60, 13), (42, 24)], self.power[1])
            else:
                polygon(c, [(41, 10), (59, 17), (42, 23)], self.power[1])
            frames.append(f'<g class="{"ab"[frame]} fast">{c.svg()}</g>')
        for n in range(9):
            t = at + n * .1
            keys = [(t + 1.5 * i / 12, 245 - 330 * i / 12, self.floor(245 - 330 * i / 12 + 34) - 52) for i in range(13)]
            self.layers.append(self.time.path("".join(frames), [key for key in keys if key[0] <= end]))
        self.add(hills, (at - .1, end))
        self.quake(at + .2, end)
        self.mood(at, end, 24)
        for t, x, y in self.passing(at + .2, 1.5, 245, -85):
            self.rubble(t, x + 4, y + 4, 5, 60)
            self.jolts.append((t, 3))
        return self.passing(at + .2, 1.5, 245, -85)

    def lightning(self, at):
        """A seal opens in the sky and the storm falls out of it."""
        rng, cx, top, last = random.Random(12), 116, 24, at + 1.25
        self.screen("#1E0410", .68, (at - .2, last + .4))
        for frame in range(2):
            c = Canvas(WIDTH, HEIGHT)
            place = lambda reach, turn: (cx + reach * math.cos(turn), top + reach * .2 * math.sin(turn))
            for reach, thick, color in ((112, 4, self.power[2]), (112, 2, self.power[1]), (98, 1, self.power[0]), (60, 2, self.power[1])):
                stroke(c, [place(reach, a * math.tau / 72) for a in range(73)], thick, color)
            for corners in ((0, 2, 4, 0), (1, 3, 5, 1)):
                stroke(c, [place(98, k * math.tau / 6 + frame * .26) for k in corners], 1, self.power[1])
            for a in range(16):
                x, y = place(105, a * math.tau / 16 + frame * .2)
                c.rect(round(x) - 1, round(y) - 1, 3, 2, "#FFFFFF")
            disc(c, cx, top, 7, self.power[1])
            disc(c, cx, top, 4, "#FFFFFF")
            self.add(f'<g class="{"ab"[frame]} fast">{c.svg()}</g>', (at - .1, last + .4))

        def bolt(x, thick, start, stop):
            c, points = Canvas(WIDTH, HEIGHT), []
            origin, foot = cx + (x - cx) * .55, self.floor(x)
            for step in range(8):
                jolt = rng.choice((-1, 1)) * rng.randint(4, 12) if 0 < step < 7 else 0
                points.append((origin + (x - origin) * step / 7 + jolt, top + (foot - top) * step / 7))
            for size, color in ((thick, self.power[2]), (thick * .7, self.power[1]), (thick * .35, "#FFFFFF")):
                for k, side in ((2, -1), (4, 1), (5, -1)):
                    stroke(c, [points[k], (points[k][0] + side * 14, points[k][1] + 9), (points[k][0] + side * 21, points[k][1] + 24)], max(1, size / 2), color, 1)
                stroke(c, points, max(1, size), color)
            self.add(c.svg(), (start, stop))
        for n in range(11):
            t, x = at + .15 + n * .095, rng.randint(12, 216)
            bolt(x, 6, t, t + .1)
            bolt(rng.randint(12, 216), 4, t + .04, t + .12)
            self.shakes.append(t)
        for n, thick in enumerate((20, 30, 24, 8)):
            bolt(cx, thick, last + n * .07, last + .07 + n * .07)
        self.screen("#FFE3E3", .85, (last, last + .06))
        self.boom(cx, round(self.floor(cx)) - 4, last, 9)
        self.quake(last, last + .4)
        self.mood(at, last + 1, 24)
        self.jolts += [(at + .2 + n * .33, 2) for n in range(3)]
        self.impact(last, cx, round(self.floor(cx)) - 6, 9, 18)
        return self.outward(last + .04, cx, 420)

    # ------------------------------------------------------------ Zero Light

    def orbs(self, at):
        """Seven stars light up, die and fall. The last one collapses, and goes off."""
        rng, cx, cy, nova = random.Random(41), 116, 66, at + 1.78
        sky = Canvas(WIDTH, HEIGHT)
        for bx, by, wide, color in ((40, 40, 34, "#2A1A6E"), (120, 60, 44, self.power[2]), (190, 34, 36, "#2A1A6E"), (150, 100, 30, "#3B1D68"), (70, 96, 34, "#1C1450")):
            for _ in range(200):
                sky.rect(round(rng.gauss(bx, wide * .6)), round(rng.gauss(by, wide * .3)), 2, 1, color)
        for _ in range(130):
            sky.dot(rng.randrange(WIDTH), rng.randrange(HEIGHT), rng.choice(("#FFFFFF", *self.power)))
        self.layers.append(f'<defs><g id="deep">{sky.svg()}</g></defs>')
        for opacity, first, last in ((.4, -.1, 0), (.75, 0, .1), (1, .1, nova - at)):
            self.screen("#03020C", .86 * opacity, (at + first, at + last))
            self.add(f'<g opacity="{opacity}"><use href="#deep"/></g>', (at + first, at + last))

        spots, falls = ((30, 34), (62, 70), (92, 26), (122, 62), (154, 24), (184, 66), (214, 32)), (204, 30, 168, 62, 136, 92, 114)
        star = Canvas(70, 70)
        for reach, fat, color in ((32, 5, self.power[2]), (28, 3.4, self.power[1]), (22, 2, "#FFFFFF")):
            for turn, share in ((0, 1), (math.pi / 4, .5)):
                for k in range(4):
                    angle = turn + k * math.pi / 2
                    polygon(star, [(35 + reach * share * math.cos(angle), 35 + reach * share * math.sin(angle)), (35 - fat * math.sin(angle), 35 + fat * math.cos(angle)), (35, 35), (35 + fat * math.sin(angle), 35 - fat * math.cos(angle))], color)
        disc(star, 35, 35, 6, "#FFFFFF")
        comet = Canvas(150, 40)
        for size, long, color in ((14, 122, self.power[2]), (10, 96, self.power[1]), (5, 66, "#FFFFFF")):
            polygon(comet, [(126, 20 - size), (126 - long, 20), (126, 20 + size)], color)
        for size, color in ((15, self.power[1]), (13, "#FFFFFF"), (11, "#07041A")):
            disc(comet, 126, 20, size, color)
        stroke(comet, [(118, 16), (124, 20), (122, 27)], 1, self.power[1])
        self.layers.append(f'<defs><g id="star"><g transform="translate(-35 -35)">{star.svg()}</g></g><g id="comet"><g transform="translate(-126 -20)">{comet.svg()}</g></g></defs>')
        self.shock(at, cx, cy, 1.4)
        for n, ((x, y), goal) in enumerate(zip(spots, falls)):
            born, drop, foot = at + .04 + n * .07, at + .78 + n * .1, round(self.floor(goal)) - 4
            self.layers.append(self.time.zoom('<use href="#star"/>', [(born, x, y, .1, 0), (born + .08, x, y, 1.25, 0), (born + .16, x, y, .7, 0), (drop - .12, x, y, .8, 0), (drop - .05, x, y, 1.4, 45), (drop, x, y, .2, 90)]))
            self.layers.append(self.time.grow('<use href="#shock"/>', born + .04, born + .26, x, y, .05, .5, 6))
            if n:
                link = Canvas(WIDTH, HEIGHT)
                stroke(link, [spots[n - 1], (x, y)], 1, self.power[1])
                self.add(link.svg(), (born + .04, at + .74))
            angle = math.degrees(math.atan2(foot - y, goal - x))
            self.layers.append(self.time.zoom(f'<g transform="rotate({angle:.0f})"><use href="#comet"/></g>', [(drop, x, y, .7, 0), (drop + .2, goal, foot, 1.15, 0)]))
            self.boom(goal, foot, drop + .2, 2.2)
            self.shock(drop + .2, goal, foot, 1.7, .45)
            self.scatter(drop + .2, goal, foot - 4, 4, 100, 0)
            self.jolts.append((drop + .2, 3))
        # the great star swells, then falls into itself
        for first, last, small, big in ((1.1, 1.5, .2, 4.4), (1.5, 1.68, 4.4, .12)):
            for share, color in ((1.25, self.power[2]), (1.12, self.power[1]), (1, "#FFFFFF")):
                self.layers.append(self.time.grow(f'<g transform="scale({share})"><use href="#disc" fill="{color}"/></g>', at + first, at + last, cx, cy, small, big, 8))
        for n in range(26):
            angle, t = n * 2.4, at + 1.2 + n * .014
            streak = self.time.move(f'<rect width="{18 + n % 4 * 8}" height="{1 + n % 2}" fill="{("#FFFFFF", *self.power)[n % 4]}"/>', t, t + .22, -190, 0, 7)
            self.layers.append(f'<g transform="translate({cx} {cy}) rotate({math.degrees(angle):.0f}) translate(196 0)">{streak}</g>')
        for first, last, tall in ((1.62, 1.68, 1), (1.68, 1.74, 3), (1.74, nova - at, 7)):  # one point of light, one long glare
            self.add("".join(f'<path d="M-10 {cy}L{cx} {cy - tall * size}L260 {cy}L{cx} {cy + tall * size}z" fill="{color}"/><path d="M{cx} -10L{cx - tall * size * .5} {cy}L{cx} 154L{cx + tall * size * .5} {cy}z" fill="{color}"/>' for size, color in ((2.4, self.power[2]), (1.6, self.power[1]), (.9, "#FFFFFF"))), (at + first, at + last))
        for late, color, big in ((0, "#FFFFFF", 26), (.08, self.power[0], 24), (.15, self.power[1], 22), (.22, self.power[2], 20), (.29, "#160B3C", 17)):  # shell after shell
            self.layers.append(self.time.grow(f'<use href="#disc" fill="{color}"/>', nova + late, nova + late + .26, cx, cy, .3, big, 7))
        for opacity, first, last in ((.85, .55, .62), (.55, .62, .7), (.25, .7, .8)):
            self.screen("#160B3C", opacity, (nova + first, nova + last))
        for n in range(3):
            self.shock(nova + .1 + n * .13, cx, cy, 6.5, 1 if n % 2 == 0 else .35)
        self.impact(nova + .28, cx, cy, 11, 0)
        self.scatter(nova + .06, cx, cy, 26, 250)
        self.mood(nova + .3, nova + 1.5, 26)
        return self.outward(nova + .3, cx, 600)

    def shatter(self, at):
        """Three blows and the picture breaks. The world behind it hangs upside down. Then the pieces come home."""
        rng, cx, cy, rays, blast, home = random.Random(21), 118, 72, 7, at + .8, at + 1.86
        rings = [[(cx + math.cos(angle) * size * wide, cy + math.sin(angle) * size * wide * .85) for angle, wide in ((n * math.tau / rays + rng.uniform(-.2, .2), rng.uniform(.8, 1.2)) for n in range(rays))] for size in (54, 300)]
        cracks = []
        for n in range(rays):
            ends = [(cx, cy), rings[0][n], (rings[0][n][0] + (rings[1][n][0] - rings[0][n][0]) * .55, rings[0][n][1] + (rings[1][n][1] - rings[0][n][1]) * .55)]
            path = [ends[0]]
            for a, b in zip(ends, ends[1:]):
                for k in (1, 2, 3):
                    path.append((a[0] + (b[0] - a[0]) * k / 3 + (rng.randint(-4, 4) if k < 3 else 0), a[1] + (b[1] - a[1]) * k / 3 + (rng.randint(-4, 4) if k < 3 else 0)))
            cracks.append(path)
        twigs = []
        for path in cracks:
            for k in (2, 3, 4, 5):
                x, y = path[k]
                twigs.append([(x, y), (x + rng.randint(-18, 18), y + rng.randint(-14, 14)), (x + rng.randint(-32, 32), y + rng.randint(-24, 24))])
        for stage, (first, last, reach, small) in enumerate(((0, .22, 3, 0), (.22, .44, 5, 14), (.44, .8, 7, 28))):
            c = Canvas(WIDTH, HEIGHT)
            for shift, extra, color in ((1, 2, self.power[2]), (0, 1, self.power[1]), (0, 0, "#FFFFFF")):
                for path in cracks:
                    stroke(c, [(x + shift, y + shift) for x, y in path[:reach]], 2 + extra, color, 1)
                for path in twigs[:small]:
                    stroke(c, [(x + shift, y + shift) for x, y in path], 1, color)
                if stage:
                    stroke(c, [(x + shift, y + shift) for x, y in rings[0] + rings[0][:1]], 1 + extra // 2, color)
            self.add(c.svg(), (at + first, at + last))
            t = at + first
            self.jolts.append((t, 4 + stage * 2))
            self.boom(cx, cy, t, 1.6 + stage)
            self.shock(t, cx, cy, 2 + stage * 1.4)
        # the other side
        rays_of = []
        for frame in range(2):
            rays_of.append(f'<g class="{"ab"[frame]} fast">' + "".join(
                f'<path d="M{cx} {cy}L{cx + 260 * math.cos(a - w):.0f} {cy + 260 * math.sin(a - w):.0f}L{cx + 260 * math.cos(a + w):.0f} {cy + 260 * math.sin(a + w):.0f}z" fill="{self.power[k % 2]}" opacity=".5"/>'
                for k, a, w in ((k, (k + frame * .5) * math.tau / 16, .05 + k % 3 * .02) for k in range(16))) + "</g>")
        other = (f'<rect width="{WIDTH}" height="{HEIGHT}" fill="#04030C"/><g style="filter:grayscale(1) brightness(.75) contrast(1.5)" transform="translate(0 {HEIGHT}) scale(1 -1)"><use href="#land"/></g>'
                 f'<rect width="{WIDTH}" height="{HEIGHT}" fill="{self.power[2]}" opacity=".45"/>{"".join(rays_of)}')
        self.add(other, (at + .46, home))
        for share, color in ((1.3, self.power[1]), (1, "#FFFFFF")):
            self.layers.append(self.time.path(f'<g transform="translate({cx} {cy}) scale({share})"><use href="#disc" fill="{color}"/></g>', [(blast, 0, 0), (home - .1, 0, 0)]))
        self.layers.append(f'<defs><g id="pane">{self.view(.05)}</g></defs>')
        for ring in (1, 0):
            for n in range(rays):
                m = (n + 1) % rays
                corners = [rings[0][n], rings[0][m], rings[1][m], rings[1][n]] if ring else [(cx, cy), rings[0][n], rings[0][m]]
                shape = "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in corners) + "z"
                angle = (n + .5) * math.tau / rays
                mx, my = cx + math.cos(angle) * (110 if ring else 30), cy + math.sin(angle) * (74 if ring else 24)
                body = (f'<clipPath id="pane{ring}{n}"><path d="{shape}"/></clipPath><g transform="translate({-mx:.1f} {-my:.1f})"><g clip-path="url(#pane{ring}{n})"><use href="#pane"/></g>'
                        f'<path d="{shape}" fill="{self.power[n % 2]}" fill-opacity="{.06 + n % 3 * .07:.2f}" stroke="#FFFFFF" stroke-width="1.6"/></g>')
                ox, oy, spin, far = rng.randint(-3, 3), rng.randint(-3, 3), rng.choice((-1, 1)) * rng.randint(14, 34) * (1 if ring else 3), (86, 70)[ring] + rng.randint(0, 24)
                away = lambda share, size, turn: (round(mx + ox + math.cos(angle) * far * share, 1), round(my + oy + math.sin(angle) * far * .8 * share, 1), size, round(spin * turn))
                self.layers.append(self.time.zoom(body, [(at + .46, *away(0, 1, 0)), (blast - .02, *away(.04, 1.01, .05)), (blast + .1, *away(.75, 1.12, .5)), (blast + .3, *away(1, 1.18, .8)), (home - .24, *away(1.14, 1.22, 1)), (home - .18, *away(1.16, 1.22, 1)), (home, round(mx, 1), round(my, 1), 1, 0)]))
        self.impact(blast, cx, cy, 10, 0)
        self.scatter(blast, cx, cy, 14, 240)
        for n in range(24):  # splinters
            angle, t = n * 2.4, blast + n % 5 * .02
            self.layers.append(self.time.zoom(f'<path d="M-5 0L2 -3L6 1L0 4z" fill="{("#FFFFFF", *self.power)[n % 4]}"/>', [(t, cx, cy, .6, 0), (t + .3, round(cx + math.cos(angle) * 100), round(cy + math.sin(angle) * 70), 1.5, 160), (t + .75, round(cx + math.cos(angle) * 190), round(cy + math.sin(angle) * 130), 2.4, 300)]))
        self.screen("#FFFFFF", .9, (home, home + .06))
        c = Canvas(WIDTH, HEIGHT)
        for path in cracks:
            stroke(c, path, 2, self.power[1], 1)
        self.add(c.svg(), (home + .06, home + .3))
        self.shock(home, cx, cy, 5)
        self.jolts.append((home, 7))
        self.mood(blast, home + .9, 26)
        return self.outward(blast + .06, cx, 500)

    def clock(self, at):
        """A clock as big as the sky locks together, counts down, and flies apart at zero."""
        cx, cy, zero = 116, 73, at + 1.38
        bang = zero + .17
        self.screen("#05031A", .72, (at - .1, bang))
        ring = lambda reach, a, o=90: (o + reach * math.sin(a), o - reach * math.cos(a))
        circle = lambda c, reach, thick, color: stroke(c, [ring(reach, a * math.tau / 72) for a in range(73)], thick, color)
        wheels = [Canvas(180, 180) for _ in range(3)]
        for reach, thick, color in ((70, 7, INK), (70, 4, self.power[2]), (71, 2, self.power[1]), (59, 1, self.power[1])):
            circle(wheels[0], reach, thick, color)
        for k in range(60):
            a = k * math.tau / 60
            stroke(wheels[0], [ring(66 if k % 5 else 61, a), ring(69, a)], 1 if k % 5 else 3, self.power[1] if k % 5 else "#FFFFFF")
        for k in range(20):  # a gear
            a = k * math.tau / 20
            for grow, color in ((1.6, INK), (0, self.power[2])):
                polygon(wheels[1], [ring(43, a - .1), ring(52 + grow, a - .075 - grow * .01), ring(52 + grow, a + .075 + grow * .01), ring(43, a + .1)], color)
        for reach, thick, color in ((42, 9, INK), (42, 6, self.power[2]), (44, 1, "#FFFFFF"), (39, 1, self.power[1])):
            circle(wheels[1], reach, thick, color)
        for k in range(10):
            x, y = ring(41.5, k * math.tau / 10)
            disc(wheels[1], round(x), round(y), 1, "#FFFFFF")
        for reach, thick, color in ((29, 5, INK), (29, 3, self.power[1]), (24, 1, self.power[2])):
            circle(wheels[2], reach, thick, color)
        for k in range(6):
            a = k * math.tau / 6
            polygon(wheels[2], [ring(36, a), ring(29, a - .16), ring(29, a + .16)], "#FFFFFF")
        face = Canvas(180, 180)
        disc(face, 90, 90, 68, "#0A0726")
        wheels = f'<g opacity=".8">{face.svg()}</g>{wheels[0].svg()}', wheels[1].svg(), wheels[2].svg()
        self.layers.append("<defs>" + "".join(f'<g id="wheel{n}"><g transform="translate(-90 -90)">{body}</g></g>' for n, body in enumerate(wheels)) + "</defs>")
        for n, (lock, turn, spin) in enumerate(((.16, -120, 50), (.28, 200, -200), (.4, -260, 330))):
            self.layers.append(self.time.zoom(f'<use href="#wheel{n}"/>', [(at - .12, cx, cy, 4, turn), (at + lock, cx, cy, 1, 0), (zero, cx, cy, 1, spin), (bang, cx, cy, .94, spin), (bang + .34, cx, cy, 5.5, spin * 1.7)]))
            self.jolts.append((at + lock, 3))
            self.shock(at + lock, cx, cy, 1.8)
        for k in range(12):  # the hours light up, faster and faster
            x, y = ring(65, (k + 1) * math.tau / 12, 0)
            t = at + .42 + .92 * ((k + 1) / 12) ** .7
            body = "".join(f'<path d="M0 {-7 * s:.1f}L{4 * s:.1f} 0L0 {7 * s:.1f}L{-4 * s:.1f} 0z" fill="{color}"/>' for s, color in ((1.7, self.power[1]), (1, "#FFFFFF")))
            self.layers.append(self.time.zoom(f'<g transform="rotate({(k + 1) * 30})">{body}</g>', [(t, round(cx + x), round(cy + y), 2.4, 0), (t + .08, round(cx + x), round(cy + y), 1, 0), (bang, round(cx + x), round(cy + y), 1, 0), (bang + .3, round(cx + x * 4), round(cy + y * 4), 3, 200)]))
        for reach, wide, color, turns in ((40, 6, self.power[1], -660), (58, 4, "#FFFFFF", -3240)):
            hand = f'<path d="M{cx - wide - 2} {cy}L{cx} {cy - reach - 5}L{cx + wide + 2} {cy}L{cx} {cy + 17}z" fill="{INK}"/><path d="M{cx - wide} {cy}L{cx} {cy - reach}L{cx + wide} {cy}L{cx} {cy + 13}z" fill="{color}"/>'
            for late, opacity in ((.05, .25), (.025, .45), (0, 1)):
                self.layers.append(f'<g opacity="{opacity}">{self.time.turn(hand, at + .36 + late, zero + late, turns, 0, cx, cy, 60)}</g>')
            self.add(hand, (zero, bang))
        for value, first, last in (("3", .42, .72), ("2", .72, 1.02), ("1", 1.02, 1.38), ("0", 1.38, 1.55)):
            c = Canvas(60, 60)
            for dx in range(-3, 4):
                for dy in range(-3, 4):
                    if abs(dx) + abs(dy) < 5:
                        c.text(value, 30 + dx, 42 + dy, INK, "big", "middle", 4)
            c.text(value, 30, 42, lambda y: "#FFFFFF" if y < 28 else self.power[0] if y < 34 else self.power[1], "big", "middle", 4)
            t = at + first
            self.layers.append(f'<defs><g id="count{value}"><g transform="translate(-32 -28)">{c.svg()}</g></g></defs>')
            self.layers.append(self.time.zoom(f'<use href="#count{value}"/>', [(t, cx, cy, 3.4, 0), (t + .08, cx, cy, .9, 0), (t + .12, cx, cy, 1, 0), (at + last, cx, cy, 1.05, 0)]))
            self.shock(t + .06, cx, cy, 2.6)
            self.jolts.append((t + .06, 4))
        self.screen("#FFFFFF", 1, (zero + .03, bang), blend="difference")  # nothing moves, and black is white
        self.screen(self.power[1], 1, (zero + .03, bang), blend="color")
        for first, last, wide in ((0, .08, 26), (.08, .16, 15), (.16, .26, 6), (.26, .36, 2)):
            self.add("".join(f'<rect x="-10" y="{cy - wide * s / 2:.1f}" width="270" height="{wide * s:.1f}" fill="{color}"/><rect x="{cx - wide * s / 2:.1f}" y="-10" width="{wide * s:.1f}" height="170" fill="{color}"/>' for s, color in ((1.9, self.power[2]), (1.4, self.power[1]), (.8, "#FFFFFF"))), (bang + first, bang + last))
        self.boom(cx, cy, bang, 9)
        self.impact(bang, cx, cy, 11, 0)
        self.scatter(bang, cx, cy, 18, 250)
        for n in range(10):  # cogs
            c, size = Canvas(40, 40), 6 + n % 4 * 3
            for k in range(8):
                a = k * math.tau / 8
                polygon(c, [(20 + size * .8 * math.cos(a - .25), 20 + size * .8 * math.sin(a - .25)), (20 + size * 1.35 * math.cos(a - .16), 20 + size * 1.35 * math.sin(a - .16)), (20 + size * 1.35 * math.cos(a + .16), 20 + size * 1.35 * math.sin(a + .16)), (20 + size * .8 * math.cos(a + .25), 20 + size * .8 * math.sin(a + .25))], self.power[1])
            for share, color in ((1, self.power[1]), (.75, self.power[2]), (.35, "#FFFFFF")):
                disc(c, 20, 20, round(size * share), color)
            angle = n * 2.4 + .5
            self.layers.append(self.time.zoom(f'<g transform="translate(-20 -20)">{c.svg()}</g>', [(bang, cx, cy, .6, 0), (bang + .22, round(cx + math.cos(angle) * 105), round(cy + math.sin(angle) * 70), 1.3, 200), (bang + .75, round(cx + math.cos(angle) * 230), round(cy + math.sin(angle) * 160), 2.2, 420)]))
        for n in range(3):
            self.shock(bang + .08 + n * .13, cx, cy, 6.5)
        self.mood(bang, bang + 1.4, 26)
        return self.outward(bang + .08, cx, 420)
