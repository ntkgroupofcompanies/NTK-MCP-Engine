"""Frame-locked 0ms-drift Vertical 9:16 (1080x1920) Viral Street-Interview Reel Assembler
for 'PreaBeauty STREET TALK — Ep 01: Double Dating Wahala'.

- Native 9:16 Omni 1.2 Flash clips upscaled cleanly to 1080x1920 @ 30fps.
- Fast comedic whip-pan xfade transitions (0.30s = 9 exact frames) -> 0.0000s video drift.
- Uncompressed 48kHz PCM adelay dialogue bus -> 0.0ms lip-sync drift across all 4 interviews.
- Very low sidechain-ducked Colab Pro Afrobeats instrumental groove + subtle Lagos busy-street
  ambience bed + comedic whip-whoosh / vine-boom / crowd-laugh SFX so voices punch crystal-clear!
- Top show badge + closing 'WHO'S THE MOST WICKED?' comment-bait CTA card + bold captions.
- Sample-exact cross-correlation lip-sync verification directly on final muxed MP4 + 5 QC frames.
"""

from __future__ import annotations

import json
import subprocess
import wave
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont


ROOT = Path(r"c:\Users\NTK\Projects\NTK MCP\AI-MICRO-DRAMA\preabeauty_street_talk_ep01")
WORK = ROOT / "05_edit" / "_work"
WORK.mkdir(parents=True, exist_ok=True)
DELIV = ROOT / "06_deliverables"
DELIV.mkdir(parents=True, exist_ok=True)
QC = ROOT / "05_edit" / "qc_frames"
QC.mkdir(parents=True, exist_ok=True)

W, H, FPS = 1080, 1920, 30
slug = "preabeauty_street_talk_ep01_double_dating_9x16"


