"""The distributed unified writing bundle ships illustrated-writing alongside sepia."""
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
            names = archive.namelist()
            self.assertTrue(all(s.startswith(("illustrated-writing/", "sepia/")) for s in names))
            self.assertTrue(any(s.startswith("illustrated-writing/") for s in names))
            self.assertTrue(any(s.startswith("sepia/") for s in names))
            self.assertFalse(any(s.endswith((".json", ".pyc", ".jpg")) for s in names))
            archive.extractall(self.work)
        self.kit = self.work / "illustrated-writing"
        self.sepia = self.work / "sepia"

    def call(self, *args):
        result = subprocess.run(args, cwd=self.work, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_reproducible_and_linked(self):
        self.call(*self.build, "two.zip")
        self.assertEqual((self.work / "one.zip").read_bytes(), (self.work / "two.zip").read_bytes())
        entry = self.kit / "SKILL.md"
        sepia_entry = self.sepia / "SKILL.md"
        self.assertEqual(sorted(self.work.rglob("SKILL.md")), sorted([entry, sepia_entry]))
        self.assertLess(len(entry.read_text(encoding="utf-8").splitlines()), 30)
        self.assertTrue((self.kit / "styles" / "recap.md").is_file())
        self.assertTrue((self.sepia / "references" / "languages" / "zh.md").is_file())
        for path in list(self.kit.rglob("*.md")) + list(self.sepia.rglob("*.md")):
            for link in re.findall(r'\]\(([^)]+)\)', path.read_text(encoding="utf-8")):
                if link.startswith(("https://", "http://", "#")):
                    continue
                target = (path.parent / link).resolve()
                self.assertIn(self.work.resolve(), target.parents, f"{path.name} -> {link}")
                self.assertTrue(target.is_file(), f"{path.name} -> {link}")

    def test_offline_text_and_recap_route(self):
        files = self.kit / "scripts"
        data = {"kicker": "Recap", "title": "The tide", "dek": "A shore survey.",
                "blocks": [{"type": "h2", "text": "Shell lines mark high water"},
                           {"type": "p", "text": "We began at the bend."}], "notes": []}
        (self.work / "copy.json").write_text(json.dumps(data), encoding="utf-8")
        (self.work / "media.json").write_text('{"assets":[]}', encoding="utf-8")
        args = ["--article", "copy.json", "--manifest", "media.json"]
        for tool in ("transcript.py", "prepare.py"):
            self.call(sys.executable, files / tool, "--help")
        self.call(sys.executable, files / "check.py", "--mode", "recap", *args)
        self.call(sys.executable, files / "render.py", *args, "--out", "copy.html")
        html = (self.work / "copy.html").read_text(encoding="utf-8")
        self.assertIn("We began at the bend.", html)
        self.assertNotIn("<figure", html)
