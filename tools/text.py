#!/usr/bin/env python3
"""Translation of the game's text into a mod (formats in tools/ntr/text.py, state in docs/modding/TRANSLATION-STATUS.md).

  python3 tools/text.py survey boej.pak languages/pt-BR
  python3 tools/text.py extract boej.pak languages/pt-BR build/text [--only 3300,3611] [--translations DIR]
  python3 tools/text.py lookup build/text 円堂 ゴッドハンド
  python3 tools/text.py check boej.pak languages/pt-BR translations/pt-BR
  python3 tools/text.py apply boej.pak languages/pt-BR translations/pt-BR

survey measures how much of the game a mod still leaves in Japanese, by area. extract lists
the lines still in Japanese, with the room each one has and the translated lines around
it, and lookup shows how a term was translated in the lines already done; both write the
game's Japanese text, so they only write under build/ (never versioned).

A translation is a folder, translations/<language> (tools/language.py: language.json says
which letters the language has and which files hold its lines), of .json files,
{"evet:32010110:4": "Ah, Endo!\\nBom dia!", ...}: the place of the line (file, entry, offset of
the text; for a table, "item.STR:offset" or "item.dat:record") and the translated text, without
any Japanese. "" skips a line on purpose (debug, unused furigana). check tells what does not
fit; apply writes the lines into the mod as patches (the mod keeps carrying no game data).
"""

import argparse
import collections
import json
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import language  # noqa: E402
import mod as modtool  # noqa: E402
from ntr import bps, lz10  # noqa: E402
from ntr.text import (COMMAND_DESC, COMMAND_NAME, COMMAND_SIZE, FURIGANA, ITEM_NAME, ITEM_SIZE, JAPANESE,  # noqa: E402
                      MOVIE_SIZE, MOVIE_TITLE, MOVIE_WIDTH, PAIRED, SPACER, SUBTITLED, BLOG, WIDE,
                      OBJECTIVE_PARTS, STR_READ, STR_STEP, fit_font, objective_fit, ssd_objectives, Font, TextError, codes, decode, encode, japanese_count, lines, problems, read_pack, scramble, ssd_records,
                      ssd_refs, ssd_rewrite, ssd_string, str_strings, subtitle_file, subtitle_records, table_bytes,
                      unscramble, write_pack,
                      DEBUG_PRINT, ssd_opcodes)

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = "data_iz/script"
LOGIC = "data_iz/logic"
FONT = "data_iz/font/FONT12.NFTR"
FONT8 = "data_iz/font/FONT8.NFTR"
MOVIE_TXT = "data_iz/movie/txt"  # subtitles of the movies (place: "op00f.dat:record")
SCRIPTS = ("eve", "mch")  # event and match scripts (SSD, LZ10)
PACKS = ("evet", "mcht") + SCRIPTS  # text lists, then the scripts
# Tables of fixed records whose strings stay in their field (place: "file:byte offset"); most are
# labels next to the id of a team, an item or a player. file -> (record size, ((field, bytes with
# the NUL), ...), how Latin text is written).
RECORDS = {**{f"PracticeGame{n}F.dat": (0x4A, ((0x0C, 22), (0x26, 22)), None) for n in range(10)},
           "premiumcondition.dat": (0x3C, ((0x04, 24),), None),
           "premiumcondition_hurri.dat": (0x40, ((0x04, 24),), None),
           "BinderData_O.dat": (0x1C, ((0x04, 18),), None),
           # the places of the binder's search by area (the bar over the list)
           "BinderData_AREA.dat": (0x20, ((0x04, 20),), None),
           # the goal of a match: the fan translation wrote it for the furigana parser
           "gamerule.dat": (0x120, ((0x20, 64),), PAIRED),
           # what wins and what opens a route of matches (ov104, the furigana parser)
           "ClearCondition.dat": (0x51, ((0x01, 0x50),), PAIRED),
           "OpenCondition.dat": (0x51, ((0x01, 0x50),), PAIRED),
           # the cups: ov022 writes the name, then the word "cup" (three letters of 12 pixels)
           **{f"TournamentName{n:02d}.dat": (0x14, ((0x00, 19),), None) for n in range(1, 17)},
           # the players: full name, the name the lists show and its reading (in kana in the game)
           "unitbase.dat": (0x68, ((0x00, 28), (0x1C, 16), (0x2C, 32)), None),
           "unitbase_npc.dat": (0x50, ((0x00, 16), (0x10, 16), (0x20, 32)), None),
           # what the players shout in a match, in the balloon over them (drawn with FONT8)
           "livetalk.dat": (0x10, ((0x00, 12),), None),
           # the blog (script/): an 8-byte header, the post's title and body; the comments under a
           # post. The fan translation wrote them for the furigana parser, as the subtitles (BLOG)
           "blogpost.dat": (0x24E, ((0x08, 0x42), (0x4A, 0x204)), BLOG),
           "blogres.dat": (0x10A, ((0x08, 0x102),), BLOG)}
# the folder of a record table, when it is not logic/
RECORD_DIRS = {"blogpost.dat": SCRIPT, "blogres.dat": SCRIPT}
# rows and pixels of a field, measured in the game when the originals' are narrower than the box:
# the blog's title (the list of posts, from x = 30), body (x = 63 to 251) and comment (x = 2 to 193); the
# name the lists show (the friends list, from x = 49 to the key at x = 112; the top screen's cards and the
# duel draw it in FONT8 and cut it after 10 letters, and at 40 pixels on the duel's right side); the
# balloon of a match
RECORD_BOXES = {("livetalk.dat", 0x00): (1, 28), ("blogpost.dat", 0x08): (1, 200), ("blogpost.dat", 0x4A): (5, 186), ("blogres.dat", 0x08): (2, 190),
                ("unitbase.dat", 0x1C): (1, 64)}
# record tables whose fields are measured each against its own originals (not against all of them)
FIELD_RULES = {"unitbase.dat", "unitbase_npc.dat", "blogpost.dat"}
# pixels the game draws after the field of a record table (the translation puts "Copa" first)
RECORD_AFTER = {f"TournamentName{n:02d}.dat": 36 for n in range(1, 17)}
# Files of lines (one per CR LF; place: "ShopName.dat:line"), which the game reads whole, so a line
# takes the bytes it needs. ShopName.dat: the shop's name, which ov062 draws after "Buy" or "Sell"
# (ov062:0x7120, 0x7128, plain) through the furigana parser, on a canvas of 128 px and no pixel
# between the letters: the name gets what the longer verb leaves ("Comprar", 34 px). -> (rows,
# width, form, pixel between letters), bytes (the parser's text out is 120 bytes, the verb too).
LINE_FILES = {"ShopName.dat": ((1, 128 - 34, PAIRED, 0), 100)}
# Overlay labels with rules of their own, (rows, width, form, pixel between letters): plain
# text, where the original's letters do not say the room.
LABEL_RULES = {
    # the verbs of the shop's title (above), through the parser with no pixel between the letters
    **dict.fromkeys(("ov062:0x7120", "ov062:0x7128"), (1, 40, None, 0)),
    # the title of the technique list (ov070, func_ov070_0211c228): sprintf("%s%s") of the kind
    # (Shoot, Dribble, Block, Catch, Skill) and the order, on a canvas of 128 px; half each
    **dict.fromkeys(("ov070:0x5240", "ov070:0x5248", "ov070:0x5254", "ov070:0x5260", "ov070:0x526c",
                     "ov070:0x5278", "ov070:0x5284", "ov070:0x52b0"), (1, 64, None, 1)),
    # what a training does (ov045, func_ov045_0211b2b0): two rows of FONT8 (FONT8_LABELS), each
    # string one row on a canvas of 128 px
    **dict.fromkeys(("ov045:0x668c", "ov045:0x6694", "ov045:0x66a0", "ov045:0x66b0", "ov045:0x66c0",
                     "ov045:0x6840", "ov045:0x6860", "ov045:0x6874", "ov045:0x6888", "ov045:0x689c",
                     "ov045:0x68b0", "ov045:0x68c4", "ov045:0x68dc", "ov045:0x68f4", "ov045:0x690c",
                     "ov045:0x6924"), (1, 128, None, 1))}
# overlay strings too short for jp_text (one kanji), but shown: "(by TP)" of the technique list
SHORT_STRINGS = {"ov070:0x5284"}
# labels drawn with FONT8, and measured with it
FONT8_LABELS = {sid for sid in LABEL_RULES if sid.startswith("ov045:")} | {f"livetalk.dat:{k * 0x10}" for k in range(0x20)}
# item.dat brings item.STR (names, then descriptions), command.dat the descriptions of command.STR;
# "ov" is the strings of the overlays, "movie" the subtitles
TABLES = ("item.dat", "tacticscmd.STR", "unitbase.STR", "games.STR", "rpgtitle.STR", "command.dat", "sp_binder.dat", "movie_view_f.dat", "ov",
          "movie") + tuple(RECORDS) + tuple(LINE_FILES)
SUBTITLE = re.compile(r"(?:op|a3[my])\d\d[a-z]\.dat")
ID = re.compile(r"(evet|mcht|eve|mch):(\d+):(\d+)"
                r"|(item\.dat|item\.STR|tacticscmd\.STR|unitbase\.STR|games\.STR|rpgtitle\.STR|command\.dat|command\.STR|sp_binder\.dat|movie_view_f\.dat|"
                + "|".join(map(re.escape, (*RECORDS, *LINE_FILES))) + "|" + SUBTITLE.pattern + r"):(\d+)"
                r"|(ov\d{3}):(0x[0-9a-f]+)")
