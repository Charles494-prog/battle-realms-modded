# Battle Realms, modded

Clan buff presets for the Steam version of *Battle Realms*, with tools that raise some of the game's built-in limits. Made for Linux (Proton).

No game files are included. You need your own copy of the game. The tools read your files and make the modded ones next to them.

## What you get

| Preset | Changes |
|---|---|
| Buffed Dragon (normal pace) | 967 |
| Buffed Lotus (normal pace) | 766 |
| Buffed Serpent (normal pace) | 1,068 |
| Buffed Serpent | 1,461 |
| Buffed Wolf (normal pace) | 814 |
| Buffed Wolf | 1,246 |
| Fast Paced | 571 |

Every change is listed in `presets/`, with the old and new value.

The patched game also:

- removes the limit of 50 buildings, for every player
- raises the unit limit to 999 for the buffed clan
- raises the yin and yang limit from 10 to 999 for the buffed clan, at half the cost
- makes peasants keep coming in large armies, faster with more peasant huts

## Set up

1. Put this folder inside the game folder and name it `Clan Buffs`.
2. Copy these two files from the game folder into `Clan Buffs`, with these new names:
   - `Battle Realms.xlsx` as `Original Battle Realms.xlsx`
   - `Battle_Realms_F.exe` as `Original Battle_Realms_F.exe`
3. Run:

```
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python build.py
```

If your game is a different version, `build.py` stops and says so before it saves a patched program.

## Play

```
./play-preset.sh
```

Pick a preset, or pick Original to go back to the normal game. The script expects Steam in `~/.steam/debian-installation`. It also sets the game to full screen in `Battle_Realms.ini`, turns off window borders in the game's Proton settings, and starts the yin and yang counter.

## Other files

- `lists.py` makes a change list from any edited data file.
- `yinyang_counter.py` shows your real yin and yang count on screen.
- `old-tools/` has the first scripts used to make the presets. They need files that are not here, so they are only for reference.

*Battle Realms* was made by Liquid Entertainment. This is an unofficial fan mod.
