"""What the hero can do: three skills and an ultimate for every title, built from a few kinds of attack."""
import math
import random

from pixels import INK, Canvas

WIDTH, HEIGHT = 250, 144
# kind of attack, name, and the shape it uses
BOOK = (
    (("wave", "Rusty Arc", 1), ("dash", "Quick Step", 0), ("rain", "Stolen Knives", "knife"), ("cuts", "Never Fall")),
    (("dash", "Shadow Step", 0), ("rain", "Dagger Rain", "knife"), ("orbs", "Night Motes", 5), ("waltz", "Midnight Waltz")),
    (("claws", "Rending Claws", 0), ("rain", "Bone Arrows", "arrow"), ("pillar", "Grave Thorns", "spike"), ("hunt", "Wild Hunt")),
    (("wave", "Crescent Edge", 1), ("pillar", "Frost Garden", "spike"), ("beam", "Moonbeam", 5), ("moon", "Moonfall")),
    (("wave", "Soul Reap", 1), ("vortex", "Hollow Maw", 0), ("pillar", "Grave Bloom", "spike"), ("scythe", "Final Harvest")),
    (("pillar", "Ember Geysers", "flame"), ("rain", "Cinder Rain", "meteor"), ("beam", "Solar Lance", 7), ("sun", "Fallen Sun")),
    (("rain", "Royal Verdict", "spear"), ("dash", "King's March", 0), ("wave", "Crimson Decree", 2), ("swords", "Crown of Ruin")),
    (("orbs", "Dead Stars", 7), ("vortex", "Silent Hollow", 0), ("beam", "Last Ray", 6), ("void", "Zero Light")),
)
ICONS = {
    "wave": [".....ww..", "...wwm...", "..wwm....", ".wwm.....", ".wwm.....", ".wwm.....", "..wwm....", "...wwm...", ".....ww.."],
    "rain": ["w...w...w", "m...m...m", "m.w.m.w.m", "..m...m..", "..m...m..", "w...w...w", "m...m...m", "m...m...m", "........."],
    "dash": ["........w", "......ww.", "d...www..", ".d.wwm...", "..dwm.d..", "..wmd..d.", ".wm..d...", "wm....d..", "m........"],
    "pillar": ["....w....", "....w....", "...wm....", "...wm..w.", ".w.wm..w.", ".wmwmm.wm", ".wmwmmwmm", "wmmwmmwmm", "ddddddddd"],
    "orbs": ["...ww....", "..wmmd...", "..wmmd...", "...dd....", ".........", ".ww...ww.", "wmmd.wmmd", "wmmd.wmmd", ".dd...dd."],
    "beam": [".........", "........d", "ddddddddm", "mmmmmmmmw", "wwwwwwwww", "mmmmmmmmw", "ddddddddm", "........d", "........."],
    "vortex": ["..mmmm...", ".m....ww.", "m..dd...w", "m.dkkd..w", "m.dkkd..m", "w..dd...m", "w.......m", ".ww....m.", "...mmmm.."],
    "claws": ["w...w...w", "w...w...w", "wm..wm..w", ".w...w..m", ".wm..wm..", "..w...w..", "..wm..wm.", "...w...w.", "....m...m"],
    "ultimate": ["....w....", "....w....", "...wmw...", ".wwmmmww.", "wwmmkmmww", ".wwmmmww.", "...wmw...", "....w....", "....w...."],
}
FALLING = {
    "knife": [".d.", ".d.", "ddd", "wmd", "wmd", "wmd", "wmd", ".w.", ".w."],
    "arrow": ["d.d", "dmd", "d.d", ".m.", ".m.", ".m.", ".m.", ".m.", "www", "www", ".w."],
    "spear": ["..d..", "..d..", ".ddd.", "..d..", "..d..", "..d..", "..d..", "..d..", ".mmm.", "mwwmm", ".wwm.", ".wwm.", ".wwm.", "..w..", "..w.."],
    "meteor": ["........d.d", ".......d.d.", "..mmm.m.d..", ".mwwwm.m...", "mwwwwwm.d..", "mwwwwmm....", "mwwwmmd....", ".mwmmd.....", "..mdd......"],
}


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


