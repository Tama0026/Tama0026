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

The title grows with all your contributions since `first_year`:

| Title | Contributions |
|---|---|
| Nameless | 0 |
| Shadowborn | 100 |
| Night Hunter | 500 |
| Moonblade | 1,000 |
| Void Reaper | 2,500 |
| Sunslayer | 5,000 |
| Eclipse Monarch | 8,000 |
| Zero Light | 12,000 |

Every title has its own hero, three skills and an ultimate. The level also counts merged pull requests, active days, streaks and languages; see [`game/level.py`](game/level.py).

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
