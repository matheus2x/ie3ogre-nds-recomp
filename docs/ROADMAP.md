# Roadmap

*Em português: [`ROADMAP.pt-BR.md`](ROADMAP.pt-BR.md).*

What is planned for the port, in rough order of priority. Nothing here has a date, and an unchecked item is a plan,
not a promise. Three areas have their own detailed plan, and this page only points to them:

| Area | Plan |
|---|---|
| GPU, anti-aliasing and upscalers | [`GRAPHICS.md`](graphics/GRAPHICS.md) |
| Filters, texture packs and the "remaster" look | [`REMASTER.md`](graphics/REMASTER.md) |
| What is left of the PT-BR translation | [`TRANSLATION-STATUS.md`](modding/TRANSLATION-STATUS.md) |

## Next: safety of saves and releases

### Save protection

`save_flush()` (`runtime/src/arm7_card.cpp`) already writes to a temporary file and renames it, but does not check that
the write worked: with a full disk, a truncated file could take the place of a good save.

- [ ] Check the write and the close before the rename; on failure, keep the old save and tell the player
- [ ] Keep the save from before the session as `<save>.bak`, copied at the session's first write
- [ ] Restore the `.bak` from the launcher's Load game page
- [ ] Tests for a failed write and for the `.bak`

### Tests on every push

Today the tests only run in the release workflow (a tag, or by hand).

- [ ] A workflow that runs `tools/tests` on every push and pull request, on Linux and Windows (no ROM needed)
- [ ] Build `ntr-recomp`, the runtime and the launcher in it, so a build error shows before the tag
- [ ] Check that generated files (`shaders_embedded.h`) match their sources

### Verifiable releases (VirusTotal and hashes)

Each release already has a `sha256sums.txt`, but the player has to open it, and nothing covers the `.exe` inside
the `.zip`.

- [ ] The release workflow sends the `.zip` and the executables in it (`ie3-launcher.exe`, `ntr-recomp.exe`) to
  VirusTotal
- [ ] Release notes with a table: file, SHA-256 and the link to its VirusTotal report
- [ ] The executables' SHA-256 in `sha256sums.txt` too
- [ ] The API key only as a repository secret; without it, or with VirusTotal down, the release still goes out and the
  notes say the scan is missing
- [ ] A short README section on checking a download, and on the Windows warning about unsigned programs

`boej.exe` stays out: it is compiled on each player's PC, never distributed, and holds the game's code.

## Next: game language as an option

Today a translation is a mod: a separate `.zip` to download, add and turn on. The goal is for the language to be **a
setting of the port**, with the official translations already in the release.

- [ ] A **Game language** setting (`[game] language`), in the launcher and in the pause menu: Japanese (original) or
  Português (Brasil), and later languages as they are made. Separate from the interface's language (`[ui] language`)
- [ ] Official translations shipped inside the release and updated with it, still as patches only, with no game data
- [ ] The choice offered when the game is prepared for the first time, suggested from the system's language
- [ ] The language applied below the mods, so that other mods work on top of any language
- [ ] Translations made by other people (`type = translation`) appear in the same list, with nothing new to learn for
  whoever makes them: they still edit only `.json` and `.png` ([`TRANSLATING.md`](modding/TRANSLATING.md))
- [ ] Whoever already uses the CyberLifePlus mod moves to the setting automatically, without the translation applied
  twice
- [ ] The language's own options, such as the HD font, next to the setting
- [ ] Warn when a save or a savestate was made in another language: savestates only open with the same mods, and a
  save made with a translation shows "????" in some names without it ([`MODS.md`](modding/MODS.md))
- [ ] CyberLife's credits visible in the launcher, not only in the mod's README

To decide: whether changing the language needs the game to restart (the simplest, as with mods today), and whether
the `.zip` keeps being published on its own.

## To investigate: accuracy

- [ ] **Depth of flat polygons:** `draw_polygon` (`runtime/src/gpu3d.cpp`) adds up the three vertices' weighted depths, and
  rounding can make coplanar polygons show through each other along the triangles' diagonals. Look for it on the
  Formation screen and, if it happens, interpolate from the first vertex
- [ ] **Reads past the end of the cartridge:** on the hardware they wrap around to the start; here they return `0xFF`
  (`runtime/src/io.cpp`, `nitro.cpp`). In Inazuma Eleven 2 this set off the copy protection. Log whether this game does
  it, and wrap as the console does

## Later

### Graphics

- [ ] **Real widescreen:** a wider field of view in the 3D, instead of only rearranging the screens (Phase 3 of
  [`REMASTER.md`](graphics/REMASTER.md)); includes what the game stops drawing outside the 4:3 picture
- [ ] **3D on the GPU**, optional, with the software renderer as the reference (Phase 2 of
  [`GRAPHICS.md`](graphics/GRAPHICS.md)); after it, better anti-aliasing, TAA, FSR and DLSS

### Platforms, mods and achievements

- [ ] Linux release (source builds only for now)
- [ ] Achievements from live game state (today they are checked against the save)
- [ ] Mods: documented formats, high-resolution textures and a special move editor

## Done

- [x] ARMv5TE/Thumb → C++ recompiler (`ntr-recomp`): ARM9, ITCM and 133 overlays
- [x] Runtime: memory, IRQs, timers, DMA, overlays and threads as fibers; BIOS, NitroSDK and ARM7 in HLE
- [x] Software 2D and 3D rendering, audio (16 channels at 32 kHz) and Mobiclip videos
- [x] Launcher with nothing from the game in it: the game is recompiled on the player's PC
- [x] Mods: replace files and overlay data, whole or as BPS patches (no game data)
- [x] Savestates, rewind, fast-forward, local achievements and Discord Rich Presence
- [x] FXAA, SMAA and FSR 1 over the Vulkan and Direct3D 12 presentation
