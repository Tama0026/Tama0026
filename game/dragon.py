"""Zero Light's true shape: a dragon of the void, seen from the front. The body is drawn once, the wings in three poses."""
from pixels import INK, Canvas
from shapes import disc, polygon, stroke

NIGHT = ("#0B0A10", "#191820", "#2A2832", "#403E4C")  # its scales, from shadow to light
BONE = ("#4B4957", "#767483", "#A5A3B2", "#ECEAF4")  # horns, claws and teeth
WIDE, TALL, MIDDLE, TOP = 250, 248, 125, 32  # the shoulders are at (125, 92), below TOP free rows for the horns
# from the shoulder outwards: elbow, wrist, the tips of the four fingers, and where the skin meets the body
WINGS = (
    ((30, -30), (52, -62), ((118, -86), (124, -44), (112, -6), (76, 20)), (8, 34)),
    ((36, -20), (66, -36), ((123, -34), (122, 4), (100, 34), (62, 44)), (8, 38)),
    ((34, -4), (66, 0), ((116, 34), (100, 66), (72, 84), (42, 74)), (8, 44)),
)

# the same for the dragon seen from the side, the near wing and the far one
SIDE_WINGS = (
    (((57, 22), (63, 4), ((82, -13), (91, 0), (89, 15), (77, 27)), (58, 43)), ((46, 20), (51, 2), ((58, -16), (72, -12), (74, 2)), (54, 36))),
    (((60, 27), (69, 15), ((92, 4), (94, 18), (89, 33), (75, 40)), (58, 45)), ((52, 22), (59, 8), ((76, -8), (86, 0), (84, 12)), (56, 38))),
    (((62, 33), (72, 32), ((94, 33), (93, 48), (84, 60), (69, 60)), (57, 48)), ((56, 26), (65, 20), ((86, 12), (92, 24), (86, 34)), (58, 42))),
)


def spots(c):
    return {(x, y) for y, row in enumerate(c.grid) for x, color in enumerate(row) if color}


def outlined(c, colors):
    """The picture with glowing lines around it, the brightest one outside its own edge first."""
    result, done = Canvas(c.w, c.h), spots(c)
    edge = set(done)
    for color in colors:
        fresh = {(x + i, y + j) for x, y in edge for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))} - done
        for x, y in fresh:
            result.dot(x, y, color)
        done |= fresh
        edge = fresh
    result.paste(c, 0, 0)
    return result


def wing(power, pose):
    """The right one, with the shoulder at (6, 112). The left one is its mirror image."""
    elbow, wrist, tips, hem = WINGS[pose]
    c, at = Canvas(162, 240), lambda p: (6 + p[0] * 1.2, 112 + p[1] * 1.2)
    ends = [*tips, hem]
    for n, (a, b) in enumerate(zip(ends, ends[1:])):  # skin between two fingers, hanging a little
        sag = ((a[0] + b[0]) / 2 * .8 + wrist[0] * .2, (a[1] + b[1]) / 2 * .8 + wrist[1] * .2)
        curve = [((1 - t) ** 2 * a[0] + 2 * t * (1 - t) * sag[0] + t * t * b[0], (1 - t) ** 2 * a[1] + 2 * t * (1 - t) * sag[1] + t * t * b[1]) for t in (k / 8 for k in range(9))]
        root = [wrist] if n < 3 else [wrist, elbow, (0, 0)]
        polygon(c, [at(p) for p in root[:1] + curve + root[:0:-1]], NIGHT[1 + n % 2])
        inner = [((p[0] * .62 + wrist[0] * .38), (p[1] * .62 + wrist[1] * .38)) for p in curve]
        polygon(c, [at(p) for p in [wrist] + inner], NIGHT[2 + n % 2])
    for tip in tips:
        stroke(c, [at(wrist), at(((wrist[0] + tip[0]) / 2 * 1.02, (wrist[1] + tip[1]) / 2 - 3)), at(tip)], 4, INK, 2)
        stroke(c, [at(wrist), at(((wrist[0] + tip[0]) / 2 * 1.02, (wrist[1] + tip[1]) / 2 - 3)), at(tip)], 2, BONE[2], 1)
    for thick, color in ((9, INK), (7, BONE[0]), (3, BONE[1])):
        stroke(c, [at((0, 0)), at(elbow), at(wrist)], thick, color, max(1, thick - 2))
    stroke(c, [at((0, -4)), at((elbow[0], elbow[1] - 4)), at((wrist[0], wrist[1] - 3))], 1, BONE[2])
    polygon(c, [at((wrist[0] - 3, wrist[1])), at((wrist[0] + 1, wrist[1] - 15)), at((wrist[0] + 4, wrist[1] + 1))], "#FFFFFF")  # the claw on the wrist
    return f'<g transform="translate(-6 -112)">{outlined(c, (power[2],)).svg()}</g>'


