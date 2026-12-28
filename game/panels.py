"""The world map, quest log, inventory and buttons below the title screen."""
import json
import math
import random
from datetime import timedelta
from pathlib import Path

import heroes
from pixels import GOLD, INK, LINE, MUTED, NAVY, PANEL, TEXT, Canvas, document, text_width, wrap, window

ICONS = json.loads((Path(__file__).parent / "icons.json").read_text(encoding="utf-8"))
OWN = {"k": INK, "w": "#FFFFFF", "c": "#F3E3BF", "n": "#B98A55", "N": "#7C5333", "r": "#F2603F", "b": "#4FA8E8", "B": "#2B62B8",
       "g": "#8B93C4", "G": "#D5DBF5", "y": "#FFC94D", "o": "#D9862B"}
OWN_ICONS = {
    "lora": ["..................", "..kkkkkkkkkkkk....", ".kcccccccccccnk...", ".kcnkkkkkkkccnk...", ".kkkcccccccckkk...", "...kcrrrrccck.....",
             "...kccccccccck....", "...kcbbbbbbcck....", "...kccccccccck....", "...kcrrrrrcyck....", "...kcccccccyyck...", "...kcbbbbyyyyyyk..",
             "...kccccccyyyck...", "...kcrrrcyyyyyk...", ".kkkcccccykcyyk...", "kcccccccccccck....", "knnnnnnnnnnnk.....", ".kkkkkkkkkkk......"],
    "llama": ["..................", "....kk.kk.........", "...kwkkwk.........", "...kwwwwwk........", "...kwwkwwk........", "..kwwwwwwk........",
              "..kNwwwwwk........", "..kwwwwwk.........", "...kkwwwk.........", "....kwwwkkkkkkk...", "....krrrwwwwwwwk..", "....kyyywwwwwwwwk.",
              "....kwwwwwwwwwwk..", "....kwwwwwwwwwk...", "....kcwkcwkcwck...", "....kck.kckkck....", "....kNk.kNkkNk....", "....kkk.kkkkkk...."],
    "ocr": ["..................", "kkkkk........kkkkk", "kyyyk........kyyyk", "kykk..........kkyk", "kyk....kkkk....kyk", "kkk..kkGGGGkk..kkk",
            "....kGwwbbwwGk....", "...kGwwbBBbwwGk...", "..kGwwbBkkBbwwGk..", "..kGwwbBkkBbwwGk..", "...kGwwbBBbwwGk...", "....kGwwbbwwGk....",
            "kkk..kkGGGGkk..kkk", "kyk....kkkk....kyk", "kykk..........kkyk", "kyyyk........kyyyk", "kkkkk........kkkkk", ".................."],
    "sql": ["..................", ".....kkkkkkkk.....", "...kkGGGGGGGGkk...", "..kGGwwwwwwGGGGk..", "..kgGGGGGGGGGGgk..", "..krkkGGGGGGkkrk..",
            "..krrrkkkkkkrrrk..", "..krwrrrrrrrrrrk..", "..krwrrrrrrrrrrk..", "..kgkkrrrrrrkkgk..", "..kGGGkkkkkkGGgk..", "..kGwGGGGGGGGGgk..",
            "..krkkGGGGGGkkrk..", "..krrrkkkkkkrrrk..", "..krwrrrrrrrrrrk..", "...kkrrrrrrrrkk...", ".....kkkkkkkk.....", ".................."],
}


def icon(c, name, x, y):
    if name in OWN_ICONS:
        c.rect(x, y, 18, 18, "#242938")
        c.sprite(OWN_ICONS[name], x, y, OWN)
    else:
        c.sprite(ICONS[name]["rows"], x, y, ICONS[name]["palette"])
    for i, j in ((0, 0), (17, 0), (0, 17), (17, 17)):
        c.dot(x + i, y + j, INK)


def heading(c, y, title, note=""):
    c.rect(0, 0, c.w, c.h, INK)
    c.text(title, 6, y + 10, GOLD, "big")
    start = 6 + len(title) * 8 + 4
    end = 243 - (c.text(note, 243, y + 9, MUTED, "small", "end") + 5 if note else 0)
    for x in range(start, int(end), 4):
        c.rect(x, y + 6, 2, 1, "#454590")


