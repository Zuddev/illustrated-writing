"""Run the article checker on disposable local inputs."""

import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

CLI = Path(__file__).resolve().parents[2] / "skills/illustrated-writing/scripts/check.py"


class CheckTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.manifest = {"assets": []}
        self.article = {
            "kicker": "Field notes", "title": "Attention", "dek": "An experiment.",
            "blocks": [{"type": "h2", "text": "The task"},
                       {"type": "p", "text": "Count the passes. [1]"},
                       {"type": "quote", "text": "I missed the last one."}],
            "notes": [{"text": "Study", "url": "https://example.org/study"}],
        }

    def check(self, error=None, original=None):
        command = [sys.executable, CLI]
        for option, value in (("article", self.article), ("manifest", self.manifest),
                              ("original", original)):
            if value is not None:
                path = self.root / (option + ".json")
                path.write_text(json.dumps(value), encoding="utf-8")
                command.extend(["--" + option, path])
        result = subprocess.run(command, capture_output=True, text=True)
        self.assertNotIn("Traceback", result.stderr)
        if error is None:
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("OK", result.stdout)
        else:
            self.assertEqual(result.returncode, 2, result.stdout)
            self.assertIn(error, result.stderr)
        return result.stdout

    def illustrate(self):
        self.manifest["assets"] = [
            {"id": "photo-001", "kind": "photo", "path": "photo.jpg"},
            {"id": "slide-003", "kind": "slide", "path": "page.png", "slide": 3},
        ]
        for item in self.manifest["assets"]:
            (self.root / item["path"]).touch()
        self.article["cover"] = {"asset": "photo-001", "alt": "Audience",
                                 "caption": "Before the task.", "source": "Archive, photo-001"}
        self.article["blocks"].append({"type": "image", "asset": "slide-003",
                                       "alt": "Count", "caption": "Expected total.",
                                       "source": "Slide 3 · 00:15"})

    def test_text_only_notes_and_headings(self):
        self.check()
        paragraph = self.article["blocks"][1]
        paragraph["text"] = "No reference."
        self.check("unused note")
        paragraph["text"] = "Wrong reference. [2]"
        self.check("missing note")
        paragraph["text"] = "Count."
        paragraph["source"] = "Study [1]"
        self.check()
        heading = self.article["blocks"][0]
        self.article["blocks"].append(heading)
        self.check("h2")
        self.article["blocks"].pop()
        self.article["blocks"].insert(0, heading)
        self.check("h2")

    def test_figures(self):
        self.illustrate()
        self.check()
        self.article["blocks"].append(dict(self.article["cover"], type="image"))
        self.check("duplicate")
        self.article["blocks"].pop()
        self.article["cover"]["source"] = "photo-0010"
        self.check("photo-001")
        self.article["cover"]["source"] = "photo-001"
        self.article["blocks"][-1]["source"] = "Slide 30"
        self.check("Slide 3")
        self.article["blocks"][-1]["asset"] = "slide-005"
        self.check("unknown asset")

    def test_manifest_sources_and_paths(self):
        self.illustrate()
        self.article["cover"]["source"] = "照片photo-001摄于现场"
        self.check()
        self.manifest["assets"][0]["path"] = "../photo.jpg"
        self.check("relative image path")
        self.manifest["assets"][0]["path"] = "missing.jpg"
        self.check("missing image")

    def test_rejects_unsafe_note_url_and_missing_text(self):
        self.article["notes"][0]["url"] = "javascript:alert(1)"
        self.check("HTTP")
        self.article["notes"][0].pop("url")
        self.article["blocks"][1].pop("text")
        self.check("text")

    def test_translation(self):
        self.illustrate()
        original = copy.deepcopy(self.article)
        self.article["title"] = "注意力"
        self.check(original=original)
        self.article["blocks"][2]["type"] = "p"
        self.check("block types", original)
        self.article["blocks"][2]["type"] = "quote"
        self.article["notes"][0]["url"] = "https://example.org/another"
        self.check("note URLs", original)
        self.article["notes"] = original["notes"]
        cover = self.article["cover"]
        slide = self.article["blocks"][-1]
        self.article["cover"] = slide
        self.article["blocks"][-1] = dict(cover, type="image")
        self.check("figure order", original)

    def test_evidence_text_and_time_bounds(self):
        self.manifest["audio"] = {"duration_seconds": 61.5}
        self.manifest["transcript"] = {"path": "transcript.txt"}
        item = {"text": "I missed the last one", "at": "00:01:01"}
        self.article["evidence"] = [item]
        self.check("transcript.txt")
        transcript = self.root / "transcript.txt"
        transcript.write_text("I missed,\n the last ONE!", encoding="utf-8")
        self.assertIn("timing", self.check())
        item["at"] = "00:01:02"
        self.check("duration")
        item["at"] = "00:00:99"
        self.check("timestamp")
        item["at"] = "00:00:10"
        item["text"] = "Count the passes."
        self.check("transcript")
        item["text"] = "Unrelated."
        transcript.write_text("Unrelated.", encoding="utf-8")
        self.check("body")
        self.manifest.pop("audio")
        self.check("duration")
