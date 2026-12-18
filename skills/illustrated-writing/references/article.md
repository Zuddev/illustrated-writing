# Portable article

Write UTF-8 JSON with plain text in every field. The renderer escapes markup. Working plans, transcript segments, and rejected images stay outside the reader's copy.

```json
{
  "lang": "en",
  "kicker": "Recap",
  "title": "When 7 a.m. is still night",
  "dek": "Circadian phase shifts outlast a single early alarm across three clinical cohorts.",
  "byline": "Speaker: Dr. Example · Editor: ZuChiangMai",
  "cover": {
    "asset": "photo-001",
    "alt": "Speaker standing beside a circadian phase diagram",
    "source": "Event photograph · photo-001"
  },
  "blocks": [
    {"type": "p", "text": "Conventional sleep advice treats wake time as a purely behavioral switch.[1]"},
    {"type": "h2", "text": "Melatonin clearance lags social dawn by two hours"},
    {"type": "p", "text": "Across the 54-participant crossover run, core temperature minima shifted gradually."},
    {"type": "image", "asset": "slide-003", "caption": "Phase response curve across 54 participants.", "alt": "Line chart comparing melatonin offset before and after light exposure", "source": "Slide 3 · Phase response"},
    {"type": "image", "asset": "photo-002", "alt": "Audience discussion with slide 3 projected on screen", "source": "Event photograph · photo-002"}
  ],
  "notes": [{"text": "Cohort protocol, entry 3."}]
}
```

This is a fictitious format example. Replace every field with supported material.

- Use an optional string `byline` for authorized credits (`Speaker` + `Editor` on a `Recap`, `Author` on an `Article`). Omit `cover` for a text-only piece. No nulls or empty placeholders.
- `blocks` is ordered. Use `p`, `h2`, `image`, or `quote`. A quote has `text` and optional `source` for speaker and recording time.
- Every image including the cover needs a distinct existing `asset`, a short descriptive `alt`, and a `source` (`Slide 3` for slides or exact `photo-NNN` ID for photos). Every `slide` figure requires a concise factual `caption`; on-site room `photo` figures omit `caption` in `Recap` pieces (rendering `<figure class="photo">` with zero visible `<figcaption>`), while `Article` pieces may optionally supply a `caption` on `photo` assets. Preserve provenance when translating.
- Cite notes in the text or visible captions with `[1]`, `[2]` in order. Each note needs `text` and can have an absolute HTTP(S) `url`. Use an empty `notes` array for a piece without notes.
- For recording quotes include a top-level `evidence` array such as `[{"text":"Core temperature minima shifted gradually","at":"00:03:15"}]`. Use the elapsed time at which the excerpt can be heard. The checker compares text and recording bounds; the renderer omits this private array.