ITEM_DESC = 0x2A  # item.dat (unscrambled): the index of the description in item.STR
TACTIC_SIZE, TACTIC_DESC = 0x14, 0x0E  # tacticscmd.dat: the index of the description in tacticscmd.STR
UNIT_SIZE, UNIT_PROFILE = 0x68, 0x66  # unitbase.dat: the index of the player's profile in unitbase.STR
BINDER_SIZE, BINDER_TEXT, BINDER_READ = 12, 10, 0x100  # sp_binder.dat: u16 count, records; the copy in ov112
COMMAND_WIDTH = 124  # px of the widest technique name of the fan translation ("Honoo no Kazamidori")
# A subtitle is one centred row under the movie, drawn with the furigana parser (func_ov016_020f24e8,
# loaded by func_ov016_020f2868) and a pixel after each letter; the game reads the whole file, so a
# text takes the bytes it needs. Written as the fan translation did (subtitled), without SPACER.
SUBTITLE_WIDTH, SUBTITLE_READ = 248, 0xF8
# Overlay strings written as plain text: button labels whose neighbours the fan translation wrote
# so ("Defend", "Look for other"); the messages go through the furigana parser and are PAIRED.
PLAIN_LABELS = {"ov050:0x46c4", "ov050:0x46cc", "ov050:0x46d4", "ov050:0x46dc", "ov050:0x46e8",
                "ov057:0xa4dc", "ov057:0xa4cc", "ov057:0xa4d4", "ov057:0xa4e4", "ov057:0xa4ec", "ov057:0xa4f8",
                "ov057:0xa504", "ov057:0xa510", "ov057:0xa51c", "ov057:0xa570", "ov057:0xa5b0", "ov057:0xa870",
                "ov057:0xa884", "ov057:0xa898", "ov057:0xa8ac", "ov056:0x70f8",
                "ov059:0x51fc", "ov059:0x5204", "ov059:0x5210", "ov059:0x5218",
                "ov063:0xa5b0", "ov063:0xa5b8", "ov063:0xa5c4", "ov063:0xa8c0", "ov063:0xaa90",
                "ov022:0x8748", "ov022:0x8754", "ov022:0x88ac", "ov022:0x8e48", "ov022:0x8f08", "ov022:0x8f78",
                "ov022:0x8fac", "ov072:0x9734", "ov001:0x2c4b4", "ov001:0x2c4bc", "ov001:0x2c4c4", "ov001:0x2c4cc",
                # the menu of a team member (ov053: part ways, equip, techniques, items), drawn
                # without the parser (func_ov053_0211b61c); the others fit in pairs
                "ov053:0x49b8"}
# Overlays whose strings are all menus, written as plain text, where a pointer can give a whole list
# (the field menu of ov000)
MENU_OVERLAYS = {0}
# Overlays of labels, written as plain text, but for the messages listed: the scout (ov020, ov021,
# ov050, ov051), the records (ov031) and the player card of the binder (ov108)
LABEL_OVERLAYS = {20, 21, 31, 50, 51, 108}
LABEL_MESSAGES = {"ov020:0x4bd8", "ov050:0x4a8c", "ov108:0x2848"}
# Overlays whose messages are lines of an event script built on the fly, shown in the dialog box
# (plain text, wrapped, with the furigana readings as separate strings): the treasure boxes and
# doors of ov131
DIALOG_OVERLAYS = {131}
# Labels of one menu window, which fit the widest original label of the menu, not their own: the
# Y menu and the sorting list of the team screen (ov044) and the columns of other screens
MENUS = [{"ov044:0x83d8", "ov044:0x83e0", "ov044:0x83e8", "ov044:0x83f0", "ov044:0x83f8", "ov044:0x8400",
          "ov044:0x8408", "ov044:0x8410", "ov044:0x841c", "ov044:0x8428", "ov044:0x8434", "ov044:0x8440",
          "ov044:0x844c", "ov044:0x8458", "ov044:0x84c4", "ov044:0x85a4", "ov044:0x8624"},
         # the label of a stat (ov109 func_ov109_02125c4c, ov110 func_ov110_02125190: FONT12, plain)
         {"ov109:0x55f4", "ov109:0x5604", "ov109:0x560c", "ov109:0x561c", "ov109:0x5650", "ov109:0x565c",
          "ov109:0x57a8"},
         {"ov110:0x21dc", "ov110:0x21e4", "ov110:0x21ec", "ov110:0x21f4", "ov110:0x21fc", "ov110:0x2208",
          "ov110:0x2284"},
         # the boxes of the records (ov031)
         {"ov031:0x20a0", "ov031:0x20bc", "ov031:0x20dc", "ov031:0x2104", "ov031:0x2124", "ov031:0x2144",
          "ov031:0x2164", "ov031:0x2184", "ov031:0x21a0", "ov031:0x21c4"},
         # the rewards of a cup (ov022)
         {"ov022:0x8748", "ov022:0x8754", "ov022:0x88ac", "ov022:0x8f78"},
         # the scout's search: the conditions and their values (ov051)
         {"ov051:0x432c", "ov051:0x445c", "ov051:0x431c", "ov051:0x4324"},
         {"ov051:0x4304", "ov051:0x430c", "ov051:0x4314", "ov051:0x43f0", "ov051:0x4474", "ov051:0x4480",
          "ov051:0x449c", "ov051:0x44ac", "ov051:0x44bc", "ov051:0x44cc", "ov051:0x4468"},
         # the player card of the binder: how to recruit, and where (ov108)
         {"ov108:0x24c8", "ov108:0x24e8", "ov108:0x22d8", "ov108:0x25bc", "ov108:0x23f8", "ov108:0x2284",
          "ov108:0x2308", "ov108:0x2508", "ov108:0x2428", "ov108:0x226c", "ov108:0x2278", "ov108:0x2544"},
         {"ov108:0x21d4", "ov108:0x21dc", "ov108:0x21e4", "ov108:0x21ec", "ov108:0x21f4", "ov108:0x21fc",
          "ov108:0x2204", "ov108:0x221c", "ov108:0x2234", "ov108:0x223c", "ov108:0x2244", "ov108:0x224c",
          "ov108:0x2254", "ov108:0x225c", "ov108:0x2264", "ov108:0x2290", "ov108:0x229c", "ov108:0x22a8",
          "ov108:0x22b4", "ov108:0x22c0", "ov108:0x22cc", "ov108:0x22e4", "ov108:0x2318", "ov108:0x2328",
          "ov108:0x2438", "ov108:0x2448", "ov108:0x2458", "ov108:0x2468", "ov108:0x2478", "ov108:0x2488",
          "ov108:0x2498", "ov108:0x24a8", "ov108:0x24b8", "ov108:0x24d8", "ov108:0x24f8", "ov108:0x251c",
          "ov108:0x2530", "ov108:0x2558", "ov108:0x256c", "ov108:0x2580", "ov108:0x2594", "ov108:0x25a8"}]


class Game:
    """The retail files and the same files with a mod applied."""

    def __init__(self, image: Path, mod: Path):
        self.rom = modtool.load_image(image)
        self.mod = mod
        self._packs: dict[tuple[str, bool], dict[int, bytes]] = {}
        self.overlays = {ov.id: ov for ov in self.rom.overlays9() if ov.id not in modtool.PROTECTED_OVERLAYS}

    def retail(self, rel: str) -> bytes:
        data = modtool.original(self.rom, "files/" + rel)
        if data is None:
            raise SystemExit(f"error: {rel} is not a file of the game")
        return data

    def modded(self, rel: str) -> bytes:
        whole, patch = self.mod / "files" / rel, self.mod / "files" / (rel + modtool.PATCH)
        if whole.exists():
            return whole.read_bytes()
        if patch.exists():
            return bps.apply(patch.read_bytes(), self.retail(rel))
        return self.retail(rel)

    def pack(self, name: str, modded: bool) -> dict[int, bytes]:
        """Entries of script/<name>.pkb, decompressed."""
        if (name, modded) not in self._packs:
            get = self.modded if modded else self.retail
            entries = read_pack(get(f"{SCRIPT}/{name}.pkh"), get(f"{SCRIPT}/{name}.pkb"))
            self._packs[name, modded] = {k: (lz10.try_decompress(d) if d[:1] == b"\x10" else None) or d
                                         for k, d in entries}
        return self._packs[name, modded]

    def overlay(self, oid: int, modded: bool) -> bytes:
        """An overlay as it is in RAM (decompressed)."""
        data = self.rom.overlay_decompressed(self.overlays[oid])
        patch = self.mod / "overlays" / f"ov{oid:03d}.bin{modtool.PATCH}"
        whole = patch.with_name(f"ov{oid:03d}.bin")
        if modded and whole.exists():
            return whole.read_bytes()
        return bps.apply(patch.read_bytes(), data) if modded and patch.exists() else data

    def font(self) -> Font:
        return Font(fit_font(self.modded(FONT)))

    def font8(self) -> Font:
        return Font(self.modded(FONT8))


