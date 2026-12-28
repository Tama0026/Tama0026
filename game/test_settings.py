"""Run with: python -m unittest discover game"""
import datetime
import unittest
import xml.dom.minidom

import build
import level
import panels
import settings
import titles

TEXT = settings.FILE.read_text(encoding="utf-8")
TODAY = datetime.date(2026, 12, 28)


def wrong(me):
    return settings.problems(me, panels.KNOWN_ICONS, panels.PICTURES)


class Settings(unittest.TestCase):
    def test_the_file_is_fine(self):
        self.assertEqual(wrong(settings.read(TEXT)), [])

    def test_a_copy_shows_its_new_owner(self):
        me = settings.read(TEXT, "octocat")
        self.assertEqual(me["login"], "octocat")
        self.assertEqual(me["fallback"], {"merged_prs": 0, "repositories": 0, "skills": {}})

    def test_the_owner_keeps_the_fallback(self):
        name = settings.tomllib.loads(TEXT)["fallback"]["login"]
        self.assertEqual(settings.read(TEXT, name.upper())["fallback"]["login"], name)

    def test_mistakes_are_explained(self):
        for change, message in (
            ({"name": "Trần"}, "cannot draw"), ({"name": "Abcdefghijk"}, "longer than 9"), ({"nickname": ""}, "nickname is missing"),
            ({"role": []}, "one or two lines"), ({"greeting": "word " * 200}, "4 lines"), ({"first_year": "2021"}, "first_year"), ({"utc_offset": 99}, "utc_offset"),
            ({"quests": [{"key": "A b", "picture": "office", "title": "x", "status": "x", "about": "x"}]}, "key has to be"),
            ({"quests": [{"key": "a", "picture": "moon", "title": "x", "status": "x", "about": "x"}]}, "picture has to be"),
            ({"inventory": [{"group": "A", "tools": [["cobol", "Cobol"]]}]}, "no icon called 'cobol'"),
            ({"inventory": [{"group": "A", "tools": ["py"]}]}, "write every tool"),
        ):
            with self.subTest(change=str(change)[:60]):
                found = wrong(settings.read(TEXT) | change)
                self.assertEqual(len(found), 1, found)
                self.assertIn(message, found[0])


class Titles(unittest.TestCase):
    def test_the_title_changes_exactly_at_its_level(self):
        for i, (need, name) in enumerate(titles.TITLES[1:], 1):
            points = level.STEP * need * need
            self.assertEqual((titles.current(points), titles.current(points - 1)), (i, i - 1), name)

    def test_progress_starts_over_with_every_title(self):
        self.assertEqual(titles.progress(0), (0, 10))
        self.assertEqual(titles.progress(9000), (0, 35))
        self.assertEqual(titles.progress(10625), (.5, 35))
        self.assertEqual(titles.progress(10 ** 6), (1, None))

    def test_languages_alone_do_not_earn_a_title(self):
        self.assertEqual(titles.current(level.experience(0, [], dict.fromkeys("abcd", 25)) - 1), 0)

    def test_the_first_and_the_last_title_can_be_drawn(self):
        for points, total in ((0, 0), (10 ** 6, 10 ** 6)):
            trophies = build.trophy_list({TODAY.isoformat(): 1}, 0, TODAY)
            xml.dom.minidom.parseString(titles.titles(points, total, 2021, trophies, build.ITEMS, build.ITEM_COLORS))


class Pictures(unittest.TestCase):
    def draw(self, days, merged, skills):
        trophies = build.trophy_list(days, merged, TODAY)
        xml.dom.minidom.parseString(build.draw(days, trophies, skills, datetime.datetime(2026, 12, 28, 12)))

    def test_a_brand_new_account(self):
        self.draw({TODAY.isoformat(): 1}, 0, {})

    def test_a_long_name(self):
        before = build.ME["name"]
        build.ME["name"] = "Octocat99"
        try:
            self.draw({TODAY.isoformat(): 30}, 5, {"Python": 100})
        finally:
            build.ME["name"] = before

    def test_every_panel(self):
        for name, content in panels.build({TODAY.isoformat(): 5}, TODAY, *build.heroes.LOOKS[0], "Nameless").items():
            with self.subTest(name):
                xml.dom.minidom.parseString(content)


if __name__ == "__main__":
    unittest.main()
