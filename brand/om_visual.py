import math, sys
sys.path.insert(0, "/home/claude/brand")
from PIL import Image, ImageDraw, ImageFilter, ImageChops
import make_images as mi, thumbs2 as T, brand as B

# video frame 1920x1080, dimmed, same family as the other v2 frames
w, h = 1920, 1080
img = mi.sky(w, h, (26, 16, 46), (58, 36, 82), seed=311, dim=0.55)
img = mi.moon(img, int(w * 0.72), int(h * 0.28), 70, (240, 222, 250), dim=0.6)
img = mi.accent(img, "waves", dim=0.6).convert("RGBA")
wm = B.wordmark(34)
r, g, b, a = wm.split()
wm = Image.merge("RGBA", (r.point(lambda v: int(v * .5)), g.point(lambda v: int(v * .5)), b.point(lambda v: int(v * .5)), a))
img.alpha_composite(wm, (w - wm.size[0] - 48, h - wm.size[1] - 40))
img.convert("RGB").save("/home/claude/om/frame_om.png")

# thumbnail 1280x720: glowing hum source with soft rings
W, H = 1280, 720
t = T.grad((30, 16, 52), (92, 52, 110))
t = T.glow(t, 930, 360, 150, (255, 200, 230), 0.55)
d = ImageDraw.Draw(t)
T.stars(d, 70, 5, (0, 0, W, 300), (220, 210, 240))
cx, cy = 930, 360
for k, rad in enumerate([95, 150, 210, 275, 345]):
    a = max(40, 230 - k * 45)
    col = (min(255, 240), int(190 + k * 8), 235)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    ld.ellipse([cx - rad, cy - rad, cx + rad, cy + rad], outline=col + (a,), width=6 - k)
    t = Image.alpha_composite(t.convert("RGBA"), lay.filter(ImageFilter.GaussianBlur(1.2))).convert("RGB")
d = ImageDraw.Draw(t)
d.ellipse([cx - 55, cy - 55, cx + 55, cy + 55], fill=(255, 232, 240))
t = T.glow(t, cx, cy, 60, (255, 220, 235), 0.5)

# text block in the house style
ov = Image.new("L", (W, H), 0); od = ImageDraw.Draw(ov)
for x in range(0, 760):
    od.line([(x, 0), (x, H)], fill=int(150 * (1 - x / 760) ** 1.3))
t.paste(Image.new("RGB", (W, H), (8, 8, 20)), (0, 0), ov)
d = ImageDraw.Draw(t)
lines = ["Ohmmm", "for babies"]
size = 112
while size > 50:
    f = B.font(B.NU, size, "ExtraBold")
    if max(d.textbbox((0, 0), l, font=f)[2] for l in lines) <= 560: break
    size -= 4
y = 230
for l in lines:
    d.text((64, y + 4), l, font=f, fill=(0, 0, 0)); d.text((60, y), l, font=f, fill=(255, 250, 240)); y += int(size * 1.12)
f2 = B.font(B.NU, 34, "SemiBold")
d.text((62, y + 14), "1 hour  ·  fades out gently", font=f2, fill=(255, 250, 240))
t2 = t.convert("RGBA"); wm = B.wordmark(30, col=(255, 250, 240))
t2.alpha_composite(wm, (W - wm.size[0] - 36, H - wm.size[1] - 28))
t2.convert("RGB").save("/home/claude/om/thumb_om.png")
print("ok")
