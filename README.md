<p align="center">
  <img src="docs/assets/ie3-ogre-logo.png" alt="Inazuma Eleven 3: Sekai heno Chousen!! The Ogre" width="520">
</p>

<h1 align="center">Inazuma Eleven 3: The Ogre — Recomp</h1>

<p align="center">
  <b>The Nintendo DS game as a native PC program.</b><br>
  Sharper 3D, widescreen layout, savestates, controllers, mods and a PT-BR translation. No emulator.
</p>

<p align="center">
  <a href="../../releases/latest"><img alt="Release" src="https://img.shields.io/github/v/release/matheus2x/ie3ogre-nds-recomp?label=release&style=for-the-badge&labelColor=0b0e1f&color=3173e6"></a>
  <img alt="Windows 10 and 11, x64" src="https://img.shields.io/badge/Windows-10_%7C_11-3173e6?style=for-the-badge&labelColor=0b0e1f">
  <img alt="Linux: from source" src="https://img.shields.io/badge/Linux-from_source-57606a?style=for-the-badge&labelColor=0b0e1f">
  <a href="LICENSE"><img alt="MIT License" src="https://img.shields.io/badge/license-MIT-57606a?style=for-the-badge&labelColor=0b0e1f"></a>
</p>

<p align="center">
  <a href="../../releases/latest"><b>Download</b></a> ·
  <a href="#how-to-play">How to play</a> ·
  <a href="#controls">Controls</a> ·
  <a href="#game-language-and-mods">Mods</a> ·
  <a href="docs/ROADMAP.md">Roadmap</a> ·
  <a href="#reporting-problems">Report a problem</a>
</p>

<p align="center"><sub><b>English</b> · <a href="README.pt-BR.md">Português</a></sub></p>

<p align="center">
  <img src="docs/assets/screenshots/match-technique.png" width="800" alt="A goalkeeper's technique in a match, in the 16:9 layout: the bottom screen large, both DS screens beside it">
</p>

> [!IMPORTANT]
> **The game is not included.** You need a dump of **your own** cartridge; the launcher builds the game from it on your
> PC. Non-profit fan project, not affiliated with LEVEL-5 or Nintendo.

> [!WARNING]
> **Pre-alpha.** The game runs with graphics, sound, videos and controls, and the story has been played past the first
> match, but there are still bugs. Back up your saves.

## Screenshots

<table>
  <tr>
    <td align="center" width="50%"><img src="docs/assets/screenshots/launcher-home.png" alt="The launcher's home screen"><br><sub>The launcher</sub></td>
    <td align="center" width="50%"><img src="docs/assets/screenshots/launcher-settings.png" alt="The launcher's Video settings"><br><sub>Settings, also in the pause menu</sub></td>
  </tr>
  <tr>
    <td align="center"><img src="docs/assets/screenshots/launcher-achievements.png" alt="The Achievements page"><br><sub>Achievements of each save</sub></td>
    <td align="center"><img src="docs/assets/screenshots/launcher-load.png" alt="The Load game page, with a card for each save"><br><sub>Play → Load game: each save with its team</sub></td>
  </tr>
  <tr>
    <td align="center"><img src="docs/assets/screenshots/formation.png" alt="The Formation screen with a player's stats"><br><sub>Formation and a player's stats</sub></td>
    <td align="center"><img src="docs/assets/screenshots/match-command.png" alt="Choosing a shot in a match"><br><sub>Choosing a shot in a match</sub></td>
  </tr>
</table>

<table>
  <tr>
    <td align="center" width="27%"><img src="docs/assets/screenshots/field-ds.png" alt="The game at the DS's resolution, both screens stacked"><br><sub>At the DS's resolution</sub></td>
    <td align="center" width="73%"><img src="docs/assets/screenshots/field.png" alt="The same place in the port, with 4x 3D in the 16:9 layout"><br><sub>In the port: 3D at 4×, 16:9 layout</sub></td>
  </tr>
</table>

<p align="center"><sub>Game screenshots taken with the game language set to Portuguese (Brazil); the original text is in Japanese.</sub></p>

## What the port adds

| | |
|---|---|
| 🎨 **Sharper picture** | 3D from **1× to 10×** the DS's resolution, with anti-aliasing |
| 🖥️ **16:9 layout** | the bottom screen large with both screens beside it, or the two stacked as on the DS |
| 💾 **Savestates and rewind** | 5 slots, and up to 30 seconds back |
| ⏩ **Your pace** | fast-forward from 2× to 10× and auto-A |
| 🎮 **Controls** | keyboard, controllers, and the mouse as the stylus; everything can be remapped |
| 🏆 **Achievements** | 34 per save, all local, with a popup in the game |
| 🧩 **Mods** | folders or `.zip` files, including the **PT-BR translation** |
| ⚙️ **Launcher** | prepares and updates the game, and manages saves, mods and screenshots, in English or Portuguese |
| 💬 **Discord** | Rich Presence with chapter, team level and time played (can be turned off) |
| 🐞 **Easy bug reports** | a log and an exact replay of every session; F8 marks the moment |

