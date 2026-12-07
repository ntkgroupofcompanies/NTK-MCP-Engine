#!/usr/bin/env python3
"""
BIGWIZ CARTOON STORIES — All-in-One Voiceover, Word Alignment & Dialogue-Span Sync Engine
Pure Python + FFmpeg (zero pydub required).

Supports:
  1. --engine edge    : 100% Free Microsoft Neural voices + exact WordBoundary timestamps
  2. --engine gemini  : Expressive Gemini 3.8 Flash TTS (`gemini-3.8-flash-tts`) via google-genai SDK
  3. --engine sapi/say: 100% Offline OS fallback (Windows SAPI / macOS say)
  4. --audio FILE     : Bring-Your-Own MP3/WAV/M4A with automatic local `faster-whisper` word sync!

Automatically strips `[SPEAKER: char_id]` script tags before TTS and maps them onto exact
word timestamps to produce `dialogue_spans` for strict dialogue-only lip-sync!
"""
from __future__ import annotations

import argparse
import asyncio
import base64
import difflib
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

import numpy as np

EDGE_VOICE_PRESETS = {
    "storyteller-male": "en-US-ChristopherNeural",
    "energetic-male": "en-US-AndrewNeural",
    "friendly-male": "en-US-BrianNeural",
    "dramatic-male": "en-US-GuyNeural",
    "british-narrator": "en-GB-RyanNeural",
    "storyteller-female": "en-US-AriaNeural",
    "energetic-female": "en-US-AvaNeural",
    "british-female": "en-GB-SoniaNeural",
}

GEMINI_VOICE_PRESETS = {
    "storyteller-male": "Charon",
    "energetic-male": "Puck",
    "dramatic-male": "Fenrir",
    "storyteller-female": "Kore",
    "energetic-female": "Aoede",
}


def ffmpeg_to_wav(src: Path, dst_wav: Path, sr: int = 44100) -> float:
    dst_wav.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-i", str(src), "-ac", "1", "-ar", str(sr), "-c:a", "pcm_s16le", str(dst_wav),
    ]
    subprocess.run(cmd, check=True)
    with wave.open(str(dst_wav), "rb") as wf:
        return wf.getnframes() / float(wf.getframerate())


def parse_script_with_speakers(raw_script: str) -> tuple[str, list[dict]]:
    """
    Parse optional `[SPEAKER: char_id] "..."` tags from script lines.
    Returns:
      clean_text: narration text with speaker tags stripped cleanly
      speaker_blocks: [{"char": char_id, "line": line_text, "tokens": [...]}]
    """
    clean_lines: list[str] = []
    speaker_blocks: list[dict] = []
    tag_re = re.compile(r"^\s*\[SPEAKER:\s*([A-Za-z0-9_\-]+)\]\s*(.+)$", re.IGNORECASE)

    for ln in raw_script.splitlines():
        s = ln.strip()
        if not s:
            continue
        m = tag_re.match(s)
        if m:
            char_id = m.group(1).strip()
            spoken = m.group(2).strip()
            clean_lines.append(spoken)
            toks = [re.sub(r"[^a-z0-9]", "", t.lower()) for t in spoken.split()]
            toks = [t for t in toks if t]
            if toks:
                speaker_blocks.append({"char": char_id, "line": spoken.strip('"').strip("'"), "tokens": toks})
        else:
            clean_lines.append(s)

    return "\n".join(clean_lines), speaker_blocks


def match_dialogue_spans(words: list[dict], speaker_blocks: list[dict]) -> list[dict]:
    """Locate each tagged speaker line inside the timestamped word sequence."""
    if not words or not speaker_blocks:
        return []
    norm_words = [re.sub(r"[^a-z0-9]", "", str(w.get("text", "")).lower()) for w in words]
    spans: list[dict] = []
    cursor = 0

    for blk in speaker_blocks:
        target = blk["tokens"]
        tlen = len(target)
        if tlen == 0:
            continue

        best_score = -1.0
        best_range = None
        # Sliding window search forward from cursor (with slight slack)
        search_start = max(0, cursor - 2)
        for i in range(search_start, max(search_start + 1, len(norm_words) - tlen + 1)):
            win = [t for t in norm_words[i : i + tlen] if t]
            if not win:
                continue
            sm = difflib.SequenceMatcher(None, target, win)
            score = sm.ratio()
            if score > best_score:
                best_score = score
                best_range = (i, min(len(words) - 1, i + tlen - 1))
            if score >= 0.96:
                break

        if best_range and best_score >= 0.55:
            i0, i1 = best_range
            spans.append({
                "char": blk["char"],
                "start": round(float(words[i0]["start"]), 3),
                "end": round(float(words[i1]["end"]), 3),
                "line": blk["line"],
                "confidence": round(best_score, 2),
            })
            cursor = i1 + 1
    return spans


