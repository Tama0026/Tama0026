"""The title scene's loop: three skills, then the ultimate with a close-up. Every attack clears the map and the gold
flies into the purse before the slimes return. Damage and gold grow with the level."""
import math
import random

import dragon
from book import BOOK, ICONS, KNIFE, MOTES
from pixels import INK, Canvas
from shapes import HEIGHT, WIDTH, burst, disc, picture
from ultimates import Fight

ROUND, FINALE, REWIND = 5.4, 11.0, 5.7  # seconds for a skill, for the ultimate, and for Zero Light's clock to undo the damage
# light, middle, dark: the power of each title
POWER = (("#FFFFFF", "#C9C2D8", "#7D7494"), ("#F0D8FF", "#B45AF2", "#5E3796"), ("#E8FFF2", "#5DFFB0", "#1F8A66"), ("#FFFFFF", "#7FE3FF", "#3E7AC0"),
         ("#FFE59A", "#A184E8", "#5E43A8"), ("#FFF6CF", "#FFB03C", "#E8502C"), ("#FFE3C4", "#FF4A4A", "#8E1A2C"), ("#FFFFFF", "#CF8CFF", "#7F2BD9"))
STYLE = f"""
.f{{animation:f 1.2s step-end infinite}}@keyframes f{{0%{{opacity:1}}25%{{opacity:0}}}}
.c{{animation:c .9s step-end infinite}}@keyframes c{{0%{{opacity:1}}25%{{opacity:0}}}}
.w{{animation:w 1.8s step-end infinite}}@keyframes w{{25%{{transform:translateY(-1px)}}50%{{transform:translateY(-2px)}}75%{{transform:translateY(-1px)}}}}
.j{{animation:j 1.5s step-end infinite}}@keyframes j{{20%{{transform:translateY(-3px)}}30%{{transform:translateY(-6px)}}42%{{transform:translateY(-8px)}}58%{{transform:translateY(-6px)}}68%{{transform:translateY(-3px)}}76%{{transform:none}}}}
.u{{animation:u 1.5s step-end infinite}}@keyframes u{{0%{{opacity:0}}20%{{opacity:1}}76%{{opacity:0}}}}
.q{{animation:q 1.5s step-end infinite}}@keyframes q{{0%{{opacity:1}}20%{{opacity:0}}76%{{opacity:1}}}}
.r{{animation:r .9s steps(9) infinite}}@keyframes r{{to{{transform:translateY(-34px);opacity:0}}}}
.m{{animation:m .9s steps(9) infinite}}@keyframes m{{to{{transform:translate(32px,44px)}}}}
.v{{animation:v 17s steps(140) infinite}}@keyframes v{{to{{transform:translateX(-290px)}}}}
.e{{animation:e 2.6s steps(13) infinite}}@keyframes e{{0%{{opacity:1}}to{{transform:translate(-7px,-26px);opacity:0}}}}
.l{{animation:l .5s linear infinite}}@keyframes l{{to{{transform:translateX(-330px)}}}}
.gallop{{animation:g .3s step-end infinite}}@keyframes g{{33%{{transform:translateY(-5px)}}66%{{transform:translateY(-2px)}}}}
"""
CALMER = "<style>@media (prefers-reduced-motion:reduce){*{animation:none!important}}</style>"
SPIN = ["..kkk..", ".kYyyk.", "kYywyok", "kYywyok", "kYywyok", ".kyyok.", "..kkk.."], ["..kkk..", "..kYok.", ".kYyok.", ".kYyok.", ".kYyok.", "..kYok.", "..kkk.."], \
       ["...k...", "..kYk..", "..kyk..", "..kyk..", "..kyk..", "..kok..", "...k..."]
BAT = ["k.......k", "kk.k.k.kk", ".kkkkkkk.", "..kRkRk..", "....k...."], [".........", "...k.k...", ".kkkkkkk.", "kkkRkRkkk", "k...k...k"]
NUGGET = [".kkk.", "kYyyk", "kywok", "kyyok", ".kkk."]
PURSE = 172, 13  # right end and baseline of the gold counter
BAR = 12, 61  # the skill bar


