"""The hero's level: experience from work done, habits and skills."""
import math

# item on the trophy shelf: experience for each point
WORTH = {"cup": 5, "shield": 4, "flame": 20, "sword": 10}
SKILL = 50
STEP, LAST = 10, 99


def experience(total, trophies, skills):
    """Every contribution is worth 1. The square root makes a second skill worth more than a deeper first one."""
    earned = total + sum(WORTH.get(item, 0) * value for item, value, _, _ in trophies)
    return earned + round(sum(SKILL * math.sqrt(share) for share in skills.values()))


def level(points):
    """Level n takes 10 x n x n experience, so each one is a little further than the last."""
    return max(1, min(LAST, math.isqrt(points // STEP)))


def progress(points):
    """Share of the way to the next level, and the experience it takes (None at the last level)."""
    now = level(points)
    if now == LAST:
        return 1, None
    low, high = STEP * now * now if now > 1 else 0, STEP * (now + 1) ** 2
    return (points - low) / (high - low), high
