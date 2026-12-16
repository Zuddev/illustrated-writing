"""End-to-end tests with disposable silent WAV files and synthetic recognition results."""

import json
import subprocess
import sys
import tempfile
import unittest
import wave
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[2] / "skills/illustrated-writing/scripts/transcript.py"


class MergeTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.parts = self.root / "parts"
        self.parts.mkdir()
        self.out = self.root / "transcript.txt"

    def part(self, number, seconds, *segments):
        name = f"part-{number}"
        with wave.open(str(self.parts / f"{name}.wav"), "wb") as wav:
            wav.setparams((1, 2, 8000, 0, "NONE", ""))
            wav.writeframes(bytes(int(seconds * 8000) * 2))
        data = {"segments": [dict(start=a, end=b, text=text) for a, b, text in segments]}
        (self.root / f"{name}.json").write_text(json.dumps(data), encoding="utf-8")

    def merge(self, *options, fail=False):
        result = subprocess.run([
            sys.executable, SCRIPT, "--wav-dir", self.parts, "--json-dir", self.root,
            "--out", self.out, *options,
        ], text=True, capture_output=True)
        self.assertEqual(result.returncode, 2 if fail else 0, result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        return result.stderr

    def test_fractional_wav_offsets_and_overruns(self):
        self.part(2, 3, (0, 1, " End"))
        self.part(0, 4.5, (0, 1, "Start"))
        self.part(1, 2.5, (0.5, 4, "講座"), (5, 6, "Outside"))
        warnings = self.merge()
        self.assertIn("past", warnings)
        self.assertEqual(self.out.read_text(encoding="utf-8"),
                         "[00:00:00] Start\n[00:00:05] 講座\n[00:00:07] End\n")

    def test_uncovered_cross_part_interval_and_tail(self):
        self.part(0, 8, (0, 4, "First"))
        self.part(1, 2)
        self.part(2, 16, (4, 5, "Last"))
        warnings = self.merge("--gap-seconds", "8", "--duration-seconds", "42")
        self.assertIn("00:00:04", warnings)
        self.assertIn("00:00:14", warnings)
        self.assertIn("tail", warnings)
        self.assertIn("no usable", warnings)
        self.assertIn("00:00:42", warnings)

    def test_unpaired_files_and_missing_pair(self):
        self.part(0, 1, (0, 1, "Test"))
        self.part(2, 1, (0, 1, "Test"))
        self.assertIn("missing", self.merge(fail=True))
        (self.parts / "part-2.wav").unlink()
        self.assertIn("part-2.wav", self.merge(fail=True))
        (self.root / "part-2.json").unlink()
        (self.root / "part-0.json").unlink()
        self.assertIn("part-0.json", self.merge(fail=True))
        self.assertFalse(self.out.exists())

    def test_bad_range_and_existing_output(self):
        self.part(0, 2, (1, 0, "Bad"))
        self.assertIn("part-0.json", self.merge(fail=True))
        self.assertFalse(self.out.exists())
        self.part(0, 2, (1, 2, "Good"))
        self.out.write_bytes(b"draft")
        self.merge(fail=True)
        self.assertEqual(self.out.read_bytes(), b"draft")