def head(power, roaring):
    """Seen from the front: hooked horns, three spikes on each cheek and a long jaw with fire in it."""
    c = Canvas(60, 62)
    s1, s2, s3, s4 = NIGHT
    b1, b2, b3, b4 = BONE

    def both(points, left, right=None):
        polygon(c, [(30 - x, y) for x, y in points], left)
        polygon(c, [(30 + x, y) for x, y in points], right or left)

    def dots(color, *places):
        for x, y, wide, high in places:
            c.rect(30 - x - wide, y, wide, high, color)
            c.rect(30 + x, y, wide, high, color)
    open_ = 1.12 if roaring else .86
    low = lambda points: [(x, 37 + (y - 37) * open_) for x, y in points]
    # cheek spikes, the lowest first
    for points, edge in (([(11, 31), (17, 30), (23, 35), (19, 35), (12, 36)], [(13, 34), (18, 34), (23, 35), (19, 35.6), (12, 36)]),
                         ([(12, 25), (20, 25), (28, 28), (21, 30), (13, 32)], [(13, 29.6), (20, 28), (28, 28), (21, 30.4), (13, 32)]),
                         ([(11, 21), (19, 20), (27, 15), (24, 22), (14, 27)], [(14, 25), (21, 22), (27, 15), (24, 22.6), (14, 27)])):
        both(points, b2)
        both(edge, b1)
    # horns: out, up and hooked back in
    both([(4, 18), (11, 14), (17, 11), (20, 7), (19, 3), (14, 0), (20, 0), (25, 4), (26, 9), (23, 15), (17, 19), (9, 22)], b2)
    both([(9, 19.6), (17, 16), (22, 11), (23, 6), (20, 0), (25, 4), (26, 9), (23, 15), (17, 19), (9, 22)], b1)
    dots(b3, (12, 14, 3, 1), (15, 13, 2, 1), (17, 11, 2, 1), (19, 8, 1, 3), (19, 4, 1, 3), (16, 1, 3, 1))
    dots(s3, (13, 16, 1, 3), (17, 14, 1, 3), (21, 11, 2, 1), (21, 7, 3, 1))
    # the lower jaw, the dark mouth and the teeth around it
    both(low([(0, 36), (14, 32), (13.4, 38), (10, 44), (7.6, 51), (6.4, 57), (4, 60), (0, 61)]), s2)
    both(low([(9, 40), (13.4, 36), (12, 41), (8.6, 47), (7, 53), (6.2, 57), (4, 60), (3, 58), (5, 54)]), s3)
    both(low([(0, 36), (11, 35), (9.6, 41), (6.6, 46), (5.4, 52), (4.4, 56), (2.6, 57.6), (0, 58)]), b3)
    both(low([(0, 36), (10.4, 35), (8.6, 40.6), (5.4, 45.6), (4.2, 51), (3.2, 55), (1.8, 56), (0, 56)]), "#050409")
    for x, y in ((7.6, 44), (5.6, 48.6), (4.6, 53)):
        both(low([(x + 1.4, y + 1), (x - 3, y - 2.4), (x + .6, y - 3)]), b4)
    # fire in the throat, never the same on both sides
    for color, points in ((power[2], [(-2, 56), (-4, 50), (-4, 46), (-7, 41), (-3, 43.4), (-2, 47), (-1, 44), (-2, 40), (1, 42), (1, 37), (2, 33), (4, 38), (4, 41), (7, 39), (6, 43), (4, 47), (4, 51), (2, 56)]),
                          (power[1], [(-1, 55), (-2, 50), (-3, 46), (0, 49), (1, 45), (2, 40), (3, 43), (3, 47), (2, 51), (1, 55)]),
                          *(((power[0], [(-1, 55), (0, 51), (1, 47), (2, 51), (1, 55)]),) if roaring else ())):
        polygon(c, [(30 + x, y) for x, y in low(points)], color)
    # skull
    both([(0, 15), (7, 15), (12, 18), (15, 21), (16, 27), (14, 33), (11, 36), (0, 37)], s3, s2)
    both([(9, 29), (15, 28), (14, 33), (11, 36), (9, 35)], s2, s1)
    dots(s4, (4, 17, 1, 3), (7, 18, 1, 3), (10, 19, 1, 2), (3, 22, 1, 3), (6, 22, 1, 2))
    # eyes, under a brow that falls towards the snout
    both([(3, 28), (5, 25), (14, 20), (15, 25), (11, 29), (5, 30)], "#050409")
    both([(4.4, 28), (8, 25.4), (13.6, 22), (13.4, 25), (10, 28), (6, 29)], power[2])
    both([(6, 27.4), (9, 25), (13.4, 22.6), (12.4, 25), (9, 27.4)], power[1])
    dots(power[0], (10, 24, 2, 2), (9, 25, 1, 2))
    both([(2, 27), (5, 23), (13, 18.4), (15, 21), (8, 24.6), (4, 28)], s4, s3)
    # snout
    both([(0, 26), (4, 27.4), (9, 30), (11.4, 35), (9, 38), (0, 38.6)], "#050409")
    both([(0, 23), (3, 25), (4, 29), (8, 31), (10, 35), (8, 38), (4, 39), (0, 38.6)], s4, s3)
    both([(0, 34), (6, 33), (9, 35), (8, 38), (4, 39), (0, 38.6)], s3, s2)
    dots("#050409", (3, 31, 3, 1), (3, 32, 2, 3))
    dots(b1, (2, 30, 4, 1), (6, 31, 2, 1), (8, 32, 1, 2))
    dots(s2, (0, 28, 1, 1), (0, 31, 1, 1), (0, 34, 1, 1))
    # crest
    both([(0, 9), (1, 11), (2.4, 14), (2.4, 20), (1, 25), (0, 27)], b2, b1)
    dots(b3, (0, 11, 1, 5))
    # upper teeth
    for x, y, long in ((0.4, 38.4, 2), (3, 39, 4), (5.6, 38.6, 3), (8.6, 37.4, 8)):
        both([(x - 1.4, y - .4), (x + 1.5, y - .4), (x + .3, y + long)], b4, b3 if x > 8 else b4)
    return c


