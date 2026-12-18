# Deliver privately

Write a new UTF-8 [article](../references/article.md) and keep the prepared media directory intact. From the skill directory run the following commands with the host's local paths (adding `--mode recap` for `Recap` pieces).

```sh
python3 scripts/check.py --mode recap --article work/draft.json --manifest work/media/manifest.json
python3 scripts/render.py --article work/draft.json --manifest work/media/manifest.json --out work/story.html
```

Omit `--mode recap` for standalone `Article` drafts that allow captioned photographs or colon titles. You can also run `python3 scripts/check.py --mode recap --article work/draft.md` directly on a Markdown or HTML `Recap` draft. For a translation add `--original work/first.json` to the checker. For a JSON piece without media use a manifest containing `{"assets":[]}`. The renderer needs Pillow for images. Choose a new output path on every revision.

Open the HTML offline at desktop and mobile widths. Check the opening view, body, data/slide captions, uncaptioned room photos, keyboard zoom, source anchors, and the closing line. For PDF, print the HTML to A4 with browser headers disabled and inspect each page for split figures, orphan headings, and clipping.

Return the finished copy first. Describe gaps, editorial substitutions, or unresolved rights separately. Hand off an editable copy only to its owner. When the owner explicitly requests a private draft destination, use the host's authorized draft tool and verify the returned draft. Publication is a separate decision.
