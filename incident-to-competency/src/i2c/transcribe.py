"""Step 1: voice note -> transcript.

Runs OpenAI Whisper locally through sherpa-onnx, so audio never leaves the
machine. Long recordings are cut into short chunks and decoded twice with
shifted cut points; Whisper sometimes loops on noisy chunks ("pulpit pulpit
pulpit ..."), and the second pass fills those gaps.

Model download (once, ~560 MB):
  https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-whisper-turbo.tar.bz2
"""
from __future__ import annotations

import re
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path


@dataclass
class Segment:
    start: float  # seconds
    text: str
    quality: float  # 0..1, share of non-repeated words


def repetition_quality(text: str) -> float:
    """Share of words that are not part of a loop. 1.0 = clean, low = looping."""
    words = text.split()
    if not words:
        return 0.0
    return len(set(words)) / len(words) if len(words) > 6 else 1.0


def clean_loops(text: str, max_repeat: int = 2) -> str:
    """Collapse runs like 'a a a a a' or 'a b a b a b' left by decoder loops."""
    words = text.split()
    out: list[str] = []
    for w in words:
        if len(out) >= max_repeat and all(x == w for x in out[-max_repeat:]):
            continue
        out.append(w)
    s = " ".join(out)
    # collapse repeated bigrams
    s = re.sub(r"\b(\S+ \S+)( \1){2,}", r"\1", s)
    return s


def _to_wav(src: Path, dst: Path) -> None:
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-ar", "16000", "-ac", "1", str(dst)], check=True)


def _split(wav: Path, outdir: Path, seconds: int, offset: float) -> list[tuple[float, Path]]:
    outdir.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(offset), "-i", str(wav), "-f", "segment",
                    "-segment_time", str(seconds), str(outdir / "c%03d.wav")], check=True)
    files = sorted(outdir.glob("c*.wav"))
    return [(offset + i * seconds, f) for i, f in enumerate(files)]


def transcribe(audio: str | Path, model_dir: str | Path, language: str = "hi", chunk_s: int = 15,
               threads: int = 2) -> list[Segment]:
    """Two-pass chunked transcription. Returns segments sorted by start time,
    keeping the cleaner of two overlapping readings."""
    import sherpa_onnx
    import soundfile as sf

    model_dir = Path(model_dir)
    enc = next(model_dir.glob("*encoder.int8.onnx"))
    dec = next(model_dir.glob("*decoder.int8.onnx"))
    tok = next(model_dir.glob("*tokens.txt"))
    rec = sherpa_onnx.OfflineRecognizer.from_whisper(encoder=str(enc), decoder=str(dec), tokens=str(tok),
                                                     language=language, task="transcribe", num_threads=threads)
    segs: list[Segment] = []
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        wav = tmp / "audio.wav"
        _to_wav(Path(audio), wav)
        for pass_no, offset in enumerate((0.0, chunk_s / 2)):
            for start, f in _split(wav, tmp / f"p{pass_no}", chunk_s, offset):
                a, sr = sf.read(str(f), dtype="float32")
                st = rec.create_stream()
                st.accept_waveform(sr, a)
                rec.decode_stream(st)
                t = st.result.text.strip()
                segs.append(Segment(start, clean_loops(t), repetition_quality(t)))
    return merge_passes(segs, chunk_s)


def merge_passes(segs: list[Segment], chunk_s: int) -> list[Segment]:
    """Keep pass-1 segments, but replace a looping one with the overlapping
    pass-2 segment(s) when those are cleaner."""
    segs = sorted(segs, key=lambda s: s.start)
    primary = [s for s in segs if (s.start / chunk_s).is_integer()]
    shifted = [s for s in segs if not (s.start / chunk_s).is_integer()]
    out: list[Segment] = []
    for p in primary:
        if p.quality >= 0.5:
            out.append(p)
            continue
        cands = [s for s in shifted if abs(s.start - p.start) <= chunk_s / 2 and s.quality > p.quality]
        out.extend(cands or [p])
    # de-duplicate by start time
    seen, final = set(), []
    for s in sorted(out, key=lambda s: s.start):
        if s.start not in seen:
            seen.add(s.start)
            final.append(s)
    return final


def to_text(segments: list[Segment]) -> str:
    return "\n".join(f"[{int(s.start // 60):02d}:{int(s.start % 60):02d}] {s.text}" for s in segments if s.text)