# ---------------------------------------------------------------- world map

TREE = ["..gg..", ".gGGg.", "gGGggd", ".gggd.", "gGgggd", "..nn.."]
TREE_COLORS = {"G": "#5DBB63", "g": "#2F8F57", "d": "#1F6B50", "n": "#6E3B2E"}
CASTLE = ["r..r..r.", "WkWkWkW.", "WWWWWWwk", "WyWWyWwk", "WWWWWWwk", "WWkkWWwk", "WWkkWWwk"]
CASTLE_COLORS = {"r": "#F2603F", "W": "#F3EEDC", "w": "#B9B4C9", "k": "#4A3F6B", "y": "#FFC94D"}
SHIP = ["......k......", ".....kwk.....", "....kwwkk....", "...kwwwkwk...", "..kwwwwkwwk..", "..krrrrkrrk..", ".kwwwwwkwwwk.", ".kkkkkkkkkkk.",
        "knnnnnnnnnnnk", ".kNNNNNNNNNk.", "..kkkkkkkkk.."]


def world(days, today):
    c, waves = Canvas(250, 186), (Canvas(250, 186), Canvas(250, 186))
    rng = random.Random(7)
    heading(c, 2, "World map", "one tile per day, past year")
    window(c, 3, 16, 244, 167)
    sea, deep = "#2E6FB7", "#285FA3"
    c.rect(6, 19, 238, 148, sea)
    for y in range(19, 167):
        for x in range(6, 244):
            if math.sin(x / 13 + math.sin(y / 9) * 2) + math.sin(y / 11) > 1.05:
                c.dot(x, y, deep)
    start = today - timedelta(days=(today.weekday() + 1) % 7 + 51 * 7)
    count = lambda w, d: days.get((start + timedelta(days=7 * w + d)).isoformat(), 0) if 0 <= w < 52 and 0 <= d < 7 else 0
    here = (51, (today - start).days % 7)
    for w in range(52):
        band, column = divmod(w, 26)
        x0, y_band = 21 + column * 8, 32 + band * 72
        first = start + timedelta(days=7 * w)
        if w == 0 or first.day <= 7:
            c.text(f"{first:%b}", x0 + 1, y_band - 4, "#FFFFFF")
        for d in range(7):
            n, y0 = count(w, d), y_band + d * 8
            if (w, d) > here:
                for j in range(8):
                    for i in range(8):
                        if (i + j) % 2 == 0:
                            c.dot(x0 + i, y0 + j, "#7FA6D6")
                continue
            if not n:
                if rng.random() < .55:
                    wx, wy = x0 + rng.randint(0, 3), y0 + rng.randint(1, 6)
                    for frame, shift in enumerate((0, 1)):
                        waves[frame].rect(wx + shift, wy, 3, 1, "#7DB8E8")
                continue
            left = column and count(w - 1, d)
            right = column < 25 and count(w + 1, d)
            up, down = count(w, d - 1), count(w, d + 1)
            c.rect(x0, y0, 8, 8, "#6CC25E")
            for i, j in ((1, 2), (5, 1), (3, 5), (6, 6)):
                if rng.random() < .6:
                    c.dot(x0 + i, y0 + j, "#9BE07A")
            if not left:
                c.rect(x0, y0, 1, 8, "#F2DDA0")
            if not right:
                c.rect(x0 + 7, y0, 1, 8, "#E3C584")
            if not up:
                c.rect(x0, y0, 8, 1, "#F2DDA0")
            if not down:
                c.rect(x0, y0 + 6, 8, 1, "#F2DDA0")
                c.rect(x0, y0 + 7, 8, 1, "#B98A55")
                c.rect(x0, y0 + 8, 8, 1, "#22508C")
            for corner, a, b in (((0, 0), left, up), ((7, 0), right, up), ((0, 7), left, down), ((7, 7), right, down)):
                if not a and not b:
                    c.dot(x0 + corner[0], y0 + corner[1], sea)
            if n >= 20:
                c.sprite(CASTLE, x0, y0, CASTLE_COLORS)
            elif n >= 10:
                for j in range(7):
                    for i in range(-j // 2 - 1, j // 2 + 2):
                        if 0 <= 4 + i < 8:
                            c.dot(x0 + 4 + i, y0 + j, "#FFFFFF" if j < 2 or (j == 2 and i % 2) else "#A79BC4" if i < 0 else "#6D5F96")
            elif n >= 4:
                c.sprite(TREE, x0 + 1, y0 + 1, TREE_COLORS)
            elif rng.random() < .4:
                c.dot(x0 + 3, y0 + 3, rng.choice(("#FFC94D", "#FF9EB0", "#FFFFFF")))
    x = 6 + 6
    for label, tile in (("rest", 0), ("1-3", 1), ("4-9", 4), ("10-19", 10), ("20+ contributions", 20)):
        c.rect(x, 171, 8, 8, sea if not tile else "#6CC25E")
        if tile == 0:
            c.rect(x + 1, 173, 3, 1, "#7DB8E8"); c.rect(x + 4, 176, 3, 1, "#7DB8E8")
        if tile == 4:
            c.sprite(TREE, x + 1, 172, TREE_COLORS)
        if tile == 10:
            for j in range(7):
                for i in range(-j // 2 - 1, j // 2 + 2):
                    if 0 <= 4 + i < 8:
                        c.dot(x + 4 + i, 171 + j, "#FFFFFF" if j < 2 else "#A79BC4" if i < 0 else "#6D5F96")
        if tile == 20:
            c.sprite(CASTLE, x, 171, CASTLE_COLORS)
        x += 10 + round(c.text(label, x + 10, 178, TEXT)) + 6
    marker = Canvas(250, 186)
    mx, my = 21 + 25 * 8, 32 + 72 + here[1] * 8
    marker.sprite(["kkkkkkk", "krrrrrk", ".krrrk.", "..krk..", "...k..."], mx, my - 6, {"k": INK, "r": "#F2603F"})
    ship = Canvas(250, 186)
    ship.sprite(SHIP, 229, 90, OWN)
    body = (c.svg() + f'<g class="a slow">{waves[0].svg()}</g><g class="b slow">{waves[1].svg()}</g>'
            f'<g class="hop">{marker.svg()}</g><g class="bob">{ship.svg()}</g>')
    return document(250, 186, body, "World map of the past year: busier days are forests, mountains and castles")


# ---------------------------------------------------------------- quest pictures, 72 by 62

def office(c, f):
    c.rect(0, 0, 72, 62, "#2B2A5E")
    for y in range(0, 44, 6):
        c.rect(0, y, 72, 1, "#333270")
    c.rect(6, 5, 20, 17, "#6E4A3A"); c.rect(8, 7, 16, 13, "#141845")
    for x, y in ((10, 9), (20, 10), (13, 16), (22, 17)):
        c.dot(x, y, "#FFFFFF")
    c.rect(16, 10, 4, 4, "#FFF0B0"); c.rect(15, 7, 1, 13, "#6E4A3A"); c.rect(8, 13, 16, 1, "#6E4A3A")
    c.rect(50, 6, 18, 2, "#6E4A3A")
    for i, color in enumerate(("#F2603F", "#4FA8E8", "#FFC94D", "#5DBB63", "#A56BE0", "#F3EEDC")):
        c.rect(51 + i * 3, 0 + i % 2, 2, 6 - i % 2, color)
    c.rect(0, 44, 72, 18, "#7C4A34"); c.rect(0, 44, 72, 2, "#B9774A"); c.rect(0, 46, 72, 1, "#5A3328")
    c.rect(4, 47, 20, 15, "#6A3E2E"); c.rect(6, 50, 16, 4, "#8C5A3E"); c.rect(13, 51, 3, 1, GOLD); c.rect(6, 56, 16, 4, "#8C5A3E"); c.rect(13, 57, 3, 1, GOLD)
    for x, y, w, h in ((3, 24, 20, 16), (25, 16, 26, 22)):
        c.rect(x - 1, y - 1, w + 2, h + 2, INK); c.rect(x, y, w, h, "#10204A"); c.rect(x + w // 2 - 2, y + h + 1, 4, 3, "#8B93C4"); c.rect(x + w // 2 - 5, 43, 10, 1, "#8B93C4")
    for i, h in enumerate((4, 7, 5, 10, 8 + f * 2)):
        c.rect(5 + i * 4 - 1, 38 - h, 3, h, "#4FD0B8" if i < 4 else GOLD)
    line = (31, 29, 30, 26, 27, 23, 24, 20 + f)
    for i in range(7):
        for k in range(3):
            c.rect(27 + i * 3 + k, round(line[i] + (line[i + 1] - line[i]) * k / 3), 1, 2, "#F2703F")
    for i in range(4):
        c.rect(27, 33 + i, 22, 1, "#1B3570" if i % 2 else "#28498C")
    c.rect(27, 18, 9, 1, "#A9B2DE")
    c.rect(28, 41, 18, 3, "#D5DBF5"); c.rect(28, 43, 18, 1, "#8B93C4")
    # the assistant
    c.rect(54, 23, 15, 13, INK); c.rect(55, 24, 13, 11, "#D5DBF5"); c.rect(55, 33, 13, 2, "#8B93C4"); c.rect(57, 26, 9, 6, "#10204A")
    c.rect(58, 28 + f, 2, 2 - f, "#4FD0B8"); c.rect(63, 28 + f, 2, 2 - f, "#4FD0B8"); c.rect(61, 20, 1, 3, INK); c.rect(60, 18, 3, 2, "#F2603F" if f else "#FFC94D")
    c.rect(56, 36, 11, 8, INK); c.rect(57, 36, 9, 8, "#8B93C4"); c.rect(60, 38, 3, 3, GOLD); c.rect(52, 37 - f, 4, 2, "#D5DBF5")


def arena(c, f):
    for y in range(62):
        c.rect(0, y, 72, 1, ("#120F3A", "#1B1650", "#2A1F6B", "#432C86")[min(3, y // 11)])
    rng = random.Random(5)
    for _ in range(26):
        c.dot(rng.randrange(72), rng.randrange(34), rng.choice(("#FFFFFF", "#8F86D6")))
    lit = {(0, 1): "#7A62E0", (1, 3): "#7A62E0", (2, 1): "#7A62E0", (1, 0): "#7A62E0"}
    for row in range(4):
        for i in range(-1, 6):
            cx, cy = i * 16 + (row % 2) * 8 + 4, 34 + row * 8
            top = lit.get((row, i), "#3D3796")
            for j, half in enumerate((2, 4, 6, 7, 7, 7, 7, 6, 4, 2)):
                c.rect(cx - half, cy + j, 2 * half + 1, 1, top)
                c.dot(cx - half, cy + j, "#8F7BF0" if j < 5 else "#241F63")
                c.dot(cx + half, cy + j, "#241F63")
            c.rect(cx - 2, cy, 5, 1, "#8F7BF0")
            c.rect(cx - 2, cy + 9, 5, 1, "#241F63")
    unit = ["..kkkk..", ".kCCCCk.", "kCCCCCck", "kCskskck", "kCsssskk", ".kkkkkk.", "kCCyCcck", "kCCCCcck", ".kckkck.", ".kkkkkk."]
    for x, y, light, dark in ((16, 29, "#F2603F", "#B8382F"), (56, 37, "#4FD0B8", "#2A8F86"), (16, 45, "#FFC94D", "#D9862B"), (8, 37, "#7FD0E8", "#3F7FC4")):
        c.rect(x, y + 9, 9, 2, "#1B1650")
        c.sprite(unit, x, y - (f if x != 16 else 0), {"k": INK, "C": light, "c": dark, "s": "#F6C79B", "y": "#FFFFFF"})
    # crystal ball holding the model
    glow = 17 + f
    for y in range(-glow, glow + 1):
        for x in range(-glow, glow + 1):
            d = math.hypot(x, y)
            if d <= 10.5:
                color = "#FFFFFF" if math.hypot(x + 4, y + 4) < 2 else "#C6A8FF" if d < 5 + f else "#8A5CF0" if d < 8 else "#5B36B8"
                c.dot(36 + x, 16 + y, color)
            elif d <= 11.5:
                c.dot(36 + x, 16 + y, INK)
            elif d <= glow and (x + y) % 2 == 0 and d < 14 + 2 * math.sin(math.atan2(y, x) * 6):
                c.dot(36 + x, 16 + y, "#A56BE0")
    for a, b in (((31, 13), (36, 11)), ((36, 11), (41, 14)), ((31, 13), (33, 19)), ((33, 19), (39, 20)), ((41, 14), (39, 20)), ((36, 11), (33, 19)), ((31, 13), (39, 20))):
        for k in range(9):
            c.dot(round(a[0] + (b[0] - a[0]) * k / 8), round(a[1] + (b[1] - a[1]) * k / 8), "#FFF0B0")
    for x, y in ((31, 13), (36, 11), (41, 14), (33, 19), (39, 20)):
        c.rect(x - 1, y - 1, 2, 2, "#FFFFFF" if (x + f) % 2 else GOLD)


def library(c, f):
    c.rect(0, 0, 72, 62, "#3B2440")
    rng = random.Random(9)
    colors = ("#B8382F", "#F2703F", "#D9A441", "#2F8F57", "#2B62B8", "#6B3BA8", "#A7B0D8", "#7C4A34")
    for x0, w in ((0, 24), (48, 24)):
        c.rect(x0, 0, w, 50, "#5A3328")
        for shelf in range(4):
            y = 11 + shelf * 12
            c.rect(x0 + 2, y - 10, w - 4, 10, "#24142B"); c.rect(x0, y, w, 2, "#A0643E"); x = x0 + 2
            while x < x0 + w - 4:
                bw, bh, color = rng.choice((2, 2, 3)), rng.randint(6, 9), rng.choice(colors)
                if rng.random() < .1:
                    x += 2; continue
                c.rect(x, y - bh, bw, bh, color); c.rect(x, y - bh + 2, bw, 1, "#F3E3BF"); c.rect(x + bw - 1, y - bh, 1, bh, "#24142B") if bw == 3 else None
                x += bw
    # arched window
    for y in range(2, 34):
        half = 9 if y > 11 else round(math.sqrt(max(0, 81 - (11 - y) ** 2)))
        c.rect(36 - half - 1, y, 2 * half + 3, 1, "#8C5A3E")
        for x in range(36 - half + 1, 36 + half):
            c.dot(x, y, ("#FFE59A", "#F6A27C", "#CF7396", "#8A56A8")[min(3, (abs(x - 36) // 3 + y // 9) % 4)])
    c.rect(36, 2, 1, 32, "#5A3328"); c.rect(27, 14, 19, 1, "#5A3328"); c.rect(27, 24, 19, 1, "#5A3328")
    c.rect(0, 50, 72, 12, "#6A3E2E")
    for y in (50, 54, 58):
        c.rect(0, y, 72, 1, "#8C5A3E")
    c.rect(22, 54, 29, 8, "#B8382F"); c.rect(24, 55, 25, 1, GOLD)
    # lectern and glowing book
    c.rect(33, 44, 7, 14, INK); c.rect(34, 44, 5, 13, "#A0643E"); c.rect(29, 57, 15, 3, INK); c.rect(30, 57, 13, 2, "#7C4A34")
    for i in range(12):
        c.rect(24 + i, 38 + (i < 3) * 0 + (i > 9), 1, 6, "#FFF6DC"); c.rect(37 + i, 38 + (i < 2), 1, 6, "#F3E3BF")
    c.rect(23, 44, 27, 2, INK); c.rect(24, 44, 25, 1, "#B8382F"); c.rect(36, 38, 1, 6, "#B98A55")
    for y in (40, 42):
        c.rect(26, y, 8, 1, "#A7B0D8"); c.rect(39, y, 8, 1, "#A7B0D8")
    for i, (x, y) in enumerate(((30, 33), (43, 31), (36, 28), (26, 28), (47, 36), (33, 24), (40, 23))):
        yy = y - f * 2 if i % 2 else y + f
        c.dot(x, yy, "#FFFFFF"); c.dot(x - 1, yy, GOLD); c.dot(x + 1, yy, GOLD); c.dot(x, yy - 1, GOLD); c.dot(x, yy + 1, GOLD)
    for x in (21, 50):
        c.rect(x, 44, 2, 7, "#F3E3BF"); c.rect(x, 40 - f, 2, 4 + f, "#FFC94D"); c.dot(x + f, 39 - f, "#F2703F")


QUESTS = {
    "work": (office, "Business apps", "Private, at work", "Dashboards, reporting and Excel automation on web and desktop, with an AI assistant over MCP.",
             ("django", "fastapi", "graphql", "react", "nextjs", "electron", "postgres", "docker")),
    "tft": (arena, "Coaching TFT", "Private", "Reads the Teamfight Tactics screen with computer vision, then plans each round with a local LLM.",
            ("py", "opencv", "ocr", "llama", "cs")),
    "course": (library, "Full Course", "Open source", "eLearning platform with AI-made lessons, anti-cheat exams and live gamification.",
               ("nextjs", "nestjs", "graphql", "postgres", "googlegemini")),
}


def picture(c, frames, draw, x, y):
    c.rect(x - 2, y - 2, 76, 66, INK)
    c.rect(x - 1, y - 1, 74, 64, "#8B93C4")
    for index, target in enumerate(frames):
        art = Canvas(72, 62)
        draw(art, index)
        target.paste(art, x, y)


def quest(key, title_row):
    draw, title, status, about, tools = QUESTS[key]
    top = 16 if title_row else 0
    height = top + 85
    c, frames = Canvas(250, height), (Canvas(250, height), Canvas(250, height))
    if title_row:
        heading(c, 2, "Quest log", "what I'm building now")
    else:
        c.rect(0, 0, 250, height, INK)
    window(c, 3, top, 244, 82)
    picture(c, frames, draw, 10, top + 10)
    c.text(title, 90, top + 16, TEXT, "big")
    c.text(status, 90, top + 26, GOLD if status == "Open source" else MUTED)
    lines = wrap(about, 152)
    assert len(lines) <= 3, (key, lines)
    for i, line in enumerate(lines):
        c.text(line, 90, top + 36 + i * 9, TEXT)
    for i, name in enumerate(tools):
        icon(c, name, 90 + i * 19, top + 59)
    return document(250, height, layers(c, frames), f"{title} ({status}). {about}")


def layers(c, frames):
    return f'{c.svg()}<g class="a">{frames[0].svg()}</g><g class="b">{frames[1].svg()}</g>'


# ---------------------------------------------------------------- inventory

BAG = (
    ("Backend", (("py", "Python"), ("django", "Django"), ("fastapi", "FastAPI"), ("nestjs", "NestJS"), ("graphql", "GraphQL"))),
    ("Frontend", (("ts", "TypeScript"), ("react", "React"), ("nextjs", "Next.js"), ("tailwind", "Tailwind"), ("antdesign", "Ant Design"), ("electron", "Electron"))),
    ("AI", (("modelcontextprotocol", "MCP"), ("lora", "LoRA"), ("llama", "llama.cpp"), ("googlegemini", "Gemini"), ("opencv", "OpenCV"), ("ocr", "OCR"))),
    ("Data", (("postgres", "PostgreSQL"), ("sqlite", "SQLite"), ("prisma", "Prisma"), ("docker", "Docker"), ("githubactions", "Actions"))),
    ("Deploy", (("vercel", "Vercel"), ("neon", "Neon"), ("render", "Render"), ("azure", "Azure"), ("firebase", "Firebase"), ("googleplay", "Google Play"))),
    ("Veteran", (("cs", "C#"), ("dotnet", ".NET"), ("sql", "SQL Server"), ("flutter", "Flutter"))),
)


def inventory():
    row_height = 47
    height = 16 + 5 + len(BAG) * row_height + 5
    c = Canvas(250, height)
    heading(c, 2, "Inventory", "tools I use")
    window(c, 3, 16, 244, height - 19)
    for row, (group, tools) in enumerate(BAG):
        y = 21 + row * row_height
        width = c.text(group, 11, y + 9, GOLD)
        for x in range(int(width) + 16, 238, 4):
            c.rect(x, y + 6, 2, 1, "#454590")
        for i, (name, label) in enumerate(tools):
            x = 11 + i * 39
            c.rect(x + 5, y + 13, 22, 22, INK)
            c.rect(x + 6, y + 14, 20, 20, "#343A8C")
            icon(c, name, x + 7, y + 15)
            c.text(label, x + 16, y + 43, TEXT, "small", "middle", fit=36)
    names = "; ".join(f"{group}: " + ", ".join(name for _, name in tools) for group, tools in BAG)
    return document(250, height, c.svg(), f"Inventory. {names}")


# ---------------------------------------------------------------- dialogue

def dialogue(hero, colors, title):
    c, arrow = Canvas(250, 64), Canvas(250, 64)
    c.rect(0, 0, 250, 64, INK)
    window(c, 3, 8, 244, 54)
    window(c, 8, 1, 44 + round(text_width(title)), 15)
    c.text("Tam", 15, 12, GOLD, "big")
    c.text(title, 44, 11.5, TEXT)
    c.rect(200, 16, 40, 38, INK)
    c.rect(201, 17, 38, 36, "#8A56A8")
    for y in range(17, 53):
        for x in range(201, 239):
            if (x + y) % 2 and y > 34 or y > 42:
                c.dot(x, y, "#CF7396")
    face = Canvas(38, 36)
    face.sprite(heroes.portrait(hero, 19, 18), 0, 0, colors, 2)
    c.paste(face, 201, 17)
    text = ("Hi! I'm a full-stack developer in Vietnam. I build Python backends, React and TypeScript frontends, "
            "and tools that put language models to work.")
    lines = wrap(text, 180)
    assert len(lines) <= 4, lines
    for i, line in enumerate(lines):
        c.text(line, 12, 27 + i * 9.5, TEXT)
    arrow.sprite(["yyyyy", ".yyy.", "..y.."], 190, 55, {"y": GOLD})
    return document(250, 64, f'{c.svg()}<g class="hop">{arrow.svg()}</g>', text)


# ---------------------------------------------------------------- buttons

ENVELOPE = ["kkkkkkkkkkkkkkk", "kwkwwwwwwwwwkwk", "kwwkwwwwwwwkwwk", "kwwwkwwwwwkwwwk", "kwwwwkwwwkwwwwk", "kwwwwwkkkwwwwwk", "kwwwwwwrwwwwwwk", "kwwwwwrrrwwwwwk",
            "kwwwwwwrwwwwwwk", "kGGGGGGGGGGGGGk", "kkkkkkkkkkkkkkk"]
PAPER = ["kkkkkkkkkk...", "kwwwwwwwkck..", "kwbbbwwwkcck.", "kwbbbwwwkkkkk", "kwwwwwwwwwwwk", "kwggggggggwwk", "kwwwwwwwwwwwk", "kwggggggggwwk", "kwwwwwwwwwwwk",
         "kwggggggwwwwk", "kwwwwwwwwwwwk", "kGGGGGGGGGGGk", "kkkkkkkkkkkkk"]


def button(label, rows, side):
    c = Canvas(125, 30)
    c.rect(0, 0, 125, 30, INK)
    x = 3 if side == "left" else 1
    window(c, x, 2, 121, 24)
    c.rect(x + 3, 5, 115, 9, "#2E3480")
    c.sprite(rows, x + 12, 14 - len(rows) // 2, OWN)
    c.text(label, x + 34, 18, GOLD, "big")
    return document(125, 30, c.svg(), label)


def build(days, today, hero, colors, title):
    return {
        "dialogue.svg": dialogue(hero, colors, title),
        "world.svg": world(days, today),
        **{f"quest-{key}.svg": quest(key, key == "work") for key in QUESTS},
        "inventory.svg": inventory(),
        "email.svg": button("Email me", ENVELOPE, "left"),
        "cv.svg": button("My CV", PAPER, "right"),
    }