Nintendo WFC (Wi-Fi) is shut down and stays disabled. What comes next is in the [**roadmap**](docs/ROADMAP.md).

## How to play

**You need:** Windows 10 or 11 (x64), a dump of your cartridge, and an internet connection the first time.

1. **Download** `ie3ogre-recomp-<version>-windows.zip` from the [latest release](../../releases/latest) and extract it
   to a folder you can write to, such as Documents (avoid "Program Files").
2. **Open** `ie3-launcher.exe` and drag your `.nds` onto the window.
3. **Wait** one to a few minutes while the launcher builds the game. This happens only once, and again after updates.
4. **Play.** Start a new game, load a save or import a `.sav` from a cartridge or an emulator.

<details>
<summary><b>What the launcher does with your dump</b></summary>

It checks the dump, creates `boej.pak` (the game's data, ~450 MB), downloads the
[llvm-mingw](https://github.com/mstorsjo/llvm-mingw) compiler once (~190 MB) and compiles `boej.exe`. After that the dump is no
longer needed.

</details>

<details>
<summary><b>The launcher's pages and folders</b></summary>

| Page | What it does |
|---|---|
| **Settings** | video, audio, controls and the launcher's language (also in the in-game pause menu, with Esc) |
| **Mods** | adds, enables, orders and removes mods; creates a mod from a modified dump |
| **Achievements** | each save's achievements, with when they were unlocked; also checks an older or imported save |
| **Gallery** | the screenshots taken in the game (F12), in `screenshots/` |
| **Updates** | downloads the new version and recompiles the game without asking for the dump; saves, settings and mods are kept |

Everything stays in the launcher's folder: `saves/` (with each save's achievements and backup), `savestates/`, `mods/`,
`screenshots/`, `logs/` and `boej.ini` (settings). The [`README.txt`](launcher/README.txt) that ships with the release explains each one.

</details>

### Supported dump

| Game | Code | SHA-1 of the `.nds` |
|---|---|---|
| Inazuma Eleven 3: Sekai heno Chousen!! The Ogre (Japan) | `BOEJ` | `9380f1d7ee75e7c6ef24f1b76c88ecdc85088957` |

Only the unmodified retail dump (for a translation shipped as an `.nds`, see
[Mods](#game-language-and-mods)). The other IE3 versions (Bomber, Spark and the European 3DS release) are
not supported. If your dump has a different SHA-1, open an issue with the hash.

## Controls

| DS | Keyboard | Controller |
|---|---|---|
| D-pad | arrow keys | D-pad or left stick |
| A / B / X / Y | X / Z / S / A | face buttons (by DS position) |
| L / R | Q / W | shoulders |
| Start / Select | Enter / Right Shift or Backspace | Start / Back |
| Touch screen | mouse on the bottom screen | — |

<details>
<summary><b>Keyboard shortcuts</b></summary>

| Shortcut | Key |
|---|---|
| Pause menu (settings, savestates, achievements, reset, quit) | Esc |
| Pause (no menu) / freeze the picture as it is (twice quickly; twice again resumes) | P / P P |
| Fast-forward (hold / toggle) | Tab / F2 |
| Auto-A (hold / toggle) | C / F3 |
| Savestate: save / load / change slot (1 to 5) | F5 / F9 / F6 and F7 |
| Rewind (hold; up to 30 s by default) | R |
| Mark a problem in the log | F8 |
| Fullscreen / screenshot (PNG in `screenshots/`) | F11 / F12 |

</details>

Everything can be remapped in the launcher or the pause menu. Savestates also hold the running recompiled code:
they only load in the same `boej.exe` and with the same mods (an update recompiles the game).

## Game language and mods

The game's text is an option: **Settings → Game language** in the launcher, or **Game language** in the pause menu (it applies the next
time the game starts). The translations come with the release, as patches only, with no game data:

| Language | What it is |
|---|---|
| Japanese | the original |
| Portuguese (Brazil) | originally made by the **CyberLife** group and continued here ([`CyberLifePlus`](languages/pt-BR/README.md)): the story is fully translated, and what is left is tracked in [`docs/modding/TRANSLATION-STATUS.md`](docs/modding/TRANSLATION-STATUS.md) |

If you used the translation as a mod, opening the launcher moves you to the option.

Mods replace game files (text, fonts, images, tables) without touching `boej.pak`. Each mod is a folder or a
`.zip` in the `mods/` folder: put it there (or drag it onto the launcher) and enable it under **Mods** in the launcher. How
to make a mod: [`docs/modding/MODS.md`](docs/modding/MODS.md). Mods work on top of any language.

## Reporting problems

If something goes wrong, press **F8** right away, close the game and open an [issue](../../issues) with:

- what happened and what you expected;
- from the `logs` folder (the "Open the logs folder" button in the launcher): the session log in
  `logs/sessoes/` and the replay with the same name in `logs/replays/` (the `.txt` and the `.sav`, which replay the
  session exactly);
- the version (Updates page) and the enabled mods.

Each time the game opens is a session named after the date and time; the 20 most recent are kept, and
`logs/historico.txt` summarizes all of them.

## How it works

The game's ARM9 and its 133 overlays are translated to C++ by `ntr-recomp` (16,057 functions) and compiled for
x86-64. What used to be DS hardware (2D and 3D graphics, sound, touch, cartridge) and the ARM7 are reimplemented
on the PC, along with the parts of the BIOS and the NitroSDK the game uses.

What is done and what comes next: [**roadmap**](docs/ROADMAP.md).

## Building

Requirements: Python 3.12+, CMake 3.28+, a C++20 compiler and SDL3. You also need the retail dump.

```sh
python3 tools/extract.py retail.nds        # once: checks the dump and creates build/boej.pak
python3 tools/analyze.py dsd retail.nds    # once: function map (ds-decomp)
python3 tools/build.py                     # recompiles and builds build/cmake-rel/game/boej
./build/cmake-rel/game/boej
python3 -m unittest discover -s tools/tests -t tools   # tests (no ROM needed)
```

Windows builds from Linux/WSL, releases, Ghidra analysis and the environment variables used for testing:
[`docs/development/DEVELOPMENT.md`](docs/development/DEVELOPMENT.md).

## Documentation

Each one also in Brazilian Portuguese (`*.pt-BR.md`).

| Document | Contents |
|---|---|
| [Roadmap](docs/ROADMAP.md) | what is planned, by priority, and what is done |
| [Development](docs/development/DEVELOPMENT.md) | repository layout, building, releases, static analysis, settings, logs and environment variables |
| [Mods](docs/modding/MODS.md) | the mod format, BPS patches, tools and how it works inside |
| [Translating](docs/modding/TRANSLATING.md) | translating the game into another language: only `.json` and `.png` to edit, and `tools/translate.py` makes the mod |
| [PT-BR translation](docs/modding/TRANSLATION-STATUS.md) | what is left to translate, the checklist, naming conventions and technical text rules |
| [CyberLifePlus](languages/pt-BR/README.md) | credits, versions and how to continue the translation |
| [Diary](docs/development/DIARY.pt-BR.md) | the project's step-by-step history, with what was learned about the game (in Portuguese; [summary](docs/development/DIARY.md)) |

## Contributing

- Never commit ROMs, dumps, extracted files or snippets of the game's code (`.gitignore` blocks the common
  cases). Mods go in as `.bps` patches, and translations in `translations/` hold only the translated text (and the
  fonts and pictures drawn for them).
- Log relevant findings and changes in `docs/development/DIARY.pt-BR.md` (the diary is in Portuguese), and translation work in the
  `docs/modding/TRANSLATION-STATUS.md` checklist too. A change to a document goes into both its English and its `.pt-BR.md`
  version.
- Run the tests (`python3 -m unittest discover -s tools/tests -t tools`) before opening a pull request.

AI tools assist the development of this project. Its direction, technical decisions and testing are the maintainer's,
who reviews every change before publishing it.

## Credits

**Translation**

- The **CyberLife** group, for the PT-BR translation that [`CyberLifePlus`](languages/pt-BR/README.md), the one
  in the port, is built on.

**Projects and libraries**

- [ds-decomp](https://github.com/AetiasHax/ds-decomp) (Aetias): the function map and the code extraction on the
  player's PC, including the DS Protect decryption (credit to taxicat1).
- [SDL3](https://libsdl.org), [Dear ImGui](https://github.com/ocornut/imgui) and
  [llvm-mingw](https://github.com/mstorsjo/llvm-mingw). Licenses in [`launcher/TERCEIROS.txt`](launcher/TERCEIROS.txt).
- [Ghidra](https://github.com/NationalSecurityAgency/ghidra), for static analysis.

**References**

- [FFCCEOT-Recomp](https://github.com/JonathanDC64/FFCCEOT-Recomp): static recompilation of a DS game; the
  architectural model for this project.
- [gen1recomp](https://github.com/bryanthaboi/gen1recomp): the model for launcher-based releases.
- [khdays-port](https://github.com/Yokimitsuro/khdays-port): a native port of a DS game from a decompilation.
- [melonDS](https://github.com/melonDS-emu/melonDS) and [GBATEK](https://problemkaputt.de/gbatek.htm): hardware
  references.

## License and legal notice

This project's code (recompiler, runtime, launcher and tools) is licensed under the [MIT License](LICENSE).
Third-party components keep their own licenses ([`launcher/TERCEIROS.txt`](launcher/TERCEIROS.txt)). The
translation in `languages/pt-BR/` and `translations/` builds on the CyberLife group's work and is not covered
by the MIT License.

*Inazuma Eleven* and its characters, logos and artwork, including the logo and the game screenshots in `docs/assets/`, the icon in
`game/icon.ico` and the captains' portraits in `achievements/icons/`, belong to LEVEL-5 Inc. This is a fan project with no affiliation to LEVEL-5 or Nintendo. You need
a legitimate copy of the game to play. The generated `boej.pak` and `boej.exe` contain the game's data and code:
they are for personal use only and must not be distributed.
