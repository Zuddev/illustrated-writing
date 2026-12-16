"""Check article structure, source references and optional transcript excerpts offline."""

import argparse
import json
import math
import re
import unicodedata
from pathlib import Path

from render import entries, field, index_assets, note_html


def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def figures(article):
    if "cover" in article:
        yield article["cover"]
    for block in entries(article, "blocks"):
        if block.get("type") == "image":
            yield block


def check_figures(article, manifest, directory):
    assets = index_assets(manifest, directory)
    pages = {item["id"]: item.get("slide") for item in manifest["assets"]}
    used = set()
    for figure in figures(article):
        identifier = field(figure, "asset")
        if identifier not in assets:
            raise ValueError(f"unknown asset {identifier}")
        kind, path = assets[identifier]
        if path in used:
            raise ValueError(f"duplicate figure {identifier}")
        used.add(path)
        if not path.is_file():
            raise ValueError(f"missing image for {identifier}")
        field(figure, "alt")
        source = field(figure, "source")
        if kind == "slide":
            page = pages[identifier]
            if type(page) is not int or page < 1:
                raise ValueError(f"missing slide number for {identifier}")
            if not re.search(rf"(?<![a-z0-9])slide\s+0*{page}(?![a-z0-9])", source, re.I):
                raise ValueError(f"source for {identifier} must include Slide {page}")
        elif not re.search(rf"(?<![\w-]){re.escape(identifier)}(?![\w-])", source, re.ASCII):
            raise ValueError(f"source must include {identifier}")
    return len(used)


def check_structure(article):
    field(article, "kicker")
    field(article, "title")
    if "byline" in article:
        field(article, "byline")
    if "lang" in article and not re.fullmatch(r"[a-zA-Z]{2,8}(?:-[a-zA-Z0-9]{1,8})*",
                                               field(article, "lang")):
        raise ValueError("expected a language tag for lang")
    linked = [field(article, "dek")]
    blocks = entries(article, "blocks")
    if not blocks:
        raise ValueError("expected at least one block")
    for n, block in enumerate(blocks, 1):
        kind = field(block, "type")
        if kind == "image":
            continue
        if kind not in ("p", "h2", "quote"):
            raise ValueError(f"unknown block type {kind}")
        if kind == "h2" and (n == len(blocks) or blocks[n].get("type") == "h2"):
            raise ValueError(f"h2 at block {n} has no content")
        linked.append(field(block, "text"))
        if "source" in block:
            linked.append(field(block, "source"))
    for image in figures(article):
        linked.extend((field(image, "caption"), field(image, "source")))
    notes = entries(article, "notes")
    for n, note in enumerate(notes, 1):
        note_html(note, n)
    used = set(re.findall(r"\[([0-9]+)\]", "\n".join(linked)))
    available = {str(i + 1) for i in range(len(notes))}
    if used - available:
        raise ValueError(f"missing note for [{min(used - available)}]")
    if available - used:
        raise ValueError(f"unused note [{min(available - used)}]")


def check_translation(article, original):
    def structure(draft):
        return {
            "block types": [field(item, "type") for item in entries(draft, "blocks")],
            "figure order": [field(item, "asset") for item in figures(draft)],
            "note URLs": [item.get("url") for item in entries(draft, "notes")],
        }
    expected = structure(original)
    for label, values in structure(article).items():
        if values != expected[label]:
            raise ValueError(f"{label} differ from the original")


def normalized(text):
    text = unicodedata.normalize("NFKC", text).casefold()
    return "".join(char for char in text if not char.isspace()
                   and not unicodedata.category(char).startswith("P"))


def check_evidence(article, manifest, directory):
    evidence = entries(article, "evidence") if "evidence" in article else []
    if not evidence:
        return 0
    audio = manifest.get("audio")
    duration = audio.get("duration_seconds") if isinstance(audio, dict) else None
    if type(duration) not in (int, float) or not math.isfinite(duration) or duration <= 0:
        raise ValueError("evidence requires audio.duration_seconds")
    path = directory / "transcript.txt"
    if not path.is_file() or path.is_symlink():
        raise ValueError("evidence requires a prepared transcript.txt")
    transcript = normalized(path.read_text(encoding="utf-8-sig"))
    body = [normalized(item["text"]) for item in article["blocks"] if item["type"] in ("p", "quote")]
    for n, item in enumerate(evidence, 1):
        timestamp = field(item, "at")
        match = re.fullmatch(r"(?:(\d+):)?([0-5]\d):([0-5]\d)", timestamp)
        if not match:
            raise ValueError(f"expected HH:MM:SS timestamp for evidence {n}")
        hours, minutes, seconds = map(int, match.groups("0"))
        if hours * 3600 + minutes * 60 + seconds > duration:
            raise ValueError(f"evidence {n} exceeds audio duration")
        excerpt = normalized(field(item, "text"))
        if not excerpt or not any(excerpt in paragraph for paragraph in body):
            raise ValueError(f"evidence {n} not found in article body")
        if excerpt not in transcript:
            raise ValueError(f"evidence {n} not found in transcript")
    return len(evidence)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--article", required=True, type=Path, help="article JSON")
    parser.add_argument("--manifest", required=True, type=Path, help="prepared manifest JSON")
    parser.add_argument("--original", type=Path, help="original article JSON for translation checks")
    args = parser.parse_args()
    try:
        article = load(args.article)
        manifest = load(args.manifest)
        directory = args.manifest.resolve().parent
        check_structure(article)
        count = check_figures(article, manifest, directory)
        if args.original:
            check_translation(article, load(args.original))
        excerpts = check_evidence(article, manifest, directory)
    except (OSError, ValueError, RuntimeError, OverflowError) as error:
        parser.error(str(error))
    totals = [(len(article["blocks"]), "block"), (count, "figure"),
              (len(article["notes"]), "note"), (excerpts, "evidence excerpt")]
    print("OK: " + ", ".join(f"{n} {name}{'' if n == 1 else 's'}" for n, name in totals) + ".")
    if excerpts:
        print("Checked excerpt text and recording bounds only. Confirm timing by listening.")


if __name__ == "__main__":
    main()
