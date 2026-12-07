#!/usr/bin/env python3
"""
STICKMAN EXPLAINER — 100% Free Procedural SFX & Royalty-Free Music Bed Generator
Zero API keys, zero downloads, zero copyright issues. Synthesizes crisp cartoon/explainer
sound effects and clean background music loops using numpy + scipy.
"""
from __future__ import annotations

import argparse
import json
import wave
from pathlib import Path

import numpy as np
from scipy import signal

SR = 44100


def write_wav(path: Path, data: np.ndarray) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    peak = float(np.max(np.abs(data))) if len(data) else 1.0
    if peak > 0.98:
        data = data / peak * 0.95
    pcm = np.clip(data * 32767.0, -32768, 32767).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())


def env_exp(n: int, attack: float = 0.008, decay: float = 5.0) -> np.ndarray:
    t = np.linspace(0, 1, n, endpoint=False)
    att = np.minimum(1.0, t / max(1e-4, attack))
    return att * np.exp(-decay * t)


def synth_sfx(name: str) -> np.ndarray:
    rng = np.random.default_rng(abs(hash(name)) % (2**32))

    if name == "pop":
        dur = 0.14
        t = np.linspace(0, dur, int(SR * dur), endpoint=False)
        f = 240 + 620 * np.exp(-t * 28)
        phase = 2 * np.pi * np.cumsum(f) / SR
        return np.sin(phase) * env_exp(len(t), 0.02, 11.0) * 0.85

    if name == "boing":
        dur = 0.42
        t = np.linspace(0, dur, int(SR * dur), endpoint=False)
        f = 190 + 180 * (1 - np.exp(-t * 10)) + 45 * np.sin(2 * np.pi * 16 * t) * np.exp(-t * 4)
        phase = 2 * np.pi * np.cumsum(f) / SR
        return (0.75 * np.sin(phase) + 0.25 * np.sin(2 * phase)) * env_exp(len(t), 0.015, 4.5) * 0.8

    if name in ("whoosh", "swoosh"):
        dur = 0.36
        n = int(SR * dur)
        t = np.linspace(0, dur, n, endpoint=False)
        noise = rng.standard_normal(n)
        b, a = signal.butter(3, [280 / (SR / 2), 2600 / (SR / 2)], btype="band")
        filt = signal.lfilter(b, a, noise)
        bell = np.sin(np.pi * (t / dur)) ** 1.6
        tone_f = 180 + 480 * (t / dur) if name == "swoosh" else 520 - 340 * (t / dur)
        tone = np.sin(2 * np.pi * np.cumsum(tone_f) / SR) * 0.18
        return (filt * 0.9 + tone) * bell * 0.85

    if name in ("chalk", "pencil", "scribble"):
        dur = 0.34
        n = int(SR * dur)
        t = np.linspace(0, dur, n, endpoint=False)
        noise = rng.standard_normal(n)
        b, a = signal.butter(2, [1400 / (SR / 2), 5500 / (SR / 2)], btype="band")
        scratch = signal.lfilter(b, a, noise)
        mod = 0.55 + 0.45 * np.sin(2 * np.pi * 24 * t)
        env = np.sin(np.pi * (t / dur)) ** 0.8
        return scratch * mod * env * 0.65

    if name in ("ding", "chime"):
        dur = 0.72
        t = np.linspace(0, dur, int(SR * dur), endpoint=False)
        freqs = (880.0, 1318.5, 1760.0) if name == "ding" else (659.25, 987.77, 1318.5)
        y = sum((0.6 / (i + 1)) * np.sin(2 * np.pi * f * t) * np.exp(-t * (4.5 + i * 2.0)) for i, f in enumerate(freqs))
        att = np.minimum(1.0, t / 0.006)
        return y * att * 0.85

    if name == "impact":
        dur = 0.45
        n = int(SR * dur)
        t = np.linspace(0, dur, n, endpoint=False)
        f = 140 * np.exp(-t * 9) + 38
        sub = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 6)
        click = rng.standard_normal(n) * np.exp(-t * 45) * 0.5
        b, a = signal.butter(2, 900 / (SR / 2), btype="low")
        return (sub * 0.9 + signal.lfilter(b, a, click)) * 0.95

    if name == "tick":
        dur = 0.06
        t = np.linspace(0, dur, int(SR * dur), endpoint=False)
        return np.sin(2 * np.pi * 1650 * t) * np.exp(-t * 70) * 0.7

    if name == "buzzer":
        dur = 0.32
        t = np.linspace(0, dur, int(SR * dur), endpoint=False)
        y = 0.5 * signal.sawtooth(2 * np.pi * 145 * t) + 0.5 * signal.sawtooth(2 * np.pi * 154 * t)
        b, a = signal.butter(2, 1100 / (SR / 2), btype="low")
        return signal.lfilter(b, a, y) * env_exp(len(t), 0.02, 5.5) * 0.65

    if name == "sparkle":
        dur = 0.55
        n = int(SR * dur)
        y = np.zeros(n, dtype=np.float64)
        notes = [1046.5, 1318.5, 1568.0, 2093.0]
        for idx, freq in enumerate(notes):
            st = int(idx * 0.065 * SR)
            rem = n - st
            if rem <= 0:
                continue
            t = np.linspace(0, rem / SR, rem, endpoint=False)
            y[st:] += np.sin(2 * np.pi * freq * t) * np.exp(-t * 10) * 0.35
        return y

    # Default clean pop
    return synth_sfx("pop")


