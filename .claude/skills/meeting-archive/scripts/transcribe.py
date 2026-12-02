# /// script
# requires-python = ">=3.11"
# dependencies = ["openai>=2.0"]
# ///
"""Transcribe a video/audio file with speaker diarization via OpenAI (needs ffmpeg and OPENAI_API_KEY)."""

import argparse
import base64
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from openai import OpenAI

MODEL = "gpt-4o-transcribe-diarize"
CHUNK_SEC = 600
MAX_KNOWN_SPEAKERS = 4


def ffmpeg(*args: str) -> None:
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *args], check=True)


def duration_sec(path: Path) -> float:
    out = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(path)], capture_output=True, text=True).stderr
    for line in out.splitlines():
        if "Duration:" in line:
            h, m, s = line.split("Duration:")[1].split(",")[0].strip().split(":")
            return int(h) * 3600 + int(m) * 60 + float(s)
    raise RuntimeError(f"cannot read duration of {path}")


def extract_audio(video: Path, dst: Path, start: float = 0, length: float | None = None) -> None:
    # Mono 16kHz 48kbps mp3: ~22MB/hour, keeps each chunk far below the 25MB API limit.
    args = ["-ss", str(start), "-i", str(video)]
    if length:
        args += ["-t", str(length)]
    ffmpeg(*args, "-vn", "-ac", "1", "-ar", "16000", "-b:a", "48k", str(dst))


def data_url(path: Path) -> str:
    return "data:audio/mpeg;base64," + base64.b64encode(path.read_bytes()).decode()


def pick_references(segments, chunk_audio: Path, workdir: Path) -> dict[str, str]:
    """Longest segment per speaker (clipped to 2..10s) as a voice sample for the next chunks."""
    best = {}
    for s in segments:
        if s.end - s.start >= 2 and (s.speaker not in best or s.end - s.start > best[s.speaker].end - best[s.speaker].start):
            best[s.speaker] = s
    refs = {}
    for speaker, s in list(best.items())[:MAX_KNOWN_SPEAKERS]:
        clip = workdir / f"ref_{speaker}.mp3"
        ffmpeg("-ss", str(s.start), "-i", str(chunk_audio), "-t", str(min(s.end - s.start, 10)), str(clip))
        refs[speaker] = data_url(clip)
    return refs


def transcribe_chunk(client: OpenAI, audio: Path, language: str | None, refs: dict[str, str]):
    kwargs = {}
    if language:
        kwargs["language"] = language
    if refs:
        kwargs["known_speaker_names"] = list(refs)
        kwargs["known_speaker_references"] = list(refs.values())
    with audio.open("rb") as f:
        return client.audio.transcriptions.create(
            model=MODEL, file=f, response_format="diarized_json", chunking_strategy="auto", **kwargs
        ).segments


def ts(sec: float) -> str:
    sec = int(sec)
    return f"{sec // 3600:02d}:{sec % 3600 // 60:02d}:{sec % 60:02d}"


def render(segments: list[dict]) -> str:
    return "".join(f"{s['speaker']}: {s['text']}\n" for s in segments if s['text'])


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("video", type=Path)
    p.add_argument("-o", "--out-dir", type=Path, default=Path("transcripts"), help="output directory")
    p.add_argument("-l", "--language", help="ISO-639-1 code, e.g. en / de (auto-detect if omitted)")
    p.add_argument("--limit", type=float, help="transcribe only the first N seconds (for tests)")
    p.add_argument("--chunk", type=float, default=CHUNK_SEC, help="chunk length in seconds")
    a = p.parse_args()

    if not shutil.which("ffmpeg"):
        sys.exit("ffmpeg not found in PATH")
    total = duration_sec(a.video)
    if a.limit:
        total = min(total, a.limit)

    if not os.environ.get("OPENAI_API_KEY"):
        sys.exit("OPENAI_API_KEY is not set (run: source tools/env.sh)")
    client = OpenAI(timeout=300, max_retries=2)
    a.out_dir.mkdir(parents=True, exist_ok=True)
    out = a.out_dir / f"{a.video.stem}.txt"
    result, refs = [], {}
    with tempfile.TemporaryDirectory() as tmp:
        workdir = Path(tmp)
        start, i = 0.0, 0
        while start < total:
            length = min(a.chunk, total - start)
            chunk = workdir / f"chunk_{i:03d}.mp3"
            print(f"chunk {i}: {ts(start)} - {ts(start + length)}", file=sys.stderr)
            extract_audio(a.video, chunk, start, length)
            segments = transcribe_chunk(client, chunk, a.language, refs)
            # First chunk defines the speakers; later chunks are matched against their voice samples.
            if not refs:
                refs = pick_references(segments, chunk, workdir)
            result += [
                {"speaker": s.speaker, "start": start + s.start, "end": start + s.end, "text": s.text.strip()}
                for s in segments
            ]
            # Saved after every chunk so a failed API call keeps what is already transcribed.
            out.write_text(render(result))
            start += length
            i += 1

    print(f"saved: {out}", file=sys.stderr)


if __name__ == "__main__":
    main()
