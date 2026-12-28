"""Reads profile.toml, the one file with everything personal in it, and explains what is wrong with it."""
import os
import re
import tomllib
from pathlib import Path

from pixels import GLYPHS, wrap

FILE = Path(__file__).parent.parent / "profile.toml"
LETTERS = set(GLYPHS["small"]["glyphs"]) & set(GLYPHS["big"])


def read(text, owner=""):
    """The settings. The account is the owner of the repository, so a copy shows its new owner's numbers."""
    me = tomllib.loads(text)
    me["login"] = me.get("login") or owner or me.get("fallback", {}).get("login", "")
    spare = me.get("fallback", {})
    if spare.get("login", "").lower() != me["login"].lower():
        spare = {}  # somebody else's numbers
    me["fallback"] = {"merged_prs": 0, "repositories": 0, "skills": {}} | spare
    return me


def problems(me, icons, pictures):
    """Everything that would not fit on the page, in plain words."""
    found = []

    def text(value, where, longest=None):
        if not isinstance(value, str) or not value.strip():
            return found.append(f"{where} is missing")
        strange = sorted(set(value) - LETTERS)
        if strange:
            found.append(f"{where} has letters the pixel font cannot draw: {' '.join(strange)}")
        elif longest and len(value) > longest:
            found.append(f"{where} is longer than {longest} letters")

    def about(value, where, width, most):
        before = len(found)
        text(value, where)
        if len(found) == before and len(wrap(value, width)) > most:
            found.append(f"{where} is too long, it has to fit on {most} lines")

    def known(name, where):
        if name not in icons:
            found.append(f"{where}: there is no icon called {name!r}. Known icons: {', '.join(sorted(icons))}")

    if not me["login"]:
        found.append("login is missing")
    text(me.get("name"), "name", 9)
    text(me.get("nickname"), "nickname", 9)
    about(me.get("greeting"), "greeting", 180, 4)
    role = me.get("role", [])
    if not isinstance(role, list) or not 1 <= len(role) <= 2:
        found.append("role needs one or two lines")
    else:
        for line in role:
            text(line, "role", 14)
    if not isinstance(me.get("first_year"), int) or me["first_year"] < 2008:
        found.append("first_year has to be a year, 2008 or later")
    if not isinstance(me.get("utc_offset"), (int, float)) or not -12 <= me["utc_offset"] <= 14:
        found.append("utc_offset has to be a number from -12 to 14")
    keys = [quest.get("key", "") for quest in me.get("quests", [])]
    for key, quest in zip(keys, me.get("quests", [])):
        where = f"quest {key!r}"
        if not re.fullmatch(r"[a-z0-9-]+", key) or keys.count(key) > 1:
            found.append(f"{where}: key has to be unique, with small letters, digits and dashes only")
        text(quest.get("title"), f"{where}: title", 19)
        text(quest.get("status"), f"{where}: status", 30)
        about(quest.get("about"), f"{where}: about", 152, 3)
        if quest.get("picture") not in pictures:
            found.append(f"{where}: picture has to be one of {', '.join(pictures)}")
        if len(quest.get("tools", [])) > 8:
            found.append(f"{where}: more than 8 tools")
        for name in quest.get("tools", []):
            known(name, where)
    for row in me.get("inventory", []):
        where = f"inventory {row.get('group', '')!r}"
        text(row.get("group"), f"{where}: group", 20)
        if not 1 <= len(row.get("tools", [])) <= 6:
            found.append(f"{where}: a row has 1 to 6 tools")
        for tool in row.get("tools", []):
            if not isinstance(tool, list) or len(tool) != 2:
                found.append(f"{where}: write every tool as [\"icon\", \"label\"]")
                continue
            known(tool[0], where)
            text(tool[1], f"{where}: label")
    return found


ME = read(FILE.read_text(encoding="utf-8"), os.environ.get("GITHUB_REPOSITORY_OWNER", ""))
