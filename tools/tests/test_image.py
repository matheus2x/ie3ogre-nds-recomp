"""Tests for tools/ntr/image.py and the edits of tools/image.py, with synthetic data only."""

import struct
import unittest
import zlib
from types import SimpleNamespace

import image as imagetool
from ntr import lz10
from ntr.image import (ImageError, Picture, colours, guess_width, is_hashed, read_hashed, read_spf, read_spl, sections,
                       write_hashed, write_spf, write_spl)
from ntr.png import read_png
from ntr.text import read_pack, write_pack


def pac(parts: list[bytes]) -> bytes:
    """A PAC as the game writes it: count, (offset, size) per section, end - 0x20; 0x20-aligned."""
    head = struct.pack("<I", len(parts))
    body = b""
    for p in parts:
        head += struct.pack("<II", 0x20 + len(body), len(p))
        body += p + bytes(-len(p) % 0x20)
    end = 0x20 + len(body) - (-len(parts[-1]) % 0x20)
    return head + struct.pack("<I", end - 0x20) + bytes(0x20 - len(head) - 4) + body


def sfp(entries: list[tuple[str, bytes]]) -> tuple[bytes, bytes]:
    """An index and its data block (the .SPL/.SPD pair)."""
    names = b"".join(n.encode() + b"\0" for n, _ in entries)
    first = 0x20 + 16 * len(entries)
    index = bytearray(b"SFP\0" + struct.pack("<III", 0, 5, 0x20) + bytes(16))
    blob = bytearray(b"SFP\0" + struct.pack("<III", 0, 5, 0x20) + bytes(0x400 - 16))
    at = first
    for name, d in entries:
        index += struct.pack("<IIII", at, len(d), len(blob) // 0x20, 0)
        at += len(name) + 1
        blob += d + bytes(-len(d) % 0x20)
    index += names
    struct.pack_into("<I", index, 0x10, len(index))
    struct.pack_into("<I", blob, 0x10, len(blob))
    return bytes(index), bytes(blob)


def texture(w: int, h: int, frames: list[tuple[int, int, int, int]]) -> bytes:
    px = bytes((x + y) % 16 | ((x + 1 + y) % 16) << 4 for y in range(h) for x in range(0, w, 2))
    params = struct.pack("<HBBI", len(frames), w.bit_length() - 4, h.bit_length() - 4, 3)
    params += b"".join(struct.pack("<4H", *f) for f in frames)
    return pac([px, struct.pack("<16H", *range(16)), params])


def tiled(cols: int, rows: int) -> bytes:
    """A 4 bpp 2D picture: a gradient tile, its mirror image and a plain one, in palette bank 1."""
    grad = bytes(x // 2 | (x // 2) << 4 for x in range(32))
    plain = bytes([0x33] * 32)
    cells = [(0 | 1 << 12) if (c + r) % 3 == 0 else (0 | 1 << 10 | 1 << 12) if (c + r) % 3 == 1 else (1 | 1 << 12)
             for r in range(rows) for c in range(cols)]
    return pac([struct.pack("<32H", *range(32)), struct.pack(f"<{len(cells)}H", *cells), grad + plain])


def rgba_png(rows) -> bytes:
    """What an image editor saves: RGBA, no palette."""
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
    raw = b"".join(b"\0" + bytes(v for px in r for v in px) for r in rows)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", len(rows[0]), len(rows), 8, 6, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))


class DrawPngTest(unittest.TestCase):
    def test_texture(self):
        p = Picture(texture(16, 8, [(0, 0, 16, 8)]), "3d")
        before = [r[:] for r in p.rows]
        self.assertEqual(p.draw_png(p.png()), 0)  # export's own PNG: nothing changes
        self.assertEqual(p.rows, before)
        _, _, rows = read_png(p.png())
        pal = colours(p.pal)
        rows[2][3] = (*pal[5], 255)          # a colour of the palette
        rows[4][4] = (pal[7][0] + 2, 0, 0, 255)  # one that is not: the nearest
        rows[5][5] = (0, 0, 0, 0)            # see-through
        self.assertEqual(p.draw_png(rgba_png(rows)), 1)
        self.assertEqual((p.rows[2][3], p.rows[4][4], p.rows[5][5]), (5, 7, 0))
        q = Picture(p.encode(), "3d")
        self.assertEqual(q.rows, p.rows)
        with self.assertRaises(ImageError):
            p.draw_png(rgba_png([[(0, 0, 0, 255)] * 4] * 4))  # not the picture's size

    def test_tiles_keep_their_bank(self):
        p = Picture(tiled(4, 2), "2d", 4)
        _, _, rows = read_png(p.png())
        pal = colours(p.pal)
        rows[1][1] = (*pal[20], 255)  # bank 1 (16-31): index 20
        rows[1][2] = (*pal[3], 255)   # bank 0's colour: the nearest of bank 1, but its see-through 16
        p.draw_png(rgba_png(rows))
        self.assertEqual((p.rows[1][1], p.rows[1][2]), (20, 17))
        self.assertEqual(Picture(p.encode(), "2d", 4).rows, p.rows)


class PacTest(unittest.TestCase):
    def test_texture_round_trip(self):
        d = texture(16, 8, [(0, 0, 16, 4), (0, 4, 16, 4)])
        p = Picture(d, "3d")
        self.assertEqual((p.w, p.h, p.frames), (16, 8, [(0, 0, 16, 4), (0, 4, 16, 4)]))
        self.assertEqual(p.rows[1][:3], [1, 2, 3])
        self.assertEqual(p.encode(), d)
        p.rows[0][0] = 9
        self.assertEqual(Picture(p.encode(), "3d").rows[0][0], 9)

    def test_tiles_round_trip_and_width(self):
        d = tiled(6, 2)
        p = Picture(d, "2d", 6)
        self.assertEqual(p.rows[0][:8], [16] * 4 + [17] * 4)
        self.assertEqual(p.rows[0][8:16], [17] * 4 + [16] * 4)  # the same tile, flipped
        self.assertEqual(Picture(p.encode(), "2d", 6).rows, p.rows)
        self.assertEqual(len(sections(p.encode())[2]), 64)  # the flipped cells reuse the tile

    def test_same_size(self):
        # one tile in the picture, three in the file: the blank ones go in before the last, which
        # the map names, so the game counts the same tiles
        d = pac([bytes(32), struct.pack("<4H", 0, 1, 2 | 1 << 10, 0), bytes([0x11] * 32 + [0x22] * 32 + [0x33] * 32)])
        p = Picture(d, "2d", 4)
        p.rows = [[1] * 24 + [2] * 8 for _ in range(8)]
        self.assertEqual(len(sections(p.encode())[2]), 64)
        q = p.encode(same_size=True)
        self.assertEqual(len(sections(q)[2]), 96)
        self.assertEqual(max(e & 0x3FF for e in struct.unpack("<4H", sections(q)[1])), 2)
        self.assertEqual(Picture(q, "2d", 4).rows, p.rows)
        p.rows = [[(x // 8 * 3 + y) % 15 + 1 for x in range(32)] for y in range(8)]  # more tiles than before: all stay
        self.assertEqual(Picture(p.encode(same_size=True), "2d", 4).rows, p.rows)

    def test_too_many_tiles(self):
        few, many = tiled(6, 2), Picture(tiled(6, 2), "2d", 6)
        game = SimpleNamespace(retail=lambda _: few, modded=lambda _: few)
        self.assertEqual(imagetool.too_many(game, "pic2d/x.pac_", {"x.pac_": many}), [])
        many.rows[0][0] = 16 + 7
        self.assertEqual(imagetool.too_many(game, "pic2d/x.pac_", {"x.pac_": many}),
                         ["pic2d/x.pac_: 3 tiles, 1 more than fit"])
        based = many.encode()  # the mod's base already has them: it fits
        game.modded = lambda _: based
        self.assertEqual(imagetool.too_many(game, "pic2d/x.pac_", {"x.pac_": many}), [])

    def test_guess_width(self):
        # two plain tiles: 4 cells per row draw A A B B, any other width breaks the halves
        cells = [0, 0, 1, 1] * 2
        d = pac([bytes(32), struct.pack("<8H", *cells), bytes([0x11] * 32) + bytes([0x22] * 32)])
        self.assertEqual(guess_width(Picture(d, "2d", 4)), 4)

    def test_new_tile_keeps_bank(self):
        p = Picture(tiled(6, 2), "2d", 6)
        p.rows[0][0] = 16 + 7
        q = Picture(p.encode(), "2d", 6)
        self.assertEqual(q.rows, p.rows)
        self.assertEqual(len(sections(p.encode())[2]), 96)


class SfpTest(unittest.TestCase):
    def test_replace_entry_moves_the_rest(self):
        a, b = texture(16, 8, [(0, 0, 16, 8)]), texture(16, 16, [(0, 0, 16, 16)])
        spl, spd = sfp([("A.PAC_", lz10.compress(a)), ("B.PAC_", b)])
        self.assertEqual([n for n, _ in read_spl(spl, spd)], ["A.PAC_", "B.PAC_"])
        bigger = lz10.compress(texture(32, 32, [(0, 0, 32, 32)]))
        spl2, spd2 = write_spl(spl, spd, {"A.PAC_": bigger})
        self.assertEqual(dict(read_spl(spl2, spd2)), {"A.PAC_": bigger, "B.PAC_": b})
        self.assertEqual(struct.unpack_from("<I", spd2, 0x10)[0], len(spd2))
        self.assertEqual(write_spl(spl, spd, {}), (spl, spd))

    def test_spf_index_and_data_in_one(self):
        spl, spd = sfp([("X.PAC", tiled(6, 2))])
        index = bytearray(spl + bytes(-len(spl) % 0x20))
        struct.pack_into("<I", index, 0x10, len(index))
        spf = lz10.compress(bytes(index) + spd)
        self.assertEqual(read_spf(spf), [("X.PAC", tiled(6, 2))])
        new = write_spf(spf, {"X.PAC": tiled(3, 4)})
        self.assertEqual(read_spf(new), [("X.PAC", tiled(3, 4))])


class HashedPackTest(unittest.TestCase):
    def test_names_and_rewrite(self):
        a, b = lz10.compress(texture(16, 8, [(0, 0, 16, 8)])), lz10.compress(texture(16, 16, [(0, 0, 16, 16)]))
        keys = sorted([zlib.crc32(b"arrow.pac_"), 0x12345678])
        pkb = a + bytes(-len(a) % 16) + b
        pkh = struct.pack("<4I", keys[0], 0, len(a), struct.unpack_from("<I", a)[0])
        pkh += struct.pack("<4I", keys[1], len(a) + (-len(a) % 16), len(b), struct.unpack_from("<I", b)[0])
        self.assertTrue(is_hashed(pkh))
        self.assertFalse(is_hashed(b"PackNum 20080626" + bytes(32)))
        names = {zlib.crc32(b"arrow.pac_"): "arrow.pac_", 0x12345678: "12345678.pac_"}
        self.assertEqual(read_hashed(pkh, pkb), [(names[keys[0]], a if keys[0] < keys[1] else b),
                                                 (names[keys[1]], b if keys[0] < keys[1] else a)])
        self.assertEqual(write_hashed(pkh, pkb, {}), (pkh, pkb + bytes(-len(pkb) % 16)))
        bigger = lz10.compress(texture(32, 32, [(0, 0, 32, 32)]))
        first = read_hashed(pkh, pkb)[0][0]
        h2, b2 = write_hashed(pkh, pkb, {first: bigger})
        self.assertEqual(read_hashed(h2, b2)[0], (first, bigger))
        self.assertEqual(read_hashed(h2, b2)[1], read_hashed(pkh, pkb)[1])
        self.assertEqual(struct.unpack_from("<I", h2, 12)[0], struct.unpack_from("<I", bigger)[0])
        self.assertEqual(struct.unpack_from("<I", h2, 20)[0] % 16, 0)


class PackNumTest(unittest.TestCase):
    def test_pictures_by_key(self):
        """A PackNum pack of 2D pictures: entries named <pack><key>.pac, of the pack's width;
        a smaller picture keeps its old room."""
        arc = "pic2d/cmd/mbd_c.pkb"
        a, b = tiled(14, 2), tiled(14, 2)
        pkh, pkb = write_pack(b"PackNum 20080626" + bytes(32 + 2 * 12), [(1, a), (51, b)])
        files = {"data_iz/pic2d/cmd/mbd_c.pkh": pkh, "data_iz/pic2d/cmd/mbd_c.pkb": pkb}
        kind, entries = imagetool.load(files.get, arc)
        self.assertEqual((kind, entries), ("2d", [("mbd_c001.pac", a), ("mbd_c051.pac", b)]))
        self.assertEqual(Picture(a, kind, imagetool.PACK_CELLS[arc]).w, 112)
        self.assertEqual(imagetool.save(files.get, arc, {}), files)
        small = tiled(2, 2)
        out = imagetool.save(files.get, arc, {"mbd_c001.pac": small})
        stored = read_pack(out["data_iz/pic2d/cmd/mbd_c.pkh"], out["data_iz/pic2d/cmd/mbd_c.pkb"])
        self.assertEqual(stored[0], (1, small + bytes(len(a) - len(small))))
        self.assertEqual(stored[1], (51, b))


class EditTest(unittest.TestCase):
    def test_keep(self):
        painter = imagetool.Painter(None)
        p = Picture(texture(16, 8, [(0, 0, 16, 4), (0, 4, 16, 4)]), "3d")
        painter.base = Picture(texture(16, 8, [(0, 0, 16, 8)]), "3d")
        painter.base.rows = [[7] * 16 for _ in range(8)]
        p.rows = [[5] * 16 for _ in range(8)]
        for e in imagetool.placed(p, {"frames": [1], "keep": [2, 1, 3, 2]}):
            self.assertEqual(painter.problems(p, e), [])
            painter.paint(p, e)
        self.assertEqual([r[1:6] for r in p.rows[4:8]], [[5] * 5, [5, 7, 7, 7, 5], [5, 7, 7, 7, 5], [5] * 5])
        painter.base = Picture(texture(16, 16, [(0, 0, 16, 16)]), "3d")
        self.assertIn("keep", painter.problems(p, {"keep": [0, 0, 1, 1]})[0])

    def test_erase_under_base(self):
        """A letter's pixel takes the base's pixel when that one is not ink, else the nearest of its row;
        ink that is the same in the base and not joined to the letters stays."""
        painter = imagetool.Painter(None)
        p = Picture(texture(16, 8, [(0, 0, 16, 8)]), "3d")
        painter.base = Picture(texture(16, 8, [(0, 0, 16, 8)]), "3d")
        p.rows = [[3] * 16 for _ in range(8)]
        painter.base.rows = [[3] * 16 for _ in range(8)]
        p.rows[0][4:8] = [9, 9, 9, 9]
        painter.base.rows[0][4:8] = [2, 9, 2, 2]
        e = {"erase": [0, 0, 16, 1], "ink": [9], "under": "base"}
        self.assertEqual(painter.problems(p, e), [])
        painter.paint(p, e)
        self.assertEqual(p.rows[0][4:8], [2, 3, 2, 2])
        p.rows[2][1] = painter.base.rows[2][1] = 9  # ink the two share, not joined to the letters
        painter.paint(p, {"erase": [0, 0, 16, 3], "ink": [9], "under": "base"})
        self.assertEqual(p.rows[2][1], 9)

    def test_erase_under_retail(self):
        """The base's letters go: a pixel takes the retail's, or the nearest when the retail had a letter there."""
        painter = imagetool.Painter(None)
        p, painter.retail = (Picture(texture(16, 8, [(0, 0, 16, 8)]), "3d") for _ in range(2))
        p.rows = [[3] * 16 for _ in range(8)]
        painter.retail.rows = [[3] * 16 for _ in range(8)]
        p.rows[0][4:8] = [9, 9, 9, 9]
        painter.retail.rows[0][4:8] = [2, 12, 2, 2]
        p.rows[2][1] = 12  # a colour of the retail letters in the picture's own art
        e = {"erase": [0, 0, 16, 3], "ink": [9], "old": [12], "under": "retail"}
        self.assertEqual(painter.problems(p, e), [])
        painter.paint(p, e)
        self.assertEqual(p.rows[0][4:8], [2, 3, 2, 2])
        self.assertEqual(p.rows[2][1], 12)
        self.assertIn("old", painter.problems(p, {"erase": [0, 0, 1, 1], "ink": [9], "under": "retail"})[0])

    def test_frames_are_relative(self):
        p = Picture(texture(16, 8, [(0, 0, 16, 4), (0, 4, 16, 4)]), "3d")
        out = imagetool.placed(p, {"frames": [1], "erase": [2, 1, 3, 2], "from": 9})
        self.assertEqual(out, [{"erase": [2, 5, 3, 2], "from": 9}])
        with self.assertRaises(imagetool.ImageError):
            imagetool.placed(p, {"frames": [0], "box": [0, 0, 16, 5]})

    def test_erase(self):
        painter = imagetool.Painter(None)
        p = Picture(texture(16, 8, [(0, 0, 16, 8)]), "3d")
        p.rows = [[5] * 16 for _ in range(8)]
        p.rows[2][4:7] = [15, 15, 1]
        painter.paint(p, {"erase": [3, 2, 6, 1], "ink": [15, 1]})
        self.assertEqual(p.rows[2], [5] * 16)
        p.rows[3] = list(range(16))
        painter.paint(p, {"erase": [2, 3, 4, 1], "from": 10})
        self.assertEqual(p.rows[3][:7], [0, 1, 10, 10, 10, 10, 6])
        p.rows[4] = [15] * 16  # text from side to side: no clean column to take the colour from
        painter.paint(p, {"erase": [0, 4, 16, 1], "fill": 0})
        self.assertEqual(p.rows[4], [0] * 16)

    def test_draw(self):
        import tempfile
        from pathlib import Path
        p = Picture(texture(16, 8, [(0, 0, 16, 4), (0, 4, 16, 4)]), "3d")
        p.rows = [[5] * 16 for _ in range(8)]
        pal = colours(p.pal)
        see = (0, 0, 0, 0)
        stamp = [[(*pal[9], 255), see, (pal[3][0] + 1, *pal[3][1:], 255)]]  # a colour, see-through, a nearby one
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "s.png").write_bytes(rgba_png(stamp))
            painter = imagetool.Painter(None, Path(d))
            edit = {"frames": [1], "draw": "s.png", "at": [2, 1]}
            for e in imagetool.placed(p, edit):
                self.assertEqual(painter.problems(p, e), [])
                painter.paint(p, e)
            self.assertEqual(p.rows[5][1:6], [5, 9, 5, 3, 5])
            out = {"draw": "s.png", "at": [14, 0]}
            self.assertIn("outside", painter.problems(p, out)[0])
            self.assertIn("draw missing.png", painter.problems(p, {"draw": "missing.png", "at": [0, 0]})[0])

    def test_erase_rows(self):
        painter = imagetool.Painter(None)
        p = Picture(texture(16, 8, [(0, 0, 16, 8)]), "3d")
        p.rows = [[x % 3 for x in range(16)] for _ in range(8)]  # upright stripes
        p.rows[4][2:9] = [15] * 7
        painter.paint(p, {"erase": [0, 3, 16, 3], "ink": [15], "rows": [0, 1]})
        self.assertEqual(p.rows[4], [x % 3 for x in range(16)])
        self.assertIn("rows", painter.problems(p, {"erase": [0, 0, 1, 1], "rows": [6, 9]})[0])


class StubFont:
    """One glyph, "I": a 1 x 2 bar in rows 1-2 of a 1 x 4 cell, advance 2."""
    cell_h, left = 4, {}

    class font:
        glyph = {ord("I"): 0}

        @staticmethod
        def advance(c):
            return 2

    @staticmethod
    def bitmap(c):
        return [[0], [1], [1], [0]]


class TextTest(unittest.TestCase):
    def setUp(self):
        self.painter = imagetool.Painter(None)
        self.painter.fonts["FONT12"] = StubFont
        self.ink = lambda **e: sorted(self.painter.ink({"text": "I", "box": [0, 0, 8, 8], "align": "left", **e}))

    def test_scale_bold_italic(self):
        self.assertEqual(self.ink(), [(0, 3, 1), (0, 4, 2)])
        self.assertEqual(self.ink(scale=2), [(0, 2, 1), (0, 3, 1), (0, 4, 2), (0, 5, 2),
                                             (1, 2, 1), (1, 3, 1), (1, 4, 2), (1, 5, 2)])
        self.assertEqual(self.ink(scale=[1, 2]), [(0, 2, 1), (0, 3, 1), (0, 4, 2), (0, 5, 2)])
        self.assertEqual(self.ink(bold=1), [(0, 3, 1), (0, 4, 2), (1, 3, 1), (1, 4, 2)])
        self.assertEqual(self.ink(italic=2), [(0, 4, 2), (1, 3, 1)])  # leans right going up

    def test_align(self):
        self.assertEqual(self.ink(text="II")[-1][0], 2)
        self.assertEqual(self.ink(text="II", align="right")[-1][0], 7)
        self.assertEqual(self.ink(text="II", align=None)[-1][0], 4)

    def test_shaded_colour_and_outline_rings(self):
        p = Picture(texture(16, 8, [(0, 0, 16, 8)]), "3d")
        p.rows = [[0] * 16 for _ in range(8)]
        self.painter.paint(p, {"text": "I", "box": [4, 0, 8, 8], "align": "left", "colour": [7, 8, 9], "outline": [1, 2]})
        self.assertEqual([r[4] for r in p.rows], [0, 2, 1, 8, 9, 1, 2, 0])
        self.assertEqual(p.rows[3][2:7], [2, 1, 8, 1, 2])


if __name__ == "__main__":
    unittest.main()
