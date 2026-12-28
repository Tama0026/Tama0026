"""Draws the profile page as a retro game, from live GitHub data.

Usage: GH_API_TOKEN=... python game/build.py <output folder>
Uses only the Python standard library.

The ground is the last 24 weeks: the busier the week, the higher the step.
A coin marks a week with five or more active days, the flag marks the busiest week.
"""
import json
import math
import os
import random
import sys
import urllib.request
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path

import battle
import heroes
import level
import panels as pages
import settings
import titles
from pixels import INK, MUTED, NAVY, TEXT, Canvas, bar, document, window
from settings import ME

LOGIN, FIRST_YEAR = ME["login"], ME["first_year"]
HERE = timezone(timedelta(hours=ME["utc_offset"]))
# Private work is only visible to a token with access to it. If the token sees
# less than this, the known values are kept.
KNOWN_MERGED_PRS, KNOWN_REPOSITORIES, KNOWN_SKILLS = (ME["fallback"][key] for key in ("merged_prs", "repositories", "skills"))

WIDTH, SCENE, HEIGHT = 250, 144, 278
WEEKS = 24
RANKS = ("C", "B", "A", "S", "SS")
RANK_COLORS = {"C": "#9AA5C9", "B": "#7FD0E8", "A": "#8BE08A", "S": "#FFC94D", "SS": "#FF8A70"}


# ---------------------------------------------------------------- data

