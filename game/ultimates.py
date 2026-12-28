"""The ultimates: one for every title."""
import math
import random

from pixels import INK, Canvas
from shapes import HEIGHT, WIDTH, cut, disc, polygon, stroke
from skills import Skills


class Fight(Skills):
    def cuts(self, at):
        """Cut after cut, until the picture itself comes apart in slices."""
        rng, close = random.Random(4), at + 1.75
        self.away.append((at, close + .1))
        self.mood(at, close + .5)
        lines = []
        for n in range(15):
            t = at + .06 + n * .075
            cx, cy, angle, half = rng.randint(30, 200), rng.randint(40, 122), rng.uniform(-.9, .9) + (math.pi if n % 2 else 0), rng.randint(70, 130)
            dx, dy = math.cos(angle) * half, math.sin(angle) * half * .6
            lines.append((cx - dx, cy - dy, cx + dx, cy + dy))
            self.add(cut(*lines[-1], 2.6, self.power), (t, t + .2))
            self.add(cut(*lines[-1], .5, self.power), (t + .2, at + 1.28))
            if n % 2 == 0:
                self.add(f'<use href="#hero" x="{cx - self.x0 - 16}" y="{cy - self.y0 - 20}"/>', (t, t + .1))
        self.screen("#07060F", 1, (at + 1.22, close + .04))
        self.add("".join(cut(*line, 1.4, self.power) for line in lines), (at + 1.22, at + 1.34))
        for n in range(7):  # the slices
            x0, x1, slide = -70 + n * 48, -70 + (n + 1) * 48, (-1) ** n * (9 + n * 5 % 13)
            edge = "".join(f'<path d="M{x + 50} -20L{x - 14} 164" stroke="#FFFFFF" stroke-width="1.5"/>' for x in (x0, x1))
            piece = f'<clipPath id="slice{n}"><path d="M{x0 + 50} -20H{x1 + 50}L{x1 - 14} 164H{x0 - 14}z"/></clipPath><g clip-path="url(#slice{n})">{self.view(.15)}</g>{edge}'
            self.layers.append(self.time.path(piece, [(at + 1.34, 0, 0), (at + 1.42, slide * -.3, slide), (close - .06, slide * -.36, slide * 1.2), (close, 0, 0)], .04))
        self.screen("#FFFFFF", .9, (close + .02, close + .08))
        self.impact(close + .02, 112, 84, 7, 14)
        self.length = 2.3
        return self.everyone(close + .06)

    def hunt(self, at):
        """Eyes in the dark, then the whole pack comes through."""
        rng, run = random.Random(15), at + .75
        self.screen("#010D08", .88, (at, run + .15))
        self.screen("#010D08", .5, (run + .15, run + 1.5))
        for n in range(17):
            x, y, big, born = rng.randint(12, 230), rng.randint(22, 128), rng.choice((1, 1, 2, 3)), at + .04 + n * .03
            c = Canvas(WIDTH, HEIGHT)
            for side in (-1, 1):
                polygon(c, [(x + side * 5 * big, y - 2 * big), (x + side * big, y + big), (x + side * 2 * big, y + 2 * big), (x + side * 4 * big, y + big)], self.power[1] if n % 4 else "#FFE59A")
            self.add(c.svg(), (born, born + .22), (born + .27, run + .1))
        rows, colors = self.look
        shade = {"#FFFFFF": "#FFFFFF", "#D8D3C0": self.power[0], "#A09A88": self.power[1], "#5DFFB0": "#FFE59A"}
        bone = {(x, y): shade[colors[key]] for y, row in enumerate(rows[:20]) for x, key in enumerate(row) if key != "." and colors[key] in shade and 6 <= x < 26}
        ghost = Canvas(WIDTH, HEIGHT)
        for x, y in bone:
            ghost.rect((x - 6) * 6 - 2, y * 6 + 10, 10, 10, "#0B2A22")
        for (x, y), color in bone.items():
            ghost.rect((x - 6) * 6, y * 6 + 12, 6, 6, color)
        self.layers.append(f'<defs><g id="beast">{ghost.svg()}</g></defs>')
        flames = []
        for frame in range(2):
            c = Canvas(WIDTH, HEIGHT)
            for i in range(11):
                y, long = 22 + i * 9, 70 + (i * 37 + frame * 23) % 60
                for size, color in ((8, self.power[2]), (5, self.power[1]), (2, "#FFFFFF")):
                    polygon(c, [(96, y - size), (96 + long * (.5 + size / 16), y - 3 + frame * 4), (96, y + size)], color)
            flames.append(f'<g class="{"ab"[frame]} fast">{c.svg()}</g>')
        for late, size, top, seconds in ((0, .42, 74, .8), (.16, .34, 20, .75), (.3, .5, 62, .8), (.42, .38, 34, .7), (.5, 1, 0, 1)):
            t = run + late
            self.layers.append(self.time.move(f'<g transform="translate(256 {top}) scale({size})">{"".join(flames)}<g class="gallop"><use href="#beast"/></g></g>', t, t + seconds, -300 - 330 * size, 0, 34))
        hits = [(run + .62 + (240 - x) / 420, x, y) for x, y in self.slimes]
        for t, x, y in hits:
            self.rubble(t, x + 4, y, 7, 70)
            self.shock(t, x + 4, y + 4, 2.6)
        self.jolts += [(run + .1, 3), (run + .55, 7), (run + .9, 6)]
        self.mood(run, run + 1.6, 26)
        self.length = 2.5
        return hits

    def moon(self, at):
        """The moon comes down, and breaks."""
        c, land, cx, hit = Canvas(120, 120), self.ground - 10, 110, at + 1.2
        for radius, dx, color in ((56, 0, self.power[1]), (53, 0, "#DCEEFF"), (46, -5, "#FFFFFF")):
            disc(c, 60 + dx, 60 + dx, radius, color)
        for x, y, r in ((40, 40, 10), (78, 32, 7), (74, 76, 12), (36, 78, 6), (56, 58, 5), (92, 58, 5), (58, 100, 6)):
            disc(c, x, y, r, "#A9C8E6")
            disc(c, x + 1, y + 2, max(1, r - 2), "#CFE4F7")
        self.screen("#030818", .55, (at, hit))
        self.mood(at, hit + 1.2, 26)
        for n in range(16):  # the air burns behind it
            x, long, t = cx - 52 + n * 7, 40 + n * 29 % 60, at + .2 + n * 13 % 8 * .05
            self.layers.append(self.time.path(f'<rect x="{x}" y="{-long}" width="{2 + n % 3}" height="{long}" fill="{self.power[n % 2]}" opacity=".75"/>', [(t, 0, -40), (hit, 0, land - 30)]))
        for n in range(6):
            wide = 10 + n * 9
            self.add(f'<rect x="{cx - wide}" y="{land + 8}" width="{2 * wide}" height="4" fill="#05051A" opacity=".7"/>', (at + n * .2, at + .2 + n * .2))
        self.layers.append(self.time.path(c.svg(), [(at, cx - 60, -150), (at + .5, cx - 60, -96), (at + .9, cx - 60, -40), (hit, cx - 60, land - 92)], .02))
        self.screen("#FFFFFF", 1, (hit + .01, hit + .1))
        for start, stop, half in ((.1, .18, 70), (.18, .26, 58), (.26, .34, 40), (.34, .42, 22), (.42, .5, 8)):
            self.add("".join(f'<rect x="{cx - round(half * size)}" y="-10" width="{2 * round(half * size)}" height="{land + 20}" fill="{color}" opacity="{opacity}"/>' for size, color, opacity in ((1.3, self.power[2], .4), (1, self.power[1], .7), (.6, "#FFFFFF", .95))), (hit + start, hit + stop))
        self.impact(hit + .08, cx, land - 14, 9, 24)
        for n in range(3):
            self.shock(hit + .15 + n * .14, cx, land + 6, 6, .25)
        self.jolts.append((hit + .45, 4))
        self.length = 2.6
        return [(hit + .12 + abs(x + 4 - cx) / 500, x, y) for x, y in self.slimes]

    def scythe(self, at):
        """The reaper stands up behind the mountains and mows the sky off the earth. Everything's soul leaves through the gap."""
        cx, sweep, part = 118, at + 1.12, at + 1.78
        shut = part + 1
        self.screen("#0C0524", .72, (at, part))
        self.mood(at, shut + .5, 22)
        moon = Canvas(WIDTH, HEIGHT)
        for radius, color in ((60, "#3A2478"), (56, self.power[2]), (50, self.power[1]), (44, "#D8C8FF")):
            disc(moon, cx, 62, radius, color)
        for x, y, r in ((96, 44, 8), (140, 78, 10), (134, 36, 5), (100, 84, 6)):
            disc(moon, x, y, r, "#B8A2F0")
        self.layers.append(self.time.path(moon.svg(), [(at, 0, 90), (at + .45, 0, 0), (part, 0, 0)]))
        giant = f'<g style="filter:brightness(.42) saturate(1.5)"><g transform="translate({cx} 150) scale(3.5) translate({-self.x0 - 16} {-self.ground})"><use href="#hero"/></g></g>'
        self.layers.append(self.time.path(giant, [(at + .1, 0, 140), (at + .62, 0, 0), (at + .72, 0, 3), (part, 0, 0)]))
        for start, stop, size in ((.66, .74, 2), (.74, .8, 6), (.8, part - at, 4)):
            eyes = Canvas(WIDTH, HEIGHT)
            for side, x in ((-1, 92), (1, 114)):
                y = 150 - round(27.5 * 3.5)
                polygon(eyes, [(x + side * 9, y - size), (x - side * 5, y + 2), (x + side * 2, y + size), (x + side * 8, y + 1)], self.power[1])
                polygon(eyes, [(x + side * 7, y - size + 1), (x - side * 3, y + 2), (x + side * 2, y + size - 1), (x + side * 6, y + 1)], "#FFFFFF")
            self.add(eyes.svg(), (at + start, at + stop))
        fog = Canvas(WIDTH + 80, 60)
        for n in range(24):
            disc(fog, n * 14, 34 - n * 7 % 11, 13 + n % 4 * 2, "#2A1A5A" if n % 2 else "#3B2878")
        self.layers.append(self.time.path(f'<g opacity=".8" transform="translate(-10 104)">{fog.svg()}</g>', [(at + .1, 0, 30), (at + .5, -14, 0), (part, -44, 0)]))

        c = Canvas(WIDTH, HEIGHT)
        for grow, blade, pole in ((2, INK, INK), (0, None, "#8A5230")):
            polygon(c, [(122 - grow, 14), (129 + grow, 14), (129 + grow, 143), (122 - grow, 143)], pole)
            polygon(c, [(132 + grow, 10 - grow), (92, 1 - grow), (48, 9 - grow), (8 - 2 * grow, 48 + grow), (50, 29 + grow), (92, 26 + grow), (132 + grow, 32 + grow)], blade or self.power[1])
        polygon(c, [(8, 48), (50, 29), (92, 26), (132, 32), (132, 27), (92, 20), (48, 22)], "#FFFFFF")
        polygon(c, [(132, 10), (92, 1), (48, 9), (28, 26), (50, 13), (92, 6), (132, 15)], self.power[0])
        for y in range(40, 140, 16):
            c.rect(121, y, 9, 3, self.power[0])
        disc(c, 126, 20, 7, INK)
        disc(c, 126, 20, 5, "#FFE59A")
        self.layers.append(self.time.turn(c.svg(), at + .62, at + .98, 40, 78, 125, 158, 8))
        self.layers.append(self.time.turn(c.svg(), at + .98, sweep, 78, 84, 125, 158, 4))
        self.layers.append(self.time.turn(c.svg(), sweep, sweep + .2, 84, -100, 125, 158, 7))
        for n in range(4):  # the light the blade leaves behind
            arc, thin = Canvas(WIDTH, HEIGHT), (30, 22, 12, 5)[n]
            for size, color in ((1, self.power[2]), (.7, self.power[1]), (.4, "#FFFFFF")):
                outer = [(125 + 150 * math.cos(math.radians(a)), 158 - 146 * math.sin(math.radians(a))) for a in range(4, 177, 4)]
                inner = [(125 + (150 - thin * size * math.sin(math.radians(a))) * math.cos(math.radians(a)), 158 - (146 - thin * size * math.sin(math.radians(a))) * math.sin(math.radians(a))) for a in range(176, 3, -4)]
                polygon(arc, outer + inner, color)
            self.add(arc.svg(), (sweep + .08 + n * .08, sweep + .16 + n * .08))
        self.screen("#FFFFFF", .7, (sweep + .1, sweep + .15))
        self.jolts += [(sweep + .1, 6), (part, 9), (shut, 7)]

        curve = "M-30 62Q125 134 280 62"
        ray = lambda wide: "".join(f'<path d="{curve}" fill="none" stroke="{color}" stroke-width="{size}"/>' for size, color in ((wide + 5, self.power[2]), (wide + 2, self.power[1]), (wide, "#FFFFFF")))
        for k in range(8):
            t = sweep + .26 + k * .05
            self.add(f'<g transform="translate(0 {(-1) ** k * (1 + k // 4)})">{ray(1 + k // 3)}</g>', (t, t + .05 if k < 7 else part))
        self.screen("#060312", 1, (part, shut + .02))
        stars, rng = Canvas(WIDTH, HEIGHT), random.Random(3)
        for _ in range(110):
            stars.dot(rng.randrange(WIDTH), rng.randrange(HEIGHT), rng.choice(self.power))
        self.add(stars.svg(), (part, shut))
        for opacity, first, last in ((1, 0, .08), (.6, .08, .16), (.3, .16, .24)):
            self.screen(self.power[0], opacity, (part + first, part + last))
        wisp = Canvas(24, 40)
        for y, size, color in ((26, 3, self.power[2]), (20, 5, self.power[2]), (9, 8, self.power[2]), (18, 3, self.power[1]), (9, 6, self.power[1]), (8, 4, "#FFFFFF")):
            disc(wisp, 9, y, size, color)
        for x in (6, 11):
            wisp.rect(x, 7, 2, 4, INK)
        self.layers.append(f'<defs><g id="wisp">{wisp.svg()}</g></defs>')
        for name, edge, drop in (("heaven", "V-60H-30z", -1), ("earth", "V220H-30z", 1)):
            half = f'<clipPath id="{name}"><path d="{curve}{edge}"/></clipPath><g clip-path="url(#{name})">{self.view(.12, False)}</g>{ray(3)}'
            far = -42 if drop < 0 else 26
            self.layers.append(self.time.path(half, [(part, 0, 2 * drop), (part + .07, 0, far * .8), (part + .2, 0, far), (shut - .1, 0, far * 1.06), (shut, 0, 0)], .03))
        for n in range(30):
            t, x, big = part + .04 + n * .024, rng.randint(4, 226), rng.choice((.5, .7, 1, 1.3))
            self.layers.append(self.time.zoom('<use href="#wisp"/>', [(t + .7 * k / 5, x + round(9 * math.sin(k * 1.5 + n)), 118 - 34 * k, big, 0) for k in range(6)]))
        self.rubble(part, cx, 96, 16, 120)
        self.shock(part, cx, 90, 6, .5)
        self.screen("#FFFFFF", .85, (shut, shut + .06))
        self.impact(shut + .02, cx, 96, 6, 8)
        self.length = 3.1
        return self.everyone(part + .06, .06)

    def swords(self, at):
        """The crown appears, and its swords come down one after another."""
        cx, last = 116, at + 1.5
        self.screen("#1E0410", .6, (at, last + .7))
        self.mood(at, last + 1, 24)
        crown, gold = Canvas(110, 70), ("#8A5A1C", "#F5BC45", "#FFF1B8")
        for grow, color in ((3, INK), (0, gold[1])):
            polygon(crown, [(12 - grow, 56 + grow), (6 - grow, 18 - grow * 2), (28, 36 - grow), (36, 8 - grow * 2), (46, 34 - grow), (55, 1 - grow), (64, 34 - grow), (74, 8 - grow * 2), (82, 36 - grow), (104 + grow, 18 - grow * 2), (98 + grow, 56 + grow)], color)
        polygon(crown, [(55, 4), (64, 36), (74, 12), (82, 38), (101, 24), (96, 46), (55, 46)], "#D9962E")
        for x, y, w, h, color in ((10, 46, 90, 12, INK), (12, 47, 86, 10, gold[1]), (12, 47, 86, 2, gold[2]), (12, 55, 86, 2, gold[0])):
            crown.rect(x, y, w, h, color)
        for x, y, r in ((6, 16, 4), (36, 7, 4), (55, 4, 5), (74, 7, 4), (104, 16, 4)):
            disc(crown, x, y, r, INK)
            disc(crown, x, y, r - 1, self.power[1])
            crown.rect(x - 1, y - 2, 2, 2, "#FFFFFF")
        for x in (24, 40, 55, 70, 86):
            polygon(crown, [(x - 4, 52), (x, 48), (x + 4, 52), (x, 56)], self.power[1] if x != 55 else "#FFFFFF")
        beams = []
        for frame in range(2):
            c = Canvas(WIDTH, HEIGHT)
            for k in range(14):
                angle = (k + frame * .5) * math.tau / 14
                polygon(c, [(cx, 40), (cx + 240 * math.cos(angle - .06), 40 + 240 * math.sin(angle - .06)), (cx + 240 * math.cos(angle + .06), 40 + 240 * math.sin(angle + .06))], self.power[2] if k % 2 else "#A8283A")
            beams.append(f'<g class="{"ab"[frame]} fast">{c.svg()}</g>')
        self.add(f'<g opacity=".5">{"".join(beams)}</g>', (at, last))
        self.layers.append(self.time.path(crown.svg(), [(at, cx - 55, -80), (at + .28, cx - 55, 14), (at + .36, cx - 55, 8), (last - .1, cx - 55, 5), (last + .02, cx - 55, 22), (last + .9, cx - 55, 22)]))
        for n, x in enumerate((206, 26, 184, 50, 160, 74, cx)):
            boss = n == 6
            c, foot, tall = Canvas(WIDTH, HEIGHT), round(self.floor(x)) + 4, 74 + boss * 14
            top, wide = foot - tall, 1.7 if boss else 1
            polygon(c, [(x - 7 * wide, top + 20), (x + 8 * wide, top + 20), (x + 7 * wide, foot - 8), (x, foot + 2), (x - 6 * wide, foot - 8)], INK)
            polygon(c, [(x - 5 * wide, top + 20), (x, top + 20), (x, foot), (x - 5 * wide, foot - 9)], self.power[0])
            polygon(c, [(x, top + 20), (x + 6 * wide, top + 20), (x + 6 * wide, foot - 9), (x, foot)], self.power[1])
            c.rect(x - 13, top + 14, 28, 7, INK)
            c.rect(x - 12, top + 15, 26, 5, "#F5BC45")
            c.rect(x - 12, top + 15, 26, 1, "#FFF1B8")
            c.rect(x - 2, top + 2, 6, 12, INK)
            c.rect(x - 1, top + 3, 4, 11, "#5A2230")
            disc(c, x, top, 3, "#F5BC45")
            t = last if boss else at + .5 + n * .14
            hover = -104 + n * 5
            keys = [(t, 0, -170), (t + .13, 0, 0)] if boss else [(at + .3 + n * .03, 0, -170), (at + .42 + n * .03, 0, hover), (t, 0, hover - 6), (t + .1, 0, 0)]
            self.layers.append(self.time.path(c.svg(), keys, last + .9 - t))
            if boss:
                self.screen("#FFFFFF", .85, (t + .12, t + .18))
                self.impact(t + .13, x, foot - 6, 9, 18)
                self.shock(t + .3, x, foot, 6, .3)
            else:
                self.shock(t + .1, x, foot, 1.8, .4)
                self.rubble(t + .1, x, foot - 4, 3, 50)
                self.jolts.append((t + .1, 3))
        cracks, rng = Canvas(WIDTH, HEIGHT), random.Random(5)
        for side in (-1, 1):
            for drop in (0, 9):
                line = [(cx + side * 6, self.floor(cx) + 4)]
                while 0 < line[-1][0] < WIDTH:
                    line.append((line[-1][0] + side * rng.randint(10, 20), self.floor(line[-1][0]) + 6 + drop + rng.randint(-4, 6)))
                for thick, color in ((5, "#2A0810"), (3, self.power[1]), (1, "#FFE59A")):
                    stroke(cracks, line, thick, color, 1)
        self.add(cracks.svg(), (last + .14, last + 1))
        self.length = 2.7
        return self.outward(last + .16, cx, 500)

    def waltz(self, at):
        """Six shadows dance around the slimes, then all strike the middle."""
        cx, cy, dancers, rng = 112, 88, 6, random.Random(8)
        self.away.append((at, at + 1.95))
        floor = Canvas(WIDTH, HEIGHT)
        for reach, thick, color in ((96, 3, self.power[2]), (90, 1, self.power[1]), (62, 1, self.power[2])):
            stroke(floor, [(cx + reach * math.cos(a * math.tau / 60), cy + 18 + reach * .3 * math.sin(a * math.tau / 60)) for a in range(61)], thick, color)
        self.add(floor.svg(), (at, at + 1.4))
        disc_of_night = Canvas(WIDTH, HEIGHT)
        for radius, color in ((58, "#2A1048"), (54, self.power[2]), (48, "#7A3CB4"), (44, "#8E4CCB")):
            disc(disc_of_night, cx, 62, radius, color)
        self.layers.append(self.time.path(f'<g opacity=".75">{disc_of_night.svg()}</g>', [(at, 0, 80), (at + .4, 0, 0), (at + 1.84, 0, 0)]))
        for step in range(13):
            turn = step * .19 + (step / 12) ** 2
            spots = sorted((cy + 26 * math.sin(turn + n * math.tau / dancers), cx + 84 * math.cos(turn + n * math.tau / dancers)) for n in range(dancers))
            self.add("".join(f'<use href="#hero" x="{round(x) - self.x0 - 16}" y="{round(y) - self.y0 - 20}"/>' for y, x in spots), (at + step * .105, at + (step + 1) * .105))
        for i in range(16):
            x, y = rng.randint(20, 210), rng.randint(20, 60)
            self.layers.append(self.time.move(f'<rect x="{x}" y="{y}" width="3" height="2" fill="{self.power[i % 2]}"/>', at + i * .05, at + .9 + i * .05, rng.randint(-24, 24), 66, 14))
        for n in range(dancers):
            t, angle = at + 1.4 + n * .055, n * math.pi / dancers + .2
            dx, dy = math.cos(angle) * 125, math.sin(angle) * 80
            self.add(cut(cx - dx, cy - dy, cx + dx, cy + dy, 3, self.power), (t, at + 1.85))
        self.boom(cx, cy, at + 1.82, 13)
        self.shakes += [at + 1.4, at + 1.85]
        self.mood(at, at + 2.6, 30)
        self.impact(at + 1.84, cx, cy, 9, 18)
        self.length = 2.4
        return self.everyone(at + 1.85)

    def dawn(self, at):
        """The sun comes up behind the hills and burns the night away."""
        cx, line, frames, rays = 112, self.ground + 2, [], []
        for frame in range(2):
            c = Canvas(WIDTH, 200)
            for size, color in ((66, self.power[2]), (59, self.power[1])):
                polygon(c, [(cx + math.cos(i * math.tau / 32) * (size + (9 if (i + frame) % 2 else 0)), 90 + math.sin(i * math.tau / 32) * (size + (9 if (i + frame) % 2 else 0))) for i in range(32)], color)
            disc(c, cx, 90, 53, "#FFD873")
            disc(c, cx, 90, 45, "#FFF6CF")
            disc(c, cx, 90, 37, "#FFFFFF")
            frames.append(f'<g class="{"ab"[frame]} fast">{c.svg()}</g>')
            c = Canvas(WIDTH, HEIGHT)
            for n in range(14):
                angle = math.pi + (n + frame * .5) * math.pi / 13
                polygon(c, [(cx, line - 20)] + [(cx + math.cos(angle + side) * 260, line - 20 + math.sin(angle + side) * 260) for side in (-.055, .055)], ("#FFB03C", "#FF7A2C")[n % 2])
            rays.append(f'<g class="{"ab"[frame]} fast">{c.svg()}</g>')
        self.add(f'<g opacity=".55">{"".join(rays)}</g>', (at + .5, at + 1.75))
        rising = self.time.move(f'<g transform="translate(0 {line - 20})">{"".join(frames)}</g>', at, at + .95, 0, -86, 22, hold=.85)
        self.layers.append(f'<clipPath id="hills"><rect width="{WIDTH}" height="{line}"/></clipPath><g clip-path="url(#hills)">{rising}</g>')
        for side in (-1, 1):  # a wall of fire runs out to both sides
            c = Canvas(60, 60)
            for size, color in ((1, self.power[2]), (.72, self.power[1]), (.42, "#FFFFFF")):
                for n in range(5):
                    polygon(c, [(6 + n * 10 - 9 * size, 58), (6 + n * 10 - side * 5, 58 - (52 - abs(n - 2) * 9) * size), (6 + n * 10 + 9 * size, 58)], color)
            self.layers.append(self.time.path(c.svg(), [(at + 1.1 + .6 * i / 8, cx - 30 + side * 170 * i / 8, self.floor(cx + side * 170 * i / 8) - 57) for i in range(9)]))
        self.add(f'<rect width="{WIDTH}" height="{HEIGHT}" fill="#FFF6CF" opacity=".75"/>', (at + 1.05, at + 1.12))
        self.shakes += [at + .3, at + .7, at + 1.1, at + 1.4]
        self.mood(at + .3, at + 2.4, 32)
        self.impact(at + 1.1, cx, line - 24, 9, 20)
        self.jolts.append((at + 1.45, 5))
        self.length = 2.3
        return [(at + 1.1 + .6 * abs(x + 4 - cx) / 170, x, y) for x, y in self.slimes]

    def true_form(self, pose):
        """What Zero Light looks like when it stops pretending: horns, claws, a drawn blade and a body that ends in smoke.

        Poses 0 and 1 beat the wings with the blade held high; 2 is the end of the cut.
        """
        beat, done = min(pose, 1), pose == 2
        c, body, cx = Canvas(200, 150), Canvas(200, 150), 100
        lift = beat * 2
        both = lambda points: ([(cx + x, y) for x, y in points], [(cx - x, y) for x, y in points])
        for grow, color in ((2.6, self.power[2]), (1.3, self.power[1]), (0, "#FFFFFF")):  # wings, a long row and a short one
            for side in (-1, 1):
                for n in range(12):
                    row, k = divmod(n, 7)
                    angle = math.radians((-74 + k * 15 if not row else -52 + k * 19) + beat * (12 - k * 1.5))
                    long, wide = ((56, 68, 84, 88, 76, 58, 42)[k] if not row else (44, 52, 50, 42, 32)[k]) + grow * 2, 4.6 - k * .3
                    root = cx + side * 9, 66 + k * 1.8
                    along, across = (side * math.cos(angle), math.sin(angle)), (-side * math.sin(angle), math.cos(angle))
                    size = (wide if grow else wide * (.3 if row else .4)) + grow
                    bend = root[0] + along[0] * long * .62, root[1] + along[1] * long * .62 - 3
                    polygon(c, [root, (bend[0] + across[0] * size, bend[1] + across[1] * size), (root[0] + along[0] * long, root[1] + along[1] * long), (bend[0] - across[0] * size, bend[1] - across[1] * size)], color)
        # the silhouette
        for x, y, tip, wide in ((-15, 74, (-50, 122), 8), (15, 74, (50, 122), 8), (-9, 80, (-27, 137), 8), (9, 80, (27, 137), 8), (0, 82, (0, 147), 9)):
            sway = (3 if beat else -3) * (1 if x >= 0 else -1)
            middle = cx + (x + tip[0]) / 2 + sway * 1.5 - (tip[0] * .16), (y + tip[1]) / 2 + 4
            polygon(body, [(cx + x - wide, y), (cx + x + wide, y), (middle[0] + wide * .7, middle[1]), (cx + tip[0] + sway, tip[1]), (middle[0] - wide * .7, middle[1])], INK)
        for shape in ([(0, 60), (17, 60), (15, 72), (9, 84), (12, 92), (0, 94)], [(5, 58), (17, 57), (36, 46), (30, 58), (39, 62), (27, 66), (20, 73), (6, 68)],
                      [(0, 34), (6, 35), (10, 40), (11, 48), (7, 56), (0, 62)], [(6, 41), (13, 35), (17, 25), (13, 9), (24, 20), (27, 33), (19, 45), (10, 49)], [(0, 38), (0, 25), (4, 36)], [(9, 50), (19, 50), (14, 55), (8, 56)]):
            for half in both(shape):
                polygon(body, half, INK)
        stroke(body, [(cx - 26, 62), (cx - 42, 74 - lift), (cx - 57, 65 - lift)], 9, INK, 6)
        if not done:
            stroke(body, [(cx + 26, 62), (cx + 43, 68 - lift), (cx + 53, 52 - lift)], 9, INK, 7)
        for tip in ((-73, 55), (-76, 63), (-73, 72), (-64, 78)):
            stroke(body, [(cx - 57, 65 - lift), (cx + tip[0] + 5, tip[1] - lift + 1), (cx + tip[0], tip[1] - lift + 3)], 4, INK, 1)
        blade = lambda size: [(cx + 50 - size * .8, 56 - lift + size), (cx + 53 - size * 1.5, 46 - lift), (cx + 72 - size, 16), (cx + 88 + size * .4, 7 - size), (cx + 82 + size, 22), (cx + 61 + size * 1.5, 50 - lift), (cx + 56 + size, 58 - lift + size)]
        if not done:
            for size, color in ((5, self.power[2]), (3, self.power[1]), (0, "#FFFFFF")):
                polygon(c, blade(size), color)
        spots = [(x, y) for y, row in enumerate(body.grid) for x, color in enumerate(row) if color]
        for size, color in ((4, self.power[2]), (3, self.power[1]), (1, "#FFFFFF")):
            for x, y in spots:
                for dx in range(-size, size + 1):
                    c.rect(x + dx, y - size + abs(dx), 1, 2 * (size - abs(dx)) + 1, color)
        for x, y in spots:
            c.dot(x, y, "#07060F")
        # light inside the armour
        inside = set(spots)
        detail = Canvas(200, 150)
        for shape in ([(18, 70), (31, 62)], [(20, 60), (32, 51)], [(5, 66), (13, 64)], [(5, 76), (12, 71)], [(4, 84), (9, 79)], [(14, 40), (20, 31), (17, 17)], [(17, 41), (23, 30)], [(10, 92), (17, 108), (25, 126)], [(16, 82), (30, 98), (42, 113)], [(3, 98), (2, 116), (1, 134)]):
            for half in both(shape):
                stroke(detail, half, 1, self.power[2])
        for shape in ([(2, 80), (6, 71), (16, 66), (28, 58)], [(0, 90), (0, 112)]):
            for half in both(shape):
                stroke(detail, half, 1, self.power[1])
        for size, color in ((7, self.power[2]), (5, self.power[1]), (3, "#FFFFFF")):
            polygon(detail, [(cx, 74 - size * 1.3), (cx + size, 74), (cx + .5, 74 + size * 1.5), (cx - size, 74)], color)
        for grow, color in ((1, self.power[1]), (0, "#FFFFFF")):
            for half in both([(2 - grow, 50), (10 + grow, 43 - grow), (9 + grow, 48 + grow), (4, 52 + grow)]):
                polygon(detail, half, color)
        polygon(detail, [(cx, 37), (cx + 2, 41), (cx + .5, 46), (cx - 1.5, 41)], self.power[1])
        for y, row in enumerate(detail.grid):
            for x, color in enumerate(row):
                if color and (x, y) in inside:
                    c.dot(x, y, color)
        if done:  # the arm has swung across the body
            for size, color in ((17, self.power[2]), (13, self.power[1]), (8, "#FFFFFF")):
                stroke(c, [(cx + 2, 96), (cx - 38, 118), (cx - 82, 143)], size, color, max(1, size - 9))
            for size, color in ((6, self.power[2]), (4, self.power[1]), (2, "#FFFFFF"), (0, "#07060F")):
                stroke(c, [(cx + 27, 62), (cx + 36, 82), (cx + 5, 95)], 9 + size, color, 7 + size)
        return c.svg()

    def void(self, at):
        """Eyes open in the sky, everything is gone, Zero Light flies out of the frame and cuts the darkness open."""
        time, tall = self.time, 278  # this one covers the panels too
        start, slash, opened = at + 1.4, at + 2.72, at + 3.74
        out = self.outside

        def eyes(share, glance=0):
            c = Canvas(WIDTH, HEIGHT)
            for side in (-1, 1):
                for grow, color in ((3, self.power[2]), (1.5, self.power[1]), (0, "#FFFFFF")):
                    inner, outer = 125 + side * (17 - grow), 125 + side * (84 + grow * 2)
                    polygon(c, [(outer, 74 - 38 * share - grow), (125 + side * 40, 74 - 8 * share - grow), (inner, 74 + 10 * share), (125 + side * 32, 76 + 17 * share + grow), (125 + side * 62, 75 + 8 * share + grow)], color)
                if share > .9:
                    x = 125 + side * 47 + glance
                    polygon(c, [(x, 60), (x + 5, 74), (x, 89), (x - 5, 74)], INK)
                    c.rect(x - 1, 70, 2, 6, self.power[1])
            return c.svg()
        dark = '<rect y="-5" width="250" height="290" fill="#020208"/>'
        self.screen("#020208", .6, (at, at + 1.05))
        for body, first, last in ((eyes(.05), .1, .22), (eyes(.4), .22, .3), (eyes(1), .3, .5), (eyes(1, -6), .5, .64), (eyes(1, 6), .64, .78), (eyes(1), .78, 1.16), (eyes(.4), 1.16, 1.22), (eyes(.05), 1.22, 1.28)):
            out.append((1, time.show(body, (at + first, at + last))))
        out.append((0, time.grow('<use href="#disc" fill="#020208"/>', at + .82, at + 1.04, 202, 34, 1.5, 40, 8)))
        out.append((0, time.show(dark, (at + 1.03, opened))))

        shapes = [f'<g id="light{beat}"><g transform="translate(-100 -64)">{self.true_form(beat)}</g></g>' for beat in range(3)]
        out.append((0, f"<defs>{''.join(shapes)}</defs>"))
        flying = '<g class="a fast"><use href="#light0"/></g><g class="b fast"><use href="#light1"/></g>'

        rng = random.Random(17)
        for n in range(44):  # streaks rush past
            angle, t = rng.uniform(0, 360), start + .1 + n * .03
            streak = time.move(f'<rect x="0" y="0" width="{rng.randint(16, 60)}" height="{1 + n % 3}" fill="{("#FFFFFF", *self.power[1:])[n % 3]}"/>', t, t + .3, 260, 0, 9)
            out.append((1, f'<g transform="translate(125 139) rotate({angle:.0f}) translate(24 0)">{streak}</g>'))
        keys = [(0, 125, 96, .06, 0), (.16, 104, 90, .16, -8), (.36, 54, 104, .42, -20), (.6, 150, 188, .85, 16), (.82, 132, 128, 1.45, 4), (.92, 125, 130, 1.36, 0), (1.22, 125, 132, 1.5, 0), (1.32, 125, 126, 1.42, 7)]
        for late, opacity in ((.12, .22), (.06, .42), (0, 1)):
            places = [(start + t + (late if t < 1.2 else 0), x, y, size, turn) for t, x, y, size, turn in keys]
            out.append((2, f'<g opacity="{opacity}">{time.zoom(flying, places)}</g>'))
        landed = '<use href="#light2"/>'
        for opacity, first, last in ((1, 0, .8), (.5, .8, .86), (.2, .86, .92)):
            places = [(slash + first, 125 - first * 5, 138 + first * 5, 1.52, -9), (slash + last, 125 - last * 5, 138 + last * 5, 1.52, -9)]
            out.append((2, f'<g opacity="{opacity}">{time.zoom(landed, places)}</g>'))
        for n in range(3):  # it spreads its wings
            t, ring = start + .9 + n * .07, Canvas(100, 100)
            for thick, color in ((3, self.power[1]), (1, "#FFFFFF")):
                stroke(ring, [(50 + 44 * math.cos(a * math.tau / 60), 50 + 44 * math.sin(a * math.tau / 60)) for a in range(61)], thick, color)
            out.append((1, time.grow(f'<g transform="translate(-50 -50)">{ring.svg()}</g>', t, t + .34, 125, 139, .4, 4.6, 9)))
        # it raises the blade, a glint, and one cut from corner to corner
        glint = Canvas(60, 60)
        for reach, color in ((26, self.power[1]), (16, "#FFFFFF")):
            for dx, dy in ((1, 0), (0, 1)):
                polygon(glint, [(30 - reach * dx - 1.5 * dy, 30 - reach * dy - 1.5 * dx), (30 + 2.5 * dy, 30 - 2.5 * dx), (30 + reach * dx + 1.5 * dy, 30 + reach * dy + 1.5 * dx), (30 - 2.5 * dy, 30 + 2.5 * dx)], color)
        out.append((3, time.grow(f'<g transform="translate(-30 -30)">{glint.svg()}</g>', slash - .2, slash - .04, 238, 58, .2, 1.7, 5)))
        a, b = (285, 5), (-35, 273)
        length = math.dist(a, b)
        along, away = ((b[0] - a[0]) / length, (b[1] - a[1]) / length), ((b[1] - a[1]) / length, -(b[0] - a[0]) / length)  # `away` points down and right
        point = lambda share, off: (a[0] + (b[0] - a[0]) * share + away[0] * off, a[1] + (b[1] - a[1]) * share + away[1] * off)
        for first, last, reach, fat in ((0, .05, .55, 1), (.05, .12, 1, 1), (.12, .18, 1, .6), (.18, .24, 1, .25)):
            c = Canvas(WIDTH, tall)
            for size, color in ((1, self.power[2]), (.78, self.power[1]), (.5, "#FFFFFF")):
                steps = [reach * k / 30 for k in range(31)]
                polygon(c, [point(k, 58 * math.sin(math.pi * k)) for k in steps] + [point(k, (58 - 50 * size * fat) * math.sin(math.pi * k)) for k in reversed(steps)], color)
            out.append((3, time.show(c.svg(), (slash + first, slash + last))))
        line = lambda wide, color: f'<path d="M{a[0]} {a[1]}L{b[0]} {b[1]}" stroke="{color}" stroke-width="{wide}"/>'
        out.append((3, time.show(f'<rect y="-5" width="{WIDTH}" height="{tall + 10}" fill="#FFFFFF" fill-opacity=".85"/>', (slash + .05, slash + .1))))
        ray = lambda wide: line(wide + 4, self.power[2]) + line(wide + 2, self.power[1]) + line(wide, "#FFFFFF")
        beats = [(.1, .2, 6, 0), (.2, .3, 3, 0)] + [(.3 + k * .05, .35 + k * .05, 1 + k // 4, (-1) ** k * (1 + k // 5)) for k in range(12)] + [(.9, opened - slash, 1, 0)]
        for first, last, wide, off in beats:  # the cut hums, louder and louder, then holds its breath
            out.append((3, time.show(f'<g transform="translate({away[0] * off:.1f} {away[1] * off:.1f})">{ray(wide)}</g>', (slash + first, slash + last))))
        cracks = []
        for n in range(15):
            x, y = point(.12 + n * .054 + rng.uniform(-.02, .02), 0)
            side, path = (-1) ** n, [(x, y)]
            for _ in range(rng.randint(3, 5)):
                x, y = x + away[0] * side * rng.randint(9, 20) + along[0] * rng.randint(-15, 15), y + away[1] * side * rng.randint(9, 20) + along[1] * rng.randint(-15, 15)
                path.append((x, y))
            cracks.append(path)
        for first, last, share in ((.42, .56, .3), (.56, .7, .6), (.7, opened - slash, 1)):
            c = Canvas(WIDTH, tall)
            for thick, color in ((4, self.power[2]), (2, self.power[1]), (1, "#FFFFFF")):
                for path in cracks:
                    stroke(c, path[:max(2, round(len(path) * share))], thick, color, 1)
            out.append((3, time.show(c.svg(), (slash + first, slash + last))))
        # the darkness comes apart along the cut, and the world is behind it
        for side in (-1, 1):
            far = [(x + along[0] * more + away[0] * side * deep, y + along[1] * more + away[1] * side * deep) for (x, y), more, deep in ((a, -300, 0), (b, 300, 0), (b, 300, 600), (a, -300, 600))]
            half = (f'<path fill="#020208" d="M{"L".join(f"{x:.0f} {y:.0f}" for x, y in far)}z"/>'
                    + "".join(f'<path d="M{far[0][0]:.0f} {far[0][1]:.0f}L{far[1][0]:.0f} {far[1][1]:.0f}" stroke="{color}" stroke-width="{wide}"/>' for wide, color in ((12, self.power[2]), (8, self.power[1]), (4, "#FFFFFF"))))
            out.append((2, time.path(half, [(opened + late, away[0] * side * gap, away[1] * side * gap) for late, gap in ((0, 4), (.04, 24), (.1, 30), (.18, 33), (.26, 62), (.36, 122), (.48, 215))])))
        for opacity, first, last in ((1, -.02, .13), (.8, .13, .2), (.55, .2, .27), (.3, .27, .34), (.12, .34, .42)):  # light floods out before the world is seen
            out.append((1, time.show(f'<rect y="-5" width="{WIDTH}" height="{tall + 10}" fill="{"#FFFFFF" if opacity > .6 else self.power[0]}" fill-opacity="{opacity}"/>', (opened + first, opened + last))))
        # light leaks through the cracks, then blazes out of the gap on both sides
        def blaze(reach, fat, seed):
            lots, body = random.Random(seed), []
            for k in range(30):
                x, y = point(.06 + k * .03, 0)
                side = (-1) ** k
                angle = math.atan2(away[1] * side, away[0] * side) + lots.uniform(-.55, .55)
                long, wide = reach * lots.uniform(.6, 1.1), fat * lots.uniform(.02, .075)
                tip = lambda a: f"{x + long * math.cos(a):.0f} {y + long * math.sin(a):.0f}"
                body.append(f'<path d="M{x - along[0] * 3:.0f} {y - along[1] * 3:.0f}L{tip(angle - wide)}L{tip(angle + wide)}L{x + along[0] * 3:.0f} {y + along[1] * 3:.0f}z" fill="{("#FFFFFF", self.power[0], self.power[1])[k % 3]}" opacity="{(.85, .7, .6)[k % 3]}"/>')
            return "".join(body)
        for n, (first, last, reach, fat) in enumerate(((-.34, -.27, 60, .5), (-.27, -.2, 90, .5), (-.2, -.13, 130, .6), (-.13, -.06, 180, .7), (-.06, 0, 250, .8))):
            out.append((3, time.show(f'<g opacity=".55">{blaze(reach, fat, n)}</g>', (opened + first, opened + last))))
        for n, (first, last, opacity) in enumerate(((0, .07, 1), (.07, .14, 1), (.14, .21, 1), (.21, .28, .9), (.28, .36, .75), (.36, .44, .55), (.44, .52, .35), (.52, .6, .18))):
            out.append((3, time.show(f'<g opacity="{opacity}">{blaze(420, 1.5 - n * .1, 20 + n)}</g>', (opened + first, opened + last))))
        middle, slope = point(.5, 0), math.degrees(math.atan2(along[1], along[0]))
        out.append((0, '<radialGradient id="glare"><stop offset="0" stop-color="#FFFFFF"/><stop offset=".3" stop-color="#FFFFFF" stop-opacity=".95"/>'
                       f'<stop offset=".6" stop-color="{self.power[1]}" stop-opacity=".55"/><stop offset="1" stop-color="{self.power[2]}" stop-opacity="0"/></radialGradient>'))
        for flat, keys in ((.16, ((-.3, .2), (-.02, .7), (.05, 1.5), (.16, 1.35), (.4, 1.2), (.62, .1))), (.75, ((0, .1), (.07, 1.1), (.18, 1), (.4, .7), (.58, .05)))):
            glow = f'<g transform="rotate({slope:.1f}) scale(1 {flat})"><circle r="170" fill="url(#glare)"/></g>'
            out.append((3, time.zoom(glow, [(opened + late, round(middle[0]), round(middle[1]), size, 0) for late, size in keys])))
        self.quarry()
        for n in range(44):  # rock and darkness fly apart in every direction, some straight at the viewer; nothing falls
            t, big = opened + n % 6 * .012, n < 7
            x, y = point(.12 + (n * .618) % 1 * .76, 0)
            angle, reach, spin = n * 2.4 + rng.uniform(-.3, .3), rng.randint(250, 420), rng.choice((-1, 1)) * (rng.randint(30, 80) if big else rng.randint(120, 420))
            near, keys = rng.choice((1.2, 1.9)) if big else rng.choice((.2, .6, 1.3, 2.4)), []
            for k in range(9):
                late = k * .1
                far = .74 * (1 - math.exp(-late * 6.5)) + .4 * late
                keys.append((t + late, round(x + math.cos(angle) * reach * far), round(y + math.sin(angle) * reach * far), round(.55 + near * far, 2), round(spin * far)))
            out.append((4, time.zoom(self.slab(rng, rng.randint(26, 34)) if big else f'<use href="#rock{n % 5}"/>', keys)))
        for n in range(26):  # splinters of light fly out of the gap
            x, y = point(rng.uniform(.08, .92), 0)
            side, t, fly, size = rng.choice((-1, 1)), opened + rng.random() * .3, rng.randint(40, 120), rng.randint(2, 5)
            out.append((3, time.move(f'<rect x="{x:.0f}" y="{y:.0f}" width="{size}" height="{size}" fill="{("#FFFFFF", self.power[1])[n % 2]}"/>', t, t + .45, round(away[0] * side * fly), round(away[1] * side * fly), 10)))
        self.jolts += [(slash + .02, 5), (opened, 11)]
        healed = self.collapse(opened, a, b, along, away)
        self.length = healed - at
        return self.everyone(healed + .08)

    def collapse(self, opened, a, b, along, away):
        """The cut went through the page itself: it cracks and breaks apart. A clock counts to zero and turns it all back."""
        time, out, tall, rng = self.time, self.outside, 278, random.Random(12)
        burst, clock = opened + 1, opened + 1.42
        ticks = [clock + .34 + n * .5 for n in range(4)]  # 3, 2, 1, 0
        healed = ticks[3] + .3
        middle, slope = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), math.degrees(math.atan2(along[1], along[0]))
        coins = "".join(f'<use href="#k0" x="{x}" y="{y}"/>' for x, y in self.coins)
        slots = "".join(f'<use href="#slot{n}"/>' for n in range(4))
        out.append((0, f'<defs><g id="whole"><g clip-path="url(#stage)">{self.view(0)}{coins}{slots}</g><use href="#panels"/></g></defs>'))
        out.append((0, time.show('<use href="#whole"/>', (opened - .02, burst))))

        # a net of cracks along the cut; the pieces are what lies between them
        def spot(share, off):
            return a[0] + (b[0] - a[0]) * share + away[0] * off, a[1] + (b[1] - a[1]) * share + away[1] * off
        edges = {}

        def edge(p, q):
            """A ragged line, the same one for the pieces on both sides."""
            if (q, p) in edges:
                return edges[q, p][::-1]
            if (p, q) not in edges:
                long = math.dist(p, q)
                side, parts = ((p[1] - q[1]) / long, (q[0] - p[0]) / long), max(2, min(6, round(long / 16)))
                edges[p, q] = [p] + [(p[0] + (q[0] - p[0]) * k / parts + side[0] * bend, p[1] + (q[1] - p[1]) * k / parts + side[1] * bend) for k in range(1, parts) for bend in (rng.uniform(-5, 5),)] + [q]
            return edges[p, q]

        def inside(shape):
            """The part of a piece that is on the page."""
            for axis, limit, sign in ((0, 0, 1), (0, WIDTH, -1), (1, 0, 1), (1, tall, -1)):
                kept = []
                for p, q in zip(shape, shape[1:] + shape[:1]):
                    here, there = (p[axis] - limit) * sign >= 0, (q[axis] - limit) * sign >= 0
                    if here:
                        kept.append(p)
                    if here != there:
                        share = (limit - p[axis]) / (q[axis] - p[axis])
                        kept.append((p[0] + (q[0] - p[0]) * share, p[1] + (q[1] - p[1]) * share))
                shape = kept
                if len(shape) < 3:
                    return []
            return shape
        seam = [spot(share, 0) for share in (0, .24, .4, .55, .72, 1)]
        pieces = []
        for side in (-1, 1):
            near = [spot(share + rng.uniform(-.03, .03), side * (62 + rng.uniform(-14, 14))) for share in (-.05, .22, .4, .58, .76, 1.05)]
            far = [spot(share, side * 260) for share in (-.3, .3, .5, .7, 1.3)]
            for n in range(5):
                corners = seam[n], seam[n + 1], near[n + 1], near[n]
                if n in (1, 3):
                    pieces += [(side, (corners[0], corners[1], corners[2])), (side, (corners[0], corners[2], corners[3]))]
                else:
                    pieces.append((side, corners))
            pieces += [(side, (near[0], near[1], far[1], far[0])), (side, (near[1], near[2], near[3], far[2], far[1])), (side, (near[3], near[4], far[3], far[2])), (side, (near[4], near[5], far[4], far[3]))]
        shapes = []
        for side, corners in pieces:
            shape = inside([p for one, two in zip(corners, corners[1:] + corners[:1]) for p in edge(one, two)[:-1]])
            if shape:
                shapes.append((side, shape))

        # the cracks spread in three blows, and close again the other way round
        seams, webs = [], []
        for path in edges.values():
            reach = min(abs((x - a[0]) * away[0] + (y - a[1]) * away[1]) for x, y in (path[0], path[-1]))
            level = max(abs((x - a[0]) * away[0] + (y - a[1]) * away[1]) for x, y in (path[0], path[-1]))
            seams.append((0 if level < 1 else 1 if reach < 1 else 2, path))
            for x, y in path[1:-1]:
                if rng.random() < .55:
                    webs.append([(x, y), (x + rng.randint(-13, 13), y + rng.randint(-13, 13)), (x + rng.randint(-26, 26), y + rng.randint(-26, 26))])
        for stage in range(3):
            line = lambda path: "M" + "L".join(f"{x:.0f} {y:.0f}" for x, y in path)
            body = ""
            for grow, color in ((3, INK), (1.4, self.power[1]), (0, "#FFFFFF")):
                for level in range(stage + 1):
                    body += f'<path d="{"".join(line(path) for when, path in seams if when == level)}" stroke-width="{1.6 + (stage > level) + grow}" stroke="{color}"/>'
                body += f'<path d="{"".join(line(path) for path in webs[:(0, len(webs) // 3, len(webs))[stage]])}" stroke-width="{1 + grow / 2}" stroke="{color}"/>'
            out.append((0, f'<defs><g id="crack{stage}" fill="none">{body}</g></defs>'))
        for stage, (first, last) in enumerate(((.34, .56), (.56, .78), (.78, 1))):
            out.append((0, time.show(f'<use href="#crack{stage}"/>', (opened + first, opened + last))))
            self.jolts.append((opened + first, 5 + stage * 2))
            out.append((0, time.show(f'<rect width="{WIDTH}" height="{tall}" fill="{self.power[1]}" opacity=".35"/>', (opened + first, opened + first + .05))))

        # nothing is behind the page, only the light of the cut
        stars = "".join(f'<rect x="{rng.randrange(WIDTH)}" y="{rng.randrange(tall)}" width="{1 + n % 5 // 4}" height="{1 + n % 5 // 4}" fill="{("#FFFFFF", *self.power[1:])[n % 3]}"/>' for n in range(90))
        out.append((0, time.show(f'<rect y="-5" width="{WIDTH}" height="{tall + 10}" fill="#04030C"/>{stars}', (burst, healed))))
        out.append((0, f'<radialGradient id="ember"><stop offset="0" stop-color="{self.power[1]}"/><stop offset=".45" stop-color="{self.power[2]}" stop-opacity=".85"/><stop offset="1" stop-color="{self.power[2]}" stop-opacity="0"/></radialGradient>'))
        glow = f'<g transform="rotate({slope:.1f}) scale(1 .3)"><circle r="170" fill="url(#ember)"/></g>'
        out.append((0, time.zoom(glow, [(t, round(middle[0]), round(middle[1]), size, 0) for t, size in ((burst, .6), (burst + .12, 1.8), (burst + .5, 1.15), (ticks[1], 1.3), (ticks[2], 1.1), (ticks[3], .9), (healed, .1))])))

        # how far everything is from home: it bursts, floats, and every count pulls it back a step
        drift = [(burst, 0), (burst + .08, .62), (burst + .24, .9), (ticks[0], 1.06)]
        for tick, share in zip(ticks[1:], (.72, .4, .16)):
            drift += [(tick + .09, share), (tick + .2, share + .05)]
        drift += [(ticks[3] + .22, .24), (healed, 0)]
        for n, (side, shape) in enumerate(sorted(shapes, key=lambda item: -abs((item[1][0][0] - a[0]) * away[0] + (item[1][0][1] - a[1]) * away[1]))):
            mx, my = sum(x for x, _ in shape) / len(shape), sum(y for _, y in shape) / len(shape)
            d = "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in shape) + "z"
            thick = "".join(f'<path transform="translate({k} {k * 1.4:.1f})" d="{d}" fill="{color}"/>' for k, color in ((5, self.power[2]), (4, "#1B1140"), (2, "#2C1D66")))  # it is a slab, not paper
            body = (f'<clipPath id="part{n}"><path d="{d}"/></clipPath><g transform="translate({-mx:.1f} {-my:.1f})">{thick}<g clip-path="url(#part{n})"><use href="#whole"/></g>'
                    f'<path d="{d}" fill="{self.power[1]}" fill-opacity="{n % 3 * .07:.2f}" stroke="{self.power[0]}" stroke-width="1.4"/></g>')
            fx, fy = (mx - middle[0]) * .3 + away[0] * side * rng.randint(16, 34), (my - middle[1]) * .3 + away[1] * side * rng.randint(16, 34)
            spin, size = rng.choice((-1, 1)) * rng.randint(9, 26), rng.uniform(-.06, .16)
            out.append((0, time.zoom(body, [(t, round(mx + fx * share, 1), round(my + fy * share, 1), round(1 + size * share, 3), round(spin * share, 1)) for t, share in drift])))
        for n in range(22):  # chips float between the pieces and go home with them
            x, y = spot(.1 + n * .037, 0)
            angle, far, spin = n * 2.4, rng.randint(40, 165), rng.choice((-1, 1)) * rng.randint(90, 260)
            chip = f'<use href="#rock{2 + n % 3}"/>' if n % 2 else f'<path d="M-5 0L2 -3L6 1L0 4z" fill="{("#FFFFFF", *self.power[:2])[n % 3]}"/>'
            out.append((1, time.zoom(chip, [(t, round(x + math.cos(angle) * far * share), round(y + math.sin(angle) * far * share), round(.5 + share * .6, 2), round(spin * share)) for t, share in drift])))
        for size, t in ((5, burst), (3.4, burst + .08), (2.6, ticks[0]), (2.6, ticks[1]), (2.6, ticks[2]), (3.2, ticks[3]), (6, healed), (4.4, healed + .08), (3, healed + .16)):
            out.append((5, time.grow('<use href="#shock"/>', t, t + .38, round(middle[0]), round(middle[1]), .3, size, 9)))
        self.jolts += [(burst, 11)] + [(t, 4) for t in ticks[:3]] + [(ticks[3], 6), (healed, 10)]

        # the clock runs backwards, one jerk for every count, and falls into itself at zero
        cx, cy = round(middle[0]), round(middle[1])
        for n, step in enumerate((-30, 72, -120)):
            keys = [(clock, cx, cy, 4.4, -step * 3), (ticks[0] - .1, cx, cy, 1.3, 0), (ticks[0], cx, cy, 1.24, 0)]
            for k, tick in enumerate(ticks[1:], 1):
                keys += [(tick, cx, cy, 1.24, step * (k - 1)), (tick + .1, cx, cy, 1.3, round(step * (k + .12))), (tick + .18, cx, cy, 1.24, step * k)]
            keys += [(healed - .1, cx, cy, 1.34, step * 3), (healed + .1, cx, cy, .04, step * 9)]
            out.append((5, time.zoom(f'<use href="#wheel{n}"/>', keys)))
        for k in range(12):  # the hours go out, from twelve back to one
            angle = k * math.tau / 12
            t = ticks[0] + (ticks[3] - ticks[0]) * ((12 - k) % 12 + 1) / 12
            body = "".join(f'<path d="M0 {-7 * s:.1f}L{4 * s:.1f} 0L0 {7 * s:.1f}L{-4 * s:.1f} 0z" fill="{color}"/>' for s, color in ((1.7, self.power[1]), (1, "#FFFFFF")))
            out.append((5, time.show(f'<g transform="translate({cx + 82 * math.sin(angle):.1f} {cy - 82 * math.cos(angle):.1f}) rotate({k * 30})">{body}</g>', (ticks[0] - .08, t))))
        for reach, wide, color, turns in ((50, 6, self.power[1], -540), (72, 4, "#FFFFFF", -2160)):
            hand = f'<path d="M{cx - wide - 2} {cy}L{cx} {cy - reach - 5}L{cx + wide + 2} {cy}L{cx} {cy + 19}z" fill="{INK}"/><path d="M{cx - wide} {cy}L{cx} {cy - reach}L{cx + wide} {cy}L{cx} {cy + 15}z" fill="{color}"/>'
            for late, opacity in ((.06, .25), (.03, .45), (0, 1)):
                out.append((5, f'<g opacity="{opacity}">{time.turn(hand, ticks[0] - .08 + late, ticks[3] + late, 0, turns, cx, cy, 60)}</g>'))
            out.append((5, time.show(hand, (ticks[3], healed - .06))))
        for value, first, last in zip("3210", ticks, ticks[1:] + [healed - .04]):
            out.append((6, time.zoom(f'<use href="#count{value}"/>', [(first - .06, cx, cy, 4.6, 0), (first + .03, cx, cy, 1.25, 0), (first + .07, cx, cy, 1.45, 0), (last - .06, cx, cy, 1.5, 0)])))
        for opacity, first, last in ((1, -.01, .06), (.6, .06, .11), (.3, .11, .17), (.12, .17, .24)):
            out.append((6, time.show(f'<rect y="-5" width="{WIDTH}" height="{tall + 10}" fill="{"#FFFFFF" if opacity > .5 else self.power[0]}" fill-opacity="{opacity}"/>', (healed + first, healed + last))))
        for stage, first, last in ((2, .06, .2), (1, .2, .34), (0, .34, .48)):
            out.append((4, time.show(f'<use href="#crack{stage}"/>', (healed + first, healed + last))))
        return healed
