"""Compiles and runs runtime/tests/savefile_test.cpp: the writing of the save file and its backup."""

import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCES = ["tests/savefile_test.cpp", "src/savefile.cpp", "src/savedata.cpp", "src/files.cpp"]
CXX = next((c for c in (os.environ.get("CXX"), "c++", "g++", "clang++") if c and shutil.which(c)), None)


@unittest.skipUnless(CXX, "no C++ compiler")
class SaveFileTest(unittest.TestCase):
    def test_savefile(self):
        with tempfile.TemporaryDirectory() as folder:
            exe = Path(folder) / "savefile_test.exe"
            build = subprocess.run([CXX, "-std=c++20", "-Wall", "-Wextra", "-I", ROOT / "runtime" / "include",
                                    *(ROOT / "runtime" / s for s in SOURCES), "-o", exe], capture_output=True, text=True)
            self.assertEqual(build.returncode, 0, build.stderr)
            work = Path(folder) / "work"
            work.mkdir()
            run = subprocess.run([exe, work], capture_output=True, text=True, timeout=60)
            self.assertEqual(run.returncode, 0, run.stdout + run.stderr)


if __name__ == "__main__":
    unittest.main()
