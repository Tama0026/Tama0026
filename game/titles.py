"""Titles: the main one grows with the level, side titles unlock at rank S."""
import math

import level
from pixels import GOLD, INK, MUTED, NAVY, TEXT, Canvas, bar, document, window

# the level it takes; languages alone are worth up to level 9, so the first step is past that
TITLES = ((1, "Nameless"), (10, "Shadowborn"), (20, "Night Hunter"), (25, "Moonblade"),
          (30, "Void Reaper"), (35, "Sunslayer"), (40, "Eclipse Monarch"), (50, "Zero Light"))
# item on the trophy shelf: title, what it takes
SIDE_TITLES = {
    "cup": ("Branch Slayer", "{} merged PRs"),
    "gem": ("Worldbreaker", "{} points in a year"),
    "flame": ("Undying Flame", "{} days in a row"),
    "shield": ("The Immortal", "{} active days"),
    "sword": ("Stormbringer", "{} points in a day"),
    "potion": ("Berserker", "{} points in 7 days"),
}
# light, middle, dark, ribbon
METALS = (("#C9A27C", "#9A7350", "#6B4B34", "#7F8AB8"), ("#E8A86C", "#B9774A", "#7C4A34", "#5DBB63"), ("#F0B98A", "#C97F4E", "#8A4B2A", "#4FA8E8"),
          ("#FFFFFF", "#C3CAE6", "#8B93C4", "#F2603F"), ("#D9C8FF", "#A184E8", "#5E43A8", "#2E3480"), ("#FFF0B0", "#FFC94D", "#D9862B", "#F2603F"),
          ("#FFE3C4", "#F6A53C", "#C9562F", "#8A3FA8"), ("#FFFFFF", "#0D0F33", "#0D0F33", "#FFC94D"))
MEDAL = ["kRk...kRk", "kRRk.kRRk", ".kRRkRRk.", "..kkkkk..", ".klllmmk.", "klmmmmmdk", "klmmmmmdk", "klmmmmmdk", "kmmmmmddk", ".kmmdddk.", "..kkkkk.."]
LOCKED = {"k": INK, "R": "#30357A", "l": "#474D96", "m": "#3A3F86", "d": "#2C3070"}


def current(points):
    """Index of the title earned with this much experience."""
    return max(i for i, (need, _) in enumerate(TITLES) if level.level(points) >= need)


def progress(points):
    """Share of the way from this title to the next one, and the level it takes (None at the last title)."""
    tier = current(points)
    if tier + 1 == len(TITLES):
        return 1, None
    low, high = (level.STEP * need * need if need > 1 else 0 for need, _ in TITLES[tier:tier + 2])
    return (points - low) / (high - low), TITLES[tier + 1][0]


def crest(c, tier, frame):
    """A 42 pixel emblem: crossed swords behind an eclipse on a shield."""
    light, middle, dark, ribbon = METALS[tier]
    for i in range(34):
        for x in (4 + i, 37 - i):
            c.rect(x - 1, 3 + i, 4, 2, INK)
    for i in range(33):
        for x in (4 + i, 37 - i):
            c.rect(x, 3 + i, 1, 1, "#FFFFFF")
            c.rect(x + 1, 3 + i, 1, 1, "#A9B2DE")
    for x, step in ((30, 1), (11, -1)):
        for i in range(-3, 4):
            c.rect(x + i * step, 31 - i, 2, 2, GOLD)
    for y in range(36):
        half = 12 if y < 18 else round(12 * math.sqrt(max(0, 1 - ((y - 18) / 18) ** 2)))
        c.rect(21 - half - 1, 4 + y, 2 * half + 3, 1, INK)
        c.rect(21 - half, 3 + y, 2 * half + 1, 1, light if y < 2 else middle)
        if half > 3 and 2 < y < 34:
            c.rect(21 - half + 2, 3 + y, 2 * half - 3, 1, "#232766")
            c.rect(21 + half - 1, 3 + y, 2, 1, dark)
    for y in range(-14, 15):
        for x in range(-14, 15):
            d, a = math.hypot(x, y), math.atan2(y, x)
            reach = 10.4 + (1 + frame) * (.7 + .9 * math.sin(a * 8 + frame))
            if d <= 7.4:
                c.dot(21 + x, 19 + y, "#0D0F33")
            elif d <= 8.6:
                c.dot(21 + x, 19 + y, "#FFFFFF")
            elif d <= 9.8:
                c.dot(21 + x, 19 + y, "#FFE59A")
            elif d <= reach:
                c.dot(21 + x, 19 + y, "#F6A53C")
    c.rect(4, 34, 35, 7, INK)
    c.rect(5, 35, 33, 5, ribbon)
    c.rect(5, 35, 33, 1, light)
    for i in range(min(tier, 5) + 1):
        c.rect(21 - min(tier, 5) * 3 + i * 6 - 1, 36, 3, 3, GOLD if ribbon != GOLD else "#FFFFFF")


