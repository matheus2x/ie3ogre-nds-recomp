#!/usr/bin/env python3
"""Text drawn on the game's images, for a translation mod (formats in tools/ntr/image.py).

  python3 tools/image.py export boej.pak languages/pt-BR build/images [--only 'pic2d/menu/MMSlot*'] [--retail]
  python3 tools/image.py check boej.pak languages/pt-BR translations/pt-BR [--png build/images/check]
  python3 tools/image.py apply boej.pak languages/pt-BR translations/pt-BR

export writes each picture of the archives (pic2d .SPF_, pic3d .SPL/.SPD, the hashed .pkb packs,
whose entries are named as tools/ntr/image.py HASHED_NAMES lists them, and the PackNum .pkb packs
of 2D pictures, whose entries are <pack><key>.pac, e.g. mbd_c051.pac) as an indexed PNG,
<archive>/<entry>.png, to look at; it is game data, so only under build/.

A translation keeps its images in images.json: archive -> entry -> list of edits on the
retail picture (pixel coordinates, as export --retail shows it; for a 2D picture,
{"width": cells, "edits": [...]} fixes the width that export guessed):

  "pic3d/option": {"OPDN_B01.PAC_": [
      {"frames": [0, 1], "erase": [19, 2, 140, 20], "from": 162},
      {"frames": [0, 1], "text": "Vídeos", "box": [19, 5, 138, 14], "colour": 15, "shadow": 7}]}

erase takes out the old text: each pixel of an "ink" colour in the rectangle takes the colour
of the nearest pixel of the row that is not ink; without "ink", the whole row takes the colour
of its pixel in column "from" (by default the one left of the rectangle), or with "fill" every
pixel takes that colour (0, see-through, for text that reaches both sides of the picture). With "under"
("archive:entry", a retail picture with the same background and the text elsewhere), an ink
pixel takes that picture's pixel when it is not ink. "under": "base" is for a picture the base
redrew with its own text over the same background (same size and palette, as for keep): only
the old letters go, the ink pixels whose colour is not the base's there and those joined to
them by ink, two steps at most (the ink the two share elsewhere, like an icon, stays); each takes
the base's pixel when that one is not ink (as the colour the picture has where the two agree, if
the base's colours are a little off), else the nearest pixel of its row that is not ink (or,
past 12 pixels, of its column). "under": "retail" is the same the other way round, after a keep
of the whole picture, for a base that painted the background clean where the retail letters
were: the base's letters, in the "ink" colours, go (joined by six steps at most, as the two
texts may cross in the same colours), each pixel taking the retail picture's unless that one is
in "old", the colours of the retail letters. With "rows": [top, bottom] (a band of
clean rows of the picture, for a background that changes along the row, like upright stripes),
every pixel of the rectangle (only the ink ones, with "ink") takes the pixel of its column in
that band, the band's rows taken in turn from the top of the rectangle. text is drawn with
a font of the mod (FONT12 by default; "font": "FONT8"), centred in box ("align": "left" or "right"), one
letter after the other with "gap" pixels between them (1), rows ("\\n") "line" pixels apart
(the font's height), with a shadow to the right and below ("shadow", a colour) or a line
all around ("outline"); "scale": 2 draws each pixel of the font as 2x2 ([1, 2] as 1x2, for
tall narrow letters; gap, line and the
shadow or outline stay in picture pixels), and "colour" may be a list, one colour per row of
the font's cell from the top (the last one goes on below), for letters shaded top to bottom;
"bold": 1 inks each letter once more one pixel to the right (with "gap": 0 the row keeps its
width); "italic": n leans the letters, one pixel to the right for every n rows up from the
bottom of the cell; "outline" may be a list of colours, one ring each from the inside out. The box
centres the font's cells of 12 rows (the capitals fill rows 3-9). Colours are palette
indices, as export shows them (for a 4 bpp 2D picture, within the 16 colours of the cell).
draw puts a small PNG of the translation folder (its path from there) over the picture, its
top left corner "at" [x, y]: each pixel takes the nearest colour of the palette, and the
see-through ones keep the picture (for letters drawn by hand, without copying the game's
art into the folder; keep these PNGs out of the pictures folder, which replaces whole ones).
keep puts back the rectangle [x, y, w, h] as the mod the edits are written over has it (the
base, e.g. a picture the base changed in more places than the text, so that the rest of it does
not go back to the retail one); the base's picture must have the same size and palette.
"frames" repeats an edit on frames of a 3D picture, with x, y, "from" counted from each
frame's corner. check lists what does not fit (--png writes the edited pictures to look
at). apply puts the edited pictures in place of the mod's (the rest of each archive stays
as the mod has it) and writes the archives as patches over the retail files; since the
edits start from the retail pictures, apply can run again.
"""