def synth_music_bed(duration: float, mood: str = "curious") -> np.ndarray:
    """Generate a clean, non-fatiguing royalty-free explainer background loop."""
    n = int(SR * max(1.0, duration))
    y = np.zeros(n, dtype=np.float64)

    presets = {
        "curious": {
            "bpm": 106,
            "chords": [[261.63, 329.63, 392.00], [220.00, 261.63, 329.63], [174.61, 220.00, 261.63], [196.00, 246.94, 293.66]],
            "bass": [130.81, 110.00, 87.31, 98.00],
            "arp": [0, 1, 2, 1, 0, 2, 1, 2],
            "pluck_decay": 9.0,
        },
        "upbeat": {
            "bpm": 120,
            "chords": [[293.66, 369.99, 440.00], [246.94, 293.66, 369.99], [196.00, 246.94, 293.66], [220.00, 277.18, 329.63]],
            "bass": [146.83, 123.47, 98.00, 110.00],
            "arp": [0, 2, 1, 2, 0, 1, 2, 1],
            "pluck_decay": 11.0,
        },
        "dark-focus": {
            "bpm": 90,
            "chords": [[220.00, 261.63, 329.63], [174.61, 220.00, 261.63], [164.81, 196.00, 246.94], [196.00, 246.94, 293.66]],
            "bass": [110.00, 87.31, 82.41, 98.00],
            "arp": [0, 1, 0, 2, 0, 1, 2, 1],
            "pluck_decay": 6.5,
        },
        "lofi-paper": {
            "bpm": 86,
            "chords": [[261.63, 329.63, 392.00, 493.88], [220.00, 261.63, 329.63, 392.00], [174.61, 220.00, 261.63, 329.63], [196.00, 246.94, 293.66, 349.23]],
            "bass": [130.81, 110.00, 87.31, 98.00],
            "arp": [0, 1, 2, 3, 2, 1, 0, 2],
            "pluck_decay": 5.5,
        },
    }
    cfg = presets.get(mood, presets["curious"])
    beat_sec = 60.0 / cfg["bpm"]
    step_sec = beat_sec / 2.0  # eighth notes
    bar_sec = beat_sec * 4.0

    # Warm pad chords
    bar_idx = 0
    while bar_idx * bar_sec < duration:
        st = int(bar_idx * bar_sec * SR)
        seg_n = min(int(bar_sec * SR), n - st)
        if seg_n <= 0:
            break
        t = np.linspace(0, seg_n / SR, seg_n, endpoint=False)
        chord = cfg["chords"][bar_idx % len(cfg["chords"])]
        pad_env = np.minimum(1.0, t / 0.18) * np.minimum(1.0, (seg_n / SR - t) / 0.18)
        pad = sum(np.sin(2 * np.pi * f * t) for f in chord) / len(chord)
        y[st : st + seg_n] += pad * pad_env * 0.22

        # Soft bass pulse on beats 1 and 3
        bf = cfg["bass"][bar_idx % len(cfg["bass"])]
        for b_off in (0.0, beat_sec * 2.0):
            bst = st + int(b_off * SR)
            bn = min(int(beat_sec * 1.4 * SR), n - bst)
            if bn > 0:
                bt = np.linspace(0, bn / SR, bn, endpoint=False)
                y[bst : bst + bn] += np.sin(2 * np.pi * bf * bt) * np.exp(-bt * 3.2) * 0.26
        bar_idx += 1

    # Gentle marimba/kalimba plucks
    step_idx = 0
    while step_idx * step_sec < duration:
        st = int(step_idx * step_sec * SR)
        seg_n = min(int(0.45 * SR), n - st)
        if seg_n <= 0:
            break
        bar_i = (step_idx // 8) % len(cfg["chords"])
        chord = cfg["chords"][bar_i]
        note_f = chord[cfg["arp"][step_idx % len(cfg["arp"])] % len(chord)] * 2.0
        t = np.linspace(0, seg_n / SR, seg_n, endpoint=False)
        pluck = (0.75 * np.sin(2 * np.pi * note_f * t) + 0.25 * np.sin(4 * np.pi * note_f * t))
        pluck *= np.minimum(1.0, t / 0.005) * np.exp(-t * cfg["pluck_decay"])
        y[st : st + seg_n] += pluck * 0.16

        # Subtle brushed shaker on off-beats
        if step_idx % 2 == 1:
            sn = min(int(0.05 * SR), n - st)
            rng = np.random.default_rng(step_idx + 42)
            sh = rng.standard_normal(sn) * np.exp(-np.linspace(0, 1, sn) * 14) * 0.035
            y[st : st + sn] += sh
        step_idx += 1

    # Gentle low-pass so music never fights voiceover intelligibility
    b, a = signal.butter(2, 3400 / (SR / 2), btype="low")
    y = signal.lfilter(b, a, y)

    # Smooth fade-in and fade-out
    fi = min(int(0.4 * SR), n // 4)
    fo = min(int(0.8 * SR), n // 3)
    if fi > 0:
        y[:fi] *= np.linspace(0, 1, fi)
    if fo > 0:
        y[-fo:] *= np.linspace(1, 0, fo)
    return y


def mix_sfx_track(cues: list[dict], duration: float) -> np.ndarray:
    n = int(SR * max(0.5, duration))
    mix = np.zeros(n, dtype=np.float64)
    cache: dict[str, np.ndarray] = {}
    for c in cues:
        name = str(c.get("name", "pop"))
        t = float(c.get("t", 0.0))
        gain = float(c.get("gain", 0.55))
        if name not in cache:
            cache[name] = synth_sfx(name)
        s = cache[name]
        st = max(0, int(round(t * SR)))
        en = min(n, st + len(s))
        if en > st:
            mix[st:en] += s[: en - st] * gain
    return mix


def main() -> int:
    p = argparse.ArgumentParser(description="Free procedural SFX & music generator for STICKMAN EXPLAINER.")
    sub = p.add_subparsers(dest="cmd", required=True)

    p_sfx = sub.add_parser("sfx", help="Generate a single SFX wav")
    p_sfx.add_argument("name", help="pop|boing|whoosh|swoosh|chalk|pencil|ding|chime|impact|tick|buzzer|sparkle")
    p_sfx.add_argument("out", help="Output .wav path")

    p_mus = sub.add_parser("music", help="Generate a royalty-free music bed")
    p_mus.add_argument("duration", type=float, help="Duration in seconds")
    p_mus.add_argument("out", help="Output .wav path")
    p_mus.add_argument("--mood", default="curious", choices=["curious", "upbeat", "dark-focus", "lofi-paper"])

    p_mix = sub.add_parser("cues", help="Render a cues.json list into a full-length SFX WAV track")
    p_mix.add_argument("cues_json", help="Path to cues.json")
    p_mix.add_argument("duration", type=float, help="Total duration in seconds")
    p_mix.add_argument("out", help="Output .wav path")

    args = p.parse_args()
    if args.cmd == "sfx":
        write_wav(Path(args.out), synth_sfx(args.name))
    elif args.cmd == "music":
        write_wav(Path(args.out), synth_music_bed(args.duration, args.mood))
    elif args.cmd == "cues":
        cues = json.loads(Path(args.cues_json).read_text(encoding="utf-8"))
        write_wav(Path(args.out), mix_sfx_track(cues, args.duration))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
