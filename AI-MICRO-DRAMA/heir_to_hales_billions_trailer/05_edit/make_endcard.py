from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

root = Path(r"c:\Users\NTK\Projects\NTK MCP\AI-MICRO-DRAMA\heir_to_hales_billions_trailer")
W, H = 1080, 1920
canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
draw = ImageDraw.Draw(canvas)

# Dark obsidian gradient bottom panel (y=980..1920)
for y in range(980, H):
    t = min(1.0, (y - 980) / 260.0)
    alpha = int(244 * t)
    draw.line([(0, y), (W, y)], fill=(8, 11, 20, alpha))

# Gold-bordered luxury card (y=1080..1815)
draw.rounded_rectangle([54, 1080, W - 54, 1815], radius=34, fill=(10, 14, 26, 246), outline=(212, 175, 55, 255), width=4)

# Crisp Official Pocket FM Cover thumbnail on the left inside the card
cov = Image.open(root / "02_references" / "official_cover.png").convert("RGBA").resize((330, 330), Image.Resampling.LANCZOS)
mask = Image.new("L", (330, 330), 0)
ImageDraw.Draw(mask).rounded_rectangle([0, 0, 330, 330], radius=22, fill=255)
draw.rounded_rectangle([94, 1134, 436, 1476], radius=26, outline=(212, 175, 55, 255), width=4)
canvas.paste(cov, (100, 1140), mask)

f_tag = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", 27)
f_title = ImageFont.truetype(r"C:\Windows\Fonts\georgiab.ttf", 52)
f_sub = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", 28)
f_body = ImageFont.truetype(r"C:\Windows\Fonts\arial.ttf", 26)
f_pill = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", 38)
f_foot = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", 28)

rx = 466
draw.text((rx, 1148), "NOW STREAMING ON POCKET FM", fill=(230, 192, 82, 255), font=f_tag)
draw.text((rx, 1198), "Heir to Hale's", fill=(255, 255, 255, 255), font=f_title)
draw.text((rx, 1258), "Billions", fill=(255, 255, 255, 255), font=f_title)
draw.text((rx, 1334), "Ep 1: Thrown Out in the Rain", fill=(220, 228, 244, 255), font=f_sub)
draw.text((rx, 1380), "51% Control. 90 Days to Survive.", fill=(182, 196, 220, 255), font=f_body)
draw.text((rx, 1416), "A Murder Hidden Inside the Will.", fill=(182, 196, 220, 255), font=f_body)

# Bold Gold CTA Pill across bottom of card
draw.rounded_rectangle([100, 1528, W - 100, 1638], radius=55, fill=(216, 174, 48, 255))
pill_txt = "LISTEN FREE ON POCKET FM"
bb = draw.textbbox((0, 0), pill_txt, font=f_pill)
draw.text(((W - (bb[2] - bb[0])) // 2, 1560), pill_txt, fill=(10, 14, 24, 255), font=f_pill)

s_txt = 'Search: "Heir to Hale\'s Billions"  •  NTK | Storyteller'
bb2 = draw.textbbox((0, 0), s_txt, font=f_foot)
draw.text(((W - (bb2[2] - bb2[0])) // 2, 1676), s_txt, fill=(242, 214, 125, 255), font=f_foot)

s_txt2 = "New Episodes Daily  •  Link in Bio / Description"
bb3 = draw.textbbox((0, 0), s_txt2, font=f_body)
draw.text(((W - (bb3[2] - bb3[0])) // 2, 1730), s_txt2, fill=(185, 198, 222, 255), font=f_body)

out = root / "05_edit" / "hale_pocketfm_endcard.png"
canvas.save(out)
print("Saved Pocket FM CTA endcard:", out)
