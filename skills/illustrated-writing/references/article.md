# Portable article

Write UTF-8 JSON with plain text in every field. The renderer escapes markup. Working plans, transcript segments and rejected images stay outside the reader's copy.

```json
{
  "lang": "en",
  "kicker": "Field notes",
  "title": "What the tide left behind",
  "dek": "A line of shells records the reach of the water.",
  "cover": {
    "asset": "photo-001",
    "caption": "The shell line follows the curve of the shore.",
    "alt": "A white arc of shells on dark sand",
    "source": "Field photograph · photo-001"
  },
  "blocks": [
    {"type": "p", "text": "The morning survey began at the first bend.[1]"},
    {"type": "h2", "text": "Reading the line"},
    {"type": "p", "text": "Beyond the bend, the shells petered out."},
    {"type": "image", "asset": "slide-003", "caption": "The survey ends at the bend.", "alt": "A shore map with a dotted line along the bay", "source": "Slide 3 · Survey map"}
  ],
  "notes": [{"text": "Survey log, entry 3."}]
}
```

This is a fictitious format example. Replace every field with supported material.

- Use an optional string `byline` only for an authorized credit. Omit `cover` for a text-only piece. No nulls or empty placeholders.
- `blocks` is ordered. Use `p`, `h2`, `image`, or `quote`. A quote has `text` and can have `source` for speaker and recording time. Give prose a chance to explain the figure.
- Every image including the cover needs a distinct existing `asset`, a short descriptive `alt`, a `caption` and a `source`. Include the exact photo ID or the original page as `Slide 3` in credits. Preserve provenance when translating.
- Cite notes in the text or caption with [1], [2] in order. Each note needs `text` and can have an absolute HTTP(S) `url`. Use an empty `notes` array for an article without notes.
- For recording quotes include a top-level `evidence` array such as `[{"text":"The water reached the bend","at":"00:03:15"}]`. Use the elapsed time at which the excerpt can be heard. The checker compares text and recording bounds. The renderer omits this private array.