import argparse
import fnmatch
import json
import struct
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import language  # noqa: E402
import text as texttool  # noqa: E402
from ntr import lz10  # noqa: E402
from ntr.image import (Glyphs, ImageError, Picture, colours, is_hashed, read_hashed, read_spf, read_spl,  # noqa: E402
                       sections, write_hashed, write_spf, write_spl)
from ntr.png import PngError, read_png  # noqa: E402
from ntr.text import codes, encode, fit_font, read_pack, write_pack  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DATA = "data_iz"
# Cells per row of the pictures of a PackNum pack (all of one size; the map does not say it).
PACK_CELLS = {"pic2d/cmd/mbd_c.pkb": 14, "pic2d/cmd/tcd_c.pkb": 17,
              # team names (the key is the team's number, as in BinderData_O and PracticeGame) and the
              # fields (wgd_s, the key is the field's number)
              "pic2d/team/po_n.pkb": 12, "pic2d/team/po_s.pkb": 32, "pic2d/team/po_t.pkb": 32,
              "pic2d/team/gmdn_s.pkb": 14, "pic2d/team/mgu_td.pkb": 15, "pic2d/field/wgd_s.pkb": 26}
SHADOW = ((1, 0), (0, 1), (1, 1))
OUTLINE = tuple((dx, dy) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dx or dy)


def archives(game: texttool.Game) -> list[str]:
    """pic2d .SPF_, pic3d archives (without .SPL/.SPD), pic3d .pkb packs with a hashed index, the
    PackNum .pkb packs of 2D pictures (PACK_CELLS) and lone .pac_ pictures, as paths under data_iz."""
    out = []
    for rel, _ in game.rom.files():
        rel = rel.lstrip("/")
        if not rel.startswith(DATA + "/pic"):
            continue
        rel = rel[len(DATA) + 1:]
        if rel.endswith(".SPF_") or rel.lower().endswith(".pac_"):
            out.append(rel)
        elif rel.endswith(".SPD"):
            out.append(rel[:-4])
        elif rel.startswith("pic3d/") and rel.endswith(".pkb") and is_hashed(game.retail(f"{DATA}/{rel[:-4]}.pkh")):
            out.append(rel)
        elif rel in PACK_CELLS:
            out.append(rel)
    return sorted(out)


def alone(arc: str) -> bool:
    """Whether the game loads the archive's pictures one at a time, each over the one before
    (Picture.encode, same_size)."""
    return arc in PACK_CELLS or arc.lower().endswith(".pac_")


def tiles(kind: str, entries: dict[str, bytes]) -> int:
    """How many 8x8 tiles the 2D pictures of an archive take in video memory."""
    if kind != "2d":
        return 0
    return sum(len(sections(d)[2]) // (64 if len(sections(d)[0]) > 256 else 32)
               for name, d in entries.items() if ".PAC" in name.upper())


def too_many(game: texttool.Game, arc: str, done: dict[str, Picture]) -> list[str]:
    """The game lays the pictures of a screen in video memory one after the other, so each tile
    more pushes the next ones, and the last ones end up over something else (or past the end).
    The archive may take the tiles it has in the game or in the mod's base, not more."""
    kind, stored = load(game.retail, arc)
    if kind != "2d" or arc in PACK_CELLS:
        return []
    based = dict(load(game.modded, arc)[1])
    limit = max(tiles(kind, dict(stored)), tiles(kind, based))
    now = tiles(kind, based | {name: pic.encode() for name, pic in done.items()})
    return [f"{arc}: {now} tiles, {now - limit} more than fit"] if now > limit else []


