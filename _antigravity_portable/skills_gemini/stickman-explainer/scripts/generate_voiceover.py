#!/usr/bin/env python3
"""
STICKMAN EXPLAINER — 100% Free Voiceover Generator & Audio Analyzer
Produces:
  1. Voiceover WAV/MP3 audio
  2. Word-level / phrase-level timestamps JSON (for beat syncing & captions)
  3. Speech amplitude envelope JSON (10 fps energy values 0..1 for stickman talk-bounce!)
  4. SRT subtitle file

Modes:
  --engine edge   : Free Microsoft Neural voices via `edge-tts` (best quality + exact word timestamps!)
  --engine sapi   : Free built-in Windows PowerShell SAPI offline voice
  --engine piper  : Free offline neural Piper CLI voice
  --engine say    : Free built-in macOS `say` voice
  --audio FILE    : Analyze user's own free-tool audio (Google AI Studio, Clipchamp, ElevenLabs Free, Mic)
"""
from __future__ import annotations

import argparse
import asyncio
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

RECOMMENDED_EDGE_VOICES = {
    "energetic-male": "en-US-AndrewNeural",
    "friendly-male": "en-US-BrianNeural",
    "storyteller-male": "en-US-ChristopherNeural",
    "british-professor": "en-GB-RyanNeural",
    "energetic-female": "en-US-AvaNeural",
    "friendly-female": "en-US-AriaNeural",
    "british-female": "en-GB-SoniaNeural",
    "dramatic-male": "en-US-GuyNeural",
}


def ffmpeg_to_wav(src: Path, dst_wav: Path, sr: int = 44100) -> float:
    cmd = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-i", str(src), "-ac", "1", "-ar", str(sr), "-c:a", "pcm_s16le", str(dst_wav)
    ]
    subprocess.run(cmd, check=True)
    with wave.open(str(dst_wav), "rb") as wf:
        return wf.getnframes() / float(wf.getframerate())


def compute_speech_envelope(wav_path: Path, fps: int = 15) -> tuple[float, list[float], list[dict]]:
    """Compute normalized speech energy envelope (for stickman talk-bounce) and silence-split phrases."""
    with wave.open(str(wav_path), "rb") as wf:
        sr = wf.getframerate()
        n = wf.getnframes()
        raw = np.frombuffer(wf.readframes(n), dtype=np.int16).astype(np.float32) / 32768.0
    duration = n / float(sr)
    hop = max(1, int(sr / fps))
    rms_vals = []
    for i in range(0, len(raw), hop):
        chunk = raw[i : i + hop]
        rms = float(np.sqrt(np.mean(chunk * chunk))) if len(chunk) else 0.0
        rms_vals.append(rms)
    arr = np.array(rms_vals, dtype=np.float32)
    peak = float(np.percentile(arr, 96)) if len(arr) else 1.0
    peak = max(peak, 1e-4)
    norm = np.clip(arr / peak, 0.0, 1.0)
    # Gate very low floor noise
    norm = np.where(norm < 0.08, 0.0, norm)
    envelope = [round(float(v), 3) for v in norm]

    # Detect spoken phrase intervals from silence gaps >= 0.28s
    active = norm > 0.08
    min_gap = max(2, int(0.28 * fps))
    phrases = []
    in_seg = False
    seg_start = 0
    silence_run = 0
    for idx, is_on in enumerate(active):
        if is_on:
            if not in_seg:
                in_seg = True
                seg_start = idx
            silence_run = 0
        else:
            if in_seg:
                silence_run += 1
                if silence_run >= min_gap:
                    seg_end = idx - silence_run + 1
                    if seg_end > seg_start:
                        phrases.append({
                            "start": round(seg_start / fps, 3),
                            "end": round(seg_end / fps, 3),
                        })
                    in_seg = False
                    silence_run = 0
    if in_seg:
        phrases.append({
            "start": round(seg_start / fps, 3),
            "end": round(len(active) / fps, 3),
        })
    return round(duration, 3), envelope, phrases