def fetch(today):
    years = " ".join(
        f'y{y}: contributionsCollection(from: "{y}-01-01T00:00:00Z", to: "{y}-12-31T23:59:59Z")'
        " { contributionCalendar { weeks { contributionDays { date contributionCount } } } }"
        for y in range(FIRST_YEAR, today.year + 1)
    )
    text = f"""{{ user(login: "{LOGIN}") {{
        merged: pullRequests(states: MERGED) {{ totalCount }}
        repositories(first: 100, ownerAffiliations: OWNER, isFork: false) {{
            totalCount nodes {{ languages(first: 20) {{ edges {{ size node {{ name }} }} }} }} }}
        {years} }} }}"""
    request = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": text}).encode(),
        headers={"Authorization": "Bearer " + os.environ["GH_API_TOKEN"], "User-Agent": "profile-game"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        body = json.load(response)
    if body.get("errors"):
        raise SystemExit("GitHub API error: " + body["errors"][0]["message"])
    user = body["data"]["user"]
    days = {
        day["date"]: day["contributionCount"]
        for key, value in user.items() if key[0] == "y"
        for week in value["contributionCalendar"]["weeks"]
        for day in week["contributionDays"]
        if day["date"] <= today.isoformat()
    }
    seen = user["merged"]["totalCount"], user["repositories"]["totalCount"]
    full = seen[0] >= KNOWN_MERGED_PRS and seen[1] >= KNOWN_REPOSITORIES
    print(f"Token sees {seen[0]} merged pull requests and {seen[1]} repositories:", "full access" if full else "public only, keeping known values")
    skills = KNOWN_SKILLS
    if user["repositories"]["totalCount"] >= KNOWN_REPOSITORIES:
        sizes = Counter()
        for repo in user["repositories"]["nodes"]:
            for edge in repo["languages"]["edges"]:
                sizes[edge["node"]["name"]] += edge["size"]
        skills = {name: round(100 * size / sum(sizes.values())) for name, size in sizes.most_common(4)}
    return days, max(user["merged"]["totalCount"], KNOWN_MERGED_PRS), skills


def longest_streak(days):
    best = run = 0
    for date in sorted(days):
        run = run + 1 if days[date] else 0
        best = max(best, run)
    return best


# ---------------------------------------------------------------- pixels

ITEM_COLORS = {"k": INK, "y": "#FFC94D", "Y": "#FFF0B0", "o": "#D9862B", "r": "#F2603F", "R": "#B8382F", "w": "#FFFFFF",
               "b": "#4FA8E8", "B": "#2B62B8", "c": "#A8E6F5", "g": "#8B93C4", "G": "#D5DBF5", "n": "#8A5230", "v": "#A56BE0", "V": "#6B3BA8"}
ITEMS = {
    "cup": ["...kkkkkkkkkk...", "...kYyyyyyyok...", ".kkkYyyyyyyokkk.", "kyykYywyyyyokyyk", "ky.kYywyyyyok.yk", "kyykYywyyyyokyyk",
            ".kykYyyyyyyokyk.", "..kkkYyyyyokkk..", "....kYyyyyok....", ".....kYyyok.....", "......kyok......", "......kyok......",
            ".....kYyyok.....", "....kkkkkkkk....", "...knnnnnnnnk...", "...kkkkkkkkkk..."],
    "gem": ["................", "...kkkkkkkkkk...", "..kccccbbbbbBk..", ".kcwccbbbbbbBBk.", "kcwccbbbbbbbbBBk", "kkkkkkkkkkkkkkkk",
            "kccbkbbbbbbkBBBk", ".kcckbbbbbbkBBk.", "..kcbkbbbbkBBk..", "...kcbkbbkBBk...", "....kcbkkBBk....", ".....kcbBBk.....",
            "......kbBk......", ".......kk.......", "................", "................"],
    "flame": [".......kk.......", "......krk.......", ".....krrk..k....", "....krrrk.krk...", "...krrrrkkrrk...", "..krrrorrrrrrk..",
              "..krroorrrorrk..", ".krroyoorroorrk.", ".krooyyooooorrk.", ".kroyyYyoyyorrk.", ".kroyYYYyyyoorRk", ".kroyYwYYyyoorRk",
              "..kooYwwYyoorRk.", "..kRooYYyoorRk..", "...kkRooorRkk...", ".....kkkkkk....."],
    "shield": ["kkkkkkkkkkkkkkk.", "kGGGGGGgggggggk.", "kGbbbbbkBBBBBgk.", "kGbbbbyyyBBBBgk.", "kGbbbyyYyyBBBgk.", "kGbbyyYYYyyBBgk.",
               "kGbbbyyYyyBBBgk.", "kGbbbbyyyBBBBgk.", "kGbbbbbkBBBBBgk.", ".kGbbbbkBBBBgk..", ".kGbbbbkBBBBgk..", "..kGbbbkBBBgk...",
               "...kGbbkBBgk....", "....kGbkBgk.....", ".....kGggk......", "......kkk......."],
    "sword": [".............kkk", "............kGwk", "...........kGwgk", "..........kGwgk.", ".........kGwgk..", "........kGwgk...",
              ".......kGwgk....", "..kk..kGwgk.....", "..kykkGwgk......", "...kyyGgk.......", "....kyyk........", "...knkyyk.......",
              "..knnkkyyk......", ".krnk..kkk......", "kyrk............", ".kk............."],
    "potion": [".....kkkkkk.....", ".....knnnnk.....", "......kGGk......", "......kGgk......", "......kGgk......", ".....kGvvgk.....",
               "....kGvvvvgk....", "...kGvvvvvvgk...", "..kGvwvvvvvVgk..", ".kGvwvvvvwvVVgk.", ".kGvvvvvvvvVVgk.", ".kGvvvwvvvvVVgk.",
               ".kGVvvvvvvVVVgk.", "..kgVVVVVVVVgk..", "...kggggggggk...", "....kkkkkkkk...."],
}


# ---------------------------------------------------------------- scene

def sky():
    """Dithered dusk, as a tile four pixels wide."""
    colors = ["#0D0F33", "#171A52", "#2B2A78", "#51409A", "#8A56A8", "#CF7396", "#F6A27C", "#FFD08F"]
    bayer = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]
    tile = Canvas(4, SCENE + 8)
    for y in range(SCENE):
        position = min(1, y / 120) ** 1.15 * (len(colors) - 1)
        for x in range(4):
            step = int(position) + (position % 1 > (bayer[y % 4][x] + .5) / 16)
            tile.dot(x, y, colors[min(step, len(colors) - 1)])
    tile.rect(0, SCENE, 4, 8, colors[0])  # the tile wraps around: without this the horizon bleeds into the top edge
    return f'<pattern id="sky" width="4" height="{SCENE + 8}" patternUnits="userSpaceOnUse">{tile.svg()}</pattern>'


def peak(c, cx, top, base, spread, light, dark, snow, shade, rng):
    ridge = cx
    for y in range(top, base):
        depth = y - top
        half = int(depth * spread) + 1
        ridge += rng.choice((-1, 0, 0, 1))
        snowline = (base - top) * .3
        for x in range(cx - half, cx + half + 1):
            lit = x < ridge
            white = depth < snowline + 3 * math.sin(x * 1.3) + 2 * math.sin(x * .55)
            c.dot(x, y, (snow if lit else shade) if white else (light if lit else dark))


def pine(c, x, base, height, color, edge):
    for i in range(height):
        half = (i % 4) + i // 5
        c.rect(x - half, base - height + i, 2 * half + 1, 1, color)
        c.dot(x - half, base - height + i, edge)


