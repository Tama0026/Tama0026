# Make this page yours

This profile is drawn as a retro game from live GitHub data. A workflow redraws it every three hours, with nothing but the Python standard library.

## Set it up

1. **Copy it.** Press *Use this template*, then *Create a new repository*, and give the repository the same name as your GitHub account. GitHub shows its README on your profile. A fork works too, but you have to rename it and press *Enable workflows* on its Actions tab.
2. **Fill in [`profile.toml`](profile.toml).** Name, role, greeting, first year, time zone, quests and tools. Delete the `[fallback]` part. The numbers on the page already come from your own account.
3. **Change [`README.md`](README.md).**
   - Replace every `Tama0026` with your account name. Without this you see my pictures.
   - Rewrite the `alt` texts; screen readers read them out.
   - Put in your own email and CV links, or delete that line.
   - Keep one `quest-<key>.svg` line for every quest in `profile.toml`.
4. **Draw it.** Open *Actions*, choose *Update game screen* and press *Run workflow*. The pictures appear on a branch called `stats` within a minute.

## Count private work (optional)

Without a token the page shows what everybody can see. To count private pull requests and the languages of private repositories:

1. Create a [classic token](https://github.com/settings/tokens/new) with the `repo` scope.
2. Save it under *Settings, Secrets and variables, Actions* as `PERSONAL_TOKEN`.

Never write the token into a file. That scope can also change your repositories, so use this token for nothing else. Only totals end up on the page, never the names of private repositories.

## Titles and levels

The level grows with experience, and the title grows with the level:

| Title | Level | Experience |
|---|---|---|
| Nameless | 1 | 0 |
| Shadowborn | 10 | 1,000 |
| Night Hunter | 20 | 4,000 |
| Moonblade | 25 | 6,250 |
| Void Reaper | 30 | 9,000 |
| Sunslayer | 35 | 12,250 |
| Eclipse Monarch | 40 | 16,000 |
| Zero Light | 50 | 25,000 |

Every title has its own hero, three skills and an ultimate. You gain experience for:

- every contribution since `first_year`: 1
- every merged pull request: 5
- every active day: 4
- every day of your longest streak: 20
- every contribution on your best day: 10
- your languages: up to 1,000 in total, more for a balanced mix

The numbers are in [`game/level.py`](game/level.py) and [`game/titles.py`](game/titles.py).

## Try it on your computer

Python 3.11 or later is enough.

```sh
python -m unittest discover game
GH_API_TOKEN=... python game/build.py dist
```

## When something is wrong

- **The workflow stops with "Please fix profile.toml".** The lines below it say what to change. The pixel font only has plain English letters, so write names without accents.
- **The pictures are old.** GitHub keeps images for a few minutes; reload with Ctrl+F5.
- **The page no longer changes.** GitHub pauses scheduled workflows after 60 days without activity in a repository. Press *Enable workflow* on the Actions tab.