def body(power, roaring):
    """Horns, head, chest, claws and tail. When it roars, the jaw drops and light burns in its throat."""
    c, light = Canvas(WIDE, TALL), "#FFFFFF"
    s1, s2, s3, s4 = NIGHT

    def shape(points, color):
        polygon(c, [(x, y + TOP) for x, y in points], color)

    def both(points, left, right=None):
        shape([(MIDDLE - x, y) for x, y in points], left)
        shape([(MIDDLE + x, y) for x, y in points], right or left)

    def lines(points, thick, left, right=None, end=None):
        stroke(c, [(MIDDLE - x, y + TOP) for x, y in points], thick, left, end)
        stroke(c, [(MIDDLE + x, y + TOP) for x, y in points], thick, right or left, end)
    # tail
    tail = [(MIDDLE, 160), (MIDDLE - 14, 186), (MIDDLE - 2, 206), (MIDDLE + 24, 206), (MIDDLE + 38, 192), (MIDDLE + 58, 194)]
    for thick, color, end in ((17, s1, 4), (13, s2, 3), (5, s3, 1)):
        stroke(c, [(x, y + TOP) for x, y in tail], thick, color, end)
    shape([(MIDDLE + 52, 193), (MIDDLE + 62, 180), (MIDDLE + 82, 190), (MIDDLE + 66, 206)], BONE[0])
    shape([(MIDDLE + 56, 193), (MIDDLE + 64, 184), (MIDDLE + 82, 190)], BONE[2])
    # hind legs
    both([(8, 142), (26, 136), (36, 150), (31, 168), (36, 184), (18, 188), (20, 170), (8, 164)], s2, s1)
    both([(14, 143), (26, 140), (32, 151), (26, 164), (20, 156)], s4, s3)
    for x in (18, 25, 32):
        both([(x, 183), (x + 5, 183), (x + 3, 196)], BONE[3], BONE[2])
    # chest, with plates
    both([(0, 74), (14, 78), (27, 88), (30, 104), (24, 126), (22, 148), (10, 166), (0, 170)], s2, s1)
    both([(15, 84), (26, 91), (27, 104), (21, 116), (17, 102)], s4, s3)
    for k in range(9):
        y, wide = 84 + k * 9, 12 - abs(k - 2) * .9
        both([(0, y), (wide, y - 3), (wide - 1, y + 4), (0, y + 8)], *((BONE[2], BONE[1]) if 1 < k < 5 else (BONE[1], BONE[0]) if k < 7 else (BONE[0], s4)))
        lines([(0, y + 8), (wide - 1, y + 4)], 1, s2)
    # arms and claws
    for thick, left, right in ((13, s1, s1), (10, s3, s2), (4, s4, s3)):
        lines([(26, 94), (41, 112), (31, 130)], thick, left, right, max(3, thick - 3))
    for tip in ((21, 143), (28, 147), (36, 146), (42, 138)):
        lines([(31, 130), tip], 4, BONE[3], BONE[2], 1)
    both([(20, 82), (39, 74), (36, 88), (44, 92), (32, 100), (22, 96)], BONE[1], BONE[0])  # shoulder spikes
    lines([(20, 82), (39, 74)], 1, BONE[2])
    both([(0, 52), (15, 54), (20, 66), (23, 84), (0, 92)], s2, s1)  # neck

    skull = head(power, roaring)
    for size, color in ((7, power[2]), (5, power[1]), (3, light)):  # the heart
        shape([(MIDDLE, 118 - size * 1.4), (MIDDLE + size, 118), (MIDDLE, 118 + size * 1.7), (MIDDLE - size, 118)], color)
    for y, row in enumerate(skull.grid):  # drawn at half size, so its pixels are as big as they should look
        for x, color in enumerate(row):
            if color:
                c.rect(round(MIDDLE + (x - 30) * 2.25), round(y * 2.25), 3, 3, color)
    return f'<g transform="translate({-MIDDLE} {-92 - TOP})">{outlined(c, (power[2],)).svg()}</g>'