def load(get, arc: str) -> tuple[str, list[tuple[str, bytes]]]:
    """(kind, [(entry, PAC bytes, decompressed)]) of an archive, read with get (retail or modded)."""
    if arc.lower().endswith(".pac_"):  # one picture, its file name as the entry
        d = get(f"{DATA}/{arc}")
        return arc[3:5], [(arc.rsplit("/", 1)[-1], lz10.try_decompress(d) or d)]
    if arc.endswith(".SPF_"):
        return "2d", read_spf(get(f"{DATA}/{arc}"))
    if arc in PACK_CELLS:
        stem = arc.rsplit("/", 1)[-1][:-4]
        return "2d", [(f"{stem}{key:03d}.pac", lz10.try_decompress(d) or d if d[:1] == b"\x10" else d)
                      for key, d in read_pack(get(f"{DATA}/{arc[:-4]}.pkh"), get(f"{DATA}/{arc}"))]
    if arc.endswith(".pkb"):
        entries = read_hashed(get(f"{DATA}/{arc[:-4]}.pkh"), get(f"{DATA}/{arc}"))
        return "3d", [(n, lz10.decompress(d) if d[:1] == b"\x10" else d) for n, d in entries]
    entries = read_spl(get(f"{DATA}/{arc}.SPL"), get(f"{DATA}/{arc}.SPD"))
    return "3d", [(n, lz10.decompress(d) if d[:1] == b"\x10" else d) for n, d in entries]


def save(get, arc: str, new: dict[str, bytes]) -> dict[str, bytes]:
    """The files of an archive with some entries replaced: {path under data_iz: bytes}."""
    if arc.lower().endswith(".pac_"):
        return {f"{DATA}/{arc}": lz10.compress(new[arc.rsplit("/", 1)[-1]])}
    if arc.endswith(".SPF_"):
        return {f"{DATA}/{arc}": write_spf(get(f"{DATA}/{arc}"), new)}
    if arc in PACK_CELLS:
        # an entry keeps at least its old size (the packs have pictures of one size, padded alike)
        pkh, pkb = get(f"{DATA}/{arc[:-4]}.pkh"), get(f"{DATA}/{arc}")
        stem = arc.rsplit("/", 1)[-1][:-4]
        entries = []
        for key, d in read_pack(pkh, pkb):
            n = new.get(f"{stem}{key:03d}.pac")
            if n is not None:
                n = lz10.compress(n) if d[:1] == b"\x10" else n
                d = n + bytes(max(0, len(d) - len(n)))
            entries.append((key, d))
        pkh, pkb = write_pack(pkh, entries)
        return {f"{DATA}/{arc[:-4]}.pkh": pkh, f"{DATA}/{arc}": pkb}
    if arc.endswith(".pkb"):
        pkh, pkb = get(f"{DATA}/{arc[:-4]}.pkh"), get(f"{DATA}/{arc}")
        stored = dict(read_hashed(pkh, pkb))
        packed = {n: lz10.compress(d) if stored[n][:1] == b"\x10" else d for n, d in new.items()}
        pkh, pkb = write_hashed(pkh, pkb, packed)
        return {f"{DATA}/{arc[:-4]}.pkh": pkh, f"{DATA}/{arc}": pkb}
    stored = dict(read_spl(get(f"{DATA}/{arc}.SPL"), get(f"{DATA}/{arc}.SPD")))
    packed = {n: lz10.compress(d) if stored[n][:1] == b"\x10" else d for n, d in new.items()}
    spl, spd = write_spl(get(f"{DATA}/{arc}.SPL"), get(f"{DATA}/{arc}.SPD"), packed)
    return {f"{DATA}/{arc}.SPL": spl, f"{DATA}/{arc}.SPD": spd}


def cmd_export(args) -> int:
    game = texttool.Game(args.image, args.dir)
    get = game.retail if args.retail else game.modded
    texttool.under_build(args.out)
    count = 0
    for arc in archives(game):
        if args.only and not fnmatch.fnmatch(arc, args.only):
            continue
        kind, entries = load(get, arc)
        for name, d in entries:
            if ".PAC" not in name.upper():
                continue
            try:
                pic = Picture(d, kind, PACK_CELLS.get(arc))
            except (ImageError, ValueError, IndexError, struct.error) as e:
                print(f"{arc}:{name}: skipped ({e})")
                continue
            out = args.out / arc / f"{name}.png"
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_bytes(pic.png(args.scale))
            size = f"{pic.cols} cells" if kind == "2d" else f"frames {pic.frames}"
            print(f"{arc}:{name}: {pic.w}x{pic.h}, {size}")
            count += 1
    print(f"{count} pictures in {args.out}")
    return 0


