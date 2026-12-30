# Features

- [x] Rebuild all seven buff presets from my own game files (`build.py`) ([evidence](.verify/2026-12-30-publish/3-compare.txt))
- [x] Build the patched game: no building cap, 999 units, 999 yin and yang, faster peasants (`build.py`) ([evidence](.verify/2026-12-30-publish/3-compare.txt)). The file is identical to the one already in use. Its effects were not tested in the game.
- [x] Stop with a clear message when files are missing or the game version differs ([missing](.verify/2026-12-30-publish/1-missing-files.txt), [different version](.verify/2026-12-30-publish/4-failures.txt))
- [x] Pick a preset or go back to Original (`play-preset.sh`) ([evidence](.verify/2026-12-30-publish/6-play-preset-fake.txt)). Tested in a fake game folder. Not tested with the real game or Steam.

## One-way doors

- `play-preset.sh` replaces the game's data file and program with the chosen preset. Pick Original to go back. Steam's "Verify integrity of game files" also restores them.
- Pushing to a public GitHub page. Game files must never be added there.