class Fight:
    """Everything an attack needs. Each attack adds layers and returns when and where every slime is hit."""

    def __init__(self, time, power, look, x0, y0, ground, slimes, level):
        self.time, self.power, self.look, self.x0, self.y0 = time, power, look, x0, y0
        self.ground, self.slimes, self.level = ground, sorted(slimes, reverse=True), level
        self.layers, self.away, self.shakes = [], [], []

    def add(self, body, *spans):
        self.layers.append(self.time.show(body, *spans))

    def boom(self, cx, cy, at, size, color="#FFFFFF"):
        """A blocky disc of light that swells and goes."""
        t = self.time
        self.layers.append(t.grow(f'<use href="#disc" fill="{self.power[1]}"/>', at, at + .35, cx, cy, .3, size, 7))
        self.layers.append(t.grow(f'<use href="#disc" fill="{color}"/>', at, at + .25, cx, cy, .2, size * .75, 5))
        self.shakes.append(at)

    def wave(self, at, count):
        middle, half = self.ground - 20, 20 + self.level // 12
        for start, end, grow in ((0, .1, 7), (.1, .2, 10)):
            c = Canvas(WIDTH, HEIGHT)
            crescent(c, self.x0 + 14, middle, half + grow, 26 + grow, self.power, 0)
            self.add(c.svg(), (at + start, at + end))
        c = Canvas(WIDTH, HEIGHT)
        for i in reversed(range(count)):
            crescent(c, 222 + i * 19, middle, half - i * 6, 16 - i * 4, self.power, 18 - i * 10)
        self.layers.append(self.time.move(c.svg(), at + .1, at + 1.3, -262, 0, 40))
        self.shakes.append(at)
        return [(at + .1 + 1.2 * (214 - x) / 262, x, y) for x, y in self.slimes]

    def rain(self, at, shape):
        rows, hits, rng = FALLING[shape], [], random.Random(7)
        tall, slant = len(rows), 44 if shape == "meteor" else 12
        for i, (x, y) in enumerate(self.slimes):
            for n in range(3 + self.level // 20):
                start, land = at + i * .22 + n * .11, y + 7 - tall
                spot = x + 2 if n == 0 else x + rng.randint(-15, 17)
                body = f'<use href="#{shape}" x="{spot + slant}" y="{land - 110}"/>'
                self.layers.append(self.time.move(body, start, start + .34, -slant, 110, 12, hold=0 if shape == "meteor" else .5))
                if shape == "meteor" and n < 2:
                    self.boom(spot + 4, y + 4, start + .34, 1.1)
            hits.append((at + i * .22 + .34, x, y))
        return hits

    def dash(self, at, _):
        hits = []
        for i, (x, y) in enumerate(self.slimes):
            t, top = at + .12 + i * .34, y + 8 - len(self.look[0])
            self.add(f'<use href="#hero" x="{x + 8 - self.x0}" y="{top - self.y0}"/>', (t, t + .26))
            for n, (a, b) in enumerate(((24, -16), (-20, -20))):
                self.add(cut(x + 4 + a, y + 4 + b, x + 4 - a, y + 4 - b, 1.6, self.power), (t + .06 + n * .08, t + .3 + n * .08))
            hits.append((t + .12, x, y))
        end = at + .12 + len(self.slimes) * .34
        self.away.append((at, end))
        for moment in (at, end):
            self.add(burst(self.x0 + 15, self.y0 + 20, 13, self.power, 3), (moment, moment + .16))
        return hits

    def pillar(self, at, kind):
        hits, rng = [], random.Random(11)
        for i, (x, y) in enumerate(self.slimes):
            t, foot = at + i * .26, y + 8
            spikes = [(x + 4 + (n - 3) * 5 + rng.randint(-1, 1), (12, 21, 31, 40, 33, 23, 14)[n] + rng.randint(-3, 3), rng.randint(-3, 3)) for n in range(7)]
            for step, share in enumerate((.3, .75, 1, .92) if kind == "spike" else (.35, .8, 1, .85, 1, .5)):
                c = Canvas(WIDTH, HEIGHT)
                for n, (cx, height, lean) in enumerate(spikes):
                    tall = height * share
                    if kind == "spike":
                        polygon(c, [(cx - 4, foot), (cx + lean, foot - tall - 1), (cx + 4, foot)], INK)
                        polygon(c, [(cx - 3, foot), (cx + lean, foot - tall), (cx + 3, foot)], self.power[1])
                        polygon(c, [(cx - 3, foot), (cx + lean, foot - tall), (cx - 1, foot)], self.power[0])
                    else:
                        sway = 3 * math.sin(step * 2 + n)
                        for size, color in ((1, self.power[2]), (.72, self.power[1]), (.42, self.power[0])):
                            polygon(c, [(cx - 5 * size, foot), (cx - 3 * size + sway, foot - tall * size * .5), (cx + sway, foot - tall * size), (cx + 4 * size - sway / 2, foot - tall * size * .45), (cx + 5 * size, foot)], color)
                self.add(c.svg(), (t + step * .08, t + (step + 1) * .08 + (.35 if kind == "spike" and step == 3 else 0)))
            self.shakes.append(t + .08)
            hits.append((t + .1, x, y))
        return hits

    def orbs(self, at, count):
        cx, cy, hits = self.x0 + 12, self.y0 + 16, []
        spots = [(cx + 24 * math.cos(n * math.tau / count), cy + 20 * math.sin(n * math.tau / count)) for n in range(count)]
        for n, (x, y) in enumerate(spots):
            x, y = round(min(243, x)), round(y)
            born, leave = at - .3 + n * .06, at + .35 + n * .1
            target = self.slimes[n % len(self.slimes)]
            orb = f'<use href="#orb" x="{x}" y="{y}"/>'
            self.add(orb, (born, leave))
            self.layers.append(self.time.fly(orb, leave, leave + .75, (round((x - cx) * .7), round((y - cy) * .7)), (target[0] - x, target[1] - y), lift=.2))
            if n < len(self.slimes):
                hits.append((leave + .75, *target))
            self.boom(target[0] + 4, target[1] + 4, leave + .75, .9)
        return hits

    def beam(self, at, thick):
        y, edge = self.ground - 19, self.x0 + 5
        for start, end, size in ((0, .08, .2), (.08, .16, .7), (.16, .24, 1.2), (.24, .34, 1), (.34, .44, 1.2), (.44, .54, 1), (.54, .64, 1.2), (.64, .74, .9), (.74, .84, .5), (.84, .92, .15)):
            bars = "".join(f'<rect x="0" y="{y - round(half * size)}" width="{edge}" height="{2 * round(half * size) + 1}" fill="{color}"/>'
                           for half, color in ((thick + 3, self.power[2]), (thick + 1, self.power[1]), (thick - 2, self.power[0]), (thick - 4, "#FFFFFF")))
            c = Canvas(WIDTH, HEIGHT)
            disc(c, edge, y, max(2, round((thick + 6) * size)), self.power[1])
            disc(c, edge, y, max(1, round((thick + 2) * size)), "#FFFFFF")
            self.add(bars + c.svg(), (at + start, at + end))
        self.shakes += [at + .1, at + .4]
        return [(at + .14 + i * .1, x, y) for i, (x, y) in enumerate(self.slimes)]

    def vortex(self, at, _):
        cx, cy = 112, 74
        for frame in range(2):
            c = Canvas(WIDTH, HEIGHT)
            for arm in range(3):
                for i in range(46):
                    angle, reach = arm * math.tau / 3 + i * .11 + frame * .5, 32 - i * .42
                    c.rect(round(cx + math.cos(angle) * reach), round(cy + math.sin(angle) * reach * .8), 2, 2, self.power[i % 3])
            disc(c, cx, cy, 13, self.power[1])
            disc(c, cx, cy, 11, "#04040C")
            self.add(f'<g class="{"ab"[frame]} fast">{c.svg()}</g>', (at, at + 1.25))
        for i, (x, y) in enumerate(self.slimes):
            self.layers.append(self.time.fly(f'<use href="#prey" x="{x}" y="{y}"/>', at + .15 + i * .1, at + 1 + i * .1, (0, -5), (cx - x - 4, cy - y - 3)))
        self.boom(cx, cy, at + 1.25, 3.6)
        self.vanish = at + .15
        return [(at + 1.27, cx - 4 + (i - (len(self.slimes) - 1) / 2) * 40, cy + (i % 2) * 12) for i in range(len(self.slimes))]

    def claws(self, at, _):
        hits = []
        for i, (x, y) in enumerate(self.slimes):
            t = at + i * .3
            for step, reach in enumerate((.55, 1, 1)):
                c = Canvas(WIDTH, HEIGHT)
                for n in range(3):
                    left, top = x - 12 + n * 12 + (6 if i % 2 else 0), y - 26
                    lean, tall = (-10 if i % 2 else 10), 40 * reach
                    for size, color in ((3.4, self.power[1]), (1.6, "#FFFFFF")) if step < 2 else ((1.2, self.power[2]),):
                        polygon(c, [(left, top), (left + lean * .8 + size, top + tall * .5), (left + lean * reach, top + tall), (left + lean * .3 - size, top + tall * .5)], color)
                self.add(c.svg(), (t + step * .07, t + (step + 1) * .07 + (.08 if step else 0)))
            self.shakes.append(t + .07)
            hits.append((t + .1, x, y))
        return hits

    # ------------------------------------------------------------ ultimates

    def everyone(self, at, gap=.05):
        return [(at + i * gap, x, y) for i, (x, y) in enumerate(self.slimes)]

    def cuts(self, at, clones=False):
        rng = random.Random(4)
        self.away.append((at, at + 1.7))
        for n in range(13):
            t = at + .1 + n * .1
            cx, cy, angle, half = rng.randint(30, 200), rng.randint(62, 122), rng.uniform(-.9, .9) + (math.pi if n % 2 else 0), rng.randint(60, 110)
            dx, dy = math.cos(angle) * half, math.sin(angle) * half * .6
            self.add(cut(cx - dx, cy - dy, cx + dx, cy + dy, 1.8, self.power), (t, t + .22))
            if clones:
                self.add(f'<use href="#hero" x="{cx - self.x0 - 16}" y="{cy - self.y0 - 20}"/>', (t, t + .2))
            elif n % 3 == 0:
                self.add(f'<use href="#hero" x="{cx - self.x0 - 16}" y="{cy - self.y0 - 20}"/>', (t, t + .12))
        self.add(cut(-10, 118, 260, 66, 5, self.power), (at + 1.5, at + 1.75))
        self.shakes += [at + .3, at + .7, at + 1.1, at + 1.5]
        return self.everyone(at + 1.52)

    def waltz(self, at):
        return self.cuts(at, True)

    def hunt(self, at):
        """A giant ghost of the hero's own mask runs across the map."""
        rows, colors = self.look
        shade = {"#FFFFFF": "#FFFFFF", "#D8D3C0": self.power[0], "#A09A88": self.power[1], "#5DFFB0": "#FFE59A"}
        bone = {(x, y): shade[colors[key]] for y, row in enumerate(rows[:20]) for x, key in enumerate(row) if key != "." and colors[key] in shade}
        bone = {spot: color for spot, color in bone.items() if 6 <= spot[0] < 26}
        ghost, trail = Canvas(WIDTH, HEIGHT), Canvas(WIDTH, HEIGHT)
        for x, y in bone:
            ghost.rect((x - 6) * 6 - 2, y * 6 + 10, 10, 10, "#0B2A22")
        for (x, y), color in bone.items():
            ghost.rect((x - 6) * 6, y * 6 + 12, 6, 6, color)
        for i in range(9):
            trail.rect(70 + i % 3 * 14, 30 + i * 10, 90 - i % 4 * 16, 3, self.power[1 + i % 2])
        self.layers.append(self.time.move(f'<g transform="translate(250 0)">{trail.svg()}<g class="gallop">{ghost.svg()}</g></g>', at, at + 1.6, -430, 0, 44))
        self.shakes += [at + .2, at + .5, at + .8, at + 1.1]
        return [(at + .35 + (240 - x) / 250, x, y) for x, y in self.slimes]

    def moon(self, at):
        c, land = Canvas(WIDTH, HEIGHT), self.ground - 4
        disc(c, 110, 40, 37, self.power[1])
        disc(c, 110, 40, 35, "#E8F4FF")
        disc(c, 106, 37, 30, "#FFFFFF")
        for x, y, r in ((95, 30, 7), (122, 22, 5), (118, 52, 8), (92, 54, 4), (108, 40, 3)):
            disc(c, x, y, r, "#BFD6EE")
            disc(c, x + 1, y + 1, max(1, r - 2), "#D8E8F8")
        self.layers.append(self.time.move(f'<g transform="translate(0 -82)">{c.svg()}</g>', at, at + 1, 0, land + 24, 20, hold=.1))
        self.boom(110, land - 18, at + 1.05, 12)
        self.shakes += [at + 1.15, at + 1.35]
        return self.everyone(at + 1.1)

    def scythe(self, at):
        c = Canvas(WIDTH, HEIGHT)
        for grow, blade, pole in ((1.5, INK, INK), (0, None, "#8A5230")):
            polygon(c, [(123 - grow, 20), (128 + grow, 20), (128 + grow, 143), (123 - grow, 143)], pole)
            polygon(c, [(130 + grow, 12 - grow), (92, 4 - grow), (52, 12 - grow), (18 - 2 * grow, 44 + grow), (56, 28 + grow), (94, 25 + grow), (130 + grow, 30 + grow)], blade or self.power[1])
        polygon(c, [(18, 44), (56, 28), (94, 25), (130, 30), (130, 26), (94, 20), (54, 23)], "#FFFFFF")
        polygon(c, [(130, 12), (92, 4), (52, 12), (34, 26), (54, 15), (92, 8), (130, 16)], self.power[0])
        self.layers.append(self.time.turn(c.svg(), at, at + 1.05, 80, -85, 125, 158, 22))
        for n, (start, stop) in enumerate(((0, .7), (.35, 1))):
            arc = Canvas(WIDTH, HEIGHT)
            outer = [(125 + 128 * math.cos(math.radians(a)), 158 - 128 * math.sin(math.radians(a))) for a in range(15, 166, 6)]
            inner = [(125 + (127 - (9 - n * 5) * math.sin(math.radians(a)) ** 2) * math.cos(math.radians(a)), 158 - (127 - (9 - n * 5) * math.sin(math.radians(a)) ** 2) * math.sin(math.radians(a))) for a in range(165, 14, -6)]
            polygon(arc, outer + inner, self.power[n])
            self.add(arc.svg(), (at + .78 + n * .12, at + .9 + n * .12))
        self.shakes += [at + .5, at + .8]
        return [(at + .35 + .5 * (240 - x) / 250, x, y) for x, y in self.slimes]

    def sun(self, at):
        frames = []
        for frame in range(2):
            c = Canvas(WIDTH, HEIGHT)
            for size, color in ((36, self.power[2]), (31, self.power[1])):
                points = [(60 + math.cos(i * math.tau / 28) * (size + (9 if (i + frame) % 2 else 0)), 60 + math.sin(i * math.tau / 28) * (size + (9 if (i + frame) % 2 else 0))) for i in range(28)]
                polygon(c, points, color)
            disc(c, 60, 60, 27, "#FFD873")
            disc(c, 58, 58, 21, "#FFFFFF")
            frames.append(f'<g class="{"ab"[frame]} fast">{c.svg()}</g>')
        self.layers.append(self.time.move(f'<g transform="translate(150 -112)">{"".join(frames)}</g>', at, at + 1.1, -100, self.ground + 38, 24))
        for n, (dx, late, size) in enumerate(((0, 0, 13), (-60, .15, 5), (62, .2, 5), (-20, .32, 6))):
            self.boom(110 + dx, self.ground - 14 + n % 2 * 8, at + 1.1 + late, size, "#FFF6CF")
        return self.everyone(at + 1.14)

    def swords(self, at):
        for n, x in enumerate((206, 26, 160, 72, 116)):
            c, foot, tall = Canvas(WIDTH, HEIGHT), self.ground + 4, 74 + (n == 4) * 22
            top = foot - tall
            polygon(c, [(x - 7, top + 20), (x + 8, top + 20), (x + 7, foot - 8), (x, foot + 2), (x - 6, foot - 8)], INK)
            polygon(c, [(x - 5, top + 20), (x, top + 20), (x, foot), (x - 5, foot - 9)], self.power[0])
            polygon(c, [(x, top + 20), (x + 6, top + 20), (x + 6, foot - 9), (x, foot)], self.power[1])
            c.rect(x - 13, top + 14, 28, 7, INK)
            c.rect(x - 12, top + 15, 26, 5, "#F5BC45")
            c.rect(x - 12, top + 15, 26, 1, "#FFF1B8")
            c.rect(x - 2, top + 2, 6, 12, INK)
            c.rect(x - 1, top + 3, 4, 11, "#5A2230")
            disc(c, x, top, 3, "#F5BC45")
            t = at + n * .24
            self.layers.append(self.time.move(f'<g transform="translate(0 -130)">{c.svg()}</g>', t, t + .2, 0, 130, 6, hold=1.75 - n * .24))
            self.boom(x, foot - 4, t + .2, 2.2 + (n == 4) * 7)
        return self.everyone(at + 1.2)

    def void(self, at):
        """The eclipse swallows the world, then a single cut lets the light back in."""
        self.layers.append(self.time.grow('<use href="#disc" fill="#020208"/>', at, at + .8, 202, 34, 1.5, 30, 14, hold=1.25))
        eyes = Canvas(WIDTH, HEIGHT)
        for side in (-1, 1):
            polygon(eyes, [(125 + side * 60, 48), (125 + side * 18, 76), (125 + side * 22, 82), (125 + side * 46, 72)], self.power[1])
            polygon(eyes, [(125 + side * 54, 54), (125 + side * 22, 76), (125 + side * 25, 79), (125 + side * 44, 70)], "#FFFFFF")
        self.add(eyes.svg(), (at + .85, at + 1.45), (at + 1.5, at + 1.6))
        for n, width in enumerate((1, 3, 9, 26)):
            self.add(cut(-60, 100 - n, 310, 56 + n, width, self.power), (at + 1.65 + n * .1, at + 1.75 + n * .1))
        self.boom(125, 78, at + 2.05, 16)
        return self.everyone(at + 2.1)
