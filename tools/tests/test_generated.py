"""The generated headers kept in the repository match the sources they are made from."""

import re
import unittest

import embed_font
import shaders


class GeneratedFilesTest(unittest.TestCase):
    def test_shaders(self):
        header = shaders.OUT.read_text(encoding="utf-8")
        made_from = re.search(r"^// Sources: sha256 ([0-9a-f]{64})$", header, re.M)
        self.assertIsNotNone(made_from, "no hash of the sources in shaders_embedded.h")
        self.assertEqual(made_from.group(1), shaders.sources_hash(),
                         "runtime/shaders/ changed: run python3 tools/shaders.py")
        # Made without dxc, the header has no DXIL and Direct3D 12 loses the passes.
        self.assertNotIn("nullptr, 0", header, "shaders_embedded.h was made without dxc")

    def test_smaa_textures(self):
        header = shaders.OUT.read_text(encoding="utf-8")
        for part in shaders.smaa_textures():
            self.assertTrue(part.strip() in header, "SMAA's textures changed: run python3 tools/shaders.py")

    def test_fonts(self):
        self.assertTrue(embed_font.OUT.read_text(encoding="utf-8") == embed_font.header(),
                        "runtime/ui/fonts/ changed: run python3 tools/embed_font.py")


if __name__ == "__main__":
    unittest.main()
