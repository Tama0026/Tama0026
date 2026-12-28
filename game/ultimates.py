"""The ultimates: one for every title."""
import math
import random

import dragon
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

    def void(self, at):
        """A dragon comes out of the dark and burns the whole page to white. A clock chains it, counts to zero, undoes it all and whirls it back to where it stood."""
        time, tall, out, rng = self.time, 278, self.outside, random.Random(17)
        page = lambda color, opacity=1: f'<rect y="-5" width="{WIDTH}" height="{tall + 10}" fill="{color}" fill-opacity="{opacity}"/>'
        fly, wake, fire, clock = at + 1.3, at + 2.36, at + 3.5, at + 5.75
        ticks = [clock + .8 + n * .5 for n in range(4)]  # 3, 2, 1, 0
        healed = ticks[3] + 1.5  # the whirl brings it home
        self.length = healed - at
        cx, cy = 125, 128
        home = 202, self.ground - 46  # the middle of the dragon that hovers over the map
        track = []  # the way home: (second, x, y, share), round and round, faster and faster
        for n in range(31):
            share = n / 30
            wide, angle = 50 * math.sin(math.pi * share ** .8), math.pi + share * 2.5 * math.tau
            drift = share * share * (3 - 2 * share)
            track.append((ticks[3] + .22 + (healed - ticks[3] - .22) * share ** .85, round(cx + (home[0] - cx) * drift + math.cos(angle) * wide, 1),
                          round(cy + (home[1] - cy) * drift + math.sin(angle) * wide * .8, 1), share))
        whirl = lambda first, last, turns: [(t, x, y, round(first + (last - first) * share, 3), round(360 * turns * share)) for t, x, y, share in track]
        coins = "".join(f'<use href="#k0" x="{x}" y="{y}"/>' for x, y in self.coins)
        slots = "".join(f'<use href="#slot{n}"/>' for n in range(4))
        out.append((0, f'<defs><g id="whole"><g clip-path="url(#stage)">{self.view(0).replace("""<use href="#hero"/>""", "")}{coins}{slots}</g><use href="#panels"/></g></defs>{dragon.shapes(self.power)}'))

        # two eyes open and the light goes out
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
        self.screen("#020208", .6, (at, at + 1.05))
        for body, first, last in ((eyes(.05), .1, .22), (eyes(.4), .22, .3), (eyes(1), .3, .5), (eyes(1, -6), .5, .64), (eyes(1, 6), .64, .78), (eyes(1), .78, 1.16), (eyes(.4), 1.16, 1.22), (eyes(.05), 1.22, 1.28)):
            out.append((1, time.show(body, (at + first, at + last))))
        out.append((0, time.grow('<use href="#disc" fill="#020208"/>', at + .82, at + 1.04, 202, 34, 1.5, 40, 8)))
        out.append((0, time.show('<use href="#whole"/>', (wake - .02, healed))))
        for opacity, first, last in ((1, at + 1.03, wake), (.75, wake, wake + .07), (.5, wake + .07, wake + .14), (.25, wake + .14, wake + .21)):  # one beat of the wings blows the dark away
            out.append((0, time.show(page("#020208", opacity), (first, last))))
        for n in range(40):
            angle, t = rng.uniform(0, 360), fly + n * .024
            streak = time.move(f'<rect width="{rng.randint(16, 60)}" height="{1 + n % 3}" fill="{("#FFFFFF", *self.power[1:])[n % 3]}"/>', t, t + .3, 260, 0, 9)
            out.append((1, f'<g transform="translate({cx} {cy}) rotate({angle:.0f}) translate(24 0)">{streak}</g>'))

        # the dragon: the wings change pose, everything hangs on one path. (second, x, y of the shoulders, size, degrees)
        keys = [(fly, 125, 110, .05, 0), (fly + .24, 96, 92, .16, -10), (fly + .52, 160, 104, .5, 9), (fly + .78, 125, 122, 1.22, 0), (fly + .94, 125, 108, 1, 0), (wake, 125, 98, 1, 0), (wake + .12, 125, 112, 1.04, 0),
                (wake + .4, 125, 100, 1, 0), (wake + .56, 125, 110, 1.02, 0), (fire - .5, 125, 104, 1, 0), (fire - .06, 125, 84, .9, 0), (fire + .06, 125, 112, 1.2, 0), (fire + 1.5, 125, 106, 1.14, 0),
                (fire + 1.75, 125, 98, 1, 0), (clock + .1, 125, 106, 1, 0), (clock + .3, 125, 110, .84, 0)]
        for n, t in enumerate((clock + .44, clock + .56, clock + .68)):  # it fights the chains
            keys.append((t, 125 + (-1) ** n * 5, 110, .82, (-1) ** n * 5))
        for tick, size, before in zip(ticks, (.66, .5, .34), (.8, .66, .5)):
            keys += [(tick, 125, 112, before, 0), (tick + .08, 125, cy - 6 - 26 * size, size, 0)]
            keys += [(tick + .16 + n * .08, 125 + (-1) ** n * 3, round(cy - 6 - 26 * size), round(size * 1.04, 2), (-1) ** n * 4) for n in range(4)]
        keys = [key if key[0] not in ticks[1:3] else (key[0], 125, round(cy - 6 - 26 * key[3]), key[3], 0) for key in keys]
        keys += [(ticks[3], 125, cy - 15, .34, 0), (ticks[3] + .12, 125, cy - 8, .42, -20), *whirl(.36, .07, 4)]
        beats, t, order = [[], [], []], fly, (0, 1, 2, 1)
        n = 0
        while t < healed:
            if wake - .1 < t < wake + .1:
                step = .1
            else:
                step = .09 if t < fire - .5 or clock < t else .5 if t < fire - .1 else .13  # wide open while it draws breath
            beats[0 if fire - .5 <= t < fire - .1 else order[n % 4]].append((round(t, 3), round(min(healed, t + step), 3)))
            t, n = t + step, n + 1
        roaring = [(fly + .72, fly + 1), (fire - .02, fire + 1.6), (clock + .3, clock + .76), *((tick + .06, tick + .4) for tick in ticks[:3])]
        quiet = [(a, b) for a, b in zip([fly] + [b for _, b in roaring], [a for a, _ in roaring] + [healed]) if b > a]
        shape = ("".join(time.show(f'<use href="#wing{pose}"/>', *spans) for pose, spans in enumerate(beats))
                 + time.show('<use href="#dragon"/>', *quiet) + time.show('<use href="#roar"/>', *roaring))
        out.append((4, time.zoom(shape, keys)))
        rings = lambda t, size, y=cy, order=3: out.append((order, time.grow('<use href="#shock"/>', t, t + .38, cx, y, .3, size, 9)))
        for t, size in ((fly + .76, 5), (fly + .84, 3.6), (fly + .92, 2.4), (wake + .04, 5), (wake + .1, 3.6), (wake + .5, 4)):
            rings(t, size)
        self.jolts += [(fly + .78, 8), (wake + .04, 7), (wake + .5, 4)]

        # it draws breath: light runs into its mouth
        for n in range(26):
            angle, far, t = n * 2.4, rng.randint(90, 170), fire - .56 + n % 9 * .035
            x, y = round(math.cos(angle) * far), round(math.sin(angle) * far)
            out.append((5, time.move(f'<rect x="{cx + x}" y="{70 + y}" width="{2 + n % 3}" height="{2 + n % 3}" fill="{("#FFFFFF", *self.power[1:])[n % 3]}"/>', t, t + .26, -x, -y, 8)))
        out.append((0, time.show(page("#05031A", .45), (fire - .5, fire))))
        for size, color in ((1.9, self.power[2]), (1.5, self.power[1]), (1, "#FFFFFF")):
            out.append((5, time.grow(f'<use href="#disc" fill="{color}"/>', fire - .44, fire, cx, 70, .1, size, 7)))

        # white fire: a torrent from the mouth, and a burning edge that runs over the page
        for frame in range(3):
            c = Canvas(WIDTH, tall)
            for spread, color in ((1.25, self.power[2]), (1, self.power[1]), (.74, "#FFFFFF")):
                left, right = [], []
                for k in range(15):
                    y, wide = 92 + k * 13.5, (7 + k ** 1.3 * 2.2) * spread
                    left.append((cx - wide - (rng.uniform(0, 5 + k * 1.6) if k else 0), y))
                    right.append((cx + wide + (rng.uniform(0, 5 + k * 1.6) if k else 0), y))
                polygon(c, left + right[::-1], color)
            out.append((0, f'<defs><g id="breath{frame}">{c.svg()}</g></defs>'))
            spans = [(fire + k * .07, fire + (k + 1) * .07) for k in range(24) if k % 3 == frame]
            out.append((5, time.show(f'<use href="#breath{frame}"/>', *[span for span in spans if span[1] <= fire + 1.5])))
        burn = []
        for frame in range(2):
            c = Canvas(240, 240)
            bumps = [(rng.uniform(0, math.tau), k, rng.uniform(.02, .06)) for k in (3, 5, 8, 13)]
            teeth = [rng.uniform(-.045, .09) if k % 2 else 0 for k in range(72)]
            for grow, color in ((1.13, INK), (1.07, "#3A1C66"), (1.03, self.power[2]), (.98, self.power[1]), (.93, self.power[0])):
                polygon(c, [(120 + math.cos(a) * r, 120 + math.sin(a) * r) for k in range(72) for a in (k * math.tau / 72,) for r in (96 * (grow + teeth[k] + sum(size * math.sin(a * many + turn) for turn, many, size in bumps)),)], color)
            burn.append(f'<g class="{"ab"[frame]} fast"><g transform="translate(-120 -120)">{c.svg()}</g></g>')
        keys = [(fire + .04, cx, 230, .05, 0), (fire + .3, cx, 226, .62, 14), (fire + .7, cx, 206, 1.05, 30), (fire + 1.1, cx, 170, 1.55, 46), (fire + 1.5, cx, cy, 2.5, 70), (ticks[0], cx, cy, 2.5, 70)]
        for tick, size, turn in zip(ticks, (1.3, .9, .5), (40, 15, -10)):  # every count takes some of it back
            keys += [(tick + .1, cx, cy, size, turn), (tick + .2, cx, cy, size * 1.05, turn), (tick + .48, cx, cy, size * 1.09, turn + 4)]
        keys += [(ticks[3] + .1, cx, cy, .3, -30), (ticks[3] + .4, cx, cy, .02, -60)]
        out.append((1, time.zoom("".join(burn), keys)))
        for opacity, first, last in ((.3, fire + 1.24, fire + 1.34), (.65, fire + 1.34, fire + 1.44), (1, fire + 1.44, ticks[0] + .02)):
            out.append((1, time.show(page(self.power[0], opacity), (first, last))))
        self.jolts += [(fire, 9), (fire + .28, 6), (fire + .56, 5), (fire + .84, 6), (fire + 1.12, 8), (fire + 1.4, 6)]
        for n in range(60):  # burning scraps of the page fly up
            t, x, y = fire + .1 + n * .028, rng.randint(4, 246), rng.randint(120, 276)
            size, color = rng.randint(3, 8), ("#181B4A", "#232766", "#F3EEDC", self.power[2], INK)[n % 5]
            scrap = f'<path d="M0 0L{size} {-size // 3}L{size + 1} {size // 2}L{size // 3} {size}z" fill="{color}"/><path d="M0 0L{size} {-size // 3}" stroke="{self.power[1]}"/>'
            out.append((3, time.zoom(scrap, [(t, x, y, 1, 0), (t + .4, x + rng.randint(-24, 24), y - 60, 1.3, rng.randint(-200, 200)), (t + .95, x + rng.randint(-50, 50), y - 170, .4, rng.randint(-400, 400))])))
        for n in range(30):  # then only ash
            t, x, y = fire + 1.5 + n * .045, rng.randint(0, 246), rng.randint(-10, 200)
            out.append((3, time.move(f'<rect x="{x}" y="{y}" width="{1 + n % 3}" height="{1 + n % 2}" fill="{("#8F86B8", "#C4BCE0", "#4A4270")[n % 3]}"/>', t, t + 1.1, rng.randint(-14, 14), 70, 14)))

        # the clock slams shut around it, ring by ring, and chains run from the hours to the dragon
        for n, (lock, step) in enumerate(((.14, -30), (.28, 72), (.42, -120))):
            keys = [(clock, cx, cy, 6, -step * 3), (clock + lock, cx, cy, 1.62, 0), (clock + lock + .06, cx, cy, 1.7, 0), (clock + lock + .12, cx, cy, 1.62, 0)]
            for k, tick in enumerate(ticks):
                size = (1.5, 1.36, 1.22, 1.1)[k]
                keys += [(tick, cx, cy, (1.62, 1.5, 1.36, 1.22)[k], step * k), (tick + .1, cx, cy, size, step * (k + 1))]
            keys += [(t, x, y, size, step * 4 + turn) for t, x, y, size, turn in whirl(.8, .1, (2, -2, 3)[n])]
            out.append((2, time.zoom(f'<use href="#wheel{n}"/>', keys)))
            self.jolts.append((clock + lock, 5 + n))
            rings(clock + lock, 4)
        link = "".join(f'<rect x="{-104 + k * 9}" y="{-2 if k % 2 else -1}" width="8" height="{4 if k % 2 else 2}" fill="{"#FFFFFF" if k % 2 else self.power[1]}" stroke="{INK}" stroke-width="1"/>' for k in range(10))
        out.append((0, f'<defs><g id="chain">{link}</g></defs>'))
        for k in range(8):
            angle, t = 22.5 + k * 45, clock + .46 + k % 4 * .05
            chain = time.move('<g transform="translate(-60 0)"><use href="#chain"/></g>', t, t + .1, 60, 0, 5, hold=ticks[3] - t)
            out.append((5, f'<g transform="translate({cx} {cy}) rotate({angle:g})">{chain}</g>'))
        for value, first, last in zip("3210", ticks, ticks[1:] + [ticks[3] + .42]):
            out.append((6, time.zoom(f'<use href="#count{value}"/>', [(first - .06, cx, cy + 6, 5, 0), (first + .03, cx, cy + 40, .9, 0), (first + .07, cx, cy + 40, 1.15, 0), (last - .06, cx, cy + 40, 1.2, 0)])))
            rings(first, 3.4, order=5)
            self.jolts.append((first, 5))

        # the seal turns into a whirl that carries the dragon home; there it comes out small again
        c = Canvas(120, 120)
        for thick, color in ((7, self.power[2]), (4, self.power[1]), (1.5, "#FFFFFF")):
            for arm in range(3):
                stroke(c, [(60 + math.cos(arm * math.tau / 3 + k * .2) * (4 + k * 2.6), 60 + math.sin(arm * math.tau / 3 + k * .2) * (4 + k * 2.6)) for k in range(20)], thick, color, .5)
        out.append((0, f'<defs><g id="whirl"><g transform="translate(-60 -60)">{c.svg()}</g></g></defs>'))
        out.append((2, time.zoom('<use href="#whirl"/>', [(ticks[3], cx, cy, .1, -400), *whirl(2.1, .75, 5)])))
        for n, (t, x, y, share) in enumerate(track[1:-1]):  # what it leaves behind
            for late, size in ((0, 5), (.12, 3), (.24, 1.5)):
                wide = round(size * (1.2 - share * .6), 1)
                out.append((1, time.show(f'<rect x="{x - wide}" y="{y - wide}" width="{2 * wide}" height="{2 * wide}" fill="{("#FFFFFF", *self.power[1:])[n % 3]}"/>', (t + late + .03, t + late + .15))))
        self.jolts += [(ticks[3] + .22, 5), (ticks[3] + .7, 4), (ticks[3] + 1.1, 5)]
        self.away.append((healed, healed + .36))
        born = f'<g transform="translate({-home[0]} {-home[1]})"><use href="#hero"/></g>'
        out.append((7, time.zoom(born, [(healed, *home, .07, -540), (healed + .2, *home, 1.2, 0), (healed + .28, *home, .94, 0), (healed + .36, *home, 1, 0)])))
        for size, t in ((6.5, healed), (4.6, healed + .08), (3, healed + .16)):
            out.append((5, time.grow('<use href="#shock"/>', t, t + .38, *home, .3, size, 9)))
        for opacity, first, last in ((1, -.01, .06), (.6, .06, .11), (.3, .11, .17), (.12, .17, .24)):
            out.append((6, time.show(page("#FFFFFF" if opacity > .5 else self.power[0], opacity), (healed + first, healed + last))))
        self.jolts.append((healed, 10))
        return self.everyone(healed + .08)