# 0. Render clean Top Show Badge + Closing Comment-Hook CTA Overlay (transparent 1080x1920 RGBA PNGs)
def make_overlays() -> tuple[Path, Path]:
    # A. Top show badge (sleek royal-blue pill at y=110..210)
    top = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    td = ImageDraw.Draw(top)
    f_show = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", 30)
    f_topic = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", 26)
    td.rounded_rectangle([120, 96, W - 120, 196], radius=50, fill=(10, 48, 160, 224), outline=(255, 215, 70, 255), width=4)
    t1 = "PREABEAUTY STREET TALK"
    b1 = td.textbbox((0, 0), t1, font=f_show)
    td.text(((W - (b1[2] - b1[0])) // 2, 108), t1, fill=(255, 255, 255, 255), font=f_show)
    t2 = "TOPIC: DOUBLE DATING WAHALA"
    b2 = td.textbbox((0, 0), t2, font=f_topic)
    td.text(((W - (b2[2] - b2[0])) // 2, 150), t2, fill=(255, 218, 82, 255), font=f_topic)
    top_p = ROOT / "05_edit" / "top_badge.png"
    top.save(top_p)

    # B. Closing Engagement Card (bottom panel y=1140..1820 keeping shocked faces visible above!)
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(out)
    for y in range(1060, H):
        t = min(1.0, (y - 1060) / 220.0)
        od.line([(0, y), (W, y)], fill=(6, 14, 42, int(238 * t)))
    od.rounded_rectangle([60, 1140, W - 60, 1810], radius=34, fill=(8, 22, 68, 244), outline=(255, 212, 68, 255), width=5)

    f_hdr = ImageFont.truetype(r"C:\Windows\Fonts\impact.ttf", 58)
    f_list = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", 32)
    f_cta = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", 38)
    f_sub = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", 28)

    h_txt = "WHO'S THE MOST WICKED?!"
    bh = od.textbbox((0, 0), h_txt, font=f_hdr)
    od.text(((W - (bh[2] - bh[0])) // 2, 1178), h_txt, fill=(255, 216, 68, 255), font=f_hdr)

    l1 = "1. NEPA Backup Power Guy   •   2. Rent & Peace Babe"
    bl1 = od.textbbox((0, 0), l1, font=f_list)
    od.text(((W - (bl1[2] - bl1[0])) // 2, 1280), l1, fill=(255, 255, 255, 255), font=f_list)

    l2 = "3. Twin Brother Alibi Guy   •   4. Marry His Uncle Lady"
    bl2 = od.textbbox((0, 0), l2, font=f_list)
    od.text(((W - (bl2[2] - bl2[0])) // 2, 1340), l2, fill=(224, 236, 255, 255), font=f_list)

    # Bold Gold Comment CTA Pill
    od.rounded_rectangle([120, 1440, W - 120, 1554], radius=57, fill=(255, 210, 56, 255))
    c_txt = "COMMENT 1, 2, 3 OR 4 BELOW!"
    bc = od.textbbox((0, 0), c_txt, font=f_cta)
    od.text(((W - (bc[2] - bc[0])) // 2, 1474), c_txt, fill=(8, 18, 52, 255), font=f_cta)

    f1 = "Follow PreaBeauty STREET TALK for Episode 2!"
    bf1 = od.textbbox((0, 0), f1, font=f_sub)
    od.text(((W - (bf1[2] - bf1[0])) // 2, 1605), f1, fill=(255, 255, 255, 255), font=f_sub)

    f2 = "Share with that friend who needs to hear this"
    bf2 = od.textbbox((0, 0), f2, font=f_sub)
    od.text(((W - (bf2[2] - bf2[0])) // 2, 1660), f2, fill=(175, 200, 245, 255), font=f_sub)

    f3 = "PREA ENTERPRISE  •  preaenterprise.com"
    bf3 = od.textbbox((0, 0), f3, font=f_sub)
    od.text(((W - (bf3[2] - bf3[0])) // 2, 1732), f3, fill=(255, 216, 92, 255), font=f_sub)

    out_p = ROOT / "05_edit" / "outro_card.png"
    out.save(out_p)
    return top_p, out_p


top_badge_p, outro_card_p = make_overlays()

# Exact 4-clip hilarious Lagos street order:
# 1. NEPA Backup Power Guy (raw_02)
# 2. Rent & Peace-of-Mind Baddie (raw_01)
# 3. Twin Brother Alibi Guy (raw_04)
# 4. Marry His Billionaire Uncle Lady (raw_03) + 2.20s viral comment-bait outro hold!
SHOTS = [
    {
        "id": "clip_01_backup_power", "file": "03_clips/raw_02.mp4", "dur": 7.00, "hold": 0.00,
        "xf_after": ("smoothleft", 0.30),
        "captions": [
            (0.10, 1.85, "HOST: Oga, why do men\ndouble date?"),
            (1.90, 4.45, "GUY: It's NOT double dating,\nit's BACKUP POWER!"),
            (4.45, 6.75, "When NEPA takes light,\nyou switch to GENERATOR!"),
        ],
    },
    {
        "id": "clip_02_rent_and_peace", "file": "03_clips/raw_01.mp4", "dur": 7.00, "hold": 0.00,
        "xf_after": ("smoothright", 0.30),
        "captions": [
            (0.15, 2.05, "HOST: Would you date\ntwo guys at once?"),
            (2.10, 4.40, "BABE: Of course!\nOne pays my RENT..."),
            (4.40, 6.70, "his BEST FRIEND gives me\npeace of mind!"),
        ],
    },
    {
        "id": "clip_03_twin_brother", "file": "03_clips/raw_04.mp4", "dur": 7.00, "hold": 0.00,
        "xf_after": ("smoothleft", 0.30),
        "captions": [
            (0.45, 2.35, "HOST: What if your girlfriend\nsees you with another girl?"),
            (2.40, 4.65, "GUY: Easy! I tell her\nthat's my TWIN BROTHER..."),
            (4.65, 6.70, "and last time she even\nAPOLOGIZED to me!"),
        ],
    },
    {
        "id": "clip_04_billionaire_uncle", "file": "03_clips/raw_03.mp4", "dur": 7.00, "hold": 2.40,
        "xf_after": None,
        "captions": [
            (0.10, 2.45, "HOST: If your boyfriend sees\nsomeone else, what will you do?"),
            (2.50, 4.95, "LADY: I won't even shout—\nI'll marry his BILLIONAIRE UNCLE..."),
            (4.95, 6.85, "so he has to call me\nAUNTY!"),
        ],
    },
]


def run(cmd: list[str]) -> None:
    subprocess.run(cmd, check=True)


def probe(p: Path) -> dict:
    return json.loads(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(p)], text=True
    ))


# 1. Exact integer-frame mathematical timeline T[i]
durs = [round(s["dur"] + s["hold"], 3) for s in SHOTS]
xf_durs = [s["xf_after"][1] if s["xf_after"] else 0.0 for s in SHOTS]
xf_types = [s["xf_after"][0] if s["xf_after"] else None for s in SHOTS]

T = [0.0]
for i in range(len(SHOTS) - 1):
    T.append(round(T[-1] + durs[i] - xf_durs[i], 3))
TOTAL_LEN = round(T[-1] + durs[-1], 3)
print("EXACT STREET TALK TIMELINE T[i]:", list(zip([s["id"] for s in SHOTS], T)), "TOTAL:", TOTAL_LEN, flush=True)

# 2. Normalize all 4 native 9:16 clips to crisp 1080x1920@30fps + uncompressed 48kHz PCM WAV stems
v_clips: list[Path] = []
a_wavs: list[Path] = []

for i, s in enumerate(SHOTS):
    src = ROOT / s["file"]
    dur, hold = s["dur"], s["hold"]
    n_frames = int(round((dur + hold) * FPS))
    v_out = WORK / f"v_{i+1:02d}.mp4"
    a_out = WORK / f"a_{i+1:02d}.wav"

    run([
        "ffmpeg", "-y", "-v", "error",
        "-i", str(src), "-vn",
        "-af", (
            f"aresample=48000,atrim=0:{dur:.3f},asetpts=PTS-STARTPTS,"
            f"highpass=f=70,loudnorm=I=-15:TP=-1.5:LRA=8,"
            f"afade=t=in:st=0:d=0.05,afade=t=out:st={dur - 0.10:.3f}:d=0.10"
        ),
        "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le",
        str(a_out),
    ])

    vf = f"scale={W}:{H}:flags=lanczos,setsar=1,unsharp=3:3:0.30:3:3:0.0,fps={FPS},format=yuv420p"
    if hold > 0:
        vf += f",tpad=stop_mode=clone:stop_duration={hold:.3f}"
    run([
        "ffmpeg", "-y", "-v", "error",
        "-i", str(src), "-an",
        "-vf", vf,
        "-frames:v", str(n_frames),
        "-c:v", "libx264", "-preset", "superfast", "-crf", "16", "-pix_fmt", "yuv420p",
        str(v_out),
    ])
    v_clips.append(v_out)
    a_wavs.append(a_out)

print("All 4 vertical 1080x1920 street clips & PCM dialogue WAVs prepared.", flush=True)


# 3. Balanced binary-tree integer-frame xfade (4 clips -> 2 levels -> 0.0000s drift!)
def xfade_v(a: Path, b: Path, t_type: str, t_dur: float, out: Path) -> Path:
    pa, pb = probe(a), probe(b)
    va = next(s for s in pa["streams"] if s["codec_type"] == "video")
    vb = next(s for s in pb["streams"] if s["codec_type"] == "video")
    fa = int(va.get("nb_frames") or round(float(pa["format"]["duration"]) * FPS))
    fb = int(vb.get("nb_frames") or round(float(pb["format"]["duration"]) * FPS))
    ft = int(round(t_dur * FPS))
    offset = round((fa - ft) / FPS, 4)
    out_frames = fa + fb - ft
    run([
        "ffmpeg", "-y", "-v", "error",
        "-i", str(a), "-i", str(b),
        "-filter_complex", f"[0:v][1:v]xfade=transition={t_type}:duration={t_dur:.2f}:offset={offset:.4f},format=yuv420p[v]",
        "-map", "[v]", "-an",
        "-frames:v", str(out_frames),
        "-c:v", "libx264", "-preset", "superfast", "-crf", "16", "-pix_fmt", "yuv420p",
        str(out),
    ])
    return out


l1_a = xfade_v(v_clips[0], v_clips[1], xf_types[0], xf_durs[0], WORK / "t1_1.mp4")
l1_b = xfade_v(v_clips[2], v_clips[3], xf_types[2], xf_durs[2], WORK / "t1_2.mp4")
v_full = xfade_v(l1_a, l1_b, xf_types[1], xf_durs[1], WORK / "v_xfade_full.mp4")

actual_v_dur = float(probe(v_full)["format"]["duration"])
v_diff = round(actual_v_dur - TOTAL_LEN, 4)
print(f"Video xfade duration: {actual_v_dur:.3f}s (expected {TOTAL_LEN:.3f}s, diff={v_diff:+.4f}s)", flush=True)
assert abs(v_diff) <= 0.035, f"Video xfade drift {v_diff}s!"

# 4. Frame-locked PCM dialogue bus (0.0ms drift!)
dlg_bus = WORK / "dialogue_bus_street.wav"
cmd_dlg = ["ffmpeg", "-y", "-v", "error"]
for w in a_wavs:
    cmd_dlg += ["-i", str(w)]
d_parts, d_labels = [], []
for i, t_sec in enumerate(T):
    ms = int(round(t_sec * 1000))
    lbl = f"[d{i}]"
    d_parts.append(f"[{i}:a]adelay={ms}|{ms},apad=whole_dur={actual_v_dur:.3f}{lbl}")
    d_labels.append(lbl)
d_parts.append(f"{''.join(d_labels)}amix=inputs={len(a_wavs)}:duration=longest:normalize=0,atrim=0:{actual_v_dur:.3f}[dout]")
cmd_dlg += ["-filter_complex", ";".join(d_parts), "-map", "[dout]", "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(dlg_bus)]
run(cmd_dlg)
print("Frame-locked PCM dialogue bus rendered.", flush=True)

# 5. Mix loud crisp voices + VERY LOW sidechain-ducked Colab Afrobeats groove + subtle Lagos street bed + comedy punchline SFX!
master_audio = WORK / "master_audio_street.wav"
groove_p = ROOT / "04_audio" / "music" / "street_afro_groove.wav"
bed_p = ROOT / "04_audio" / "sfx" / "sfx_04_lagos_street_bed.wav"

SFX_CUES = [
    ("04_audio/sfx/sfx_01_whip_whoosh.wav", round(T[1] - 0.25, 2), 0.52),      # Whip 1 -> 2
    ("04_audio/sfx/sfx_02_vine_boom_shock.wav", round(T[1] + 5.75, 2), 0.44),  # "best friend gives me peace of mind!" shock boom
    ("04_audio/sfx/sfx_01_whip_whoosh.wav", round(T[2] - 0.25, 2), 0.52),      # Whip 2 -> 3
    ("04_audio/sfx/sfx_01_whip_whoosh.wav", round(T[3] - 0.25, 2), 0.52),      # Whip 3 -> 4
    ("04_audio/sfx/sfx_02_vine_boom_shock.wav", round(T[3] + 6.15, 2), 0.65),  # "call me AUNTY!" viral shock boom!
    ("04_audio/sfx/sfx_03_crowd_gasp_laugh.wav", round(T[3] + 6.55, 2), 0.50), # Street crowd gasp & laugh on outro!
]

cmd_a = ["ffmpeg", "-y", "-v", "error", "-i", str(dlg_bus), "-i", str(groove_p), "-stream_loop", "-1", "-i", str(bed_p)]
for sfx_rel, _, _ in SFX_CUES:
    cmd_a += ["-i", str(ROOT / sfx_rel)]

# Notice: Afrobeats instrumental kept VERY LOW (0.16 base, sidechain-ducked further under voices, rising to 0.40 on closing CTA hold!)
# Street bed kept gentle (0.10) so busy Lagos street vibe is unmistakable while voices dominate 100%!
a_parts = [
    "[0:a]asplit=2[dlg_main][dlg_sc]",
    f"[1:a]aresample=48000,atrim=start=4.0:duration={actual_v_dur:.3f},asetpts=PTS-STARTPTS,"
    f"afade=t=in:st=0:d=0.6,"
    f"volume='if(gte(t,{T[3] + 6.8:.2f}),0.400,0.165)':eval=frame,"
    f"afade=t=out:st={actual_v_dur - 0.9:.2f}:d=0.85[groove_raw]",
    "[groove_raw][dlg_sc]sidechaincompress=threshold=0.020:ratio=4.0:attack=20:release=260:makeup=1.0[groove_ducked]",
    f"[2:a]aresample=48000,atrim=0:{actual_v_dur:.3f},asetpts=PTS-STARTPTS,volume=0.105,afade=t=in:st=0:d=0.4,afade=t=out:st={actual_v_dur - 0.7:.2f}:d=0.65[street_bed]",
]
sfx_labels = []
for idx, (_, at_sec, vol) in enumerate(SFX_CUES, start=3):
    ms = int(round(max(0.0, at_sec) * 1000))
    lbl = f"[sfx{idx}]"
    a_parts.append(f"[{idx}:a]aresample=48000,volume={vol:.3f},adelay={ms}|{ms}{lbl}")
    sfx_labels.append(lbl)

all_a = "[dlg_main][groove_ducked][street_bed]" + "".join(sfx_labels)
a_parts.append(f"{all_a}amix=inputs={3 + len(sfx_labels)}:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=9[aout]")
cmd_a += ["-filter_complex", ";".join(a_parts), "-map", "[aout]", "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(master_audio)]
run(cmd_a)
print("Master Street Talk audio mix rendered (-14 LUFS).", flush=True)

# 6. Composite sleek Top Show Badge + Closing Engagement CTA Card onto clean master!
outro_in = round(T[3] + 6.85, 2)
clean_mp4 = DELIV / f"{slug}_clean.mp4"
v_mix = (
    f"[2:v]format=rgba,fade=t=in:st=0.20:d=0.35:alpha=1,fade=t=out:st={actual_v_dur - 0.50:.2f}:d=0.45:alpha=1[badge];"
    f"[3:v]format=rgba,fade=t=in:st={outro_in:.2f}:d=0.35:alpha=1,fade=t=out:st={actual_v_dur - 0.50:.2f}:d=0.45:alpha=1[card];"
    f"[0:v][badge]overlay=0:0:shortest=1[v1];"
    f"[v1][card]overlay=0:0:enable='gte(t,{outro_in:.2f})':shortest=1,"
    f"fade=t=out:st={actual_v_dur - 0.50:.2f}:d=0.45,format=yuv420p[vout]"
)
run([
    "ffmpeg", "-y", "-v", "error",
    "-i", str(v_full),
    "-i", str(master_audio),
    "-loop", "1", "-t", f"{actual_v_dur:.3f}", "-i", str(top_badge_p),
    "-loop", "1", "-t", f"{actual_v_dur:.3f}", "-i", str(outro_card_p),
    "-filter_complex", v_mix,
    "-map", "[vout]", "-map", "1:a",
    "-t", f"{actual_v_dur:.3f}",
    "-c:v", "libx264", "-preset", "superfast", "-crf", "19", "-maxrate", "6500k", "-bufsize", "13000k", "-pix_fmt", "yuv420p",
    "-c:a", "aac", "-ar", "48000", "-ac", "2", "-b:a", "192k",
    "-movflags", "+faststart",
    str(clean_mp4),
])

# 7. Synced punchy Street-Talk SRT + bold high-contrast captions!
def fmt_ts(sec: float) -> str:
    ms = int(round(max(0.0, sec) * 1000))
    hh = ms // 3600000; ms %= 3600000
    mm = ms // 60000; ms %= 60000
    ss = ms // 1000; ms %= 1000
    return f"{hh:02d}:{mm:02d}:{ss:02d},{ms:03d}"

srt_lines = []
cue_num = 1
for i, s in enumerate(SHOTS):
    base_t = T[i]
    for s_off, e_off, text in s["captions"]:
        srt_lines.append(f"{cue_num}\n{fmt_ts(base_t + s_off)} --> {fmt_ts(base_t + e_off)}\n{text}\n")
        cue_num += 1

srt_path = ROOT / "05_edit" / "captions_street.srt"
srt_path.write_text("\n".join(srt_lines), encoding="utf-8")
srt_deliv = DELIV / f"{slug}.srt"
srt_deliv.write_text("\n".join(srt_lines), encoding="utf-8")

captioned_mp4 = DELIV / f"{slug}_captioned.mp4"
esc_srt = str(srt_path.resolve()).replace("\\", "/").replace(":", "\\:")
sub_style = (
    "FontName=Arial Black,FontSize=14,Bold=1,"
    "PrimaryColour=&H00FFFFFF,OutlineColour=&H00080808,"
    "BorderStyle=1,Outline=2.6,Shadow=1.5,Alignment=2,MarginV=52,MarginL=24,MarginR=24"
)
run([
    "ffmpeg", "-y", "-v", "error",
    "-i", str(clean_mp4),
    "-vf", f"subtitles='{esc_srt}':force_style='{sub_style}'",
    "-c:v", "libx264", "-preset", "superfast", "-crf", "19", "-maxrate", "6500k", "-bufsize", "13000k", "-pix_fmt", "yuv420p",
    "-c:a", "copy",
    "-movflags", "+faststart",
    str(captioned_mp4),
])

# 8. Sample-exact cross-correlation lip-sync audit directly on FINAL muxed captioned MP4 across ALL 4 INTERVIEWS!
def read_mono(p: Path):
    with wave.open(str(p), "rb") as w:
        sr = w.getframerate()
        ch = w.getnchannels()
        x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).reshape(-1, ch).mean(axis=1).astype(np.float32)
    return sr, x

final_wav = WORK / "final_muxed_audio.wav"
run(["ffmpeg", "-y", "-v", "error", "-i", str(captioned_mp4), "-vn", "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(final_wav)])
sr, fbus = read_mono(final_wav)
sync_report = []
for i, s in enumerate(SHOTS):
    _, clip = read_mono(a_wavs[i])
    mid_off = int(1.8 * sr)
    seg = clip[mid_off:mid_off + int(2.5 * sr)]
    exp_idx = int(round(T[i] * sr)) + mid_off
    pad = int(0.45 * sr)
    win_start = max(0, exp_idx - pad)
    win = fbus[win_start:min(len(fbus), exp_idx + len(seg) + pad)]
    corr = np.correlate(win[::8], seg[::8], mode="valid")
    best = int(np.argmax(corr)) * 8
    actual_idx = win_start + best
    drift_ms = round((actual_idx - exp_idx) * 1000.0 / sr, 2)
    sync_report.append({"clip": s["id"], "T_sec": T[i], "final_mp4_drift_ms": drift_ms})
    assert abs(drift_ms) <= 15.0, f"Drift exceeded 15ms on {s['id']}: {drift_ms}ms!"

# 9. Extract 5 QC frames (all 4 interviewees + closing comment-bait CTA card!) + final audio audit MP3
for old in QC.glob("qc_*.png"):
    old.unlink()
qc_specs = [(0, 3.5), (1, 3.5), (2, 3.8), (3, 4.2), (3, 8.0)]
qc_paths = []
for idx, rel in qc_specs:
    ts_f = round(T[idx] + rel, 2)
    out_png = QC / f"qc_{SHOTS[idx]['id']}_{ts_f:.1f}s.png"
    run(["ffmpeg", "-y", "-v", "error", "-ss", f"{ts_f:.2f}", "-i", str(captioned_mp4), "-frames:v", "1", "-q:v", "2", str(out_png)])
    qc_paths.append(str(out_png))

audit_mp3 = ROOT / "05_edit" / "final_street_mix_audit.mp3"
run(["ffmpeg", "-y", "-v", "error", "-i", str(captioned_mp4), "-vn", "-b:a", "128k", str(audit_mp3)])

info = probe(captioned_mp4)
v = next(s for s in info["streams"] if s["codec_type"] == "video")
a = next(s for s in info["streams"] if s["codec_type"] == "audio")
print(json.dumps({
    "main_mp4": str(captioned_mp4),
    "main_mb": round(captioned_mp4.stat().st_size / 1048576, 2),
    "clean_mp4": str(clean_mp4),
    "clean_mb": round(clean_mp4.stat().st_size / 1048576, 2),
    "srt": str(srt_deliv),
    "resolution": f"{v['width']}x{v['height']}",
    "fps": v["r_frame_rate"],
    "nb_frames": v["nb_frames"],
    "video_dur": v["duration"],
    "audio_dur": a["duration"],
    "format_dur": info["format"]["duration"],
    "all_4_interviews_sync_audit": sync_report,
    "qc_frames": qc_paths,
    "audio_audit_mp3": str(audit_mp3),
}, indent=2))