def fmt_srt_time(sec: float) -> str:
    ms = int(round(max(0.0, sec) * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def build_srt_from_words(words: list[dict], max_words_per_cue: int = 5) -> str:
    if not words:
        return ""
    cues = []
    buf = []
    for w in words:
        buf.append(w)
        ends_sentence = bool(re.search(r"[.!?]$", w["text"]))
        if len(buf) >= max_words_per_cue or ends_sentence:
            cues.append((buf[0]["start"], buf[-1]["end"], " ".join(x["text"] for x in buf)))
            buf = []
    if buf:
        cues.append((buf[0]["start"], buf[-1]["end"], " ".join(x["text"] for x in buf)))

    lines = []
    for i, (st, en, txt) in enumerate(cues, start=1):
        lines.append(f"{i}\n{fmt_srt_time(st)} --> {fmt_srt_time(en)}\n{txt}\n")
    return "\n".join(lines)


def estimate_words_from_script(text: str, duration: float) -> list[dict]:
    tokens = [t for t in re.split(r"\s+", text.strip()) if t]
    if not tokens or duration <= 0:
        return []
    weights = [max(2, len(re.sub(r"[^A-Za-z0-9]", "", t))) + (4 if re.search(r"[.!?]$", t) else (2 if re.search(r"[,;:]$", t) else 0)) for t in tokens]
    total_w = float(sum(weights))
    t_cur = 0.08
    usable = max(0.2, duration - 0.16)
    out = []
    for tok, w in zip(tokens, weights):
        dur = usable * (w / total_w)
        out.append({"text": tok, "start": round(t_cur, 3), "end": round(t_cur + dur * 0.92, 3)})
        t_cur += dur
    return out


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
                start = chunk["offset"] / 10_000_000.0
                dur = chunk["duration"] / 10_000_000.0
                words.append({
                    "text": chunk["text"],
                    "start": round(start, 3),
                    "end": round(start + dur, 3),
                })
    return words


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


def run_piper(text: str, model_path: str, out_wav: Path) -> None:
    proc = subprocess.run(
        ["piper", "--model", model_path, "--output_file", str(out_wav)],
        input=text.encode("utf-8"),
        check=True,
    )
    _ = proc


def main() -> int:
    p = argparse.ArgumentParser(description="Generate or analyze free voiceover for STICKMAN EXPLAINER.")
    p.add_argument("--text", help="Script text to speak (or use --script-file)")
    p.add_argument("--script-file", help="Path to plain-text narration script")
    p.add_argument("--audio", help="Existing user voiceover audio file (mp3/wav/m4a) to analyze & sync")
    p.add_argument("--engine", choices=["auto", "edge", "sapi", "piper", "say"], default="auto")
    p.add_argument("--voice", default="energetic-male", help="Preset name or exact voice ID (e.g. en-US-AndrewMultilingualNeural)")
    p.add_argument("--rate", default="+4%", help="Edge-TTS speaking rate (e.g. +0%, +8%, -5%)")
    p.add_argument("--pitch", default="+0Hz", help="Edge-TTS pitch shift (e.g. +0Hz, +2Hz)")
    p.add_argument("--piper-model", help="Path to .onnx voice model when using --engine piper")
    p.add_argument("-o", "--out-dir", required=True, help="Output folder (writes voiceover.wav, voiceover.json, captions.srt)")
    p.add_argument("--list-voices", action="store_true", help="Print recommended free Edge-TTS voice presets")
    args = p.parse_args()

    if args.list_voices:
        print(json.dumps(RECOMMENDED_EDGE_VOICES, indent=2))
        return 0

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    out_wav = out_dir / "voiceover.wav"
    out_json = out_dir / "voiceover.json"
    out_srt = out_dir / "captions.srt"

    script_text = ""
    if args.script_file:
        script_text = Path(args.script_file).read_text(encoding="utf-8").strip()
    elif args.text:
        script_text = args.text.strip()

    words: list[dict] = []
    used_engine = "user-audio"

    if args.audio:
        ffmpeg_to_wav(Path(args.audio), out_wav)
    else:
        if not script_text:
            print("Error: Provide --text, --script-file, or --audio.", file=sys.stderr)
            return 2

        engine = args.engine
        if engine == "auto":
            try:
                import edge_tts  # noqa: F401
                engine = "edge"
            except ImportError:
                if platform.system() == "Windows":
                    engine = "sapi"
                elif platform.system() == "Darwin" and shutil.which("say"):
                    engine = "say"
                else:
                    print("Error: edge-tts not installed. Run `pip install edge-tts` or pass --audio.", file=sys.stderr)
                    return 3

        used_engine = engine
        if engine == "edge":
            voice_id = RECOMMENDED_EDGE_VOICES.get(args.voice, args.voice)
            tmp_mp3 = out_dir / "voiceover_raw.mp3"
            try:
                words = asyncio.run(run_edge_tts(script_text, voice_id, args.rate, args.pitch, tmp_mp3))
                ffmpeg_to_wav(tmp_mp3, out_wav)
            except Exception as e:
                print(f"[warn] edge-tts failed ({e}); falling back to offline engine.", file=sys.stderr)
                if platform.system() == "Windows":
                    used_engine = "sapi-fallback"
                    run_windows_sapi(script_text, out_wav)
                else:
                    raise
        elif engine == "sapi":
            run_windows_sapi(script_text, out_wav)
        elif engine == "say":
            run_macos_say(script_text, out_wav, None if args.voice in RECOMMENDED_EDGE_VOICES else args.voice)
        elif engine == "piper":
            if not args.piper_model:
                print("Error: --piper-model path required for piper engine.", file=sys.stderr)
                return 2
            run_piper(script_text, args.piper_model, out_wav)

    duration, envelope, phrases = compute_speech_envelope(out_wav, fps=15)
    if not words and script_text:
        words = estimate_words_from_script(script_text, duration)

    srt_text = build_srt_from_words(words)
    if srt_text:
        out_srt.write_text(srt_text, encoding="utf-8")

    meta = {
        "engine": used_engine,
        "voice": RECOMMENDED_EDGE_VOICES.get(args.voice, args.voice) if used_engine == "edge" else args.voice,
        "audio_wav": str(out_wav),
        "srt_path": str(out_srt) if srt_text else None,
        "duration": duration,
        "envelope_fps": 15,
        "envelope": envelope,
        "phrases": phrases,
        "words": words,
    }
    out_json.write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print(json.dumps({
        "engine": used_engine,
        "duration": duration,
        "word_count": len(words),
        "phrase_count": len(phrases),
        "audio_wav": str(out_wav),
        "meta_json": str(out_json),
        "srt": str(out_srt) if srt_text else None,
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
