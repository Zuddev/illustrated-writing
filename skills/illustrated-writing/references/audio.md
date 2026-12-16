# Prepare an offline listening transcript

Run the examples from the skill directory with a private working folder. Keep the original recording and any supplied transcript unchanged. If you already have matching WAV and JSON files, go straight to the merge.

## Make contiguous audio parts

Use FFmpeg and fresh directories. This example produces mono PCM WAV files of about five minutes each. Preserve silence and avoid overlapping cuts.

```sh
mkdir -p work/parts work/recognized
ffmpeg -n -i materials/recording.m4a -map 0:a:0 -ac 1 -ar 16000 -c:a pcm_s16le \
  -f segment -segment_time 300 -reset_timestamps 1 work/parts/part-%03d.wav
```

## Recognize each part locally

Use one installed CLI with trusted weights already on disk. Replace the example path with the actual checkpoint or model directory. Use a multilingual model for multilingual audio. If the weights are unavailable, keep the recording local and report the missing prerequisite.

[OpenAI Whisper](https://github.com/openai/whisper/blob/main/whisper/transcribe.py) accepts a [local checkpoint file](https://github.com/openai/whisper/blob/main/whisper/__init__.py) through `--model`.

```sh
whisper work/parts/*.wav --model ./models/whisper.pt --task transcribe \
  --output_format json --output_dir work/recognized --verbose False
```

For [MLX Whisper](https://github.com/ml-explore/mlx-examples/blob/main/whisper/mlx_whisper/cli.py), use a local MLX model directory and one invocation per part to keep output names distinct.

```sh
for wav in work/parts/*.wav
do
  HF_HUB_OFFLINE=1 mlx_whisper "$wav" --model ./models/whisper-mlx \
    --task transcribe --output-format json --output-dir work/recognized --verbose False
done
```

## Merge and check

Use Python 3.10+ with the standard library. Pair each `part-000.wav` with `part-000.json` containing a `segments` array with local `start`, `end` in seconds and `text`. Keep unrelated files out of both directories. A single pair can use any common stem. Multiple pairs need one consecutive numeric suffix series starting at 0 or 1.

```sh
python3 scripts/transcript.py --wav-dir work/parts --json-dir work/recognized \
  --out work/listening.txt --gap-seconds 30
```

Add `--duration-seconds` with the original recording's `audio.duration_seconds` from [media preparation](media-prep.md) to catch missing audio at either end. A discrepancy of at least one second prompts review. Missing pairs at the beginning or end can otherwise be indistinguishable from a shorter recording.

- Each line starts with `[HH:MM:SS]`. The script adds preceding WAV sample durations, then rounds the segment start down to a whole second. Silence counts toward the offset.
- Check stderr for uncovered intervals of at least 30 seconds by default, including the tail, and for parts with no usable text. A gap may be silence. Listen before treating it as missing speech.
- An end past the WAV boundary is clipped for coverage checks. Segments starting past the boundary are skipped and counted. Review those regions against the audio and original JSON.
- An unpaired file, missing interior number, invalid timestamp or existing output stops the merge. Fix the input or choose a new output path. Keep the listening transcript separate from the edited article and verify quotes against the recording.