class Timeline:
    """Collects keyframes. Moments are given in seconds of the loop."""

    def __init__(self, seconds):
        self.rules, self.seconds = [], seconds

    def rule(self, body):
        self.rules.append(f"@keyframes s{len(self.rules)}{{{body}}}")
        return f"s{len(self.rules) - 1}"

    def at(self, second):
        return f"{min(100, 100 * second / self.seconds):.2f}%"

    def show(self, body, *spans):
        spans = [(start, end) for start, end in spans if end > start]
        first = any(start <= 0 for start, _ in spans)
        steps = "".join(f"{self.at(start)}{{opacity:1}}" + (f"{self.at(end)}{{opacity:0}}" if end < self.seconds else "") for start, end in spans)
        return f'<g class="t" opacity="{int(first)}" style="animation-name:{self.rule(("" if first else "0%{opacity:0}") + steps)}">{body}</g>'

    def tween(self, body, start, end, before, after, steps, hold=0):
        name = self.rule(f"0%,{self.at(start)}{{transform:{before};animation-timing-function:steps({steps})}}{self.at(end)},to{{transform:{after}}}")
        return self.show(f'<g class="t" style="animation-name:{name}">{body}</g>', (start, end + hold))

    def move(self, body, start, end, dx, dy, steps, hold=0):
        return self.tween(body, start, end, "none", f"translate({dx}px,{dy}px)", steps, hold)

    def path(self, body, keys, hold=0):
        """Moves along the points (second, x, y)."""
        places = [f"{{transform:translate({x:.1f}px,{y:.1f}px);animation-timing-function:linear}}" for _, x, y in keys]
        name = self.rule(f"0%,{self.at(keys[0][0])}{places[0]}" + "".join(self.at(key[0]) + place for key, place in zip(keys[1:-1], places[1:-1])) + f"{self.at(keys[-1][0])},to{places[-1]}")
        return self.show(f'<g class="t" style="animation-name:{name}">{body}</g>', (keys[0][0], keys[-1][0] + hold))

    def zoom(self, body, keys):
        """Flies through the points (second, x, y, size, degrees)."""
        places = [f"{{transform:translate({x}px,{y}px) scale({size}) rotate({turn}deg);animation-timing-function:linear}}" for _, x, y, size, turn in keys]
        name = self.rule(f"0%,{self.at(keys[0][0])}{places[0]}" + "".join(self.at(key[0]) + place for key, place in zip(keys[1:-1], places[1:-1])) + f"{self.at(keys[-1][0])},to{places[-1]}")
        return self.show(f'<g class="t" style="animation-name:{name}">{body}</g>', (keys[0][0], keys[-1][0]))

    def rise(self, body, start, end):
        return self.move(body, start, end, 0, -9, 9)

    def grow(self, body, start, end, cx, cy, small, big, steps, hold=0):
        return f'<g transform="translate({cx} {cy})">{self.tween(body, start, end, f"scale({small})", f"scale({big})", steps, hold)}</g>'

    def turn(self, body, start, end, first, last, cx, cy, steps):
        return f'<g transform="translate({cx} {cy})">{self.tween(f"""<g transform="translate({-cx} {-cy})">{body}</g>""", start, end, f"rotate({first}deg)", f"rotate({last}deg)", steps)}</g>'

    def fly(self, body, start, end, pop, target, lift=.3):
        """Pops up, then curves to the target: the two directions speed up differently."""
        for axis, first, last, ease in zip("YX", pop[::-1], target[::-1], (".2,.4,.6,1", ".6,0,.9,.5")):
            name = self.rule(f"0%,{self.at(start)}{{transform:none;animation-timing-function:ease-out}}{self.at(start + lift)}{{transform:translate{axis}({first}px);"
                             f"animation-timing-function:cubic-bezier({ease})}}{self.at(end)},to{{transform:translate{axis}({last}px)}}")
            body = f'<g class="t" style="animation-name:{name}">{body}</g>'
        return self.show(body, (start, end))

    def style(self):
        return f"<style>{STYLE}.t{{animation:{self.seconds:.1f}s step-end infinite}}{''.join(self.rules)}</style>{CALMER}"


