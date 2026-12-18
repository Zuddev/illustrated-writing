# Prepare lecture materials

Run from the skill directory with Python 3.10 or later. Choose a new or empty private destination outside the source folders. Supply any combination of the four input options.

```sh
python3 scripts/prepare.py \
  --deck materials/slides.pptx \
  --photos materials/photos \
  --audio materials/recording.m4a \
  --transcript materials/transcript.md \
  --out work/media
```

| Input | Local dependencies | Result |
| --- | --- | --- |
| PDF | Pillow and pypdfium2 | One PNG per page, 1920 pixels on the long edge, available text in the manifest, plus page aspect-ratio geometry (`width / height >= 1.25` marks landscape slide decks, including `.pptx.pdf` exports without `slides` in the filename) |
| PPTX | PDF dependencies plus LibreOffice with `soffice` or `libreoffice` on PATH and the deck fonts installed | PDF rendering of a temporary copy, including hidden slides |
| Photo directory | Pillow, plus pillow-heif for HEIC or HEIF | Full-size JPEG or transparent PNG copies, with orientation applied and embedded metadata removed |
| Recording | FFmpeg's `ffprobe` on PATH | Duration in `audio.duration_seconds`. The recording stays in place |
| Transcript | Standard library | Byte-for-byte copy of UTF-8 text or Markdown as `transcript.txt` |

For decks and common photo formats, install the Python dependencies in your environment with `python3 -m pip install Pillow pypdfium2`. Add `pillow-heif` when needed. The command itself runs locally and requires no network connection. LibreOffice runs in a temporary profile with macros and active content disabled. For a macro-enabled or externally linked presentation, supply a static PDF from the presenter.

## Review the output

1. Open the JPEG contact sheets under `contacts/`. Each thumbnail carries the ID from `manifest.json`. Slides follow page order. Photos follow a case-insensitive filename sort of regular JPEG, PNG, WebP, TIFF, HEIC and HEIF files directly in the directory. Hidden files, symlinks and subdirectories are skipped.
2. Open each candidate at its relative `assets[].path`. Check typography, legibility and cropping against the original. Font substitution and slide builds can change what appears. For a mismatch, use a PDF exported by the presenter. An empty `text` field can mean a slide is an image. The command performs no OCR or transcription.
3. Keep the manifest with its output directory. IDs such as `slide-001` and `photo-001` identify positions within this run. Check source filenames and SHA-256 hashes before reusing selections with a different input set. Recording duration alone cannot establish when a slide appeared.
4. Keep the source inventory, transcript and contact sheets private. Review consent and visible personal details for each selected photo before publication.

From the repository root, run `python3 -m unittest discover -s tests/illustrated_media -v`. Tests generate disposable inputs and skip unavailable tools. Install `python-pptx` to include the LibreOffice conversion test.
