"""Exercise the offline article CLI with disposable, generated images."""

import base64
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path

CLI = Path(__file__).resolve().parents[2] / "skills/illustrated-writing/scripts/render.py"


class Tags(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags = {}

    def handle_starttag(self, tag, attrs):
        self.tags.setdefault(tag, []).append(dict(attrs))


@unittest.skipUnless(importlib.util.find_spec("PIL"), "requires Pillow")
class RenderTests(unittest.TestCase):
    def setUp(self):
        from PIL import Image
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.media = self.root / "media"
        self.media.mkdir()
        self.photo = self.media / "cover.jpg"
        self.slide = self.media / "diagram.png"
        Image.new("RGB", (60, 90), "navy").save(self.photo)
        Image.new("RGB", (96, 54), "white").save(self.slide)
        self.assets = [
            {"id": "photo-001", "kind": "photo", "path": self.photo.name},
            {"id": "slide-001", "kind": "slide", "path": self.slide.name, "slide": 1},
        ]
        self.article = {
            "title": "Light & Shade", "kicker": "Field notes", "dek": "Inside the studio.",
            "cover": {"asset": "photo-001", "caption": "Dusk.", "alt": "A navy wall",
                      "source": "Studio archive"},
            "blocks": [
                {"type": "p", "text": "The light faded. [1]"},
                {"type": "h2", "text": "The last hour"},
                {"type": "image", "asset": "slide-001", "caption": "How the light shifts.",
                 "alt": "Light striking a wall", "source": "Slide 1 · 03:45"},
                {"type": "quote", "text": "We waited.", "source": "Recording, 04:15"},
            ],
            "notes": [{"text": "Studio log", "url": "https://example.org/?a=1&b=2"}],
        }
        self.out = self.root / "output" / "index.html"

    def render(self, fail=False):
        previous = self.out.read_bytes() if self.out.exists() else None
        draft = self.root / "draft.json"
        manifest = self.media / "manifest.json"
        draft.write_text(json.dumps(self.article), encoding="utf-8")
        manifest.write_text(json.dumps({"assets": self.assets}), encoding="utf-8")
        result = subprocess.run([sys.executable, CLI, "--article", draft,
                                 "--manifest", manifest, "--out", self.out],
                                capture_output=True, text=True)
        if fail:
            self.assertNotEqual(result.returncode, 0)
            self.assertNotIn("Traceback", result.stderr)
            self.assertEqual(self.out.read_bytes() if self.out.exists() else None, previous)
            return
        self.assertEqual(result.returncode, 0, result.stderr)
        return self.out.read_text(encoding="utf-8")

    def test_no_visual_survived_review(self):
        del self.article["cover"]
        self.article["blocks"] = self.article["blocks"][:1]
        self.assets = []
        html = self.render()
        self.assertIn("The light faded.", html)
        self.assertNotIn("<figure", html)

    def test_portable_and_repeatable(self):
        html = self.render()
        self.assertEqual(html, self.render())
        tags = Tags()
        tags.feed(html)
        self.assertNotIn(str(self.root), html)
        images = tags.tags["img"]
        self.assertEqual(len(images), 2)
        for image, path in zip(images, [self.photo, self.slide]):
            self.assertEqual(base64.b64decode(image["src"].split(",")[1]), path.read_bytes())
        self.assertIn("Slide 1 · 03:45", html)
        self.assertIn("Recording, 04:15", html)
        self.assertIn("Light &amp; Shade", html)
        self.assertIn("A4", html)
        links = [a["href"] for a in tags.tags["a"]]
        self.assertIn("#note-1", links)
        self.assertIn(self.article["notes"][0]["url"], links)

    def test_escapes_plain_text_and_attributes(self):
        self.article["byline"] = "</p><script>alert(1)</script>"
        self.article["cover"]["alt"] = '" onload="alert(2)'
        self.article["blocks"][0]["text"] = "<img src=evil>"
        tags = Tags()
        html = self.render()
        tags.feed(html)
        self.assertIn("&lt;script&gt;", html)
        self.assertEqual(len(tags.tags["img"]), 2)
        self.assertNotIn("onload", tags.tags["img"][0])
        self.assertEqual(tags.tags["img"][0]["alt"], self.article["cover"]["alt"])

    def test_parallel_edition_without_source_notes(self):
        self.article.update(lang="zh-Hans", title="光与影", notes=[])
        html = self.render()
        self.assertIn('lang="zh-Hans"', html)
        self.assertIn("光与影", html)
        self.assertNotIn('href="#notes"', html)
        self.assertNotIn('href="#note-1"', html)
        self.assertIn("The light faded. [1]", html)

    def test_does_not_overwrite_inputs(self):
        before = self.photo.read_bytes()
        self.out = self.photo
        self.render(fail=True)
        self.assertEqual(self.photo.read_bytes(), before)

    def test_rejects_unsafe_links(self):
        for url in ("javascript:alert(1)", "file:///etc/hosts", "//example.org", "https:"):
            self.article["notes"][0]["url"] = url
            self.render(fail=True)

    def test_rejects_escaping_or_corrupt_images(self):
        outside = self.root / "private.jpg"
        outside.write_bytes(self.photo.read_bytes())
        (self.media / "link.jpg").symlink_to(outside)
        (self.media / "broken.jpg").write_bytes(b"<html>Oops</html>")
        for path in (str(outside), "../private.jpg", "link.jpg", "broken.jpg", "absent.jpg"):
            self.assets[0]["path"] = path
            self.render(fail=True)

    def test_rejects_missing_or_ambiguous_references(self):
        self.article["cover"]["asset"] = "photo-002"
        self.render(fail=True)
        self.article["cover"]["asset"] = "photo-001"
        self.assets.append(self.assets[0])
        self.render(fail=True)
        self.assets.pop()
        self.article["blocks"][0]["type"] = "html"
        self.render(fail=True)

    def test_uncaptioned_room_photo_omits_figcaption_while_slide_keeps_caption(self):
        self.article["cover"].pop("caption")
        html = self.render()
        self.assertIn('<figure class="cover photo"><img ', html)
        self.assertNotIn("Studio archive", html)
        self.assertIn("<figcaption>How the light shifts.<small>Slide 1 · 03:45</small></figcaption>", html)

        self.article["blocks"][2].pop("caption")
        self.render(fail=True)
