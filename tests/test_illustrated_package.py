"""The distributed skill must be independent of both parent projects."""
import json
import re
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class StandaloneSkillTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.work = Path(tmp.name)
        self.build = [sys.executable, ROOT / "scripts/package_illustrated.py"]
        self.call(*self.build, "one.zip")
        with zipfile.ZipFile(self.work / "one.zip") as archive:
            self.assertIsNone(archive.testzip())
            self.assertTrue(all(s.startswith("illustrated-writing/") for s in archive.namelist()))
            self.assertFalse(any(s.endswith((".json", ".pyc", ".jpg")) for s in archive.namelist()))
            archive.extractall(self.work)
        self.kit = self.work / "illustrated-writing"

    def call(self, *args):
        result = subprocess.run(args, cwd=self.work, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_reproducible_and_linked(self):
        self.call(*self.build, "two.zip")
        self.assertEqual((self.work / "one.zip").read_bytes(), (self.work / "two.zip").read_bytes())
        entry = self.kit / "SKILL.md"
        self.assertEqual(list(self.kit.rglob("SKILL.md")), [entry])
        self.assertLess(len(entry.read_text().splitlines()), 30)
        for path in self.kit.rglob("*.md"):
            for link in re.findall(r'\]\(([^)]+)\)', path.read_text(encoding="utf-8")):
                if link.startswith("https://"):
                    continue
                target = (path.parent / link).resolve()
                self.assertIn(self.kit.resolve(), target.parents)
                self.assertTrue(target.is_file(), f"{path.name} -> {link}")

    def test_offline_text_route(self):
        files = self.kit / "scripts"
        data = {"kicker": "Report", "title": "The tide", "dek": "A shore survey.",
                "blocks": [{"type": "p", "text": "We began at the bend."}], "notes": []}
        (self.work / "copy.json").write_text(json.dumps(data))
        (self.work / "media.json").write_text('{"assets":[]}')
        args = ["--article", "copy.json", "--manifest", "media.json"]
        for tool in ("transcript.py", "prepare.py"):
            self.call(sys.executable, files / tool, "--help")
        self.call(sys.executable, files / "check.py", *args)
        self.call(sys.executable, files / "render.py", *args, "--out", "copy.html")
        html = (self.work / "copy.html").read_text(encoding="utf-8")
        self.assertIn("We began at the bend.", html)
        self.assertNotIn("<figure", html)