def sprite(rows, x, y, palette):
    c = Canvas(WIDTH, HEIGHT)
    c.sprite(rows, x, y, palette)
    return c.svg()


def gaps(spans, seconds):
    """The rest of the loop."""
    result, last = [], 0
    for start, end in sorted(spans):
        if start > last:
            result.append((last, start))
        last = max(last, end)
    return result + [(last, seconds)]


def without(spans, gone):
    """The spans, minus the moments when the hero has left the spot."""
    for low, high in gone:
        spans = [piece for a, b in spans for piece in ((a, min(b, low)), (max(a, high), b)) if piece[1] > piece[0]]
    return spans


def flutter(rows, phase):
    """The loose left edge of the cape moves; the body stays put."""
    result = []
    for y, row in enumerate(rows):
        edge, body = row[:9], row[9:]
        shift = round(1.5 * math.sin(y * .5 - phase * math.pi / 2) * (y - 18) / 19) if y > 19 else 0
        if shift > 0:
            edge = "." * shift + edge[:-shift]
        elif shift < 0:
            edge = edge[-shift:] + edge[-1] * -shift
        result.append(edge + body)
    return result


def sunk(rows):
    """One pixel lower, knees bent."""
    return ["." * len(rows[0])] + rows[:31] + rows[32:]


def aura(rows, x0, y0, power, wide):
    """A flickering outline of light around the hero."""
    c = Canvas(WIDTH, HEIGHT)
    body = {(x, y) for y, row in enumerate(rows) for x, key in enumerate(row) if key != "."}
    for size, color in ((3, power[2]), (2, power[1]), (1, power[0])):
        for x, y in body:
            for dx in range(-size, size + 1):
                for dy in range(-size - (2 if wide else 0), size + 1):
                    if abs(dx) + abs(dy) <= size + (wide and dy < 0) and (size < 3 or (x + dx + y + dy + wide) % 2):
                        c.dot(x0 + x + dx, y0 + y + dy, color)
    return c.svg()


def number(text, x, y, color="#FFE59A", anchor="middle", scale=1):
    c = Canvas(WIDTH, HEIGHT)
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1), (1, 1), (-1, -1), (1, -1), (-1, 1)) + (((2, 2), (2, 1), (1, 2)) if scale > 1 else ()):
        c.text(text, x + dx, y + dy, INK, "big", anchor=anchor, scale=scale)
    c.text(text, x, y, color, "big", anchor=anchor, scale=scale)
    return c.svg()


