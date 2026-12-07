"""Synthesize image-matched Lagos pedestrian open-air market ambient bed (ZERO vehicles/engines/horns)
plus crisp viral comedy SFX (bank alert chime, vinyl record scratch, cash-register cha-ching) at 48kHz stereo.
"""
from pathlib import Path
import numpy as np
from scipy.signal import butter, sosfilt
import wave

SR = 48000
SFX_DIR = Path(r"c:\Users\NTK\Projects\NTK MCP\AI-MICRO-DRAMA\preabeauty_street_talk_forgive_cheating_10m\04_audio\sfx")
SFX_DIR.mkdir(parents=True, exist_ok=True)


def write_wav(path: Path, stereo: np.ndarray) -> None:
    peak = np.max(np.abs(stereo)) + 1e-9
    if peak > 0.95:
        stereo = stereo * (0.95 / peak)
    pcm = np.clip(stereo * 32767.0, -32768, 32767).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())


rng = np.random.default_rng(42)

# 1. Pure Pedestrian Lagos Market Ambient Bed (48s stereo, ZERO traffic/engine/horns!)
# Soft overlapping crowd chatter formants (300-2400 Hz) + gentle air/footstep rustle + occasional distant cloth/basket shuffle
dur = 48.0
n = int(SR * dur)
t = np.arange(n) / SR

# Pink-ish base air (high-passed > 180Hz so ZERO engine/low traffic rumble!)
white_l = rng.standard_normal(n)
white_r = rng.standard_normal(n)
sos_chatter = butter(4, [240, 2600], btype="bandpass", fs=SR, output="sos")
bed_l = sosfilt(sos_chatter, white_l)
bed_r = sosfilt(sos_chatter, white_r)

# Modulate into natural crowd murmur syllables (multiple slow AM envelopes simulating overlapping voices)
murmur_l = np.zeros(n)
murmur_r = np.zeros(n)
for k in range(14):
    f_mod = rng.uniform(1.8, 5.5)
    ph = rng.uniform(0, 2 * np.pi)
    env = 0.5 + 0.5 * np.sin(2 * np.pi * f_mod * t + ph)
    env *= 0.6 + 0.4 * np.sin(2 * np.pi * rng.uniform(0.15, 0.55) * t + rng.uniform(0, 6.28))
    fc = rng.uniform(350, 1750)
    bw = rng.uniform(140, 320)
    sos_v = butter(2, [max(200, fc - bw / 2), min(3200, fc + bw / 2)], btype="bandpass", fs=SR, output="sos")
    src = sosfilt(sos_v, rng.standard_normal(n)) * env
    pan = rng.uniform(0.15, 0.85)
    murmur_l += src * (1.0 - pan) * 0.28
    murmur_r += src * pan * 0.28

# Subtle soft pedestrian footsteps / rustle bursts
steps_l = np.zeros(n)
steps_r = np.zeros(n)
sos_step = butter(2, [900, 4200], btype="bandpass", fs=SR, output="sos")
for s_t in np.arange(0.3, dur - 0.5, 0.42):
    jitter = rng.uniform(-0.08, 0.08)
    idx = int((s_t + jitter) * SR)
    L = int(0.065 * SR)
    if 0 <= idx and idx + L < n:
        burst = sosfilt(sos_step, rng.standard_normal(L)) * np.hanning(L) * rng.uniform(0.08, 0.22)
        pan = rng.uniform(0.2, 0.8)
        steps_l[idx:idx + L] += burst * (1 - pan)
        steps_r[idx:idx + L] += burst * pan

market_l = 0.14 * bed_l + murmur_l + 0.35 * steps_l
market_r = 0.14 * bed_r + murmur_r + 0.35 * steps_r
# Strict highpass at 200Hz so ZERO bass/engine rumble can ever exist
sos_hp = butter(4, 200, btype="highpass", fs=SR, output="sos")
market = np.stack([sosfilt(sos_hp, market_l), sosfilt(sos_hp, market_r)], axis=1)
market = market / (np.max(np.abs(market)) + 1e-9) * 0.45
write_wav(SFX_DIR / "sfx_04_lagos_market_pedestrian_bed.wav", market)

# 2. Bank Alert / OPay Notification Chime (0.65s crisp bright two-tone marimba/bell ping)
n_al = int(SR * 0.65)
ta = np.arange(n_al) / SR
sig_al = np.zeros(n_al)
for start_s, f0 in [(0.0, 1174.66), (0.11, 1567.98)]:  # D6 -> G6 bright bank alert!
    idx = int(start_s * SR)
    tt = np.arange(n_al - idx) / SR
    tone = (
        0.75 * np.sin(2 * np.pi * f0 * tt) * np.exp(-tt * 9.5)
        + 0.35 * np.sin(2 * np.pi * f0 * 2.0 * tt) * np.exp(-tt * 16.0)
        + 0.15 * np.sin(2 * np.pi * f0 * 3.0 * tt) * np.exp(-tt * 22.0)
    )
    attack = np.minimum(1.0, tt / 0.004)
    sig_al[idx:] += tone * attack
write_wav(SFX_DIR / "sfx_05_bank_alert_ping.wav", np.stack([sig_al, sig_al], axis=1) * 0.85)

# 3. Vinyl Record Scratch (0.38s punchy comedy stop)
n_sc = int(SR * 0.38)
ts = np.arange(n_sc) / SR
freq_sweep = 1650 * np.exp(-ts * 7.5) + 210 * np.sin(2 * np.pi * 19 * ts) + 180
phase = 2 * np.pi * np.cumsum(freq_sweep) / SR
scratch = (np.sin(phase) + 0.55 * np.sin(2.03 * phase) + 0.3 * np.sign(np.sin(phase)))
scratch += 0.35 * sosfilt(butter(2, [800, 5000], btype="bandpass", fs=SR, output="sos"), rng.standard_normal(n_sc))
env_sc = np.minimum(1.0, ts / 0.012) * np.exp(-ts * 5.2)
scratch *= env_sc
write_wav(SFX_DIR / "sfx_06_record_scratch.wav", np.stack([scratch, scratch], axis=1) * 0.82)

# 4. Cash Register Cha-Ching (0.85s mechanical click + bright brass bell)
n_cc = int(SR * 0.85)
tc = np.arange(n_cc) / SR
cc = np.zeros(n_cc)
# Metallic drawer slide/click 0.00..0.16s
L_cl = int(0.16 * SR)
click_noise = sosfilt(butter(2, [2200, 9500], btype="bandpass", fs=SR, output="sos"), rng.standard_normal(L_cl))
cc[:L_cl] += click_noise * np.exp(-np.arange(L_cl) / (0.045 * SR)) * 0.65
# Bright cash bell at 0.14s
idx_b = int(0.14 * SR)
tb = np.arange(n_cc - idx_b) / SR
bell = (
    0.70 * np.sin(2 * np.pi * 2349.3 * tb) * np.exp(-tb * 5.8)
    + 0.45 * np.sin(2 * np.pi * 4698.6 * tb) * np.exp(-tb * 8.5)
    + 0.25 * np.sin(2 * np.pi * 6271.9 * tb) * np.exp(-tb * 11.0)
)
cc[idx_b:] += bell * np.minimum(1.0, tb / 0.002)
write_wav(SFX_DIR / "sfx_07_cash_cha_ching.wav", np.stack([cc, cc], axis=1) * 0.85)

print("Built Lagos pedestrian market bed + 3 comedy SFX cleanly.")