def eclipse(rays):
    c = Canvas(WIDTH, SCENE)
    cx, cy = 202, 34
    for y in range(-30, 31):
        for x in range(-30, 31):
            d, a = math.hypot(x, y), math.atan2(y, x)
            reach = 19.5 + rays * (1.6 + 1.6 * math.sin(a * 8 + rays) + 2.2 * max(0, math.sin(a * 3 + 1)))
            if d <= 15.4:
                color = "#0D0F33"
            elif d <= 17.4:
                color = "#FFFFFF"
            elif d <= 19.4:
                color = "#FFE59A"
            elif d <= reach:
                color = "#F6A53C"
            elif d <= reach + 2.2 and (x + y) % 2 == 0:
                color = "#B85C6E"
            else:
                continue
            c.dot(cx + x, cy + y, color)
    for x, y in ((11, -12), (12, -12), (11, -13), (12, -13), (13, -12), (12, -11)):
        c.dot(cx + x, cy + y, "#FFFFFF")
    return c.svg()


def castle(c, x, base):
    wall, shade, roof, glow = "#4A3C86", "#362B69", "#8A3F78", "#FFD98A"
    for tx, w, h in ((-20, 8, 26), (-9, 18, 20), (12, 8, 30), (-5, 9, 40)):
        c.rect(x + tx, base - h, w, h, wall)
        c.rect(x + tx + w - 2, base - h, 2, h, shade)
        if w < 12:
            for j in range(8):
                half = j * (w // 2 + 1) // 8
                c.rect(x + tx + w // 2 - half, base - h - 8 + j, 2 * half + 1, 1, roof if j % 3 else "#B0578F")
            c.rect(x + tx + w // 2, base - h - 12, 1, 4, "#F3EEDC")
            c.rect(x + tx + w // 2 + 1, base - h - 12, 3, 2, "#F2603F")
        else:
            for i in range(0, w, 4):
                c.rect(x + tx + i, base - h - 2, 2, 2, wall)
        for wy in range(base - h + 4, base - 6, 8):
            c.rect(x + tx + w // 2 - 1, wy, 2, 3, glow)
    c.rect(x - 2, base - 8, 5, 8, "#21194A")


SLIME = [["..kkkkk..", ".kpPPPpk.", "kpPwppppk", "kpkppkppk", "kpppppppk", "kqqqqqqqk", ".kkkkkkk."],
         [".........", "..kkkkk..", ".kpPPPpk.", "kpkppkppk", "kppppppppk", "kqqqqqqqqk", "kkkkkkkkkk"]]
SLIME_COLORS = {"k": INK, "p": "#FF8FB8", "P": "#FFC2DA", "q": "#D45F95", "w": "#FFFFFF"}
FIRE = [["....r....", "...rr.r..", "..rrorr..", "..royor..", ".rroYyor.", ".royYYor.", ".nnyyynn.", "nNNnnNNnn"],
        ["..r......", "..rr.r...", "..rorrr..", ".rroyor..", ".royYorr.", ".roYYyor.", ".nnyyynn.", "nNNnnNNnn"]]
FIRE_COLORS = {"r": "#F2603F", "o": "#F6A53C", "y": "#FFC94D", "Y": "#FFF6CF", "n": "#8A5230", "N": "#5A3328"}


def terrain(days, today):
    weeks = []
    for w in range(WEEKS):
        dates = [today - timedelta(days=7 * (WEEKS - 1 - w) + d) for d in range(7)]
        counts = [days.get(d.isoformat(), 0) for d in dates]
        weeks.append((sum(counts), sum(n > 0 for n in counts)))
    top = max(total for total, _ in weeks) or 1
    return weeks, [SCENE - 9 - round(31 * (total / top) ** .8) for total, _ in weeks]


def scene(c, days, today):
    rng = random.Random(26)
    for _ in range(46):
        x, y, color = rng.randrange(WIDTH), rng.randrange(44), rng.choice(("#FFFFFF", "#A9B2DE", "#6C70B8"))
        if math.hypot(x - 202, y - 34) > 28:
            c.dot(x, y, color)
    for cx, top, spread in ((30, 74, 1.0), (92, 84, 1.1), (160, 66, .95), (232, 78, 1.05), (196, 90, 1.2), (60, 92, 1.2)):
        peak(c, cx, top, 134, spread, "#7A5BA6", "#54428C", "#FFE3D0", "#C79BC0", rng)
    for x in range(-2, WIDTH + 4, 5):
        castle(c, 122, 126) if x == -2 else None
        base = 134 + round(3 * math.sin(x / 17))
        pine(c, x + rng.randint(-1, 1), base, rng.randint(13, 24), "#2F2F6E", "#454590")
    for x in range(0, WIDTH + 4, 7):
        pine(c, x + rng.randint(-2, 2), 142, rng.randint(11, 19), "#1B2154", "#2D3A78")
    c.rect(0, 132, WIDTH, SCENE - 132, "#1B2154")

    weeks, tops = terrain(days, today)
    steps = tops + [tops[-1]]
    for i, y in enumerate(steps):
        x = i * 10
        c.rect(x, y, 10, SCENE - y, "#8C4A3A")
        c.rect(x, y + 13, 10, max(0, SCENE - y - 13), "#6E3638")
        for _ in range(7):
            px, py = x + rng.randint(0, 8), y + rng.randint(6, 40)
            if py < SCENE - 1:
                c.rect(px, py, 2, 1, "#B56A48" if py < y + 13 else "#8C4A3A")
        if i and steps[i - 1] > y:
            c.rect(x, y, 1, min(steps[i - 1], SCENE) - y, "#4A2233")
        if i + 1 < len(steps) and steps[i + 1] > y:
            c.rect(x + 9, y, 1, min(steps[i + 1], SCENE) - y, "#4A2233")
        c.rect(x, y, 10, 4, "#3FA35B")
        c.rect(x, y, 10, 1, "#B6EE7C")
        c.rect(x, y + 1, 10, 1, "#6CCB62")
        for px in range(x, x + 10):
            c.rect(px, y + 4, 1, rng.choice((0, 0, 1, 2)), "#24705A")
            if rng.random() < .22:
                c.dot(px, y - 1, "#6CCB62")
        if rng.random() < .3 and i < WEEKS - 2:
            fx = x + rng.randint(2, 7)
            c.rect(fx, y - 3, 1, 3, "#3FA35B")
            c.dot(fx, y - 4, rng.choice(("#FFC94D", "#FF9EB0", "#FFFFFF")))
    busiest = max(range(WEEKS - 2), key=lambda i: weeks[i][0])
    fx, fy = busiest * 10 + 4, steps[busiest]
    c.rect(fx, fy - 19, 1, 19, "#F3EEDC")
    for j, w in enumerate((9, 8, 6, 8, 9)):
        c.rect(fx + 1, fy - 18 + j, w, 1, "#F2603F" if j < 3 else "#B8382F")
    coins = [(i * 10 + 2, steps[i] - 13) for i in range(WEEKS - 2) if weeks[i][1] >= 5 and i != busiest]
    quiet = [i for i in range(3, WEEKS - 5) if i != busiest and (i * 10 + 2, steps[i] - 13) not in coins] or [5, 14]
    slimes = [(i * 10, steps[i] - 7) for i in (quiet[0], quiet[len(quiet) // 2], quiet[-1])]
    fire = (WEEKS - 3) * 10 - 9, steps[WEEKS - 4] - 8
    return coins, slimes, fire, steps[-1]


def logo(c, title):
    x, y, name = 10, 38, ME["name"].upper()
    scale = 3 if len(name) < 6 else 2
    fill = ["#FFF6CF", "#FFE59A", "#FFC94D", "#F6A53C", "#F2703F", "#D9483F"]
    for dx, dy, color in [(3, 4, INK), (2, 4, INK)] + [(i, j, INK) for i in (-2, -1, 0, 1, 2) for j in (-2, -1, 0, 1, 2)]:
        c.text(name, x + dx, y + dy, color, "big", scale=scale)
    c.text(name, x, y, lambda py: fill[max(0, min(5, (py - y + 8 * scale) * 6 // (8 * scale)))], "big", scale=scale)
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1), (1, 1)):
        c.text(title, x + 2 + dx, y + 16 + dy, INK, "big")
    c.text(title, x + 2, y + 16, "#F3EEDC", "big")


# ---------------------------------------------------------------- panels

def trophy_list(days, merged, today):
    """Item, value, label, and what it takes for ranks B, A, S and SS."""
    recent = sum(days.get((today - timedelta(days=d)).isoformat(), 0) for d in range(7))
    years = Counter()
    for date, n in days.items():
        years[date[:4]] += n
    return [
        ("cup", merged, "merged PRs", (50, 200, 500, 1000)),
        ("gem", max(years.values()), "best year", (300, 1000, 2000, 4000)),
        ("flame", longest_streak(days), "day streak", (7, 14, 30, 60)),
        ("shield", sum(n > 0 for n in days.values()), "active days", (100, 250, 500, 1000)),
        ("sword", max(days.values()), "best day", (10, 25, 50, 100)),
        ("potion", recent, "last 7 days", (5, 20, 50, 100)),
    ]


def panels(c, days, trophies, skills, today):
    c.rect(0, SCENE, WIDTH, HEIGHT - SCENE, INK)
    total = sum(days.values())
    points = level.experience(total, trophies, skills)
    share, goal = level.progress(points)
    y = SCENE + 2
    window(c, 3, y, 121, 46)
    c.rect(9, y + 6, 38, 26, INK)
    c.rect(10, y + 7, 36, 24, "#8A56A8")
    rows, colors = heroes.LOOKS[titles.current(points)]
    c.sprite(heroes.portrait(rows, 18, 12, 3), 10, y + 7, colors, 2)
    c.text(f"LV {level.level(points)}", 52, y + 15, "#FFC94D", "big")
    for i, line in enumerate(ME["role"]):
        c.text(line, 52, y + 24 + i * 9, TEXT, fit=68)
    c.text("EXP", 9, y + 42, MUTED, "small")
    bar(c, 28, y + 37, 38, share, "#6CCB62")
    c.text(f"{points:,}/{goal:,}" if goal else "MAX", 118, y + 42, TEXT, "small", "end", fit=48)

    window(c, 126, y, 121, 46)
    for i, ((name, share), color) in enumerate(zip(skills.items(), ("#FFC94D", "#4FA8E8", "#A56BE0", "#4FD0B8"))):
        row = y + 12 + i * 9
        c.text(name, 133, row, TEXT)
        bar(c, 184, row - 5, 36, share / max(skills.values()), color)
        c.text(f"{share}%", 241, row, MUTED, "small", "end")

    y += 48
    window(c, 3, y, 244, 84)
    for i, (item, value, label, steps) in enumerate(trophies):
        x0, y0 = 8 + (i % 3) * 79, y + 5 + (i // 3) * 38
        rank = sum(value >= step for step in steps)
        low, high = (0, *steps)[rank], steps[min(rank, 3)]
        share = 1 if rank == 4 else (value - low) / (high - low)
        color = RANK_COLORS[RANKS[rank]]
        c.rect(x0, y0, 76, 36, INK)
        c.rect(x0 + 1, y0 + 1, 74, 34, NAVY)
        c.rect(x0 + 3, y0 + 4, 20, 20, INK)
        c.rect(x0 + 4, y0 + 5, 18, 18, "#343A8C")
        c.sprite(ITEMS[item], x0 + 5, y0 + 6, ITEM_COLORS)
        c.text(f"{value:,}", x0 + 27, y0 + 13, TEXT, "big")
        c.text(label, x0 + 27, y0 + 23, MUTED, fit=46)
        c.text(RANKS[rank], x0 + 13 - 4 * len(RANKS[rank]), y0 + 34, color, "big")
        bar(c, x0 + 27, y0 + 28, 20, share, color)
        c.text(f"{high:,}" if rank < 4 else "max", x0 + 73, y0 + 33, MUTED, "small", "end")


def draw(days, trophies, skills, now):
    today = now.date()
    points = level.experience(sum(days.values()), trophies, skills)
    tier = titles.current(points)
    back, front, sign = Canvas(WIDTH, HEIGHT), Canvas(WIDTH, HEIGHT), Canvas(WIDTH, SCENE)
    coins, slimes, fire, ground = scene(back, days, today)
    logo(sign, titles.TITLES[tier][1])
    panels(front, days, trophies, skills, today)

    def both(frames, places, palette):
        """Two animation frames of the same sprite in several places."""
        result = []
        for rows in frames:
            c = Canvas(WIDTH, HEIGHT)
            for x, y in places:
                c.sprite(rows, x, y, palette)
            result.append(c.svg())
        return result

    values = {item: value for item, value, _, _ in trophies}
    power = level.level(points)
    show = battle.battle(heroes.LOOKS[tier], tier, ground, coins, list(dict.fromkeys(slimes)), (SLIME, SLIME_COLORS), ITEM_COLORS,
                                         [values["potion"], values["sword"], values["flame"]], (eclipse(1.7), eclipse(2.1)), power, sum(days.values()) * power)
    fire_frames = both(FIRE, [fire], FIRE_COLORS)
    rng = random.Random(8)
    sparks = []
    for _ in range(2):
        c = Canvas(WIDTH, HEIGHT)
        for _ in range(16):
            c.dot(rng.randrange(6, WIDTH - 6), rng.randrange(96, 128), rng.choice(("#FFF0B0", "#FFC94D")))
        for _ in range(5):
            c.dot(fire[0] + rng.randrange(1, 8), fire[1] - rng.randrange(1, 9), "#F6A53C")
        sparks.append(c.svg())
    embers = "".join(f'<rect class="e" x="{fire[0] + 2 + i % 5}" y="{fire[1] + i % 3}" width="1" height="1" fill="{color}" style="animation-delay:-{i * .37:.2f}s"/>'
                     for i, color in enumerate(("#FFC94D", "#F6A53C", "#F2603F", "#FFF0B0", "#F6A53C", "#FFC94D", "#F2603F")))
    comet = Canvas(WIDTH, SCENE)
    for i in range(14):
        comet.dot(168 + i, 14 - i // 2, "#FFFFFF" if i < 4 else "#FFE59A" if i < 9 else "#8A7BC8")
    clouds = Canvas(WIDTH, SCENE)
    for x, y, w in ((112, 58, 34), (6, 72, 26), (170, 76, 30), (138, 20, 22)):
        clouds.rect(x, y, w, 2, "#E89AA6")
        clouds.rect(x + 4, y - 2, w - 11, 2, "#FFC9B0")
        clouds.rect(x + 9, y - 4, w // 3, 2, "#FFE3C4")
    label = f"{ME['name']}, {titles.TITLES[tier][1]}. " + ", ".join(f"{v:,} {name}" for _, v, name, _ in trophies)
    pair = lambda frames, kind="": f'<g class="a {kind}">{frames[0]}</g><g class="b {kind}">{frames[1]}</g>'
    # the stage has rounded top corners; its bottom edge hides behind the panels
    before = f'{show["defs"]}<defs>{sky()}<clipPath id="stage"><rect width="{WIDTH}" height="{SCENE + 4}" rx="2.5"/></clipPath><clipPath id="page"><rect width="{WIDTH}" height="{HEIGHT + 4}" rx="2.5"/></clipPath></defs>'
    scenery = (f'<g id="land"><rect width="{WIDTH}" height="{SCENE}" fill="url(#sky)"/><g class="star">{comet.svg()}</g>{pair((eclipse(1), eclipse(1.7)), "sun")}<g class="cloud">{clouds.svg()}</g>'
               f'{back.svg()}</g>{pair(sparks, "slow")}{show["world"]}{pair(fire_frames, "fast")}{embers}')
    name = f'<g id="sign">{sign.svg()}</g>'  # part of the picture, so attacks can cover it, cut it and swallow it
    body = (f'<g class="t" style="animation-name:{show["jolt"]}"><g clip-path="url(#stage)"><g class="t" style="animation-name:{show["camera"]}">{scenery}{show["styles"].show(name, *show["calm"])}{show["front"]}</g>'
            f'{show["overlay"]}</g><g id="panels">{front.svg()}</g><g clip-path="url(#page)">{show["outside"]}</g></g>')
    before = show["styles"].style() + before
    return document(WIDTH, HEIGHT, body, label, before)


def main():
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    wrong = settings.problems(ME, pages.KNOWN_ICONS, pages.PICTURES)
    if wrong:
        raise SystemExit("Please fix profile.toml:\n- " + "\n- ".join(wrong))
    now = datetime.now(HERE)
    days, merged, skills = fetch(now.date())
    if not any(days.values()):
        raise SystemExit("GitHub returned no contributions; keeping the published image.")
    trophies, total = trophy_list(days, merged, now.date()), sum(days.values())
    points = level.experience(total, trophies, skills)
    tier = titles.current(points)
    files = {
        "title.svg": draw(days, trophies, skills, now),
        "titles.svg": titles.titles(points, total, FIRST_YEAR, trophies, ITEMS, ITEM_COLORS),
        **pages.build(days, now.date(), *heroes.LOOKS[tier], titles.TITLES[tier][1]),
    }
    for name, content in files.items():
        (out / name).write_text(content, encoding="utf-8", newline="\n")
        print(f"{name}: {len(content) // 1024} KB")
    print(f"{sum(days.values())} contributions, {merged} merged pull requests, {skills}")


if __name__ == "__main__":
    main()