def side(power, pose):
    """The dragon on the map, seen from its left while it hovers: 98 x 92, the shoulders at (50, 54)."""
    c = Canvas(98, 92)
    s1, s2, s3, s4 = NIGHT
    b1, b2, b3, b4 = BONE
    at = lambda points: [(x + 2, y + 18) for x, y in points]
    fill = lambda points, color: polygon(c, at(points), color)
    line = lambda points, thick, color, end=None: stroke(c, at(points), thick, color, end)

    def wing(shoulder, elbow, wrist, tips, hem, skins, bones):
        ends = [*tips, hem]
        for n, (a, b) in enumerate(zip(ends, ends[1:])):
            sag = (a[0] + b[0]) / 2 * .8 + wrist[0] * .2, (a[1] + b[1]) / 2 * .8 + wrist[1] * .2
            fill([wrist, a, sag, b] + ([] if n < len(tips) - 1 else [shoulder, elbow]), skins[n % 2])
        for tip in tips:
            line([wrist, tip], 1, bones[1])
        line([shoulder, elbow, wrist], 4, INK, 3)
        line([shoulder, elbow, wrist], 3, bones[0], 2)
        line([(shoulder[0], shoulder[1] - 1), (elbow[0] - 1, elbow[1] - 1), (wrist[0] - 1, wrist[1])], 1, bones[1])
        fill([(wrist[0] - 2, wrist[1] + 1), (wrist[0] - 3, wrist[1] - 6), (wrist[0] + 2, wrist[1])], b4)
    near, far = SIDE_WINGS[pose]
    wing((47, 35), *far, (s1, s2), (b1, b1))
    # tail, thin and curled up, with a blade at the end
    tail = [(56, 48), (62, 58), (71, 64), (81, 62), (87, 54), (86, 46)]
    line(tail, 9, s2, 2)
    line([(x - .6, y - 1) for x, y in tail], 4, s3, 1)
    fill([(86, 48), (81, 43), (86, 33), (91, 43)], b2)
    fill([(86, 48), (86, 33), (91, 43)], b1)
    for x, y in ((67, 58), (74, 59), (80, 57)):
        fill([(x - 2, y + 2), (x + 1, y - 3), (x + 2, y + 2)], b2)
    # the legs on the far side
    line([(45, 44), (39, 50), (33, 48)], 3, s1, 2)
    line([(58, 52), (62, 60), (57, 66)], 4, s1, 2)
    # neck and body in one long curve
    spine = [(31, 14), (38, 17), (41, 24), (41, 31), (46, 40), (53, 47), (59, 52)]
    for (a, wide), (b, thin) in zip(list(zip(spine, (9, 9, 9, 11, 17, 16, 12)))[:-1], list(zip(spine, (9, 9, 9, 11, 17, 16, 12)))[1:]):
        line([a, b], wide, s2, thin)
    for (a, wide), (b, thin) in zip(list(zip(spine, (4, 4, 4, 5, 8, 8, 5)))[:-1], list(zip(spine, (4, 4, 4, 5, 8, 8, 5)))[1:]):
        line([(a[0] + 1.6, a[1] - 1), (b[0] + 1.6, b[1] - 1)], wide, s3, thin)
    for n, (x, y) in enumerate(((34, 20), (35.6, 23), (36, 26), (35.6, 29), (36, 32), (37, 35), (38, 38), (39.6, 41), (42, 44), (45, 47), (48, 50))):  # belly plates
        line([(x, y), (x + 3 + (n > 4), y - 1)], 2, b2 if n % 2 else b3, 1)
    for x, y in ((40, 11), (45, 16), (47, 22), (48, 28)):  # spikes on the neck
        fill([(x - 3, y + 1), (x + 4, y - 2), (x - 1, y + 5)], b2)
    # the legs on this side
    line([(47, 43), (43, 51), (35, 53)], 5, s1, 4)
    line([(47, 43), (43, 51), (35, 53)], 3, s4, 2)
    fill([(51, 45), (60, 44), (65, 52), (60, 60), (53, 57)], s1)
    fill([(52, 46), (59, 45), (63, 52), (59, 58), (54, 56)], s4)
    line([(58, 57), (54, 63), (47, 65)], 4, s1, 3)
    line([(58, 57), (54, 63), (47, 65)], 2, s4)
    for x, y in ((34, 51), (33, 53), (35, 55), (46, 63), (45, 65), (47, 67)):
        line([(x, y), (x - 3, y + 2)], 1, b4)
    # head: horns, the open jaw with fire in it, skull and snout
    fill([(29, 9), (34, 3), (41, 0), (49, -7), (46, 3), (39, 7), (33, 13)], b1)
    fill([(8, 26), (14, 22), (25, 17), (34, 18), (31, 24), (22, 28), (12, 31)], s2)
    fill([(9, 27), (16, 23), (22, 25), (13, 29)], s4)
    fill([(9, 18), (26, 14), (30, 19), (24, 22), (12, 27), (11, 25), (17, 20)], "#050409")
    fill([(13, 24), (19, 19), (28, 17), (26, 21), (18, 24)], power[2])
    fill([(17, 22), (22, 19), (27, 18), (24, 21)], power[1])
    fill([(32, 5), (36, 11), (37, 17), (33, 22), (27, 20), (20, 17), (8, 18), (4, 16), (4, 12), (8, 10), (15, 9), (21, 4), (27, 2)], s2)
    fill([(31, 5), (34, 11), (30, 14), (20, 13), (9, 13), (6, 12), (9, 10.6), (16, 10), (22, 5), (27, 3)], s4)
    for points, color in (([(33, 13), (43, 11), (36, 17)], b2), ([(33, 17), (41, 19), (33, 22)], b2), ([(29, 21), (34, 27), (26, 24)], b2),
                          ([(27, 3), (32, 0), (39, -2), (45, -8), (47, -13), (49, -6), (45, 1), (39, 5), (33, 9)], b2), ([(29, 3), (33, 1), (40, -1), (46, -7), (43, -1), (36, 3)], b3)):
        fill(points, color)
    fill([(6, 10), (8, 6), (11, 10)], b2)  # the horn on its nose
    for x, y, high in ((6, 17, 5), (10, 18, 3), (14, 18, 4), (18, 18, 3)):  # teeth
        fill([(x - 1.4, y), (x + 1.4, y), (x, y + high)], b4)
    for x, y in ((11, 26), (15, 24), (19, 23)):
        fill([(x - 1.2, y), (x + 1.4, y - .5), (x - .3, y - 4)], b4)
    c.rect(*at([(6, 12)])[0], 2, 1, "#050409")
    fill([(14, 10), (21, 6), (28, 9), (24, 13), (18, 13)], "#050409")
    fill([(17, 11.4), (21, 9), (26, 9), (23, 12)], power[1])
    c.rect(*at([(20, 10)])[0], 3, 1, "#FFFFFF")
    line([(14, 9), (21, 6), (28, 7)], 2, s3, 1)
    wing((50, 36), *near, (s3, s2), (b1, b3))
    return outlined(c, (power[2],))


def shapes(power):
    """What the ultimate needs, as definitions; every shape has the shoulders at (0, 0)."""
    wings = "".join(f'<g id="wing{pose}"><g id="half{pose}">{wing(power, pose)}</g><use href="#half{pose}" transform="scale(-1 1)"/></g>' for pose in range(3))
    return f'<defs>{wings}<g id="dragon">{body(power, False)}</g><g id="roar">{body(power, True)}</g></defs>'
