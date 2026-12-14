# Caravan Games launcher

One sign-in, a library of games, downloads for playing offline, friends, messages, profile pictures and hours played.
`python3 build.py` makes the downloads in `dist/` (see the top of build.py for what it needs).

| Computer | Download | To start |
|---|---|---|
| Windows 10 or 11, 64-bit | `CaravanGames-Windows.zip` | Unzip, then double-click `Caravan Games.exe`. If Windows warns you, choose More info, then Run anyway. |
| Mac with an Apple chip | `CaravanGames-Setup.dmg` | Open it, drag Caravan Games onto Applications and open it from there. The first time: System Settings, Privacy & Security, Open Anyway. |
| Linux, 64-bit | `CaravanGames-Linux.zip` | Unzip, then run `./caravan-games` (or `sh install.sh` once for a menu entry). |

The launcher is not signed with a paid developer certificate, which is why the warnings appear.

- Accounts, friends and the list of added games live on the casino server (server/launcher.py there).
- Road to Jerusalem can be downloaded and played offline; progress goes to the account next time online.
- The casino can be downloaded too, but playing it needs the internet: it is shared with friends.
- To test against a server on this computer: `CARAVAN_SERVER=http://127.0.0.1:8797 CARAVAN_DATA=/tmp/x` before starting.
  The server needs `STUDIO_ORIGINS=game://jerusalem`.

## Updates

The launcher checks `update/update.json` in the download repo when it starts, and its "Update to" button
fetches the newer files and restarts. To send one: raise `version` in `app/package.json`, run
`python3 publish-update.py`, then commit and push `~/caravan-games-download`. Only the launcher's own
files update this way; a newer Electron needs a fresh download. Whoever can push to that repo can change
what installed launchers run.

## Installers and game files

- The Windows setup file `CaravanGames-Setup.exe` (from `src/installer.nsi`) is only made when NSIS is unpacked
  in `vendor/nsis`, so that it has `vendor/nsis/mac/makensis`. That one runs on Intel code, through Rosetta.
- Downloaded games each have a folder in the launcher's data folder. Browse files opens it; Verify files
  checks it against the checksums saved in `manifests/` and downloads the game again if anything is wrong.
- The page offers `CaravanGames-Windows.7z` and `CaravanGames-Linux.tar.xz`: GitHub refuses files of 100 MB or more,
  and its large-file storage needs lfs.github.com, which the network here blocks.
