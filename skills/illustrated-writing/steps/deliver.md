# Deliver privately

Write a new UTF-8 [article](../references/article.md) and keep the prepared media directory intact. From the skill directory run the following commands with the host's local paths.

```sh
python3 scripts/check.py --article work/draft.json --manifest work/media/manifest.json
python3 scripts/render.py --article work/draft.json --manifest work/media/manifest.json --out work/story.html
```

For a translation add `--original work/first.json` to the checker. For an article without media use a manifest containing `{"assets":[]}`. The renderer needs Pillow for images. Choose a new output path on every revision.

Open the HTML offline at desktop and mobile widths. Check the opening view, body, captions, keyboard zoom, source anchors and the last line. For PDF, print the HTML to A4 with browser headers disabled. Inspect each page for split figures, orphan headings and clipping.

Return the finished copy first. Describe gaps, editorial substitutions or unresolved rights separately. Hand off an editable copy only to its owner. When the owner explicitly requests a private draft destination, use the host's authorized draft tool and verify the returned draft. Publication is a separate decision.