class Slot:
    """A place that holds one line: where it is, how many bytes fit, the original and what the mod has.
    A table string has table = (rows, width): the most rows and pixels of the table's own strings."""

    def __init__(self, sid: str, capacity: int, source: bytes, current: bytes, context: list[str],
                 table: tuple[int, int] | None = None, objective: bool = False):
        self.id, self.capacity, self.source, self.current, self.context = sid, capacity, source, current, context
        self.table, self.objective = table, objective
        self.list: tuple[int, int, int, int] | None = None  # in a list of an overlay: head, index, count, room
        name, *key, offset = sid.split(":")
        self.file, self.key, self.offset = name, int(key[0]) if key else 0, int(offset, 0)
        self.group = name.split(".")[0] if table else name if name != "evet" else key[0][:4]


def text_at(d: bytes, at: int) -> bytes:
    end = d.find(b"\0", at)
    return d[at:end if end >= 0 else len(d)]


def slots(game: Game, names=PACKS + TABLES):
    """Every line of the dialogue packs, every string of the scripts' data and of the tables."""
    for name in names:
        if name in TABLES:
            yield from table_slots(game, name)
            continue
        if name in SCRIPTS:
            yield from script_slots(game, name)
            continue
        retail, modded = game.pack(name, False), game.pack(name, True)
        scripts = game.pack("eve", True) if name == "evet" else {}
        retail_scripts = game.pack("eve", False) if name == "evet" else {}
        for key, base in retail.items():
            cur = modded[key]
            # The lines of evet are where its script points ("@offset,length"): the fan translation
            # moved the lines of some entries (and their pointers), and translated lines run over
            # the furigana records after them.
            refs = ssd_refs(scripts[key]) if key in scripts else {}
            same = key not in scripts or refs == ssd_refs(retail_scripts[key])
            places = ([(off + 4, off + length, text_at(base if same else cur, off + 4))
                       for off, length in sorted(refs.items())] if refs else lines(base))
            context: list[str] = []
            for at, end, raw in places:
                text = text_at(cur, at)
                yield Slot(f"{name}:{key}:{at}", end - at - 1, FURIGANA.sub(b"", raw), text, context[-3:])
                if not japanese_count(text):
                    context = context + [decode(text)]


def script_rooms(game: Game, name: str) -> dict[int, int]:
    """Opcode -> the longest string of the game's scripts for it: a string of an instruction
    may grow up to that (apply makes its record larger), as the game takes one that long for
    the same instruction (the place of the top screen goes to a field of 0x20 bytes, its
    longest Japanese string has 23)."""
    out: dict[int, int] = {}
    for d in game.pack(name, False).values():
        ops = ssd_opcodes(d)
        for at, size in ssd_records(d):
            op = ops.get(d[at:at + 2])
            text = ssd_string(d, at, size)
            if op is not None and text and not text.startswith(b"@") and text[:1] >= b" ":
                out[op] = max(out.get(op, 0), len(text))
    return out


def record_path(name: str) -> str:
    """The path of a table of data_iz/logic, or of a record table elsewhere (RECORD_DIRS)."""
    return f"{RECORD_DIRS.get(name, LOGIC)}/{name}"


def script_slots(game: Game, name: str):
    """Strings of the scripts' data, but the "@offset,length" pointers and the debug prints."""
    retail, modded = game.pack(name, False), game.pack(name, True)
    longest = script_rooms(game, name)
    for key, cur in modded.items():
        base = retail[key]
        objectives, ops = ssd_objectives(cur), ssd_opcodes(cur)
        # the fan translation made strings longer: the original of a record is the game's in the same order
        records, originals = ssd_records(cur), ssd_records(base)
        same = len(records) == len(originals)
        for k, (at, size) in enumerate(records):
            text = ssd_string(cur, at, size)
            if not text or text.startswith(b"@") or text[:1] < b" " or ops.get(cur[at:at + 2]) == DEBUG_PRINT:
                continue
            source = ssd_string(base, *originals[k]) if same else text
            yield Slot(f"{name}:{key}:{at + 4}", max(size - 5, longest.get(ops.get(cur[at:at + 2]), 0)),
                       FURIGANA.sub(b"", source), text, [], objective=at in objectives)


RUBY = re.compile(r"\[([^/\]]*)/[^\]]*\]")


def visible(raw: bytes) -> str:
    """A table string as the game shows it: no furigana or SPACER, \\n for the newline."""
    return RUBY.sub(r"\1", decode(raw)).replace("\n", "\\n").replace(SPACER, "")


def table_rules(font: Font, sources: list[bytes]) -> tuple[int, int]:
    rows = [r for raw in sources for r in visible(raw).split("\\n")]
    return max(len(visible(raw).split("\\n")) for raw in sources), max(map(font.measure, rows))


