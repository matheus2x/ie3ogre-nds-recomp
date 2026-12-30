Inazuma Eleven 3 - Sekai heno Chousen!! The Ogre (native port by recompilation)
================================================================================

This package does NOT contain the game: no data and no code. The launcher
prepares everything on your computer from a dump of YOUR cartridge.
(Em português: LEIA-ME.txt.)

LANGUAGE
The launcher and the pause menu are in English. For Brazilian Portuguese,
pick "Português (Brasil)" under "Language / Idioma", in the corner of the
home screen, or under Settings > Launcher.
The game's own text is another option: "Game language", under Settings (and
in the pause menu). Japanese is the original; Brazilian Portuguese comes
with the port, in the "languages" folder (a translation originally made by
the CyberLife group and continued in this project). The change applies the
next time the game starts. If you used the CyberLifePlus mod, you are moved
to this option automatically: the mod is turned off and can be removed.

FIRST TIME
1. Extract this folder somewhere you can write to (Documents, for example;
   avoid "Program Files").
2. Open ie3-launcher.exe and pick the dump (.nds, code BOEJ, unmodified),
   or drag the file onto the launcher's window.
3. The launcher:
   - checks the dump's SHA-1;
   - creates boej.pak (the game's data, ~450 MB) in this folder;
   - downloads the llvm-mingw compiler (~190 MB, only the first time);
   - recompiles the game's code and compiles boej.exe (a few minutes,
     depending on the processor).
   After that, the dump is no longer needed. Just click "Play".

UPDATES
The Updates page downloads the new version and checks it against the
release's sha256sums.txt. The game is compiled again automatically, without
asking for the dump. Your saves and settings are not touched.

MODS
Each mod is a folder or a .zip. To add one, put it in the "mods" folder,
next to boej.exe (or drag it onto the launcher's window). Then, under Mods,
turn mods on and off, order and remove them. Add only copies the mod
to the "mods" folder, and Remove only deletes that copy: the original file
or folder is not changed. The page also creates a mod from a modified dump
(a translation, for example), as long as its code is the original game's.
Changes apply the next time the game starts. How to make a mod: see
docs/modding/MODS.md in the project's repository (address at the end of this file).
Mods work on top of any game language. To update a mod, add the new .zip
under Mods: it takes the old one's place and stays on.

SAVES
Saves live in the "saves" folder, next to boej.exe, one .sav file per save
(64 KB, the same format as the cartridge's save). Under "Play", the
launcher offers "New game" (asks for a name for the new save; the game
makes the file when you save, and the other saves do not change), "Load
game" (the saves with a game in them, each with the player name, chapter,
team level, members, play time and team faces: click one to play it) and
"Import save" (a save dumped from the cartridge or from another emulator;
you can also drag the .sav onto the launcher's window or put it in the
"saves" folder; it is copied and the original is not touched).
Files are always named <name>-<number>.sav, with the name in lowercase and
only letters and numbers: "Second Run" becomes secondrun-1.sav, and a save
imported as My Save.sav becomes mysave-1.sav (with the game open, this
waits for it to close). The game writes over the chosen save. The first time
you save in a session, the save from before it is kept as <save>.sav.bak;
"Load game" shows "Restore the backup" under the save (with the game
closed), and the save of now becomes the backup, so you can undo it. There
is one backup per save: keep your own copy of an important one. If the save
cannot be written (full disk), the game warns you, keeps the previous save
and tries again by itself.

ACHIEVEMENTS
Each save has its own achievements, on your PC only (nothing online). The
game checks them when it starts and every time you save; a new one shows
up in the corner of the screen (turn that off in boej.ini with
[ui] achievement_popups = false). The list is in the pause menu, under
"Achievements", and in the launcher's "Achievements" page, which can also
check an older or imported save ("Check this save"). They are kept in
saves\<save>.achievements.json, next to the .sav: each achievement,
whether it was unlocked, when, and its icon.

DISCORD
With the Discord app open on this PC, your profile shows that you are
playing, the save's chapter and team level, and for how long ("Paused"
while the game is paused). The game only talks to the Discord app on your
PC. It is on by default: turn it off in Settings -> Launcher ("Discord
presence"), in the pause menu under Shortcuts, or in boej.ini with
[ui] discord_presence = false.

FILES CREATED IN THIS FOLDER
- boej.exe, boej.pak  the game, prepared from your dump (personal use only:
                      do not distribute)
- cache\, toolchain\  code extracted from the dump, and the compiler
- saves\              the saves (boej.sav at first; the launcher names each
                      one after its player, and the one chosen under Play is
                      the one used) and each one's achievements
                      (.achievements.json) and backup (.sav.bak)
- savestates\         the savestates (slots 1 to 5)
- screenshots\        the screenshots (F12), shown in the launcher's Gallery
- boej.ini            settings (also editable in the launcher)
- logs\               records for reporting problems: launcher.log,
                      historico.txt (every game session), sessoes\ and
                      replays\ (log and recording of each of the last 20)
- mods\               the mods (one folder or .zip per mod)

DEFAULT CONTROLS (change them in the game's menu or the launcher's Settings)
  D-pad       arrow keys (controller: D-pad or left stick)
  A B X Y     X Z S A
  L R         Q W
  Start       Enter        Select   Right Shift or Backspace
  Touch       left mouse button on the bottom screen
  Esc         pauses and opens the menu (settings apply at once, reset
              the game, quit)
  P           pauses the game (no menu); P again resumes. P twice quickly
              freezes the picture as it is, with nothing over it; P twice
              quickly again resumes. Esc while paused opens the menu, and
              closing it goes back to the pause
  F11 fullscreen, F12 screenshot (a PNG in the "screenshots" folder, shown
      in the launcher's Gallery; in the 16:9 layout, three: the DS screens,
      the enlarged bottom screen (-ampliada) and the whole layout (-completa))
  F5 saves a savestate, F9 loads it, F6/F7 change the slot (1 to 5); also
      in the pause menu, under "Savestates". They only work in this build
      of the game: an update recompiles it and old savestates do not load.
      They also need the same game language and mods they were saved with.
  Tab (hold) or F2: fast-forward     C (hold) or F3: auto-A
  R (hold): rewind, up to 30 seconds by default; turn it on or off and
      change the time in the menu, under "Shortcuts"
  F8: if something goes wrong, press it right away and send, from the logs
      folder, the session's .log (sessoes\) and the .txt and .sav with the
      same name (replays\)

PROJECT
Source code, documentation, issues and releases:
  https://github.com/matheus2x/ie3ogre-nds-recomp
The port's code is under the MIT License (licenses/ie3ogre-recomp.txt).
Third-party components: TERCEIROS.txt. Inazuma Eleven belongs to LEVEL-5
Inc.; this is a fan project with no affiliation to LEVEL-5 or Nintendo.