def compute_rms_envelope(wav_path: Path, fps: int = 24) -> tuple[float, list[float], list[dict]]:
    with wave.open(str(wav_path), "rb") as wf:
        sr = wf.getframerate()
        n = wf.getnframes()
        raw = np.frombuffer(wf.readframes(n), dtype=np.int16).astype(np.float32) / 32768.0
    duration = n / float(sr)
    hop = max(1, int(round(sr / float(fps))))
    rms_vals = []
    for i in range(0, len(raw), hop):
        chunk = raw[i : i + hop]
        rms_vals.append(float(np.sqrt(np.mean(chunk * chunk))) if len(chunk) else 0.0)
    arr = np.array(rms_vals, dtype=np.float32)
    peak = max(float(np.percentile(arr, 96)) if len(arr) else 1.0, 1e-4)
    norm = np.clip(arr / peak, 0.0, 1.0)
    norm = np.where(norm < 0.06, 0.0, norm)
    envelope = [round(float(v), 3) for v in norm]

    # Silence-split spoken phrases (gap >= 0.28s)
    active = norm > 0.07
    min_gap = max(2, int(round(0.28 * fps)))
    phrases = []
    in_seg, seg_start, sil_run = False, 0, 0
    for idx, on in enumerate(active):
        if on:
            if not in_seg:
                in_seg, seg_start = True, idx
            sil_run = 0
        elif in_seg:
            sil_run += 1
            if sil_run >= min_gap:
                seg_end = idx - sil_run + 1
                if seg_end > seg_start:
                    phrases.append({"start": round(seg_start / fps, 3), "end": round(seg_end / fps, 3)})
                in_seg, sil_run = False, 0
    if in_seg:
        phrases.append({"start": round(seg_start / fps, 3), "end": round(len(active) / fps, 3)})
    return round(duration, 3), envelope, phrases


def align_words_faster_whisper(wav_path: Path, model_size: str = "tiny") -> list[dict]:
    from faster_whisper import WhisperModel  # type: ignore

    model = WhisperModel(model_size, device="cpu", compute_type="int8")
    segments, _info = model.transcribe(str(wav_path), word_timestamps=True, vad_filter=True)
    words: list[dict] = []
    for seg in segments:
        if not seg.words:
            continue
        for wd in seg.words:
            txt = str(wd.word).strip()
            if txt:
                words.append({
                    "text": txt,
                    "start": round(float(wd.start), 3),
                    "end": round(float(wd.end), 3),
                })
    return words


def align_words_script_guided(clean_text: str, duration: float, phrases: list[dict]) -> list[dict]:
    """Distribute script words across detected active speech phrases (fallback when Whisper unavailable)."""
    tokens = [t for t in re.split(r"\s+", clean_text.strip()) if t]
    if not tokens or duration <= 0:
        return []
    weights = [
        max(2, len(re.sub(r"[^A-Za-z0-9]", "", t)))
        + (4 if re.search(r"[.!?]$", t) else (2 if re.search(r"[,;:]$", t) else 0))
        for t in tokens
    ]
    active_spans = phrases if phrases else [{"start": 0.05, "end": max(0.2, duration - 0.05)}]
    total_active = sum(max(0.05, p["end"] - p["start"]) for p in active_spans)
    total_w = float(sum(weights))

    # Map cumulative weight onto active speech time
    words: list[dict] = []
    cum_t = 0.0

    def map_active_time(at: float) -> float:
        acc = 0.0
        for sp in active_spans:
            sp_d = max(0.05, sp["end"] - sp["start"])
            if at <= acc + sp_d:
                return sp["start"] + (at - acc)
            acc += sp_d
        return active_spans[-1]["end"]

    for tok, wt in zip(tokens, weights):
        dur = total_active * (wt / total_w)
        st = map_active_time(cum_t)
        en = map_active_time(cum_t + dur * 0.92)
        words.append({"text": tok, "start": round(st, 3), "end": round(max(st + 0.06, en), 3)})
        cum_t += dur
    return words