def table_slots(game: Game, name: str):
    """Strings of a table, in place: a .STR string has the room up to the next one (and the
    128 bytes the game reads); an item name has its 0x20 bytes."""
    font = game.font()
    if name == "item.dat":
        retail, cur = game.retail(f"{LOGIC}/item.dat"), game.modded(f"{LOGIC}/item.dat")
        recs = [(k, unscramble(retail[k * ITEM_SIZE:(k + 1) * ITEM_SIZE]),
                 unscramble(cur[k * ITEM_SIZE:(k + 1) * ITEM_SIZE])) for k in range(len(retail) // ITEM_SIZE)]
        recs = [(k, a, b) for k, a, b in recs if a[0]]
        name_of = lambda r: r[:ITEM_NAME].split(b"\0")[0]  # noqa: E731
        rules = table_rules(font, [name_of(a) for _, a, _ in recs])
        sr, sc = game.retail(f"{LOGIC}/item.STR"), game.modded(f"{LOGIC}/item.STR")
        room = dict(str_strings(sr))
        # the description box draws with the furigana parser, which drops ASCII (seen in the game)
        desc_rules = table_rules(font, [text_at(sr, at) for at in room]) + (PAIRED,)
        for k, a, b in recs:
            yield Slot(f"item.dat:{k}", ITEM_NAME - 1, name_of(a), name_of(b), [], rules)
            at = struct.unpack_from("<H", a, ITEM_DESC)[0] * STR_STEP
            if at in room:  # the place is the original's; apply may move the text (put_description)
                yield Slot(f"item.STR:{at}", STR_READ - 1, text_at(sr, at),
                           text_at(sc, struct.unpack_from("<H", b, ITEM_DESC)[0] * STR_STEP),
                           [visible(name_of(b))], desc_rules)
        return
    if name == "command.dat":
        # A technique's name or description may outgrow its place: apply moves it to the end of
        # command.STR (the fan translation reordered it). A description's place is its offset in
        # the original; the game reads it into the box of the item descriptions (ov109).
        dr, dc = game.retail(f"{LOGIC}/command.dat"), game.modded(f"{LOGIC}/command.dat")
        sr, sc = game.retail(f"{LOGIC}/command.STR"), game.modded(f"{LOGIC}/command.STR")
        index = lambda d, k, field: struct.unpack_from("<H", d, k * COMMAND_SIZE + field)[0] * STR_STEP  # noqa: E731
        recs = range(len(dr) // COMMAND_SIZE)
        descs = {index(dr, k, COMMAND_DESC): text_at(sr, index(dr, k, COMMAND_DESC)) for k in recs}
        # the box of the item descriptions: the widest of both tables
        items = game.retail(f"{LOGIC}/item.STR")
        desc_rules = table_rules(font, [t for t in descs.values() if t] + [text_at(items, at) for at, _ in str_strings(items)])
        desc_rules += (PAIRED,)
        for k in recs:
            source = text_at(sr, index(dr, k, COMMAND_NAME))
            if source:
                yield Slot(f"command.dat:{k}", STR_READ - 1, source, text_at(sc, index(dc, k, COMMAND_NAME)),
                           [], (1, COMMAND_WIDTH, WIDE))
            at = index(dr, k, COMMAND_DESC)
            if descs.pop(at, None):
                yield Slot(f"command.STR:{at}", STR_READ - 1, text_at(sr, at), text_at(sc, index(dc, k, COMMAND_DESC)),
                           [visible(text_at(sc, index(dc, k, COMMAND_NAME)))], desc_rules)
        return
    if name in RECORDS:
        size, fields, form = RECORDS[name]
        dr, dc = game.retail(record_path(name)), game.modded(record_path(name))
        recs = range(len(dr) // size)
        # the rows and width of the fields in all the tables of the same kind (PracticeGame0F–9F)
        kind = [game.retail(record_path(n)) for n, spec in RECORDS.items() if spec == RECORDS[name]]
        rules = table_rules(font, [text_at(d, at) for d in kind for f, _ in fields
                                   for at in range(f, len(d), size) if japanese_count(text_at(d, at))])
        rules = (rules[0], rules[1] + RECORD_AFTER.get(name, 0))
        rules += (form, 1) if form else ()
        for field, room in fields:
            if name in FIELD_RULES:
                rules = table_rules(font, [text_at(d, at) for d in kind for at in range(field, len(d), size)
                                           if japanese_count(text_at(d, at))]) + ((form, 1) if form else ())
            if (name, field) in RECORD_BOXES:
                rules = RECORD_BOXES[name, field] + rules[2:]
            # the original's Shift-JIS strings (a name of full-width letters too), not the "0" of an empty field
            places = [k * size + field for k in recs if max(text_at(dr, k * size + field), default=0) >= 0x81]
            if not places:
                continue
            for at in places:
                base = at - field
                yield Slot(f"{name}:{at}", room - 1, text_at(dr, at), text_at(dc, at),
                           [visible(text_at(dc, base + f)) for f, _ in fields if f != field], rules)
        return
    if name == "ov":
        yield from overlay_slots(game, font)
        return
    if name == "sp_binder.dat":
        # The text of the binder of techniques (ov112): sp_binder.dat points at each string of
        # sp_binder.STR by its byte offset, and the game copies it into 0x100 bytes and draws it
        # with the furigana parser (PAIRED). apply writes sp_binder.STR again, string after string.
        dr, dc = game.retail(f"{LOGIC}/{name}"), game.modded(f"{LOGIC}/{name}")
        sr, sc = game.retail(f"{LOGIC}/sp_binder.STR"), game.modded(f"{LOGIC}/sp_binder.STR")
        recs = range(struct.unpack_from("<H", dr, 0)[0])
        source = lambda k: text_at(sr, struct.unpack_from("<H", dr, 2 + k * BINDER_SIZE + BINDER_TEXT)[0])  # noqa: E731
        rules = table_rules(font, [source(k) for k in recs]) + (PAIRED,)
        items = game.modded(f"{LOGIC}/item.dat")
        for k in recs:
            item = struct.unpack_from("<H", dr, 2 + k * BINDER_SIZE + 2)[0]
            yield Slot(f"{name}:{k}", BINDER_READ - 1, source(k),
                       text_at(sc, struct.unpack_from("<H", dc, 2 + k * BINDER_SIZE + BINDER_TEXT)[0]),
                       [visible(unscramble(items[item * ITEM_SIZE:(item + 1) * ITEM_SIZE])[:ITEM_NAME].split(b"\0")[0])],
                       rules)
        return
    if name == "movie":
        for path, _ in game.rom.files():
            if not path.startswith(MOVIE_TXT + "/"):
                continue
            file = path.rsplit("/", 1)[1]
            dr, dc = game.retail(path), game.modded(path)
            recs, cur = subtitle_records(dr), subtitle_records(dc)
            if len(recs) != len(cur):
                sys.exit(f"error: {path}: the mod has {len(cur)} subtitles, the game {len(recs)}")
            context: list[str] = []
            for k, ((_, _, at), (_, _, mat)) in enumerate(zip(recs, cur)):
                s = Slot(f"{file}:{k}", SUBTITLE_READ - 1, text_at(dr, at), text_at(dc, mat), context[-2:],
                         (1, SUBTITLE_WIDTH, SUBTITLED))
                s.group = "movie"
                yield s
                context = context + [visible(text_at(dc, mat))]
        return
    if name in LINE_FILES:
        rules, room = LINE_FILES[name]
        dr, dc = game.retail(f"{LOGIC}/{name}").split(b"\r\n"), game.modded(f"{LOGIC}/{name}").split(b"\r\n")
        for k, line in enumerate(dr):
            if jp_text(line):
                yield Slot(f"{name}:{k}", room - 1, line, dc[k] if k < len(dc) else b"", [], rules)
        return
    if name == "movie_view_f.dat":
        dr, dc = game.retail(f"{LOGIC}/{name}"), game.modded(f"{LOGIC}/{name}")
        recs = range(len(dr) // MOVIE_SIZE)
        at = lambda k: k * MOVIE_SIZE + MOVIE_TITLE  # noqa: E731
        rules = (table_rules(font, [text_at(dr, at(k)) for k in recs])[0], MOVIE_WIDTH, PAIRED)
        for k in recs:
            yield Slot(f"{name}:{k}", MOVIE_SIZE - MOVIE_TITLE - 1, text_at(dr, at(k)), text_at(dc, at(k)),
                       [decode(text_at(dr, k * MOVIE_SIZE + 0x0C))], rules)
        return
    retail, cur = game.retail(f"{LOGIC}/{name}"), game.modded(f"{LOGIC}/{name}")
    strs = str_strings(retail)
    rules = table_rules(font, [text_at(retail, at) for at, _ in strs if not DEBUG.search(visible(text_at(retail, at)))])
    # the descriptions of the tactics go to the box of the item descriptions (PAIRED)
    # (the players' profiles too: the box of the friends draws them with the furigana parser)
    descs: dict[int, int] = {}  # original place -> where the mod has it
    if name in DESCRIPTIONS and not DESCRIPTIONS[name][3] and name != "command.STR":
        dat_name, size, field, _ = DESCRIPTIONS[name]
        dat, mdat = game.retail(f"{LOGIC}/{dat_name}"), game.modded(f"{LOGIC}/{dat_name}")
        descs = {struct.unpack_from("<H", dat, k + field)[0] * STR_STEP:
                 struct.unpack_from("<H", mdat, k + field)[0] * STR_STEP for k in range(0, len(dat), size)}
        desc_rules = table_rules(font, [text_at(retail, at) for at, _ in strs if at in descs]) + (PAIRED,)
        others = [text_at(retail, at) for at, _ in strs if at not in descs]
        rules = table_rules(font, others) if others else desc_rules
    context: list[str] = []
    for at, room in strs:
        text = text_at(cur, descs.get(at, at))
        yield Slot(f"{name}:{at}", STR_READ - 1 if at in descs else room - 1, text_at(retail, at), text,
                   context[-2:], desc_rules if at in descs else rules)
        context = context + [visible(text)]


def overlay_strings(game: Game, oid: int):
    """(offset, room) of the strings of an overlay's data that its code points at (a 32-bit word
    with the address): the code was recompiled with those addresses, so a translation stays in
    place. The room is the string's own, up to its NUL and the padding to 4 bytes (the zero
    words after that could be data)."""
    ov, data = game.overlays[oid], game.overlay(oid, False)
    code = [(a - ov.ram_address, b - ov.ram_address) for a, b in modtool.code_ranges(ov)]
    in_code = lambda at: any(a <= at < b for a, b in code)  # noqa: E731
    targets = sorted({w - ov.ram_address for w in struct.unpack_from(f"<{len(data) // 4}I", data)
                      if 0 <= w - ov.ram_address < len(data)})
    out = []
    for k, at in enumerate(targets):
        source = text_at(data, at)
        if in_code(at) or not (jp_text(source) or f"ov{oid:03d}:{at:#x}" in SHORT_STRINGS):
            continue
        limit = targets[k + 1] if k + 1 < len(targets) else len(data)
        out.append((at, min((at + len(source) + 4) & ~3, limit) - at))
    return out


def overlay_lists(data: bytes, places: list[tuple[int, int]]) -> dict[int, tuple[list[int], int]]:
    """The menus given by one pointer: the code passes the first string and a count, and the
    game finds the others after each NUL (the fan translation moved them, ov000). Head -> (the
    strings in order, the bytes of all of them up to the next pointer)."""
    ends = sorted(at for at, _ in places)
    out = {}
    for k, (at, _) in enumerate(sorted(places)):
        limit = ends[k + 1] if k + 1 < len(ends) else len(data)
        members, nxt = [at], at + len(text_at(data, at)) + 1
        while nxt < limit and data[nxt]:
            members.append(nxt)
            nxt += len(text_at(data, nxt)) + 1
        if len(members) > 1:
            out[at] = members, min((nxt + 3) & ~3, limit) - at
    return out


def list_bytes(cur: bytes, head: int, count: int) -> list[bytes]:
    """The strings of a list as the mod has them now, walking the NULs from its head."""
    out, at = [], head
    for _ in range(count):
        out.append(text_at(cur, at))
        at += len(out[-1]) + 1
    return out


def overlay_slots(game: Game, font: Font):
    """Strings of the overlays (menus and messages). A message goes through the furigana parser
    of the message boxes and is written PAIRED, with the rows and width of the overlay's own
    messages; a plain label (PLAIN_LABELS) fits the width of its original letters, or of the
    widest label of its menu. A string of a list has the room of the whole list."""
    for oid in sorted(game.overlays):
        retail, cur = game.overlay(oid, False), game.overlay(oid, True)
        places = overlay_strings(game, oid)
        lists = overlay_lists(retail, places) if oid in MENU_OVERLAYS else {}
        member = {m: (head, k) for head, (ms, _) in lists.items() for k, m in enumerate(ms)}
        places = [(at, room) for at, room in places if at not in lists] + \
            [(m, room) for ms, room in lists.values() for m in ms]
        sids = {at: f"ov{oid:03d}:{at:#x}" for at, _ in places}
        plain = {sid for sid in sids.values() if sid in PLAIN_LABELS or oid in MENU_OVERLAYS or
                 (oid in LABEL_OVERLAYS and sid not in LABEL_MESSAGES) or any(sid in menu for menu in MENUS)}
        messages = [text_at(retail, at) for at, _ in places if sids[at] not in plain]
        rules = (table_rules(font, messages) if messages else (1, 0)) + (PAIRED, 1)
        for at, room in sorted(places):
            source = text_at(retail, at)
            # a label's button was made for Japanese letters of 12 pixels
            menu = next((m for m in MENUS if sids[at] in m), None) or \
                ({f"ov{oid:03d}:{m:#x}" for m in lists[member[at][0]][0]} if at in member else {sids[at]})
            labels = [visible(text_at(retail, int(sid.split(":")[1], 0))).split("\\n") for sid in menu]
            width = 12 * max(len(row) for rows in labels for row in rows)
            # one row: the plain drawer stops at a newline (the records of ov031 have two in Japanese)
            table = None if oid in DIALOG_OVERLAYS else LABEL_RULES.get(sids[at]) or \
                ((1, width) if sids[at] in plain else rules)
            now = list_bytes(cur, member[at][0], member[at][1] + 1)[-1] if at in member else text_at(cur, at)
            slot = Slot(sids[at], room - 1, source, now, [], table)
            if at in member:
                head, k = member[at]
                slot.list = head, k, len(lists[head][0]), room
            yield slot


def under_build(path: Path):
    """Files with the game's Japanese text never go where git would see them."""
    path = path.resolve()
    if path.is_relative_to(ROOT) and not path.is_relative_to(ROOT / "build"):
        sys.exit(f"error: {path} is in the repository; this writes the game's text, use build/")


def load_translations(folder: Path) -> dict[str, str]:
    """The lines of a translation folder (its language.json says which files), with the
    language's letters active for encode and decode from now on."""
    out: dict[str, str] = {}
    lang = language.load(folder).activate()
    for f in lang.texts:
        try:
            lines = json.loads(f.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            sys.exit(f"error: {f}: not valid JSON ({e})")
        if not isinstance(lines, dict) or not all(isinstance(t, str) for t in lines.values()):
            sys.exit(f'error: {f}: a file of lines is {{"place": "text", ...}}')
        for sid, text in lines.items():
            if not ID.fullmatch(sid):
                sys.exit(f"error: {f.name}: {sid!r} is not a place (evet|mcht|eve|mch:entry:offset, "
                         "item.STR:offset, item.dat:record, movie_view_f.dat:record…)")
            if JAPANESE.search(text):
                sys.exit(f"error: {f.name}: {sid} has Japanese; translations carry no Japanese, only the translated text")
            if sid in out and out[sid] != text:
                sys.exit(f"error: {sid} is in two files with different texts")
            out[sid] = text
    return out


# --- survey ------------------------------------------------------------------------------

def strings(d: bytes):
    """Runs of valid Shift-JIS that end in NUL, with 2+ Japanese characters."""
    return (raw for _, raw in string_runs(d))


def string_runs(d: bytes):
    """(offset, run) of strings()."""
    i = start = 0
    while i < len(d):
        c = d[i]
        if c == 0:
            if i > start and japanese_count(d[start:i]) >= 2:
                yield start, d[start:i]
            i += 1
            start = i
        elif (0x81 <= c <= 0x9F or 0xE0 <= c <= 0xFC) and i + 1 < len(d) and 0x40 <= d[i + 1] <= 0xFC \
                and d[i + 1] != 0x7F:
            i += 2
        elif 0x20 <= c < 0x7F or c in (9, 10, 13) or 0xA1 <= c <= 0xDF:
            i += 1
        else:
            i += 1
            start = i


# (a dated note of a developer: "…2010/4/8 j_kuramoto")
DEBUG = re.compile(r"[■★⇒◆●]|%d|%x|%\d|ERROR|-----|＝|=|\.SAD|sCmd|dbg|DEBUG|デバッグ|テスト|ダミー|\d{4}/\d{1,2}/\d{1,2}")


def plausible(t: str) -> bool:
    """Text and not code or graphics read as Shift-JIS: kana, common kanji, punctuation."""
    kana = common = rare = good = 0
    for ch in t:
        o = ord(ch)
        if 0x3041 <= o <= 0x30FE:
            kana += 1
            good += 1
        elif 0x4E00 <= o <= 0x9FFF:
            try:
                first = ch.encode("cp932")[0] <= 0x98
            except UnicodeEncodeError:
                first = False
            common, rare, good = common + first, rare + (not first), good + first
        elif ch.isalnum() or ch in " \n\t　、。！？…・「」『』（）～ー－：%/()[]!?.,'\"-+×☆♪○●◆■\\" \
                or 0xFF10 <= o <= 0xFF5A:
            good += 1
    if not t or rare > max(1, (kana + common) // 4) or good / len(t) < 0.85:
        return False
    if kana >= 2:
        return True
    return common >= 2 and len(t) <= 12 and rare == 0


def jp_text(raw: bytes) -> tuple[str, int] | None:
    """Visible Japanese of a string (furigana and markers out) and its kana/kanji, or None."""
    t = RUBY.sub(r"\1", decode(FURIGANA.sub(b"", raw)))
    n = len(JAPANESE.findall(t))
    if n < 2 or DEBUG.search(t) or not plausible(t):
        return None
    return t, n


AREAS = [  # (group or file, name)
    ("31", "História: aberturas de capítulo (evet 31xx)"),
    ("3212", "Capítulo 12 / epílogo (evet 3212)"),
    ("3250", "Eventos extras (evet 3250/3251)"), ("3251", "Eventos extras (evet 3250/3251)"),
    ("32", "História, capítulos 1–11 (evet 3201–3211)"),
    ("3300", "Subeventos: telefonemas, recrutamento (evet 3300)"),
    ("35", "Mensagens de campo, lojas, máquina de busca (evet 35xx)"),
    ("3611", "Scout e rotas de batalha (evet 3611/3613/3618)"),
    ("3613", "Scout e rotas de batalha (evet 3611/3613/3618)"),
    ("3618", "Scout e rotas de batalha (evet 3611/3613/3618)"),
    ("36", "NPCs das cidades (evet 36xx)"),
    ("3700", "Falas dos jogadores nas partidas (evet 3700)"),
    ("mcht", "Recrutar/convidar e eventos das partidas (mcht.pkb)"),
    ("mch", "Outros scripts (ações da partida, ajuda…)"),
    ("ov", "Menus no código (overlays)"),
    ("eve", "Strings dos scripts de evento (eve.pkb)"),
]
FILES = [
    ("data_iz/logic/unitbase.STR", "Perfis dos jogadores (unitbase.STR)"),
    ("data_iz/logic/item.STR", "Descrições de itens (item.STR)"),
    ("data_iz/logic/unitbase", "Nomes de jogadores (unitbase*.dat, sem as leituras em kana)"),
    ("data_iz/logic/tacticscmd", "Táticas (tacticscmd.STR)"),
    ("data_iz/logic/fieldinf", "Nomes de locais (fieldinf)"),
    ("data_iz/logic/movie_view_f", "Títulos da galeria de vídeos (movie_view_f)"),
    ("data_iz/logic/usearch", None),  # "未定" placeholders
    ("data_iz/logic/", "Outras tabelas (golpes, torneios, condições…)"),
    ("data_iz/script/blog", "Blog (blogpost/blogres)"),
    ("data_iz/script/", "Outros scripts (ações da partida, ajuda…)"),
]
KANA_ONLY = re.compile(r"^[ぁ-ヿ　 ]+$")


def blobs(get, path: str):
    """The data of a file: the entries of a pack, decompressed, or the file itself."""
    data = get(path)
    try:
        entries = read_pack(get(path[:-4] + ".pkh"), data) if path.endswith(".pkb") else [(0, data)]
    except TextError:  # a .pkb with another kind of index
        entries = [(0, data)]
    if path.endswith("/item.dat"):
        entries = [(0, b"".join(unscramble(data[k:k + ITEM_SIZE]) for k in range(0, len(data), ITEM_SIZE)))]
    for _, d in entries:
        yield (lz10.try_decompress(d) if d[:1] == b"\x10" else None) or d


def leftover(retail: bytes, cur: bytes, at: int) -> bool:
    """A run of the mod that starts in the middle of an original string, after the NUL of a
    shorter translation: what is left of the original (sometimes touched by an older, longer
    translation), which the game never shows."""
    return 0 < at and len(retail) == len(cur) and retail[at - 1] != 0 and retail[at] != 0


def shown(get, path: str) -> set[int] | None:
    """The strings of a table that the game reads, when another table says which (None: all).
    The tables of descriptions keep, unused, the Japanese of every text that went to the end of
    the .STR because it did not fit in its place (put_description), and command.STR the Japanese
    names the fan translation moved away from."""
    name = path.rsplit("/", 1)[-1]
    if path != f"{LOGIC}/{name}" or name not in DESCRIPTIONS:
        return None
    dat_name, size, field, scrambled = DESCRIPTIONS[name]
    dat = get(f"{LOGIC}/{dat_name}")
    if dat is None:
        return None
    fields = (field, COMMAND_NAME) if name == "command.STR" else (field,)
    recs = (dat[k:k + size] for k in range(0, len(dat) - size + 1, size))
    return {struct.unpack_from("<H", unscramble(rec) if scrambled else rec, f)[0] * STR_STEP
            for rec in recs for f in fields}


def area_of_group(group: str) -> str:
    return next((name for prefix, name in AREAS if group.startswith(prefix)), "Outros eventos")


def cmd_survey(args) -> int:
    game = Game(args.image, args.dir)
    found: dict[str, list[collections.Counter]] = collections.defaultdict(
        lambda: [collections.Counter(), collections.Counter()])  # area -> [retail, mod] text -> count

    for s in slots(game, PACKS):
        area = area_of_group(s.group)
        for side, raw in ((0, s.source), (1, s.current)):
            if got := jp_text(raw):
                found[area][side][got[0]] += 1

    packs = {f"{SCRIPT}/{n}.{ext}" for n in PACKS for ext in ("pkh", "pkb")}
    for path, _ in game.rom.files():
        area = next((name for prefix, name in FILES if path.startswith(prefix)), None)
        if area is None or path in packs or path.endswith(".pkh"):
            continue
        retail = list(blobs(game.retail, path))
        for side, get in ((0, game.retail), (1, game.modded)):
            used = shown(get, path)
            for k, blob in enumerate(blobs(get, path)):
                base = retail[k] if k < len(retail) else b""
                if blob[:4] == b"SSD\0":
                    ops = ssd_opcodes(blob)
                    runs = [(at, ssd_string(blob, at, size)) for at, size in ssd_records(blob)
                            if ops.get(blob[at:at + 2]) != DEBUG_PRINT]
                else:
                    runs = [(at, raw) for at, raw in string_runs(blob)
                            if (used is None or at in used) and not (side and leftover(base, blob, at))]
                for _, raw in runs:
                    if (got := jp_text(raw)) and not (area.startswith("Nomes") and KANA_ONLY.match(got[0])):
                        found[area][side][got[0]] += 1

    for side_ov in (0, 1):
        for ov in game.rom.overlays9():
            if ov.id in modtool.PROTECTED_OVERLAYS:
                continue
            data = game.rom.overlay_decompressed(ov)
            if side_ov:
                p = args.dir / "overlays" / f"ov{ov.id:03d}.bin"
                if p.exists():
                    data = p.read_bytes()
                elif p.with_name(p.name + modtool.PATCH).exists():
                    data = bps.apply(p.with_name(p.name + modtool.PATCH).read_bytes(), data)
            for raw in strings(data):
                if got := jp_text(raw):
                    found["Menus no código (overlays)"][side_ov][got[0]] += 1

    def chars(c: collections.Counter, unique: bool) -> int:
        return sum(len(JAPANESE.findall(t)) * (1 if unique else n) for t, n in c.items())

    print(f"{'área':62} {'japonês: original → agora':>27} {'traduzido':>9}")
    total = [0, 0, 0, 0]
    for area, (base, cur) in sorted(found.items()):
        a, b = chars(base, False), chars(cur, False)
        total = [total[0] + a, total[1] + b, total[2] + chars(base, True), total[3] + chars(cur, True)]
        print(f"{area:62} {a:>12} → {b:<12} {100 * (1 - b / a) if a else 100:8.1f}%")
    print(f"\ntraduzido, com repetições: {100 * (1 - total[1] / total[0]):.1f}% "
          f"({total[1]} de {total[0]} caracteres japoneses ainda no jogo)")
    print(f"traduzido, textos únicos:  {100 * (1 - total[3] / total[2]):.1f}% "
          f"({total[3]} de {total[2]})")
    print("\nFora da conta: imagens, legendas dos vídeos e o ARM9 (veja docs/modding/TRANSLATION-STATUS.md).")
    return 0


# --- extract and lookup ------------------------------------------------------------------

def cmd_extract(args) -> int:
    under_build(args.out)
    game = Game(args.image, args.dir)
    done = load_translations(args.translations) if args.translations else {}
    only = set(args.only.split(",")) if args.only else None
    items, pairs = [], []
    for s in slots(game):
        show = visible if s.table else decode
        jp = japanese_count(s.current)
        if not jp and japanese_count(s.source) and s.current.strip():
            pairs.append([s.id, show(s.source), show(s.current)])
        # --redo also lists what the mod has in another language (the tables came from an English patch)
        redo = args.redo and s.current != s.source and japanese_count(s.source)
        if not (jp or redo) or s.id in done or (only and not {s.group, s.file, s.group[:2]} & only):
            continue
        items.append({"id": s.id, "group": s.group, "capacity": s.capacity, "jp": show(s.source),
                      "now": "" if jp else show(s.current), "context": s.context})
    args.out.mkdir(parents=True, exist_ok=True)
    for old in args.out.glob("*.txt"):  # lists of a previous run
        old.unlink()
    (args.out / "items.json").write_text(json.dumps(items, ensure_ascii=False, indent=0), encoding="utf-8")
    (args.out / "pairs.json").write_text(json.dumps(pairs, ensure_ascii=False), encoding="utf-8")
    by_group = collections.defaultdict(list)
    for it in items:
        by_group[it["group"]].append(it)
    for group, its in sorted(by_group.items()):
        with open(args.out / f"{group}.txt", "w", encoding="utf-8") as f:
            for it in its:
                f.write(f"### {it['id']}  ({it['capacity']} bytes)\n")
                for c in it["context"][-2:]:
                    f.write(f"  antes: {c[:110]}\n")
                f.write(f"  JP: {it['jp']}\n")
                if it["now"]:
                    f.write(f"  agora: {it['now']}\n")
    counts = collections.Counter(it["group"] for it in items)
    print(f"{args.out}: {len(items)} lines still in Japanese ({len({i['jp'] for i in items})} different), "
          f"{len(pairs)} translated lines for lookup")
    for group, n in sorted(counts.items()):
        print(f"  {group}: {n}  ({area_of_group(group)})")
    return 0


def cmd_lookup(args) -> int:
    pairs = json.loads((args.out / "pairs.json").read_text(encoding="utf-8"))
    words = lambda s: set(re.findall(r"[A-ZÀ-Ú][\wÀ-ú'’\-]+(?: [A-ZÀ-Ú][\wÀ-ú'’\-]+)*", s))  # noqa: E731
    base = collections.Counter()
    for _, _, pt in pairs:
        base.update(words(pt))
    for term in args.terms:
        hits = [(jp, pt) for _, jp, pt in pairs if term in jp]
        c = collections.Counter()
        for _, pt in hits:
            c.update(words(pt))
        best = sorted(((n * n / (base[w] + 1), w, n) for w, n in c.items() if n >= max(1, len(hits) // 4)),
                      reverse=True)[:5]
        print(f"== {term}: {len(hits)} lines; names in them: " + ", ".join(f"{w} ({n})" for _, w, n in best))
        seen = set()
        for jp, pt in hits:
            if pt not in seen and len(seen) < args.examples:
                seen.add(pt)
                print(f"   {jp[:60]}  =>  {pt[:110]}".replace("\\n", " / ").replace("\n", " / "))
    return 0


# --- check and apply ---------------------------------------------------------------------

def checked(game: Game, folder: Path) -> tuple[dict[str, Slot], dict[str, str], int]:
    tr = load_translations(folder)
    wanted = {"item.dat" if sid.startswith("item.") else "command.dat" if sid.startswith("command.")
              else "ov" if sid.startswith("ov") else "movie" if SUBTITLE.fullmatch(sid.split(":")[0])
              else sid.split(":")[0] for sid in tr}
    by_id = {s.id: s for s in slots(game, [n for n in PACKS + TABLES if n in wanted])}
    font, font8 = game.font(), game.font8()
    bad = 0
    for sid, text in tr.items():
        s = by_id.get(sid)
        if s is None:
            print(f"!! {sid}: there is no line there")
            bad += 1
        elif text and (p := line_problems(s, text, font8 if sid in FONT8_LABELS else font)):
            print(f"!! {sid}: {'; '.join(p)}\n   {text[:100]}")
            bad += 1
    for (file, head), (data, room) in overlay_list_bytes(game, by_id, tr).items():
        if len(data) > room:
            print(f"!! {file}:{head:#x}: the list takes {len(data)} bytes, room for {room}")
            bad += 1
    skipped = sum(1 for t in tr.values() if not t)
    print(f"{len(tr) - bad - skipped} lines ok, {skipped} skipped on purpose, {bad} with problems")
    return by_id, tr, bad


def overlay_list_bytes(game: Game, by_id: dict[str, Slot],
                       tr: dict[str, str]) -> dict[tuple[str, int], tuple[bytes, int]]:
    """The lists of the overlays that a translation touches, as written (each string after the
    NUL of the one before, an untranslated one as the mod has it now, the last NUL included),
    and their room."""
    out: dict[tuple[str, int], list[bytes]] = {}
    rooms: dict[tuple[str, int], int] = {}
    for sid, text in tr.items():
        s = by_id.get(sid)
        if not (s and s.list and text):
            continue
        head, k, count, rooms[s.file, head] = s.list
        if (s.file, head) not in out:
            out[s.file, head] = list_bytes(game.overlay(int(s.file[2:]), True), head, count)
        out[s.file, head][k] = table_bytes(text, s.table[2] if len(s.table) > 2 else None)
    return {key: (b"\0".join(strs) + b"\0", rooms[key]) for key, strs in out.items()}


def line_problems(s: Slot, text: str, font: Font) -> list[str]:
    """Why a translated line does not fit in its place."""
    if s.objective and objective_fit(text, font) is None:
        return [f"wider than the {OBJECTIVE_PARTS} sprites of the objective"]
    # a dialog line of an overlay has real newlines (one byte), not the \\n of the scripts
    return problems(s.source, placed(s, text, font), s.capacity + (
        text.count("\\n") if s.file.startswith("ov") and not s.table else 0), font, s.table)


def written(s: Slot, text: str, font: Font) -> bytes:
    """The bytes apply writes for a line, without its NUL."""
    if s.group == "movie":
        return table_bytes(text, SUBTITLED)
    if s.table or s.file.startswith("ov"):
        return table_bytes(text, s.table[2] if s.table and len(s.table) > 2 else None)
    return encode(placed(s, text, font))


UNWIDE = {0x3000: " "} | {c: chr(c - 0xFEE0) for c in range(0xFF01, 0xFF5F)}


def as_written(s: Slot, raw: bytes) -> str:
    """The text of a line as a translation writes it (the inverse of written)."""
    if s.group == "movie" or s.table or s.file.startswith("ov"):
        t = visible(raw)
        form = s.table[2] if s.table and len(s.table) > 2 else SUBTITLED if s.group == "movie" else None
        return t.translate(UNWIDE) if form in (WIDE, SUBTITLED, BLOG) else t
    return decode(raw).replace(SPACER, "")


def placed(s: Slot, text: str, font: Font) -> str:
    """The text as written into the game: an objective gets the spaces of objective_fit."""
    return objective_fit(text, font) if s.objective else text


def check(image: Path, mod: Path, folder: Path) -> int:
    """How many lines of a translation do not fit in the mod."""
    return checked(Game(image, mod), folder)[2]


def cmd_check(args) -> int:
    return 1 if check(args.image, args.dir, args.translations) else 0


def put_command_name(tables: dict[str, bytearray], game: Game, record: int, data: bytes):
    """The name of a technique, in its place in command.STR or, if it does not fit, at the end."""
    for name in ("command.dat", "command.STR"):
        if f"{LOGIC}/{name}" not in tables:
            tables[f"{LOGIC}/{name}"] = bytearray(game.modded(f"{LOGIC}/{name}"))
    dat, strs = tables[f"{LOGIC}/command.dat"], tables[f"{LOGIC}/command.STR"]
    at = record * COMMAND_SIZE + COMMAND_NAME
    off = struct.unpack_from("<H", dat, at)[0] * STR_STEP
    room = dict(str_strings(bytes(strs))).get(off, 0)
    if len(data) > room:
        strs += bytes(-len(strs) % STR_STEP)
        off, room = len(strs), (len(data) + STR_STEP - 1) // STR_STEP * STR_STEP
        strs += bytes(room)
        struct.pack_into("<H", dat, at, off // STR_STEP)
    strs[off:off + room] = data + bytes(room - len(data))


# A table of descriptions -> the table that points at them: (file, record size, field of the index, scrambled)
DESCRIPTIONS = {"item.STR": ("item.dat", ITEM_SIZE, ITEM_DESC, True),
                "command.STR": ("command.dat", COMMAND_SIZE, COMMAND_DESC, False),
                "tacticscmd.STR": ("tacticscmd.dat", TACTIC_SIZE, TACTIC_DESC, False),
                "unitbase.STR": ("unitbase.dat", UNIT_SIZE, UNIT_PROFILE, False)}


def put_description(tables: dict[str, bytearray], game: Game, name: str, at: int, data: bytes):
    """A description (its place is the original's offset), where the mod has it or, if it does
    not fit there, at the end of the .STR, the records that point at it changed to match."""
    dat_name, size, field, scrambled = DESCRIPTIONS[name]
    for rel in (name, dat_name):
        if f"{LOGIC}/{rel}" not in tables:
            tables[f"{LOGIC}/{rel}"] = bytearray(game.modded(f"{LOGIC}/{rel}"))
    strs, dat = tables[f"{LOGIC}/{name}"], tables[f"{LOGIC}/{dat_name}"]
    retail = game.retail(f"{LOGIC}/{dat_name}")
    read = (lambda d, k: unscramble(bytes(d[k * size:(k + 1) * size]))) if scrambled else \
        (lambda d, k: bytes(d[k * size:(k + 1) * size]))  # noqa: E731
    recs = [k for k in range(len(retail) // size) if struct.unpack_from("<H", read(retail, k), field)[0] * STR_STEP == at]
    now = {struct.unpack_from("<H", read(dat, k), field)[0] * STR_STEP for k in recs}
    off = now.pop() if len(now) == 1 else at
    room = dict(str_strings(bytes(strs))).get(off, 0)
    if len(data) > room:
        strs += bytes(-len(strs) % STR_STEP)
        off, room = len(strs), (len(data) + STR_STEP - 1) // STR_STEP * STR_STEP
        strs += bytes(room)
        for k in recs:
            rec = bytearray(read(dat, k))
            struct.pack_into("<H", rec, field, off // STR_STEP)
            dat[k * size:(k + 1) * size] = scramble(bytes(rec)) if scrambled else rec
    strs[off:off + room] = data + bytes(room - len(data))


def put_binder(tables: dict[str, bytearray], game: Game, new: dict[int, bytes]):
    """sp_binder.STR written again with the new strings (NUL included), each record of
    sp_binder.dat pointing at its own."""
    if f"{LOGIC}/sp_binder.dat" not in tables:
        tables[f"{LOGIC}/sp_binder.dat"] = bytearray(game.modded(f"{LOGIC}/sp_binder.dat"))
    dat = tables[f"{LOGIC}/sp_binder.dat"]
    old = game.modded(f"{LOGIC}/sp_binder.STR")
    out = bytearray()
    for k in range(struct.unpack_from("<H", dat, 0)[0]):
        at = 2 + k * BINDER_SIZE + BINDER_TEXT
        data = new.get(k) or text_at(old, struct.unpack_from("<H", dat, at)[0]) + b"\0"
        if len(out) > 0xFFFF:
            raise TextError("sp_binder.STR grew past the 16-bit offsets of sp_binder.dat")
        struct.pack_into("<H", dat, at, len(out))
        out += data
    tables[f"{LOGIC}/sp_binder.STR"] = out


def write_file(mod: Path, game: Game, rel: str, data: bytes) -> bool:
    """A file of the mod as a patch (none if it is the retail file); False if it was already so."""
    dst = mod / "files" / rel
    patch = dst.with_name(dst.name + modtool.PATCH)
    if data == game.modded(rel) and not dst.exists():
        return False
    dst.unlink(missing_ok=True)
    if data == game.retail(rel):
        patch.unlink(missing_ok=True)
    else:
        modtool.write(dst, game.retail(rel), data, True)
    return True


def write_overlay(mod: Path, game: Game, oid: int, data: bytes) -> bool:
    """An overlay of the mod as a patch, like write_file."""
    dst = mod / "overlays" / f"ov{oid:03d}.bin"
    patch = dst.with_name(dst.name + modtool.PATCH)
    if data == game.overlay(oid, True) and not dst.exists():
        return False
    dst.unlink(missing_ok=True)
    if data == game.overlay(oid, False):
        patch.unlink(missing_ok=True)
    else:
        modtool.write(dst, game.overlay(oid, False), data, True)
    return True


def cmd_apply(args) -> int:
    return apply(args.image, args.dir, args.translations)


def apply(image: Path, mod: Path, folder: Path) -> int:
    """Write the lines of a translation into the mod as patches; 1 if some do not fit (nothing written)."""
    game = Game(image, mod)
    by_id, tr, bad = checked(game, folder)
    if bad:
        print("nothing written: fix the problems first")
        return 1
    font = game.font()
    changed: dict[str, dict[int, bytearray]] = collections.defaultdict(dict)
    tables: dict[str, bytearray] = {}
    overlays: dict[int, bytearray] = {}
    binder: dict[int, bytes] = {}  # record of sp_binder.dat -> its new string
    subtitles: dict[str, dict[int, bytes]] = collections.defaultdict(dict)  # movie/txt file -> record -> text
    strings: dict[tuple[str, int], dict[int, bytes]] = collections.defaultdict(dict)  # script -> record -> string
    line_files: dict[str, dict[int, bytes]] = collections.defaultdict(dict)  # file of lines -> line -> text
    for sid, text in tr.items():
        if not text:
            continue
        s = by_id[sid]
        room = s.capacity + 1
        if s.list:
            continue  # with its list, below
        if s.current == written(s, text, font):
            continue  # the mod has it so already: its bytes after the NUL stay too
        if s.file.startswith("ov"):
            oid = int(s.file[2:])
            d = overlays.setdefault(oid, bytearray(game.overlay(oid, True)))
            data = table_bytes(text, s.table[2] if s.table and len(s.table) > 2 else None) + b"\0"
            d[s.offset:s.offset + room] = data + bytes(room - len(data))
            continue
        if s.group == "movie":
            subtitles[f"{MOVIE_TXT}/{s.file}"][s.offset] = table_bytes(text, SUBTITLED)
            continue
        if s.file in LINE_FILES:
            line_files[s.file][s.offset] = table_bytes(text, s.table[2])
            continue
        if s.table:
            rel = record_path(s.file)
            d = tables.setdefault(rel, bytearray(game.modded(rel)))
            data = table_bytes(text, s.table[2] if len(s.table) > 2 else None) + b"\0"
            if s.file == "command.dat":
                put_command_name(tables, game, s.offset, data)
            elif s.file in DESCRIPTIONS and PAIRED in s.table[2:3]:
                put_description(tables, game, s.file, s.offset, data)
            elif s.file == "sp_binder.dat":
                binder[s.offset] = data
            elif s.file == "movie_view_f.dat":
                at = s.offset * MOVIE_SIZE + MOVIE_TITLE
                d[at:at + room] = data + bytes(room - len(data))
            elif s.file == "item.dat":
                at = s.offset * ITEM_SIZE
                rec = bytearray(unscramble(d[at:at + ITEM_SIZE]))
                rec[:room] = data + bytes(room - len(data))
                d[at:at + ITEM_SIZE] = scramble(bytes(rec))
            else:
                d[s.offset:s.offset + room] = data + bytes(room - len(data))
            continue
        if s.file in SCRIPTS:  # a string may outgrow its record: the script is written again, below
            strings[s.file, s.key][s.offset - 4] = encode(placed(s, text, font))
            continue
        d = changed[s.file].setdefault(s.key, bytearray(game.pack(s.file, True)[s.key]))
        data = encode(placed(s, text, font)) + b"\0"
        d[s.offset:s.offset + room] = data + bytes(room - len(data))
    for (name, key), new in strings.items():
        changed[name][key] = bytearray(ssd_rewrite(game.pack(name, True)[key], new))
    for (file, head), (data, room) in overlay_list_bytes(game, by_id, tr).items():
        oid = int(file[2:])
        if game.overlay(oid, True)[head:head + len(data)] == data:
            continue
        d = overlays.setdefault(oid, bytearray(game.overlay(oid, True)))
        d[head:head + room] = data + bytes(room - len(data))
    if any(by_id[sid].objective or PAIRED in (by_id[sid].table or ())[2:3] for sid, text in tr.items() if text):
        tables[FONT] = bytearray(fit_font(game.modded(FONT)))  # the SPACER without ink
    if binder:
        put_binder(tables, game, binder)
    for rel, texts in subtitles.items():
        tables[rel] = bytearray(subtitle_file(game.modded(rel), texts))
    for name, texts in line_files.items():
        tables[f"{LOGIC}/{name}"] = bytearray(lines_file(game, name, texts))
    for rel, data in tables.items():
        if write_file(mod, game, rel, bytes(data)):
            print(f"{rel}: changed")
    for oid, data in overlays.items():
        if write_overlay(mod, game, oid, bytes(data)):
            print(f"overlay {oid}: changed")
    for name, entries in changed.items():
        pkh = game.modded(f"{SCRIPT}/{name}.pkh")
        stored = read_pack(pkh, game.modded(f"{SCRIPT}/{name}.pkb"))
        new = []
        updated = 0
        for key, data in stored:
            if key in entries and bytes(entries[key]) != game.pack(name, True)[key]:
                data = lz10.compress(bytes(entries[key])) if data[:1] == b"\x10" else bytes(entries[key])
                updated += 1
            new.append((key, data))
        if not updated:
            continue
        h, b = write_pack(pkh, new)
        for ext, data in ((".pkh", h), (".pkb", b)):
            write_file(mod, game, f"{SCRIPT}/{name}{ext}", data)
        print(f"{name}: {updated} entries changed")
    print(f"{mod}: done; raise the version in mod.ini and check with tools/mod.py check")
    return 0


def lines_file(game: Game, name: str, texts: dict[int, bytes]) -> bytes:
    """A file of lines (LINE_FILES) again, with the game's lines (the fan translation's ShopName.dat
    joined two with a bare LF, and its last names went one line down): a translated line, or the
    mod's own where it has as many lines as the game, or the game's."""
    retail = game.retail(f"{LOGIC}/{name}").split(b"\r\n")
    mod = game.modded(f"{LOGIC}/{name}").split(b"\r\n")
    same = len(mod) == len(retail)
    return b"\r\n".join(texts.get(k, mod[k] if same else line) for k, line in enumerate(retail))


def place_map(a: Game, b: Game) -> dict[str, str]:
    """The places of the scripts' strings and of the lines of evet in a's layout that are
    elsewhere in b's (the fan translation made strings of eve longer and moved lines): the
    records of a script are in the same order in both, as are its "@offset,length" pointers."""
    out = {}
    for name in SCRIPTS:
        pa, pb = a.pack(name, True), b.pack(name, True)
        for key, da in pa.items():
            ra, rb = ssd_records(da), ssd_records(pb.get(key, b""))
            if len(ra) == len(rb):
                out |= {f"{name}:{key}:{x + 4}": f"{name}:{key}:{y + 4}" for (x, _), (y, _) in zip(ra, rb) if x != y}
            if name == "eve":
                fa, fb = list(ssd_refs(da)), list(ssd_refs(pb.get(key, b"")))
                if len(fa) == len(fb):
                    out |= {f"evet:{key}:{x + 4}": f"evet:{key}:{y + 4}" for x, y in zip(fa, fb) if x != y}
    return out


def file_of(s: Slot) -> str:
    """The .json file a new line of a group goes to (the PT-BR files are named so)."""
    if s.file.startswith("ov"):
        return "overlays.json"
    group = re.sub(r"^(PracticeGame)\dF$|^(TournamentName)\d\d$", r"\1\2", s.group)
    return f"{group}.json"


def cmd_export(args) -> int:
    """The lines the mod has translated and the translation does not, into its .json files, when
    apply would write them back to the same bytes and check takes them."""
    lang = language.load(args.translations)
    tr = load_translations(args.translations)
    files: dict[str, str] = {}  # place -> file
    for f in lang.texts:
        files.update(dict.fromkeys(json.loads(f.read_text(encoding="utf-8")), f.name))
    game = Game(args.image, args.dir)
    font = game.font()
    by_group: dict[str, str] = {}  # group -> file of the lines it already has
    new: dict[str, dict[str, str]] = collections.defaultdict(dict)
    kept: collections.Counter = collections.Counter()
    examples: dict[str, list[str]] = collections.defaultdict(list)
    all_slots = list(slots(game))
    for s in all_slots:
        if s.id in files:
            by_group.setdefault(s.group, files[s.id])
    for s in all_slots:
        if s.id in tr or not s.current.strip() or japanese_count(s.current) or s.current == s.source:
            continue
        text = as_written(s, s.current)
        why = ("not written back the same" if "<" in text and re.search(r"<[0-9a-f]{2}>", text)
               or written(s, text, font) != s.current else "; ".join(line_problems(s, text, font)))
        if why:
            kept[s.group] += 1
            if len(examples[s.group]) < 2:
                examples[s.group].append(f"{s.id}: {why}: {text[:60]}")
            continue
        new[by_group.get(s.group) or file_of(s)][s.id] = text
    for name, lines in sorted(new.items()):
        print(f"{name}: {len(lines)} lines")
    print(f"{sum(map(len, new.values()))} lines to export; {sum(kept.values())} stay only in the base:")
    for group, n in sorted(kept.items()):
        print(f"  {group}: {n}  ({'; '.join(examples[group])})")
    if not args.write:
        print("nothing written (--write to write them)")
        return 0
    folder = lang.texts[0].parent if lang.texts else lang.folder
    for name, lines in sorted(new.items()):
        f = folder / name
        body = ",\n".join(f" {json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}" for k, v in lines.items())
        if f.exists():
            old = f.read_text(encoding="utf-8").rstrip()
            if not old.endswith("}"):
                sys.exit(f"error: {f} does not end in }}")
            head = old[:-1].rstrip()
            f.write_text(head + (",\n" if head != "{" else "\n") + body + "\n}\n", encoding="utf-8")
        else:
            f.write_text("{\n" + body + "\n}\n", encoding="utf-8")
    print(f"{folder}: written")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0],
                                 formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    sub = ap.add_subparsers(dest="command", required=True)

    p = sub.add_parser("survey", help="how much of the game is still in Japanese, by area")
    p.add_argument("image", type=Path, help="boej.pak or the retail .nds")
    p.add_argument("dir", type=Path, help="the mod folder")
    p.set_defaults(fn=cmd_survey)

    p = sub.add_parser("extract", help="the lines still in Japanese, to translate (writes under build/)")
    p.add_argument("image", type=Path)
    p.add_argument("dir", type=Path)
    p.add_argument("out", type=Path, help="a folder under build/")
    p.add_argument("--only", help="groups, e.g. 3300,3611,mcht,eve, ov057 or ov (all the overlays)")
    p.add_argument("--translations", type=Path, help="leave out the lines this translation already has")
    p.add_argument("--redo", action="store_true", help="also the lines the mod has in another language")
    p.set_defaults(fn=cmd_extract)

    p = sub.add_parser("lookup", help="how terms were translated in the lines already done")
    p.add_argument("out", type=Path, help="the folder of extract")
    p.add_argument("terms", nargs="+")
    p.add_argument("--examples", type=int, default=3)
    p.set_defaults(fn=cmd_lookup)

    p = sub.add_parser("export", help="the lines a mod has translated into the translation's .json files")
    p.add_argument("image", type=Path)
    p.add_argument("dir", type=Path, help="the mod whose lines to take")
    p.add_argument("translations", type=Path, help="the translation folder")
    p.add_argument("--write", action="store_true", help="write them (without it, only count)")
    p.set_defaults(fn=cmd_export)

    for name, fn, text in (("check", cmd_check, "what in a translation does not fit"),
                           ("apply", cmd_apply, "write a translation into the mod, as patches")):
        p = sub.add_parser(name, help=text)
        p.add_argument("image", type=Path)
        p.add_argument("dir", type=Path)
        p.add_argument("translations", type=Path, help="folder of .json files")
        p.set_defaults(fn=fn)

    args = ap.parse_args()
    try:
        return args.fn(args)
    except TextError as e:
        sys.exit(f"error: {e}")


if __name__ == "__main__":
    sys.exit(main())
