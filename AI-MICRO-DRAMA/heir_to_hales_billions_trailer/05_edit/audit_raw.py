import json
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw

root = Path(r"c:\Users\NTK\Projects\NTK MCP\AI-MICRO-DRAMA\heir_to_hales_billions_trailer")
clips = sorted((root / "03_clips").glob("raw_*.mp4"))
thumbs = []
for p in clips:
    info = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(p)], text=True))
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    a = next((s for s in info["streams"] if s["codec_type"] == "audio"), None)
    print(f"{p.name}: {v['width']}x{v['height']} dur={float(info['format']['duration']):.2f}s audio={a['codec_name'] + ' ' + a['sample_rate'] if a else 'NONE'}")
    img_p = root / "05_edit" / f"thumb_{p.stem}.png"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", "1.8", "-i", str(p), "-frames:v", "1", str(img_p)], check=True)
    im = Image.open(img_p).convert("RGB").resize((360, 640))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 180, 44], fill=(0, 0, 0))
    d.text((12, 10), p.name, fill=(255, 220, 80))
    thumbs.append(im)

cols = 3
rows = max(1, (len(thumbs) + cols - 1) // cols)
sheet = Image.new("RGB", (360 * cols, 640 * rows), (10, 10, 10))
for i, im in enumerate(thumbs):
    sheet.paste(im, ((i % cols) * 360, (i // cols) * 640))
out = root / "05_edit" / "raw_sheet.png"
sheet.save(out)
print("Saved", out)

# Also extract one combined MP3 with 0.6s gaps so we can listen/verify EVERY spoken word directly!
parts = []
cmd = ["ffmpeg", "-y", "-v", "error"]
for i, p in enumerate(clips):
    cmd += ["-i", str(p)]
    parts.append(f"[{i}:a]aresample=48000,apad=pad_dur=0.6[a{i}]")
concat_in = "".join(f"[a{i}]" for i in range(len(clips)))
parts.append(f"{concat_in}concat=n={len(clips)}:v=0:a=1[out]")
audit_mp3 = root / "05_edit" / "raw_audio_audit.mp3"
cmd += ["-filter_complex", ";".join(parts), "-map", "[out]", "-b:a", "128k", str(audit_mp3)]
subprocess.run(cmd, check=True)
print("Saved audio audit:", audit_mp3)