def fmt_srt_time(sec: float) -> str:
    ms = int(round(max(0.0, sec) * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def build_srt(words: list[dict], max_words: int = 5) -> str:
    if not words:
        return ""
    cues, buf = [], []
    for w in words:
        buf.append(w)
        if len(buf) >= max_words or re.search(r"[.!?]$", str(w["text"])):
            cues.append((buf[0]["start"], buf[-1]["end"], " ".join(str(x["text"]) for x in buf)))
            buf = []
    if buf:
        cues.append((buf[0]["start"], buf[-1]["end"], " ".join(str(x["text"]) for x in buf)))
    return "\n".join(
        f"{i}\n{fmt_srt_time(st)} --> {fmt_srt_time(en)}\n{txt}\n"
        for i, (st, en, txt) in enumerate(cues, start=1)
    )


async def run_edge_tts(text: str, voice: str, rate: str, pitch: str, out_mp3: Path) -> list[dict]:
    import edge_tts

    try:
        comm = edge_tts.Communicate(text, voice=voice, rate=rate, pitch=pitch, boundary="WordBoundary")
    except TypeError:
        comm = edge_tts.Communicate(text, voice=voice, rate=rate, pitch=pitch)

    words: list[dict] = []
    with open(out_mp3, "wb") as f:
        async for chunk in comm.stream():
            ctype = chunk.get("type")
            if ctype == "audio":
                f.write(chunk["data"])
            elif ctype == "WordBoundary":
                st = chunk["offset"] / 10_000_000.0
                dur = chunk["duration"] / 10_000_000.0
                words.append({"text": chunk["text"], "start": round(st, 3), "end": round(st + dur, 3)})
    return words


def run_gemini_tts(text: str, voice: str, model: str, out_raw: Path) -> Path:
    """Generate expressive TTS via current Gemini 3.8 Flash TTS Interactions API."""
    from google import genai  # type: ignore

    client = genai.Client()
    voice_name = GEMINI_VOICE_PRESETS.get(voice, voice)
    interaction = client.interactions.create(
        model=model,
        input=text,
        response_format={"type": "audio"},
        generation_config={"speech_config": [{"voice": voice_name}]},
    )
    out_audio = getattr(interaction, "output_audio", None)
    if out_audio is None or not getattr(out_audio, "data", None):
        raise RuntimeError("Gemini TTS returned no output_audio payload.")

    raw_bytes = base64.b64decode(out_audio.data) if isinstance(out_audio.data, str) else bytes(out_audio.data)
    if raw_bytes[:4] == b"RIFF":
        out_raw.write_bytes(raw_bytes)
    else:
        # Wrap raw 24kHz 16-bit mono PCM into WAV
        with wave.open(str(out_raw), "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(24000)
            wf.writeframes(raw_bytes)
    return out_raw


def run_windows_sapi(text: str, out_wav: Path, rate: int = 1) -> None:
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as tf:
        tf.write(text)
        txt_path = tf.name
    try:
        ps = (
            "Add-Type -AssemblyName System.Speech; "
            "$s = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
            f"$s.Rate = {int(rate)}; "
            f"$s.SetOutputToWaveFile('{str(out_wav)}'); "
            f"$t = Get-Content -Raw -Encoding UTF8 '{txt_path}'; "
            "$s.Speak($t); $s.Dispose();"
        )
        subprocess.run(["powershell", "-NoProfile", "-Command", ps], check=True)
    finally:
        try:
            os.remove(txt_path)
        except OSError:
            pass


def run_macos_say(text: str, out_wav: Path, voice: str | None = None) -> None:
    aiff = out_wav.with_suffix(".aiff")
    cmd = ["say", "-o", str(aiff)]
    if voice:
        cmd += ["-v", voice]
    cmd.append(text)
    subprocess.run(cmd, check=True)
    ffmpeg_to_wav(aiff, out_wav)
    aiff.unlink(missing_ok=True)


def main() -> int:
    p = argparse.ArgumentParser(description="All-in-one voiceover & word-sync pipeline for BigWiz Cartoon Stories.")
    p.add_argument("--text", help="Direct narration script text")
    p.add_argument("--script-file", help="Path to script .txt (supports [SPEAKER: char_id] tags!)")
    p.add_argument("--audio", help="User-uploaded MP3/WAV/M4A voiceover file to sync")
    p.add_argument("--engine", choices=["auto", "edge", "gemini", "sapi", "say"], default="auto")
    p.add_argument("--voice", default="storyteller-male", help="Preset name or exact Edge/Gemini voice ID")
    p.add_argument("--gemini-model", default="gemini-3.8-flash-tts", help="Gemini TTS model (default: gemini-3.8-flash-tts)")
    p.add_argument("--rate", default="+4%", help="Edge-TTS speaking rate (e.g. +0%, +6%, -5%)")
    p.add_argument("--pitch", default="+0Hz", help="Edge-TTS pitch shift")
    p.add_argument("--align", choices=["auto", "faster-whisper", "script", "none"], default="auto", help="Word alignment mode for uploaded/non-Edge audio")
    p.add_argument("--whisper-model", default="tiny", help="faster-whisper model size (tiny/base/small)")
    p.add_argument("--fps", type=int, default=24, help="Envelope sample rate matching video FPS (default: 24)")
    p.add_argument("-o", "--out-dir", required=True, help="Output folder (writes voiceover.wav, voiceover.json, captions.srt)")
    p.add_argument("--list-voices", action="store_true", help="List voice presets and exit")
    args = p.parse_args()

    if args.list_voices:
        print(json.dumps({"edge": EDGE_VOICE_PRESETS, "gemini": GEMINI_VOICE_PRESETS}, indent=2))
        return 0

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    out_wav = out_dir / "voiceover.wav"
    out_json = out_dir / "voiceover.json"
    out_srt = out_dir / "captions.srt"

    raw_script = ""
    if args.script_file:
        raw_script = Path(args.script_file).read_text(encoding="utf-8")
    elif args.text:
        raw_script = args.text

    clean_text, speaker_blocks = parse_script_with_speakers(raw_script)
    words: list[dict] = []
    used_engine = "user-audio"
    align_used = "none"

    if args.audio:
        ffmpeg_to_wav(Path(args.audio), out_wav)
    else:
        if not clean_text:
            print("Error: Provide --text, --script-file, or --audio.", file=sys.stderr)
            return 2

        engine = args.engine
        if engine == "auto":
            try:
                import edge_tts  # noqa: F401
                engine = "edge"
            except ImportError:
                engine = "sapi" if platform.system() == "Windows" else ("say" if shutil.which("say") else "edge")

        used_engine = engine
        if engine == "edge":
            voice_id = EDGE_VOICE_PRESETS.get(args.voice, args.voice)
            tmp_mp3 = out_dir / "voiceover_raw.mp3"
            try:
                words = asyncio.run(run_edge_tts(clean_text, voice_id, args.rate, args.pitch, tmp_mp3))
                ffmpeg_to_wav(tmp_mp3, out_wav)
                align_used = "edge-word-boundary"
            except Exception as exc:
                print(f"[warn] edge-tts failed ({exc}); falling back to offline engine.", file=sys.stderr)
                if platform.system() == "Windows":
                    used_engine = "sapi-fallback"
                    run_windows_sapi(clean_text, out_wav)
                else:
                    raise
        elif engine == "gemini":
            raw_gem = out_dir / "voiceover_gemini_raw.wav"
            run_gemini_tts(clean_text, args.voice, args.gemini_model, raw_gem)
            ffmpeg_to_wav(raw_gem, out_wav)
        elif engine == "sapi":
            run_windows_sapi(clean_text, out_wav)
        elif engine == "say":
            run_macos_say(clean_text, out_wav, None if args.voice in EDGE_VOICE_PRESETS else args.voice)

    duration, envelope, phrases = compute_rms_envelope(out_wav, fps=args.fps)

    # Word-level alignment if not already provided by Edge-TTS
    if not words and args.align != "none":
        if args.align in ("auto", "faster-whisper"):
            try:
                words = align_words_faster_whisper(out_wav, model_size=args.whisper_model)
                align_used = f"faster-whisper-{args.whisper_model}"
            except Exception as exc:
                if args.align == "faster-whisper":
                    print(f"[warn] faster-whisper failed ({exc}); falling back to script alignment.", file=sys.stderr)
        if not words and clean_text:
            words = align_words_script_guided(clean_text, duration, phrases)
            align_used = "script-guided"

    dialogue_spans = match_dialogue_spans(words, speaker_blocks)
    srt_text = build_srt(words)
    if srt_text:
        out_srt.write_text(srt_text, encoding="utf-8")

    meta = {
        "engine": used_engine,
        "alignment": align_used,
        "voice": EDGE_VOICE_PRESETS.get(args.voice, args.voice) if used_engine == "edge" else args.voice,
        "audio_wav": str(out_wav),
        "srt_path": str(out_srt) if srt_text else None,
        "duration": duration,
        "envelope_fps": args.fps,
        "envelope": envelope,
        "phrases": phrases,
        "dialogue_spans": dialogue_spans,
        "words": words,
    }
    out_json.write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print(json.dumps({
        "engine": used_engine,
        "alignment": align_used,
        "duration": duration,
        "word_count": len(words),
        "phrase_count": len(phrases),
        "dialogue_span_count": len(dialogue_spans),
        "dialogue_spans": dialogue_spans,
        "audio_wav": str(out_wav),
        "meta_json": str(out_json),
        "srt": str(out_srt) if srt_text else None,
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