def battle(look, tier, ground, coins, slimes, slime, coin_colors, stats, flare, level, gold):
    """Returns the styles, the world, what happens in front of it, the overlays, the camera and when the screen is calm."""
    seconds = 3 * ROUND + FINALE + (REWIND if tier == 7 else 0)
    time, power, (rows, colors) = Timeline(seconds), POWER[tier], look
    x0, y0 = 250 - len(rows[0]), ground - len(rows)
    flying = tier == 7  # the dragon hovers; it is much bigger than the others and has a picture of its own
    if flying:
        x0, y0, left, top = x0 - 21, y0 - 11, 153, ground - 92
    fight = Fight(time, power, look, x0, y0, ground, slimes, level, tier)
    fight.coins = coins
    shapes, palette = slime

    # when things happen: (cast, attack) for every skill
    casts = [(n * ROUND + .7, n * ROUND + 1.4) for n in range(3)]
    close = 3 * ROUND + .5, 3 * ROUND + 2.7  # the close-up before the ultimate
    casts.append((close[0], close[1] + .25))
    ends = [ROUND, 2 * ROUND, 3 * ROUND, seconds]

    lean = Canvas(WIDTH, HEIGHT)
    for y, row in enumerate(rows):
        lean.sprite([row], x0 - round((len(rows) - 1 - y) * .16), y0 + y, colors)
    round_disc = Canvas(24, 24)
    disc(round_disc, 10, 10, 9, "none")
    defs = "".join(f'<g id="{name}">{body}</g>' for name, body in (
        *((f"k{i}", sprite(face, 0, 0, coin_colors)) for i, face in enumerate(SPIN)), ("g", sprite(NUGGET, 0, 0, coin_colors)),
        ("hero", f'<use href="#beat1" x="{left}" y="{top}"/>' if flying else lean.svg()), ("prey", sprite(shapes[0], 0, 0, palette)), ("flat", sprite(shapes[1], 0, 0, palette)),
        ("disc", f'<g transform="translate(-10.5 -10.5)">{round_disc.svg()}</g>'.replace(' fill="none"', "")), ("knife", picture(KNIFE, power)), ("mote", picture(MOTES[tier], power))))
    if flying:
        defs = "".join(f'<g id="beat{pose}">{dragon.side(power, pose).svg()}</g>' for pose in range(3)) + defs
    defs += (f'<radialGradient id="edge" cx=".5" cy=".5" r=".75"><stop offset=".62" stop-color="{power[1]}" stop-opacity="0"/>'
             f'<stop offset=".85" stop-color="{power[1]}" stop-opacity=".28"/><stop offset="1" stop-color="{power[2]}" stop-opacity=".7"/></radialGradient>')

    world, front, loot, arrivals = [], [], [], []
    purse = PURSE[0] - 8 * len(f"{gold:,}") - 9, PURSE[1] - 7
    alive = [[0] for _ in slimes]
    rng = random.Random(3)
    for n, ((cast, strike), end, (kind, _)) in enumerate(zip(casts, ends, BOOK[tier])):
        fight.vanish = None
        hits = getattr(fight, kind)(strike)
        pieces, worth = min(8, 3 + level // 10) if n < 3 else 9, level * (1 if n < 3 else 3)
        order = {spot: i for i, spot in enumerate(slimes)}
        for i, ((moment, x, y), spot) in enumerate(zip(hits, fight.slimes)):
            x, y, value = round(x), round(y), stats[order[spot] % len(stats)] * worth
            gone = fight.vanish + i * .1 if fight.vanish else moment
            alive[order[spot]].append(gone)
            if not fight.vanish:
                front.append(time.show(f'<g opacity=".9">{sprite(shapes[0], x, y, {key: "#FFFFFF" for key in palette})}</g>', (moment, moment + .07)))
            for a, b, radius in ((0, .08, 4), (.08, .18, 8), (.18, .3, 12)):
                front.append(time.show(burst(x + 4, y + 3, radius, ("#FFFFFF", "#FF8FB8", power[1]), i), (moment + a, moment + b)))
            front.append(time.rise(number(f"{value:,}", min(214, max(26, x + 4)), y - 3, "#FFE59A" if n < 3 else "#FF8A70"), moment + .03, moment + 1.1))
            for piece in range(pieces):
                start = moment + .06 + piece * .045
                pop = round((piece - (pieces - 1) / 2) * 26 / pieces), -rng.randint(9, 18)
                loot.append(time.fly(f'<use href="#g" x="{x + 2}" y="{y}"/>', start, start + 1.1, pop, (purse[0] - 1 - x, purse[1] + 1 - y)))
                arrivals.append((start + 1.1, value / pieces))
            back = end - .55 + order[spot] * .12
            alive[order[spot]].append(back)
            for step in range(3):
                world.append(time.show(f'<use href="#prey" x="{slimes[order[spot]][0]}" y="{slimes[order[spot]][1] - 26 + step * 11}"/>', (back - .3 + step * .1, back - .2 + step * .1)))
    final = casts[3][1]
    swept = max(final + 1.2, max((moment for moment, _, _ in hits), default=0) + .3)  # when the coins on the map are taken

    # the world: coins ripple until the ultimate takes them, slimes jump until they are hit
    for x, y in coins:
        turn = "".join(f'<use href="#k{face}" class="c" opacity="{int(i == 0)}" style="animation-delay:{-x / 160 - .9 + i * .225:.2f}s"/>' for i, face in enumerate((0, 1, 2, 1)))
        spinning = f'<g transform="translate({x} {y})"><g class="w" style="animation-delay:{-x / 90:.2f}s">{turn}</g></g>'
        taken = swept + (230 - x) / 400
        world.append(time.show(spinning, (0, taken), (seconds - 1.2 + x / 500, seconds)))
        loot.append(time.fly(f'<use href="#k0" x="{x}" y="{y}"/>', taken, taken + 1.1, (0, -9), (purse[0] - x, purse[1] - y)))
        arrivals.append((taken + 1.1, level))
    for i, (x, y) in enumerate(slimes):
        moments, delay = alive[i] + [seconds], f'style="animation-delay:-{i * .55:.2f}s"'
        jump = f'<g class="j" {delay}><g class="u" opacity="0" {delay}><use href="#prey" x="{x}" y="{y}"/></g><g class="q" {delay}><use href="#flat" x="{x}" y="{y}"/></g></g>'
        world.append(time.show(jump, *zip(moments[::2], moments[1::2])))
    bat = {"k": "#1A1440", "R": "#FF5A4A"}
    world += [f'<g class="v" style="animation-delay:-{delay}s"><g transform="translate(262 {y})"><g class="a fast">{sprite(BAT[0], 0, 0, bat)}</g><g class="b fast">{sprite(BAT[1], 0, 0, bat)}</g></g></g>'
              for y, delay in ((60, 2), (69, 2.7), (50, 10.5))]

    # the purse counts up as the coins arrive
    arrivals.sort()
    prize, full = round(sum(amount for _, amount in arrivals)), arrivals[-1][0]
    start, counter = max(0, gold - prize), []
    marks = [casts[0][1]]
    for moment, _ in arrivals:
        if moment - marks[-1] > .16:
            marks.append(moment)
    marks = marks[:-1] + [full] if full - marks[-1] < .16 else marks + [full]
    for a, b in zip(marks, marks[1:] + [seconds - .4]):
        value = start + round((gold - start) * sum(amount for when, amount in arrivals if when <= a + .01) / prize)
        spans = [(a, min(b, close[0]))] + [(max(a, close[1]), b)] if a < close[1] and b > close[0] else [(a, b)]
        counter.append(time.show(number(f"{value:,}", *PURSE, "#FFC94D", "end"), *spans))
    counter.append(time.show(f'<use href="#k0" x="{purse[0]}" y="{purse[1]}"/>', (casts[0][1], close[0]), (close[1], seconds - .4)))
    counter.append(time.rise(number(f"+{prize:,}", PURSE[0], PURSE[1] + 19, "#8BE08A", "end"), full, full + 1.6))

    # night falls when power gathers
    dark = "0%{opacity:0}" + "".join(f"{time.at(a)}{{opacity:0}}{time.at(a + .35)},{time.at(b)}{{opacity:{deep}}}{time.at(b + .5)}{{opacity:0}}"
                                    for a, b, deep in [(cast, strike + .8, .45) for cast, strike in casts[:3]] + [(close[0], final + fight.length - .2, .72)]) + "to{opacity:0}"
    night = f'<rect width="{WIDTH}" height="{HEIGHT}" fill="#05051A" opacity="0" style="animation:{time.rule(dark)} {seconds:.1f}s linear infinite"/>'
    sun = time.show(f'<g class="a fast">{flare[0]}</g><g class="b fast">{flare[1]}</g>', (close[0], final + 1.4))
    motes, rng = [], random.Random(5)
    for i in range(12):
        motes.append(f'<rect class="m" x="{202 + rng.randint(-9, 9)}" y="{44 + rng.randint(-6, 6)}" width="{1 + i % 2}" height="{1 + i % 2}" fill="{power[i % 2]}" style="animation-delay:-{i * .075:.2f}s"/>')
    streams = "".join(motes)
    motes = "".join(f'<rect class="r" x="{rng.randint(212, 248)}" y="{ground - rng.randint(0, 14)}" width="1" height="{2 + i % 3}" fill="{power[i % 3]}" style="animation-delay:-{i * .045:.2f}s"/>' for i in range(20))

    # the hero: at rest, gathering power, striking, or gone
    charging = [(cast, strike) for cast, strike in casts]
    striking = [(strike, strike + (.9 if n < 3 else 1.7)) for n, (_, strike) in enumerate(casts)]
    calm = [flutter(rows, phase) for phase in range(4)]
    rest = "".join(f'<g class="f" opacity="{int(i == 0)}" style="animation-delay:{-1.2 + i * .3:.1f}s">{sprite(pose, x0, y0, colors)}</g>' for i, pose in enumerate((calm[0], sunk(calm[1]), sunk(calm[2]), calm[3])))
    low, gathering = sunk(rows), sprite(sunk(rows), x0, y0, colors)
    if flying:  # up, level, down, level; the body rises when the wings come down
        def hover(seconds):
            return "".join(f'<g class="f" opacity="{int(i == 0)}" style="animation-duration:{seconds}s;animation-delay:{(i / 4 - 1) * seconds:.2f}s"><g transform="translate(0 {rise})"><use href="#beat{pose}" x="{left}" y="{top}"/></g></g>'
                           for i, (pose, rise) in enumerate(((0, 2), (1, 0), (2, -3), (1, -1))))
        rest, gathering = hover(.8), hover(.4)
    outline = (["".join("x" if color else "." for color in row) for row in dragon.side(power, 1).grid], left, top) if flying else (low, x0, y0)
    glow = f'<g class="a fast">{aura(*outline, power, False)}</g><g class="b fast">{aura(*outline, power, True)}</g>'
    eyes = Canvas(WIDTH, HEIGHT)
    level_of_eyes = top + 28 if flying else y0 + 10
    for x in (left + 23,) if flying else (x0 + 12, x0 + 19):
        for reach, color in ((7, power[1]), (4, "#FFFFFF")):
            eyes.rect(x - reach, level_of_eyes, 2 * reach + 1, 1, color)
            eyes.rect(x, level_of_eyes - reach // 2, 1, 2 * (reach // 2) + 1, color)
    lunge = "0%{transform:none}" + "".join(f"{time.at(a)}{{transform:translateX(-7px)}}{time.at(a + .5)}{{transform:translateX(-4px)}}{time.at(a + .8)}{{transform:none}}" for a, _ in striking)
    hero = [time.show(streams, (close[0], final)), time.show(motes, *charging, (full, full + .7)), time.show(glow, *charging, (full, full + .5)),
            time.show(rest, *gaps(charging + striking + [(a, b) for a, b in fight.away if b > a], seconds)), time.show(gathering, *charging),
            f'<g class="t" style="animation-name:{time.rule(lunge)}">{time.show("""<use href="#hero"/>""", *without(striking, fight.away))}</g>',
            time.show(eyes.svg(), (close[0] + .55, close[0] + .7), (close[0] + .8, close[0] + 1.25))]
    names = [time.show(number(BOOK[tier][n][1], 246, y0 - 5, power[0], "end"), (casts[n][0], casts[n][1] + 1)) for n in range(3)]
    names.append(time.rise(number(f"+{stats[0]} EXP", 220, y0 - 1, power[0]), full, full + 1.2))

    # the camera: shakes on impact, moves in for the ultimate
    look_at, height = (-122, top) if flying else (-400 / 2.6, y0 - 9)
    near = f"translate({look_at * 2.6:.0f}px,{-2.6 * height:.0f}px) scale(2.6)"
    keys = [(0, "none", "step-end"), (close[0], "none", "cubic-bezier(.2,.8,.3,1)"), (close[0] + .35, near, "linear"),
            (close[1], f"translate({look_at * 2.8 - (0 if flying else 19):.0f}px,{-2.8 * (height + 2):.0f}px) scale(2.8)", "cubic-bezier(.6,0,.9,.4)"), (close[1] + .2, "none", "step-end")]
    busy = -1
    for moment in sorted(fight.shakes):
        if moment > busy and not close[0] - .3 < moment < close[1] + .2:
            hard = 2 if moment > close[1] else 1
            keys += [(moment + i * .05, f"translate({dx * hard}px,{dy * hard}px)" if dx or dy else "none", "step-end") for i, (dx, dy) in enumerate(((1, 1), (-1, 0), (1, 0), (0, -1), (0, 0)))]
            busy = moment + .25
    camera = time.rule("".join(f"{time.at(moment)}{{transform:{value};animation-timing-function:{ease}}}" for moment, value, ease in sorted(keys)) + "to{transform:none}")

    # a blow so hard that the whole panel jumps; it zooms in a little, so that no edge shows
    blows = {}
    for moment, hard in sorted(fight.jolts):
        for i, (dx, dy) in enumerate(((1, .7), (-.9, -.8), (.7, -.6), (-.6, .5), (.4, .35), (-.25, -.2))):
            zoom = 1 + .0125 * hard * (1 - i / 6)
            blows[moment + i * .045] = f"translate({dx * hard - 125 * (zoom - 1):.1f}px,{dy * hard - 139 * (zoom - 1):.1f}px) scale({zoom:.3f})"
        blows[moment + .27] = "none"
    jolt = time.rule("0%{transform:none}" + "".join(f"{time.at(moment)}{{transform:{value}}}" for moment, value in sorted(blows.items())))

    # overlays: the skill bar and the title card of the ultimate
    overlay = [time.show("".join(counter), (0, seconds))]
    slots = []
    for n, (kind, _) in enumerate(BOOK[tier]):
        x, (cast, strike) = BAR[0] + n * 15, casts[n]
        c, lit = Canvas(WIDTH, HEIGHT), Canvas(WIDTH, HEIGHT)
        for canvas, edge in ((c, "#6C70B8" if n < 3 else "#D9862B"), (lit, "#FFFFFF")):
            canvas.rect(x, BAR[1], 13, 13, edge)
            canvas.rect(x + 1, BAR[1] + 1, 11, 11, INK if canvas is c else power[2])
            canvas.sprite(ICONS[kind], x + 2, BAR[1] + 2, dict(zip("wmd", power)) | {"k": INK})
        slots.append(f'<g id="slot{n}">{c.svg()}</g>' + time.show(lit.svg(), (cast, strike)))
        for step in range(4):  # cooling down
            tall = 11 - step * 3
            slots.append(time.show(f'<rect x="{x + 1}" y="{BAR[1] + 12 - tall}" width="11" height="{tall}" fill="#05051A" opacity=".72"/>', (strike + step * .9, strike + (step + 1) * .9)))
    overlay.append(time.show("".join(slots), (0, close[0]), (final + fight.length, seconds)))
    lines = "".join(f'<rect class="l" x="{250 + rng.randint(0, 80)}" y="{rng.randint(18, 124)}" width="{rng.randint(18, 60)}" height="{1 + i % 2}" fill="{power[i % 3]}" opacity=".55" style="animation-delay:-{i * .037:.2f}s"/>' for i in range(14))
    card = lines + "".join(f'<rect x="0" y="{y}" width="{WIDTH}" height="13" fill="#05050F"/>' for y in (0, HEIGHT - 13))
    overlay.append(time.show(card, (close[0] + .1, close[1])))
    words = BOOK[tier][3][1].split()
    if len(words) > 2:
        words = [" ".join(words[:-1]), words[-1]]
    title = "".join(number(word, 10, 72 + i * 22, lambda py, base=72 + i * 22: "#FFFFFF" if py < base - 8 else power[0] if py < base - 4 else power[1], "start", 2) for i, word in enumerate(words))
    overlay.append(time.move(f'<g transform="translate(-160 0)">{title}</g>', close[0] + .3, close[0] + .55, 160, 0, 6, hold=close[1] - close[0] - .55))
    flash = [time.show(f'<rect width="{WIDTH}" height="{HEIGHT}" fill="{power[1]}" opacity=".3"/>', *((strike, strike + .06) for _, strike in casts))]
    return {"styles": time, "defs": f"<defs>{defs}</defs>", "world": "".join(world), "front": night + sun + "".join(hero + fight.layers + front + flash + names),
            "overlay": "".join(loot + overlay), "outside": "".join(layer for _, layer in sorted(fight.outside, key=lambda item: item[0])), "camera": camera, "jolt": jolt, "calm": [(0, close[0]), (final + fight.length, seconds)]}
