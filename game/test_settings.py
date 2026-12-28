"""Run with: python -m unittest discover game"""
import datetime
import unittest
import xml.dom.minidom

import build
import panels
import settings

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
