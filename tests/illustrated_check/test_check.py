"""Run the article checker on disposable local inputs."""

import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

CLI = Path(__file__).resolve().parents[2] / "skills/press/scripts/check.py"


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

    def check(self, error=None, original=None, mode=None, article_path=None, omit_manifest=False):
        command = [sys.executable, CLI]
        if mode is not None:
            command.extend(["--mode", mode])
        if article_path is not None:
            command.extend(["--article", article_path])
        else:
            path = self.root / "article.json"
            path.write_text(json.dumps(self.article), encoding="utf-8")
            command.extend(["--article", path])
        if not omit_manifest and self.manifest is not None:
            mpath = self.root / "manifest.json"
            mpath.write_text(json.dumps(self.manifest), encoding="utf-8")
            command.extend(["--manifest", mpath])
        if original is not None:
            opath = self.root / "original.json"
            opath.write_text(json.dumps(original), encoding="utf-8")
            command.extend(["--original", opath])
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

    def test_uncaptioned_room_photos_vs_captioned_slides(self):
        self.illustrate()
        self.manifest["assets"].append({"id": "photo-002", "kind": "photo", "path": "room.jpg"})
        (self.root / "room.jpg").touch()
        self.article["cover"].pop("caption")
        self.article["blocks"].append({"type": "image", "asset": "photo-002",
                                       "alt": "Speaker beside projected chart",
                                       "source": "Event photo-002"})
        self.check()
        self.check(mode="recap")

        self.article["cover"]["caption"] = "Attendees listen intently."
        self.check()
        self.check("room photo", mode="recap")
        self.article["cover"].pop("caption")

        slide_block = next(b for b in self.article["blocks"]
                           if b.get("type") == "image" and b.get("asset") == "slide-003")
        slide_block.pop("caption")
        self.check("caption")
        self.check("caption", mode="recap")

    def test_recap_mode_allows_direct_colon_headings_and_protocol_tables_while_rejecting_visible_timestamps(self):
        self.article["title"] = "When 7:00 a.m. is still night"
        self.check(mode="recap")

        self.article["title"] = "Oura v3 vs Multichannel EEG: Why Deep Sleep Overpredicts by 50%"
        self.check(mode="recap")

        self.article["title"] = "红光理疗剂量边界：波长、贴肤距离与照射频次"
        self.article["blocks"][0]["text"] = "波长与穿透深度：660 nm 表层 vs 808 nm 深层关节"
        self.article["blocks"][1]["text"] = "| 波长 | 穿透深度 |\n| --- | --- |\n| 660 nm | 0.3–0.5 cm | [1]"
        self.check(mode="recap")

        self.article["blocks"][0]["text"] = "波长与穿透深度 @12:34"
        self.check("timestamps", mode="recap")
        self.article["blocks"][0]["text"] = "波长与穿透深度"

        self.article["blocks"][1]["text"] = "讲者在 [12:34] 提到肝脏截留。 [1]"
        self.check("timestamps", mode="recap")
        self.article["blocks"][1]["text"] = "| 波长 | 穿透深度 |\n| --- | --- |\n| 660 nm | 0.3–0.5 cm | [1]"

        for ai_h2 in ("先看结论", "TL;DR", "Key Takeaways", "总结与展望"):
            self.article["blocks"][0]["text"] = ai_h2
            self.check("self-announcing summary heading", mode="recap")
        self.article["blocks"][0]["text"] = "波长与穿透深度"

    def test_markdown_and_html_recap_checks(self):
        md = self.root / "recap.md"
        md.write_text(
            "# 一针基因疗法打进身体之后\n\n"
            "*从 mRNA 到病毒载体，五类药物里只有一种直接改写染色体。*\n\n"
            "![](recap-cover.jpg)\n\n"
            "## 质粒只停留几周，长出的血管能留五年\n\n"
            "质粒进入细胞核借用转录机器造蛋白，但不会嵌进染色体。\n\n"
            "![下肢动脉造影对比](recap-fig-2.png)\n"
            "*治疗前与 6 个月后的下肢动脉造影，150 例随访无不良事件。*\n\n"
            "![](recap-room-qa.jpg)\n",
            encoding="utf-8",
        )
        self.check(mode="recap", article_path=md, omit_manifest=True)

        md.write_text(md.read_text(encoding="utf-8") + "*观众认真记笔记。*\n", encoding="utf-8")
        self.check("room photo", mode="recap", article_path=md, omit_manifest=True)

        bad_slide_md = self.root / "bad_slide.md"
        bad_slide_md.write_text(
            "# 一针基因疗法打进身体之后\n\n"
            "![下肢动脉造影](recap-fig-2.png)\n\n"
            "这段没有给机制图配图注。\n",
            encoding="utf-8",
        )
        self.check("requires a caption", mode="recap", article_path=bad_slide_md, omit_manifest=True)

        table_md = self.root / "protocol_table.md"
        table_md.write_text(
            "# 红光理疗剂量边界：波长、贴肤距离与照射频次\n\n"
            "| 波长 | 穿透深度 |\n| --- | --- |\n| 660 nm | 0.3–0.5 cm |\n",
            encoding="utf-8",
        )
        self.check(mode="recap", article_path=table_md, omit_manifest=True)

        html = self.root / "recap.html"
        html.write_text(
            "<!doctype html><html><body><article>"
            "<h1>一针基因疗法打进身体之后</h1>"
            '<figure class="cover photo"><img src="cover.jpg" alt="Speaker at diagram"></figure>'
            "<h2>单碱基编辑与绕不开的肝脏</h2><p>静脉载体多被肝脏截留。</p>"
            '<figure class="slide"><img src="slide3.png" alt="ORION-1 curve">'
            "<figcaption>单针 180 天平均降低 LDL-C 38.4%。</figcaption></figure>"
            "</article></body></html>",
            encoding="utf-8",
        )
        self.check(mode="recap", article_path=html, omit_manifest=True)

        captioned_room_html = self.root / "bad_room.html"
        captioned_room_html.write_text(
            html.read_text(encoding="utf-8").replace(
                '</figure><h2>',
                '<figcaption>现场观众提问。</figcaption></figure><h2>',
            ),
            encoding="utf-8",
        )
        self.check("room photo", mode="recap", article_path=captioned_room_html, omit_manifest=True)