def titles(points, total, first_year, trophies, items, colors):
    height = 222
    c, frames = Canvas(250, height), (Canvas(250, height), Canvas(250, height))
    c.rect(0, 0, 250, height, INK)
    tier, (share, goal) = current(points), progress(points)
    name = TITLES[tier][1]
    c.text("Titles", 6, 12, GOLD, "big")
    note = f"next: {TITLES[tier + 1][1]}" if tier + 1 < len(TITLES) else "the last title"
    end = 243 - c.text(note, 243, 11, MUTED, "small", "end") - 5
    for x in range(58, int(end), 4):
        c.rect(x, 8, 2, 1, "#454590")
    window(c, 3, 16, 244, height - 19)

    for index, frame in enumerate(frames):
        art = Canvas(42, 42)
        crest(art, tier, index)
        frame.paste(art, 11, 23)
    c.text(name, 62, 36, GOLD, "big")
    c.text(f"LV {level.level(points)}", 238, 36, TEXT, "big", "end")
    c.text(f"{points:,} EXP, {total:,} contributions since {first_year}", 62, 47, TEXT, fit=176)
    bar(c, 62, 53, 140, share, GOLD)
    c.text(f"LV {goal}" if goal else "MAX", 238, 58, MUTED, "small", "end")

    for i, (need, title) in enumerate(TITLES):
        x, y = 9 + i // 4 * 117, 71 + i % 4 * 16
        earned = i <= tier
        c.rect(x, y, 114, 15, GOLD if i == tier else INK)
        c.rect(x + 1, y + 1, 112, 13, "#343A8C" if i == tier else NAVY)
        light, middle, dark, ribbon = METALS[i]
        c.sprite(MEDAL, x + 5, y + 2, {"k": INK, "l": light, "m": middle, "d": dark, "R": ribbon} if earned else LOCKED)
        c.text(title, x + 19, y + 10.5, TEXT if earned else "#8C95CC", fit=64)
        c.text(f"LV {need}", x + 110, y + 10.5, MUTED if earned else "#8C95CC", "small", "end")

    c.text("Side titles", 11, 146, GOLD)
    for x in range(61, 238, 4):
        c.rect(x, 143, 2, 1, "#454590")
    for i, (item, value, _, steps) in enumerate(trophies):
        x, y = 9 + i % 2 * 117, 150 + i // 2 * 22
        title, need = SIDE_TITLES[item]
        earned = value >= steps[2]
        c.rect(x, y, 114, 21, INK)
        c.rect(x + 1, y + 1, 112, 19, NAVY)
        palette = colors if earned else {key: INK if key == "k" else "#474D96" if key in "wYGyc" else "#343982" for key in colors}
        c.sprite(items[item], x + 3, y + 3, palette)
        c.text(title, x + 23, y + 9.5, GOLD if earned else "#8C95CC", fit=88)
        c.text(need.format(f"{steps[2]:,}") if earned else f"{value:,} of " + need.format(f"{steps[2]:,}"), x + 23, y + 18, MUTED if earned else "#8C95CC", fit=88)
    body = f'{c.svg()}<g class="a slow">{frames[0].svg()}</g><g class="b slow">{frames[1].svg()}</g>'
    earned = [SIDE_TITLES[item][0] for item, value, _, steps in trophies if value >= steps[2]]
    return document(250, height, body, f"Title: {name}, level {level.level(points)}. Side titles: {', '.join(earned) or 'none yet'}")
