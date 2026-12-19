"""Exercise the installed command on local, generated inputs."""

import importlib.util
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
import wave
import zipfile
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[2] / "skills/illustrated-writing/scripts/prepare.py"
PILLOW = importlib.util.find_spec("PIL")
PDFIUM = importlib.util.find_spec("pypdfium2")


class PrepareTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.out = self.root / "preview"

    def prepare(self, *options, fail=False):
        result = subprocess.run(
            [sys.executable, SCRIPT, *options, "--out", self.out],
            text=True, capture_output=True, cwd=self.root,
        )
        if fail:
            self.assertNotEqual(result.returncode, 0)
            self.assertNotIn("Traceback", result.stderr)
            self.assertFalse((self.out / "manifest.json").exists())
            return result.stderr
        self.assertEqual(result.returncode, 0, result.stderr)
        manifest = (self.out / "manifest.json").read_text(encoding="utf-8")
        self.assertNotIn(str(self.root), manifest)
        return json.loads(manifest)

    def test_rejects_missing_inputs_and_nonempty_destination(self):
        self.assertIn("input", self.prepare(fail=True))
        original = self.out / "text.txt"
        self.out.mkdir()
        original.write_bytes(b"lecture")
        self.assertIn("empty", self.prepare("--transcript", original, fail=True))
        self.assertEqual(original.read_bytes(), b"lecture")

    def test_rejects_macro_before_conversion(self):
        deck = self.root / "disguised.pptx"
        with zipfile.ZipFile(deck, "w") as archive:
            archive.writestr("ppt/vbaProject.bin", b"dummy")
        self.assertIn("macro", self.prepare("--deck", deck, fail=True).lower())

    def test_rejects_linked_media(self):
        deck = self.root / "linked.pptx"
        with zipfile.ZipFile(deck, "w") as archive:
            archive.writestr("[Content_Types].xml", "<Types/>")
            archive.writestr("ppt/presentation.xml", "<presentation/>")
            archive.writestr("ppt/slides/_rels/slide1.xml.rels", (
                '<Relationships><Relationship Type="media/image" TargetMode="External" '
                'Target="https://example.invalid/image.jpg"/></Relationships>'
            ))
        self.assertIn("external media", self.prepare("--deck", deck, fail=True))

    @unittest.skipUnless(
        PILLOW and PDFIUM and importlib.util.find_spec("pptx")
        and (shutil.which("soffice") or shutil.which("libreoffice")),
        "requires Pillow, pypdfium2, python-pptx and LibreOffice",
    )
    def test_pptx_keeps_page_text_and_hidden_slides_in_order(self):
        from pptx import Presentation
        from pptx.util import Inches

        deck = Presentation()
        labels = ["Opening", "Hidden", "Closing"]
        if Path("/System/Library/Fonts/Hiragino Sans GB.ttc").exists():
            labels[1] += " 講座"
        for index, label in enumerate(labels):
            slide = deck.slides.add_slide(deck.slide_layouts[6])
            box = slide.shapes.add_textbox(Inches(1), Inches(1), Inches(6), Inches(2))
            box.text = label
            if index == 1:
                slide.element.set("show", "0")
        source = self.root / "test deck.pptx"
        deck.save(source)
        original = source.read_bytes()
        self.out.mkdir()
        result = self.prepare("--deck", source)
        self.assertEqual([asset["text"] for asset in result["assets"]], labels)
        self.assertEqual(source.read_bytes(), original)
        self.assertEqual(set(self.root.iterdir()), {source, self.out})

    @unittest.skipUnless(PILLOW and PDFIUM, "requires Pillow and pypdfium2")
    def test_preserves_originals_and_stable_relative_references(self):
        from PIL import Image
        Image.init()
        deck = self.root / "deck.pdf"
        Image.new("RGB", (200, 150), "blue").save(
            deck, save_all=True, append_images=[Image.new("RGB", (200, 150), "green")],
        )
        photos = self.root / "photos"
        photos.mkdir()
        for name, color in (("b.JPG", "red"), ("a.jpg", "yellow")):
            Image.new("RGB", (30, 50), color).save(photos / name, comment=b"private")
        source = self.root / "transcript.md"
        source.write_bytes("講座\r\n".encode())
        originals = {p: p.read_bytes() for p in [source, deck, *photos.iterdir()]}
        options = ("--deck", deck, "--photos", photos, "--transcript", source)
        result = self.prepare(*options)
        self.assertEqual([a["id"] for a in result["assets"]],
                         ["slide-001", "slide-002", "photo-001", "photo-002"])
        self.assertEqual([a["slide"] for a in result["assets"][:2]], [1, 2])
        for asset in result["assets"]:
            with Image.open(self.out / asset["path"]) as picture:
                self.assertNotIn("comment", picture.info)
                if asset["id"] == "photo-001":
                    self.assertGreater(picture.getpixel((0, 0))[1], 240)
        self.assertEqual(len(result["contact_sheets"]), 2)
        for path in result["contact_sheets"]:
            self.assertTrue((self.out / path).is_file())
        self.assertEqual((self.out / result["transcript"]["path"]).read_bytes(), source.read_bytes())
        self.out = self.root / "again"
        self.assertEqual(result, self.prepare(*options))
        for path, before in originals.items():
            self.assertEqual(path.read_bytes(), before)

    @unittest.skipUnless(shutil.which("ffprobe"), "requires ffprobe")
    def test_audio_duration(self):
        recording = self.root / "lecture.wav"
        with wave.open(str(recording), "wb") as audio:
            audio.setparams((1, 2, 8000, 0, "NONE", ""))
            audio.writeframes(bytes(24000))
        manifest = self.prepare("--audio", recording)
        self.assertEqual(manifest["audio"]["duration_seconds"], 1.5)
        self.assertEqual(list(self.out.iterdir()), [self.out / "manifest.json"])

    def test_invalid_transcript_leaves_no_partial_files(self):
        source = self.root / "text.md"
        source.write_bytes(b"\xff")
        self.assertIn("UTF-8", self.prepare("--transcript", source, fail=True))
        self.assertFalse(self.out.exists() and any(self.out.iterdir()))

    @unittest.skipUnless(PILLOW and PDFIUM, "requires Pillow and pypdfium2")
    def test_detects_landscape_slide_pdf_vs_portrait_document(self):
        from PIL import Image
        Image.init()
        landscape = self.root / "talk.pptx.pdf"
        Image.new("RGB", (320, 180), "white").save(landscape)
        res_land = self.prepare("--deck", landscape)
        self.assertTrue(res_land["deck"]["landscape"])
        self.assertGreaterEqual(res_land["deck"]["aspect_ratio"], 1.25)

        self.out = self.root / "portrait_out"
        portrait = self.root / "transcript_handout.pdf"
        Image.new("RGB", (180, 260), "white").save(portrait)
        res_port = self.prepare("--deck", portrait)
        self.assertFalse(res_port["deck"]["landscape"])
        self.assertLess(res_port["deck"]["aspect_ratio"], 1.25)