class Painter:
    def __init__(self, game: texttool.Game, folder: Path | None = None):
        self.game, self.folder = game, folder
        self.base: Picture | None = None  # the picture as the mod has it, for keep
        self.retail: Picture | None = None  # the picture as the game has it, for "under": "retail"
        self.drawn: dict[str, tuple[int, int, list]] = {}
        self.fonts: dict[str, Glyphs] = {}
        self.others: dict[str, Picture] = {}

    def other(self, ref: str) -> Picture:
        """A retail picture named "archive:entry" (the clean pixels for an erase)."""
        if ref not in self.others:
            arc, name = ref.rsplit(":", 1)
            kind, entries = load(self.game.retail, arc)
            self.others[ref] = Picture(dict(entries)[name], kind, PACK_CELLS.get(arc))
        return self.others[ref]

    def glyphs(self, name: str) -> Glyphs:
        if name not in self.fonts:
            self.fonts[name] = Glyphs(fit_font(self.game.modded(f"{DATA}/font/{name}.NFTR")))
        return self.fonts[name]

    def stamp(self, name: str) -> tuple[int, int, list]:
        """(width, height, RGBA rows) of a draw edit's PNG."""
        if name not in self.drawn:
            self.drawn[name] = read_png((self.folder / name).read_bytes())
        return self.drawn[name]

    def layout(self, e: dict) -> list[tuple[int, int, int]]:
        """(x, y, code) of each letter of a text edit."""
        g = self.glyphs(e.get("font", "FONT12"))
        k, ky = scales(e)
        gap, line = e.get("gap", 1), e.get("line", g.cell_h * ky)
        bx, by, bw, bh = e["box"]
        rows = e["text"].split("\n")
        y = by + (bh - line * len(rows)) // 2
        out = []
        for row in rows:
            cs = list(codes(encode(row)))
            width = sum((g.font.advance(c) - 1) * k + gap + e.get("bold", 0) for c in cs) - gap
            x = {"left": bx, "right": bx + bw - width}.get(e.get("align"), bx + (bw - width) // 2)
            for c in cs:
                out.append((x, y, c))
                x += (g.font.advance(c) - 1) * k + gap + e.get("bold", 0)
            y += line
        return out

    def ink(self, e: dict) -> list[tuple[int, int, int]]:
        """(x, y, row of the font's cell) of each pixel of a text edit's letters."""
        g = self.glyphs(e.get("font", "FONT12"))
        (k, ky), italic = scales(e), e.get("italic")
        out = []
        for x, y, c in self.layout(e):
            left = g.left.get(g.font.glyph[c], 0)
            for r, row in enumerate(g.bitmap(c)):
                for col, v in enumerate(row):
                    if v:
                        out += [(x + (left + col) * k + i + ((g.cell_h * ky - 1 - r * ky - j) // italic if italic else 0),
                                 y + r * ky + j, r)
                                for j in range(ky) for i in range(k + e.get("bold", 0))]
        return out

    def problems(self, pic: Picture, e: dict) -> list[str]:
        out = []
        if "text" in e:
            if "colour" not in e:
                return out + [f"{e['text']!r} has no colour"]
            g = self.glyphs(e.get("font", "FONT12"))
            bx, by, bw, bh = e["box"]
            missing = [c for _, _, c in self.layout(e) if c not in g.font.glyph]
            if missing:
                return out + [f"no letter {c:#x} in {e.get('font', 'FONT12')}" for c in missing]
            for px, py, _ in self.ink(e):
                if not (bx <= px < bx + bw and by <= py < by + bh):
                    return out + [f"{e['text']!r} does not fit in {e['box']}"]
        if "draw" in e:
            try:
                w, h, _ = self.stamp(e["draw"])
            except (OSError, PngError) as err:
                return out + [f"draw {e['draw']}: {err}"]
            x, y = e["at"]
            if x < 0 or y < 0 or x + w > pic.w or y + h > pic.h:
                out.append(f"draw {e['draw']} ({w}x{h} at {x}, {y}) outside the {pic.w}x{pic.h} picture")
        for key in ("erase", "box", "keep"):
            if key in e:
                x, y, w, h = e[key]
                if x < 0 or y < 0 or x + w > pic.w or y + h > pic.h:
                    out.append(f"{key} {e[key]} outside the {pic.w}x{pic.h} picture")
        if "keep" in e or e.get("under") == "base":
            b = self.base
            if b is None or (b.w, b.h, b.bpp, b.pal) != (pic.w, pic.h, pic.bpp, pic.pal):
                out.append(f"{'keep' if 'keep' in e else 'under'}: the mod's picture has another size or palette")
        if e.get("under") == "retail" and not ("ink" in e and "old" in e):
            out.append('under: "retail" needs "ink" and "old"')
        if "rows" in e and not 0 <= e["rows"][0] <= e["rows"][1] < pic.h:
            out.append(f"rows {e['rows']} outside the {pic.w}x{pic.h} picture")
        return out

    def erase_letters(self, pic: Picture, e: dict):
        """erase with "under": "base": the old letters, the ink pixels unlike the base's and those
        joined to them by ink (two steps at most, so a line of ink colour is not followed), take
        the base's pixel or the nearest one, along the row or the column, that is not ink.
        With "under": "retail", the retail picture stands for the base and "old" for its ink."""
        x0, y0, w, h = e["erase"]
        ink, rows, base = set(e["ink"]), pic.rows, (self.retail if e["under"] == "retail" else self.base).rows
        old_ink = set(e.get("old", e["ink"]))
        rgb = colours(pic.pal)
        is_ink = (lambda c: c % 16 in ink) if pic.bpp == 4 else (lambda c: c in ink)
        is_old = (lambda c: c % 16 in old_ink) if pic.bpp == 4 else (lambda c: c in old_ink)
        far = lambda a, b: sum(abs(i - j) for i, j in zip(rgb[a], rgb[b])) > 24
        box = {(x, y) for y in range(y0, y0 + h) for x in range(x0, x0 + w) if is_ink(rows[y][x])}
        todo = [p for p in box if far(rows[p[1]][p[0]], base[p[1]][p[0]])]
        old = set(todo)
        for _ in range(6 if e["under"] == "retail" else 2):  # the two texts may cross, in the same colours
            step = []
            for x, y in todo:
                for dx in (-1, 0, 1):
                    for dy in (-1, 0, 1):
                        q = (x + dx, y + dy)
                        if q in box and q not in old:
                            old.add(q)
                            step.append(q)
            todo = step
        # the base may have its colours a little off (requantised): each base colour stands for
        # the picture's colour most often found where the two agree
        # there, row by row (a gradient changes colour down the rectangle)
        seen: dict[tuple[int, int], Counter] = {}
        for y in range(y0, y0 + h):
            for x in range(x0, x0 + w):
                a, b = rows[y][x], base[y][x]
                if not far(a, b) and not is_ink(a):
                    seen.setdefault((y, b), Counter())[a] += 1
        same = {k: c.most_common(1)[0][0] for k, c in seen.items()}
        before = [r[:] for r in rows]
        ok = lambda x, y: 0 <= x < pic.w and 0 <= y < pic.h and (x, y) not in old and not is_ink(before[y][x])
        for x, y in old:
            if not is_old(base[y][x]):
                rows[y][x] = same.get((y, base[y][x]), base[y][x])
                continue
            # along the row first (backgrounds are mostly bands across), then the column too
            ways = [((x - d, y), (x + d, y)) for d in range(1, 13)]
            ways += [((x - d, y), (x + d, y), (x, y - d), (x, y + d)) for d in range(1, max(pic.w, pic.h))]
            for way in ways:
                near = [(a, b) for a, b in way if ok(a, b)]
                if near:
                    rows[y][x] = before[near[0][1]][near[0][0]]
                    break

    def paint(self, pic: Picture, e: dict):
        rows = pic.rows
        if "erase" in e:
            x0, y0, w, h = e["erase"]
            ink = set(e.get("ink", ()))
            for y in range(y0, y0 + h):
                row = rows[y]
                if "rows" in e:
                    top, bottom = e["rows"]
                    band = rows[top + (y - y0) % (bottom - top + 1)]
                    for x in range(x0, x0 + w):
                        if not ink or (row[x] % 16 in ink if pic.bpp == 4 else row[x] in ink):
                            row[x] = band[x]
                    continue
                if "fill" in e:
                    row[x0:x0 + w] = [pic.bank(x, y) + e["fill"] for x in range(x0, x0 + w)]
                    continue
                if not ink:
                    row[x0:x0 + w] = [row[e.get("from", x0 - 1)]] * w
                    continue
                if e.get("under") in ("base", "retail"):
                    break
                old = row[:]
                under = self.other(e["under"]).rows[y] if "under" in e else None
                for x in range(x0, x0 + w):
                    if old[x] % 16 in ink if pic.bpp == 4 else old[x] in ink:
                        if under and (under[x] % 16 not in ink if pic.bpp == 4 else under[x] not in ink):
                            row[x] = under[x]
                            continue
                        for d in range(1, pic.w):
                            near = [k for k in (x - d, x + d) if 0 <= k < pic.w and
                                    (old[k] % 16 not in ink if pic.bpp == 4 else old[k] not in ink)]
                            if near:
                                row[x] = old[near[0]]
                                break
        if "erase" in e and e.get("under") in ("base", "retail") and "ink" in e and "rows" not in e and "fill" not in e:
            self.erase_letters(pic, e)
        if "keep" in e:
            x0, y0, w, h = e["keep"]
            for y in range(y0, y0 + h):
                rows[y][x0:x0 + w] = self.base.rows[y][x0:x0 + w]
        if "draw" in e:
            _, _, px = self.stamp(e["draw"])
            x0, y0 = e["at"]
            for dy, row in enumerate(px):
                for dx, (r, g, b, a) in enumerate(row):
                    if a >= 128:
                        rows[y0 + dy][x0 + dx] = pic.nearest(x0 + dx, y0 + dy, (r, g, b))
        if "text" in e:
            colour = e["colour"] if isinstance(e["colour"], list) else [e["colour"]]
            ink = [(x, y, colour[min(r, len(colour) - 1)]) for x, y, r in self.ink(e)]
            shadow = []
            if "shadow" in e:
                shadow = [(x + dx, y + dy, e["shadow"]) for x, y, _ in ink for dx, dy in SHADOW]
            if "outline" in e:
                rings = e["outline"] if isinstance(e["outline"], list) else [e["outline"]]
                inside = {(x, y) for x, y, _ in ink}
                for ring in rings:  # each ring one pixel around the letters and the rings inside it
                    around = {(x + dx, y + dy) for x, y in inside for dx, dy in OUTLINE} - inside
                    shadow = [(x, y, ring) for x, y in around] + shadow
                    inside |= around
            for x, y, colour in shadow + ink:
                if 0 <= x < pic.w and 0 <= y < pic.h:
                    rows[y][x] = pic.bank(x, y) + colour


def scales(e: dict) -> tuple[int, int]:
    """(across, down) of a text edit's "scale": one number for both, or [across, down]."""
    k = e.get("scale", 1)
    return (k[0], k[1]) if isinstance(k, list) else (k, k)


def edits_of(folder: Path) -> dict:
    """The images.json of a translation folder (its language.json may name another file), with
    the language's letters active."""
    lang = language.load(folder).activate()
    if lang.images is None:
        return {}
    try:
        return json.loads(lang.images.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        sys.exit(f"error: {lang.images}: not valid JSON ({e})")


def placed(pic: Picture, e: dict) -> list[dict]:
    """An edit in picture coordinates, once per frame it names."""
    if "frames" not in e:
        return [e]
    out = []
    for f in e["frames"]:
        if not 0 <= f < len(pic.frames):
            raise ImageError(f"no frame {f} (the picture has {len(pic.frames)})")
        fx, fy, fw, fh = pic.frames[f]
        one = {k: v for k, v in e.items() if k != "frames"}
        if "at" in e:
            one["at"] = [e["at"][0] + fx, e["at"][1] + fy]
        for key in ("erase", "box", "keep"):
            if key in e:
                x, y, w, h = e[key]
                if x + w > fw or y + h > fh:
                    raise ImageError(f"{key} {e[key]} outside frame {f} ({fw}x{fh})")
                one[key] = [x + fx, y + fy, w, h]
        if "from" in e:
            one["from"] = e["from"] + fx
        if "rows" in e:
            one["rows"] = [r + fy for r in e["rows"]]
        out.append(one)
    return out


def pictures(game: texttool.Game, folder: Path):
    """(archive, {entry: edited Picture}, problems): the retail picture, drawn anew from a PNG
    of the language's pictures folder if it has one, then the edits of images.json."""
    painter = Painter(game, folder)
    edits = edits_of(folder)
    pngs = language.load(folder).pictures
    for arc, _ in pngs:
        edits.setdefault(arc, {})
    for (arc, name), _ in pngs.items():
        edits[arc].setdefault(name, [])
    for arc, entries in edits.items():
        try:
            kind, stored = load(game.retail, arc)
        except (SystemExit, ImageError) as e:
            yield arc, {}, [f"{arc}: not an archive of pictures ({e})"]
            continue
        stored = dict(stored)
        based = None  # the mod's entries, read when an edit keeps some of them
        done, bad = {}, []
        for name, spec in entries.items():
            if name not in stored:
                bad.append(f"{arc}: no entry {name}")
                continue
            width = spec.get("width") if isinstance(spec, dict) else PACK_CELLS.get(arc)
            pic = Picture(stored[name], kind, width)
            painter.base, painter.retail = None, Picture(stored[name], kind, width)
            if any("keep" in e or e.get("under") == "base" for e in (spec["edits"] if isinstance(spec, dict) else spec)):
                if based is None:
                    based = dict(load(game.modded, arc)[1])
                painter.base = Picture(based[name], kind, width) if name in based else None
            if (arc, name) in pngs:
                try:
                    near = pic.draw_png(pngs[arc, name].read_bytes())
                except (ImageError, PngError) as e:
                    bad.append(f"{arc}:{name}: {e}")
                    continue
                if near:
                    print(f"{arc}:{name}: {near} pixels of colours not in its palette took the nearest")
            for edit in spec["edits"] if isinstance(spec, dict) else spec:
                try:
                    edits = placed(pic, edit)
                except ImageError as err:
                    bad.append(f"{arc}:{name}: {err}")
                    continue
                for e in edits:
                    bad += [f"{arc}:{name}: {p}" for p in painter.problems(pic, e)]
                    if not bad:
                        painter.paint(pic, e)
            done[name] = pic
        yield arc, done, bad or too_many(game, arc, done)


def cmd_check(args) -> int:
    return 1 if check(args.image, args.dir, args.translations, args.png, args.scale) else 0


def check(image: Path, mod: Path, folder: Path, png: Path | None = None, scale: int = 1) -> int:
    """How many problems the edited images of a translation have (png: write them there)."""
    game = texttool.Game(image, mod)
    total = count = 0
    if png:
        texttool.under_build(png)
    for arc, done, bad in pictures(game, folder):
        for p in bad:
            print(p)
        for name, pic in done.items() if png else ():
            out = png / arc / f"{name}.png"
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_bytes(pic.png(scale))
        total += len(bad)
        count += len(done)
    print(f"{count} pictures, {total} problems")
    return total


def cmd_apply(args) -> int:
    return apply(args.image, args.dir, args.translations)


def apply(image: Path, mod: Path, folder: Path) -> int:
    """Write the edited images of a translation into the mod as patches; 1 if some have problems."""
    game = texttool.Game(image, mod)
    failed = False
    for arc, done, bad in pictures(game, folder):
        if bad:
            for p in bad:
                print(p)
            failed = True
            continue
        new = {name: pic.encode(alone(arc)) for name, pic in done.items()}
        for rel, data in save(game.modded, arc, new).items():
            if texttool.write_file(mod, game, rel, data):
                print(f"{rel}: changed")
    if failed:
        print("some archives were not written: fix the problems first")
        return 1
    print(f"{mod}: done; raise the version in mod.ini and check with tools/mod.py check")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0],
                                 formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    sub = ap.add_subparsers(dest="command", required=True)
    p = sub.add_parser("export", help="the pictures as PNG, to look at (writes under build/)")
    p.add_argument("image", type=Path, help="boej.pak or the retail .nds")
    p.add_argument("dir", type=Path, help="the mod folder")
    p.add_argument("out", type=Path, help="a folder under build/")
    p.add_argument("--only", help="archives, e.g. 'pic2d/menu/MMSlot*' or 'pic3d/menu_MovieView'")
    p.add_argument("--retail", action="store_true", help="the retail pictures, not the mod's")
    p.add_argument("--scale", type=int, default=1)
    p.set_defaults(fn=cmd_export)
    for name, fn, text in (("check", cmd_check, "what in the translated images does not fit"),
                           ("apply", cmd_apply, "write the translated images into the mod, as patches")):
        p = sub.add_parser(name, help=text)
        p.add_argument("image", type=Path)
        p.add_argument("dir", type=Path)
        p.add_argument("translations", type=Path)
        if name == "check":
            p.add_argument("--png", type=Path, help="write the edited pictures here (under build/)")
            p.add_argument("--scale", type=int, default=1)
        p.set_defaults(fn=fn)
    args = ap.parse_args()
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
