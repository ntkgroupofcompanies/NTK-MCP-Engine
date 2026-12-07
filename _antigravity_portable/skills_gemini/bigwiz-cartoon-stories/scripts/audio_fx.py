#!/usr/bin/env python3
"""
BIGWIZ CARTOON STORIES — Storytelling SFX Library, Music Bed Synthesizer & -14 LUFS Voice-Ducked Mixer
Pure NumPy + SciPy + FFmpeg. Zero API keys, zero downloads, zero copyright issues.

Includes 28+ storytelling & comedic diegetic SFX, 6 narrative music beds, and broadcast
-14 LUFS mastering with automatic sidechain ducking under the voiceover.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import wave
from pathlib import Path

import numpy as np
from scipy import signal

SR = 44100

AVAILABLE_SFX = (
    "pop", "boing", "whoosh", "whip", "swoosh_up", "swoosh_down", "slide_whistle",
    "impact", "boom", "cannon", "musket", "explosion", "sword_clash", "stamp",
    "suspense_sting", "pin_drop", "paper_flip", "coin_clink", "cash_register",
    "glass_clink", "clock_tick", "war_drum", "drum_roll", "water_splash",
    "ding", "sparkle", "buzzer", "record_scratch", "comic_rimshot", "sad_trombone",
)

AVAILABLE_MUSIC = (
    "historical_jaunt",
    "sneaky_scheme",
    "epic_march",
    "quirky_doc",
    "suspense_dark",
    "modern_story",
)


def write_wav(path: Path, data: np.ndarray, sr: int = SR) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    arr = np.asarray(data, dtype=np.float64)
    peak = float(np.max(np.abs(arr))) if len(arr) else 1.0
    if peak > 0.96:
        arr = arr / peak * 0.94
    pcm = np.clip(arr * 32767.0, -32768, 32767).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


def read_audio_mono(path: Path, sr: int = SR) -> np.ndarray:
    """Decode any WAV/MP3/M4A file into a float64 mono array at `sr` via ffmpeg."""
    cmd = [
        "ffmpeg", "-hide_banner", "-loglevel", "error",
        "-i", str(path), "-ac", "1", "-ar", str(sr), "-f", "s16le", "-",
    ]
    raw = subprocess.check_output(cmd)
    return np.frombuffer(raw, dtype=np.int16).astype(np.float64) / 32768.0


def _env_exp(n: int, attack: float = 0.008, decay: float = 5.0) -> np.ndarray:
    t = np.linspace(0.0, 1.0, n, endpoint=False)
    att = np.minimum(1.0, t / max(1e-4, attack))
    return att * np.exp(-decay * t)


def _lp(x: np.ndarray, cutoff: float, order: int = 2) -> np.ndarray:
    b, a = signal.butter(order, min(0.95, cutoff / (SR / 2.0)), btype="low")
    return signal.lfilter(b, a, x)


def _bp(x: np.ndarray, lo: float, hi: float, order: int = 2) -> np.ndarray:
    b, a = signal.butter(order, [max(0.001, lo / (SR / 2.0)), min(0.95, hi / (SR / 2.0))], btype="band")
    return signal.lfilter(b, a, x)


def _hp(x: np.ndarray, cutoff: float, order: int = 2) -> np.ndarray:
    b, a = signal.butter(order, max(0.001, cutoff / (SR / 2.0)), btype="high")
    return signal.lfilter(b, a, x)


def synth_sfx(name: str) -> np.ndarray:
    key = name.strip().lower().replace("-", "_")
    rng = np.random.default_rng(abs(hash(key)) % (2**32))

    if key == "pop":
        dur = 0.14
        t = np.linspace(0, dur, int(SR * dur), endpoint=False)
        f = 240 + 680 * np.exp(-t * 30)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * _env_exp(len(t), 0.02, 11.0) * 0.88

    if key == "boing":
        dur = 0.45
        t = np.linspace(0, dur, int(SR * dur), endpoint=False)
        f = 185 + 195 * (1 - np.exp(-t * 10)) + 48 * np.sin(2 * np.pi * 17 * t) * np.exp(-t * 4)
        ph = 2 * np.pi * np.cumsum(f) / SR
        return (0.76 * np.sin(ph) + 0.24 * np.sin(2 * ph)) * _env_exp(len(t), 0.015, 4.5) * 0.84

    if key in ("whoosh", "swoosh_up", "swoosh_down"):
        dur = 0.36
        n = int(SR * dur)
        t = np.linspace(0, dur, n, endpoint=False)
        noise = _bp(rng.standard_normal(n), 280, 2900, order=3)
        bell = np.sin(np.pi * (t / dur)) ** 1.6
        tf = (200 + 520 * (t / dur)) if key == "swoosh_up" else (580 - 380 * (t / dur))
        tone = np.sin(2 * np.pi * np.cumsum(tf) / SR) * 0.20
        return (noise * 0.92 + tone) * bell * 0.88

    if key == "whip":
        dur = 0.24
        n = int(SR * dur)
        t = np.linspace(0, dur, n, endpoint=False)
        sw = _bp(rng.standard_normal(n), 600, 5200, order=2) * np.sin(np.pi * (t / dur)) ** 2.0
        crack = rng.standard_normal(n) * np.exp(-np.abs(t - 0.14) * 140) * 1.4
        return np.tanh((sw * 0.8 + crack) * 1.2) * 0.86

    if key == "slide_whistle":
        dur = 0.48
        t = np.linspace(0, dur, int(SR * dur), endpoint=False)
        f = 520 + 980 * (t / dur) ** 1.3
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * _env_exp(len(t), 0.05, 3.2) * 0.72

    if key in ("impact", "boom"):
        dur = 0.58 if key == "boom" else 0.44
        n = int(SR * dur)
        t = np.linspace(0, dur, n, endpoint=False)
        f = (120 if key == "boom" else 155) * np.exp(-t * 8.5) + 34
        sub = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * (4.5 if key == "boom" else 6.5))
        thump = _lp(rng.standard_normal(n) * np.exp(-t * 36), 850) * 0.65
        return np.tanh((sub * 1.1 + thump) * 1.2) * 0.95

    if key in ("cannon", "explosion"):
        dur = 1.15 if key == "explosion" else 0.95
        n = int(SR * dur)
        t = np.linspace(0, dur, n, endpoint=False)
        sub = np.sin(2 * np.pi * np.cumsum(110 * np.exp(-t * 5.0) + 28) / SR) * np.exp(-t * 2.8)
        blast = _lp(rng.standard_normal(n), 1800) * np.exp(-t * (2.6 if key == "explosion" else 3.4))
        crack = _hp(rng.standard_normal(n), 1200) * np.exp(-t * 32) * 0.85
        return np.tanh((sub * 0.95 + blast * 0.9 + crack) * 1.35) * 0.95

    if key == "musket":
        dur = 0.42
        n = int(SR * dur)
        t = np.linspace(0, dur, n, endpoint=False)
        snap = _bp(rng.standard_normal(n), 900, 6800) * np.exp(-t * 28) * 1.3
        body = _lp(rng.standard_normal(n), 1100) * np.exp(-t * 9.5) * 0.85
        return np.tanh((snap + body) * 1.3) * 0.92

    if key == "sword_clash":
        dur = 0.65
        n = int(SR * dur)
        t = np.linspace(0, dur, n, endpoint=False)
        ratios = [1180, 1890, 2670, 3910, 5420]
        ring = sum((0.45 / (i + 1)) * np.sin(2 * np.pi * f * t) * np.exp(-t * (5.0 + i * 1.8)) for i, f in enumerate(ratios))
        scrape = _hp(rng.standard_normal(n), 2400) * np.exp(-t * 22) * 0.55
        return np.tanh((ring + scrape) * 1.2) * 0.88

    if key == "stamp":
        dur = 0.28
        n = int(SR * dur)
        t = np.linspace(0, dur, n, endpoint=False)
        thud = np.sin(2 * np.pi * np.cumsum(175 * np.exp(-t * 18) + 52) / SR) * np.exp(-t * 14)
        slap = _bp(rng.standard_normal(n), 300, 2400) * np.exp(-t * 38) * 0.9
        return np.tanh((thud + slap) * 1.3) * 0.92

    if key == "pin_drop":
        dur = 0.32
        t = np.linspace(0, dur, int(SR * dur), endpoint=False)
        ping = (0.7 * np.sin(2 * np.pi * 2450 * t) + 0.35 * np.sin(2 * np.pi * 4120 * t)) * np.exp(-t * 18)
        wood = np.sin(2 * np.pi * 340 * t) * np.exp(-t * 34) * 0.65
        return (ping * 0.75 + wood) * 0.88

    if key == "paper_flip":
        dur = 0.34
        n = int(SR * dur)
        t = np.linspace(0, dur, n, endpoint=False)
        rustle = _bp(rng.standard_normal(n), 1100, 6200, order=2)
        env = np.sin(np.pi * (t / dur)) ** 1.1 * (0.6 + 0.4 * np.sin(2 * np.pi * 16 * t))
        return rustle * env * 0.72

    if key in ("coin_clink", "cash_register"):
        dur = 0.62 if key == "cash_register" else 0.42
        n = int(SR * dur)
        t = np.linspace(0, dur, n, endpoint=False)
        y = np.zeros(n)
        hits = [(0.0, 2850, 4420), (0.09, 3150, 5120)] if key == "coin_clink" else [(0.0, 1480, 2960), (0.14, 2093, 4186)]
        for offset, f1, f2 in hits:
            st = int(offset * SR)
            rem = n - st
            if rem > 0:
                lt = np.linspace(0, rem / SR, rem, endpoint=False)
                y[st:] += (0.65 * np.sin(2 * np.pi * f1 * lt) + 0.35 * np.sin(2 * np.pi * f2 * lt)) * np.exp(-lt * 10.5)
        if key == "cash_register":
            mech = _bp(rng.standard_normal(n), 1600, 5500) * np.exp(-t * 32) * 0.45
            y += mech
        return np.tanh(y * 1.1) * 0.86

    if key == "glass_clink":
        dur = 0.55
        t = np.linspace(0, dur, int(SR * dur), endpoint=False)
        y = (0.6 * np.sin(2 * np.pi * 2210 * t) + 0.4 * np.sin(2 * np.pi * 3690 * t)) * np.exp(-t * 9.0)
        return y * 0.85

    if key == "clock_tick":
        dur = 0.08
        t = np.linspace(0, dur, int(SR * dur), endpoint=False)
        return (np.sin(2 * np.pi * 1850 * t) * 0.65 + np.sin(2 * np.pi * 920 * t) * 0.35) * np.exp(-t * 68) * 0.8

    if key == "war_drum":
        dur = 0.65
        n = int(SR * dur)
        t = np.linspace(0, dur, n, endpoint=False)
        body = np.sin(2 * np.pi * np.cumsum(92 * np.exp(-t * 7) + 46) / SR) * np.exp(-t * 5.2)
        skin = _bp(rng.standard_normal(n), 120, 950) * np.exp(-t * 20) * 0.55
        return np.tanh((body + skin) * 1.25) * 0.92

    if key == "drum_roll":
        dur = 0.88
        n = int(SR * dur)
        y = np.zeros(n)
        for k in range(14):
            st = int((k * 0.055) * SR)
            sn = min(int(0.09 * SR), n - st)
            if sn > 0:
                lt = np.linspace(0, sn / SR, sn, endpoint=False)
                hit = _bp(rng.standard_normal(sn), 450, 4200) * np.exp(-lt * 42) + np.sin(2 * np.pi * 195 * lt) * np.exp(-lt * 32) * 0.45
                y[st : st + sn] += hit * (0.4 + 0.6 * (k / 13.0))
        return np.tanh(y * 1.1) * 0.85

    if key == "water_splash":
        dur = 0.68
        n = int(SR * dur)
        t = np.linspace(0, dur, n, endpoint=False)
        plop = np.sin(2 * np.pi * np.cumsum(220 + 480 * np.exp(-t * 14)) / SR) * np.exp(-t * 12) * 0.5
        spray = _bp(rng.standard_normal(n), 550, 4600) * np.exp(-t * 4.5) * 0.9
        return np.tanh((plop + spray) * 1.1) * 0.85

    if key == "ding":
        dur = 0.72
        t = np.linspace(0, dur, int(SR * dur), endpoint=False)
        y = sum((0.6 / (i + 1)) * np.sin(2 * np.pi * f * t) * np.exp(-t * (4.4 + i * 2.0)) for i, f in enumerate((880.0, 1318.5, 1760.0)))
        return y * np.minimum(1.0, t / 0.006) * 0.88

    if key == "sparkle":
        dur = 0.56
        n = int(SR * dur)
        y = np.zeros(n)
        for idx, freq in enumerate((1046.5, 1318.5, 1568.0, 2093.0)):
            st = int(idx * 0.062 * SR)
            rem = n - st
            if rem > 0:
                lt = np.linspace(0, rem / SR, rem, endpoint=False)
                y[st:] += np.sin(2 * np.pi * freq * lt) * np.exp(-lt * 10.0) * 0.42
        return y

    if key == "buzzer":
        dur = 0.36
        t = np.linspace(0, dur, int(SR * dur), endpoint=False)
        y = 0.5 * signal.sawtooth(2 * np.pi * 138 * t) + 0.5 * signal.sawtooth(2 * np.pi * 147 * t)
        return _lp(y, 1150) * _env_exp(len(t), 0.02, 5.2) * 0.74

    if key == "record_scratch":
        dur = 0.38
        n = int(SR * dur)
        t = np.linspace(0, dur, n, endpoint=False)
        f = 780 - 610 * (t / dur) + 190 * np.sin(2 * np.pi * 18 * t)
        zip_sig = signal.sawtooth(2 * np.pi * np.cumsum(np.maximum(80, f)) / SR)
        grit = _bp(rng.standard_normal(n), 1400, 5200) * 0.45
        return _bp(zip_sig * 0.7 + grit, 350, 4800) * np.sin(np.pi * (t / dur)) ** 0.7 * 0.86

    if key == "suspense_sting":
        dur = 0.95
        t = np.linspace(0, dur, int(SR * dur), endpoint=False)
        # Dramatic minor-second / tritone orchestral stab
        freqs = (110.0, 155.56, 220.0, 233.08, 311.13)
        y = sum(signal.sawtooth(2 * np.pi * f * t) * (0.28 if i < 2 else 0.16) for i, f in enumerate(freqs))
        return _lp(y, 1900) * _env_exp(len(t), 0.015, 2.8) * 0.88

    if key == "comic_rimshot":
        dur = 0.72
        n = int(SR * dur)
        y = np.zeros(n)
        for off, pitch in ((0.0, 190.0), (0.15, 165.0)):
            st = int(off * SR)
            sn = min(int(0.14 * SR), n - st)
            lt = np.linspace(0, sn / SR, sn, endpoint=False)
            y[st : st + sn] += (_bp(rng.standard_normal(sn), 500, 3800) * 0.65 + np.sin(2 * np.pi * pitch * lt) * 0.5) * np.exp(-lt * 24)
        st = int(0.32 * SR)
        sn = n - st
        lt = np.linspace(0, sn / SR, sn, endpoint=False)
        cym = _hp(rng.standard_normal(sn), 3200) * np.exp(-lt * 5.2) * 0.75
        y[st:] += cym
        return np.tanh(y * 1.1) * 0.86

    if key == "sad_trombone":
        dur = 1.35
        n = int(SR * dur)
        y = np.zeros(n)
        notes = [(0.0, 0.28, 311.13), (0.30, 0.28, 293.66), (0.60, 0.28, 277.18), (0.90, 0.45, 261.63)]
        for st_s, d_s, f0 in notes:
            st = int(st_s * SR)
            sn = min(int(d_s * SR), n - st)
            lt = np.linspace(0, sn / SR, sn, endpoint=False)
            vib = 1.0 + (0.025 * np.sin(2 * np.pi * 6.5 * lt) if st_s > 0.8 else 0.0)
            drop = 1.0 - (0.08 * (lt / d_s) if st_s > 0.8 else 0.0)
            ph = 2 * np.pi * np.cumsum(f0 * vib * drop) / SR
            brass = _lp(signal.sawtooth(ph), 1350)
            y[st : st + sn] += brass * _env_exp(sn, 0.04, 2.2) * 0.62
        return y

    return synth_sfx("pop")


def synth_music_bed(duration: float, mood: str = "historical_jaunt") -> np.ndarray:
    """Synthesize a clean, narrative-friendly royalty-free music bed designed to sit under voiceover."""
    n = int(SR * max(1.0, duration))
    y = np.zeros(n, dtype=np.float64)

    presets = {
        "historical_jaunt": {
            "bpm": 116,
            "chords": [[293.66, 349.23, 440.00], [261.63, 329.63, 392.00], [233.08, 293.66, 349.23], [220.00, 277.18, 329.63]],
            "bass": [146.83, 130.81, 116.54, 110.00],
            "arp": [0, 2, 1, 2, 0, 1, 2, 1],
            "pluck_decay": 12.0,
            "perc": "jaunt",
        },
        "sneaky_scheme": {
            "bpm": 102,
            "chords": [[220.00, 261.63, 329.63], [220.00, 261.63, 311.13], [174.61, 220.00, 261.63], [164.81, 207.65, 246.94]],
            "bass": [110.00, 103.83, 87.31, 82.41],
            "arp": [0, 1, 2, 1, 0, 2, 1, 0],
            "pluck_decay": 15.0,
            "perc": "sneak",
        },
        "epic_march": {
            "bpm": 108,
            "chords": [[146.83, 220.00, 293.66], [116.54, 174.61, 233.08], [130.81, 196.00, 261.63], [110.00, 164.81, 220.00]],
            "bass": [73.42, 58.27, 65.41, 55.00],
            "arp": [0, 1, 2, 1, 2, 1, 0, 2],
            "pluck_decay": 7.5,
            "perc": "march",
        },
        "quirky_doc": {
            "bpm": 110,
            "chords": [[261.63, 329.63, 392.00], [220.00, 261.63, 329.63], [174.61, 220.00, 261.63], [196.00, 246.94, 293.66]],
            "bass": [130.81, 110.00, 87.31, 98.00],
            "arp": [0, 1, 2, 1, 0, 2, 1, 2],
            "pluck_decay": 10.0,
            "perc": "jaunt",
        },
        "suspense_dark": {
            "bpm": 84,
            "chords": [[164.81, 196.00, 246.94], [155.56, 196.00, 233.08], [146.83, 174.61, 220.00], [164.81, 196.00, 246.94]],
            "bass": [82.41, 77.78, 73.42, 82.41],
            "arp": [0, 1, 0, 2, 0, 1, 0, 2],
            "pluck_decay": 5.5,
            "perc": "pulse",
        },
        "modern_story": {
            "bpm": 118,
            "chords": [[293.66, 369.99, 440.00], [246.94, 293.66, 369.99], [196.00, 246.94, 293.66], [220.00, 277.18, 329.63]],
            "bass": [146.83, 123.47, 98.00, 110.00],
            "arp": [0, 2, 1, 2, 0, 1, 2, 1],
            "pluck_decay": 11.0,
            "perc": "jaunt",
        },
    }
    cfg = presets.get(mood, presets["historical_jaunt"])
    beat_sec = 60.0 / cfg["bpm"]
    step_sec = beat_sec / 2.0
    bar_sec = beat_sec * 4.0

    # Warm pad & pizzicato/upright bass
    bar_idx = 0
    while bar_idx * bar_sec < duration:
        st = int(bar_idx * bar_sec * SR)
        seg_n = min(int(bar_sec * SR), n - st)
        if seg_n <= 0:
            break
        t = np.linspace(0, seg_n / SR, seg_n, endpoint=False)
        chord = cfg["chords"][bar_idx % len(cfg["chords"])]
        pad_env = np.minimum(1.0, t / 0.22) * np.minimum(1.0, (seg_n / SR - t) / 0.22)
        pad = sum(np.sin(2 * np.pi * f * t) for f in chord) / len(chord)
        y[st : st + seg_n] += pad * pad_env * (0.26 if mood == "suspense_dark" else 0.16)

        bf = cfg["bass"][bar_idx % len(cfg["bass"])]
        bass_beats = (0.0, beat_sec, beat_sec * 2.0, beat_sec * 3.0) if cfg["perc"] in ("sneak", "march") else (0.0, beat_sec * 2.0)
        for bi, b_off in enumerate(bass_beats):
            bst = st + int(b_off * SR)
            bn = min(int(beat_sec * 0.9 * SR), n - bst)
            if bn > 0:
                bt = np.linspace(0, bn / SR, bn, endpoint=False)
                note = bf * (1.5 if (bi % 2 == 1 and cfg["perc"] == "sneak") else 1.0)
                y[bst : bst + bn] += (0.8 * np.sin(2 * np.pi * note * bt) + 0.2 * np.sin(4 * np.pi * note * bt)) * np.exp(-bt * 5.2) * 0.28
        bar_idx += 1

    # Pizzicato / marimba storytelling plucks + light rhythmic texture
    step_idx = 0
    while step_idx * step_sec < duration:
        st = int(step_idx * step_sec * SR)
        seg_n = min(int(0.42 * SR), n - st)
        if seg_n <= 0:
            break
        bar_i = (step_idx // 8) % len(cfg["chords"])
        chord = cfg["chords"][bar_i]
        nf = chord[cfg["arp"][step_idx % len(cfg["arp"])] % len(chord)] * (1.5 if mood == "epic_march" else 2.0)
        t = np.linspace(0, seg_n / SR, seg_n, endpoint=False)
        pluck = (0.72 * np.sin(2 * np.pi * nf * t) + 0.28 * np.sin(4 * np.pi * nf * t))
        pluck *= np.minimum(1.0, t / 0.005) * np.exp(-t * cfg["pluck_decay"])
        y[st : st + seg_n] += pluck * (0.10 if mood == "suspense_dark" else 0.18)

        # Light percussion
        if cfg["perc"] == "march" and step_idx % 2 == 0:
            sn = min(int(0.14 * SR), n - st)
            lt = np.linspace(0, sn / SR, sn, endpoint=False)
            y[st : st + sn] += np.sin(2 * np.pi * (88 * np.exp(-lt * 12) + 48) * lt) * np.exp(-lt * 12) * 0.16
        elif cfg["perc"] == "jaunt" and step_idx % 2 == 1:
            sn = min(int(0.05 * SR), n - st)
            rng = np.random.default_rng(step_idx + 101)
            y[st : st + sn] += rng.standard_normal(sn) * np.exp(-np.linspace(0, 1, sn) * 14) * 0.032
        step_idx += 1

    # Carve warmth so music sits politely underneath voiceover
    y = _lp(y, 3100, order=2)
    fi = min(int(0.45 * SR), n // 4)
    fo = min(int(0.90 * SR), n // 3)
    if fi > 0:
        y[:fi] *= np.linspace(0.0, 1.0, fi)
    if fo > 0:
        y[-fo:] *= np.linspace(1.0, 0.0, fo)
    return y


def build_sfx_track(cues: list[dict], duration: float) -> np.ndarray:
    n = int(SR * max(0.5, duration))
    mix = np.zeros(n, dtype=np.float64)
    cache: dict[str, np.ndarray] = {}
    for c in cues:
        t = float(c.get("t", 0.0))
        gain = float(c.get("gain", 0.58))
        file_ref = c.get("file")
        if file_ref and Path(file_ref).exists():
            ck = f"file:{file_ref}"
            if ck not in cache:
                cache[ck] = read_audio_mono(Path(file_ref), sr=SR)
            s = cache[ck]
        else:
            name = str(c.get("name", "pop"))
            if name not in cache:
                cache[name] = synth_sfx(name)
            s = cache[name]
        st = max(0, int(round(t * SR)))
        en = min(n, st + len(s))
        if en > st:
            mix[st:en] += s[: en - st] * gain
    return mix


def mix_master_audio(
    vo_wav: Path,
    out_wav: Path,
    duration: float,
    sfx_wav: Path | None = None,
    music_path: Path | None = None,
    music_gain_db: float = -17.0,
    sfx_gain_db: float = -2.0,
    duck_music: bool = True,
    target_lufs: float = -14.0,
) -> Path:
    """Mix VO + ducked music + selective diegetic SFX and normalize to -14 LUFS via ffmpeg."""
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    inputs = ["-i", str(vo_wav)]
    fg_parts = []
    mix_labels = ["[vo_clean]"]

    # Clean voiceover conditioning
    fg_parts.append("[0:a]aformat=sample_fmts=fltp:sample_rates=44100:channel_layouts=stereo,highpass=f=75[vo_pre]")
    if music_path and music_path.exists() and duck_music:
        fg_parts.append("[vo_pre]asplit=2[vo_clean][vo_sc]")
    else:
        fg_parts.append("[vo_pre]acopy[vo_clean]")

    idx = 1
    if music_path and music_path.exists():
        inputs += ["-stream_loop", "-1", "-t", f"{duration + 0.5:.3f}", "-i", str(music_path)]
        fg_parts.append(
            f"[{idx}:a]aformat=sample_fmts=fltp:sample_rates=44100:channel_layouts=stereo,"
            f"atrim=0:{duration:.3f},asetpts=PTS-STARTPTS,volume={music_gain_db:.1f}dB[mus_lvl]"
        )
        if duck_music:
            fg_parts.append(
                "[mus_lvl][vo_sc]sidechaincompress=threshold=0.03:ratio=4.5:attack=18:release=260:makeup=1[mus_out]"
            )
            mix_labels.append("[mus_out]")
        else:
            mix_labels.append("[mus_lvl]")
        idx += 1

    if sfx_wav and sfx_wav.exists():
        inputs += ["-i", str(sfx_wav)]
        fg_parts.append(
            f"[{idx}:a]aformat=sample_fmts=fltp:sample_rates=44100:channel_layouts=stereo,"
            f"volume={sfx_gain_db:.1f}dB[sfx_out]"
        )
        mix_labels.append("[sfx_out]")
        idx += 1

    if len(mix_labels) == 1:
        fg_parts.append(
            f"{mix_labels[0]}loudnorm=I={target_lufs:.1f}:TP=-1.5:LRA=11[master]"
        )
    else:
        fg_parts.append(
            f"{''.join(mix_labels)}amix=inputs={len(mix_labels)}:duration=first:normalize=0,"
            f"alimiter=limit=0.95,loudnorm=I={target_lufs:.1f}:TP=-1.5:LRA=11[master]"
        )

    cmd = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        *inputs,
        "-filter_complex", ";".join(fg_parts),
        "-map", "[master]",
        "-t", f"{duration:.3f}",
        "-c:a", "pcm_s16le",
        str(out_wav),
    ]
    subprocess.run(cmd, check=True)
    return out_wav


def main() -> int:
    p = argparse.ArgumentParser(description="SFX, music, and -14 LUFS mastering for BigWiz Cartoon Stories.")
    sub = p.add_subparsers(dest="cmd", required=True)

    p_list = sub.add_parser("list", help="List available SFX and music moods")
    _ = p_list

    p_sfx = sub.add_parser("sfx", help="Synthesize one SFX to WAV")
    p_sfx.add_argument("name")
    p_sfx.add_argument("out")

    p_mus = sub.add_parser("music", help="Synthesize a storytelling music bed to WAV")
    p_mus.add_argument("duration", type=float)
    p_mus.add_argument("out")
    p_mus.add_argument("--mood", default="historical_jaunt", choices=list(AVAILABLE_MUSIC))

    p_cues = sub.add_parser("cues", help="Render a cues JSON list into a full SFX track WAV")
    p_cues.add_argument("cues_json")
    p_cues.add_argument("duration", type=float)
    p_cues.add_argument("out")

    args = p.parse_args()
    if args.cmd == "list":
        print(json.dumps({"sfx": AVAILABLE_SFX, "music": AVAILABLE_MUSIC}, indent=2))
    elif args.cmd == "sfx":
        write_wav(Path(args.out), synth_sfx(args.name))
    elif args.cmd == "music":
        write_wav(Path(args.out), synth_music_bed(args.duration, args.mood))
    elif args.cmd == "cues":
        cues = json.loads(Path(args.cues_json).read_text(encoding="utf-8"))
        write_wav(Path(args.out), build_sfx_track(cues, args.duration))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
