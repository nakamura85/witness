# -*- coding: utf-8 -*-
"""
v4.07 · ground_wash.png —— 九一八关卡旱地「钢笔淡彩」可平铺地面贴图（rev2）
rev1 的多尺度噪声经双线性放大后出现竖向条纹（用户视角 = 地面有一条条竖带）。
rev2 改用上千个随机软斑点 + 干笔擦痕 + 墨点 + 枯草笔触，全部 wrap-around 无缝平铺，
不再有任何网格痕迹。尺寸 1024x512。
"""
import random
from PIL import Image, ImageDraw, ImageFilter

W, H = 1024, 512
BASE = (168, 150, 102)          # = Color(0.66, 0.59, 0.40) 原地面色
random.seed(19310918)

img = Image.new("RGB", (W, H), BASE)

# ---- 1) 软斑点罩染（两档：大块明暗 + 中等水渍），高斯模糊后叠加 ----
mottle = Image.new("L", (W, H), 128)
md = ImageDraw.Draw(mottle)
for _ in range(700):
    x, y = random.uniform(0, W), random.uniform(0, H)
    r = random.uniform(30, 150)
    v = random.uniform(-14, 14)
    for dx in (-W, 0, W):
        for dy in (-H, 0, H):
            md.ellipse([x+dx-r, y+dy-r*0.62, x+dx+r, y+dy+r*0.62], fill=128+int(v))
mottle = mottle.filter(ImageFilter.GaussianBlur(26))
for _ in range(900):
    x, y = random.uniform(0, W), random.uniform(0, H)
    r = random.uniform(8, 42)
    v = random.uniform(-9, 9)
    for dx in (-W, 0, W):
        for dy in (-H, 0, H):
            md.ellipse([x+dx-r, y+dy-r*0.62, x+dx+r, y+dy+r*0.62], fill=128+int(v))
mottle = mottle.filter(ImageFilter.GaussianBlur(6))

src = img.load()
mpx = mottle.load()
for y in range(H):
    for x in range(W):
        f = 1.0 + (mpx[x, y] / 255.0 - 0.5)
        r, g, b = src[x, y]
        src[x, y] = (max(0, min(255, int(r*f))),
                     max(0, min(255, int(g*f))),
                     max(0, min(255, int(b*f))))

overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
dr = ImageDraw.Draw(overlay)

def wrap_line(p1, p2, fill, width):
    for dx in (-W, 0, W):
        for dy in (-H, 0, H):
            dr.line([(p1[0]+dx, p1[1]+dy), (p2[0]+dx, p2[1]+dy)], fill=fill, width=width)

# ---- 2) 横向干笔擦痕（枯笔留白：偏亮 / 偏暗两种）----
for _ in range(150):
    y = random.uniform(0, H)
    x0 = random.uniform(0, W)
    ln = random.uniform(70, 380)
    wob = random.uniform(-4, 4)
    if random.random() < 0.55:
        c = (120, 104, 66, random.randint(10, 26))
    else:
        c = (196, 182, 138, random.randint(10, 24))
    wdt = random.choice([2, 2, 3, 3, 4])
    seg = 6
    for i in range(seg):
        t0 = i / seg; t1 = (i + 1) / seg
        p1 = (x0 + ln * t0, y + wob * (0.5 - abs(t0 - 0.5)) + random.uniform(-1.2, 1.2))
        p2 = (x0 + ln * t1, y + wob * (0.5 - abs(t1 - 0.5)) + random.uniform(-1.2, 1.2))
        wrap_line(p1, p2, c, wdt)

# ---- 3) 稀疏墨点 / 碎石粒 ----
for _ in range(420):
    x, y = random.uniform(0, W), random.uniform(0, H)
    r = random.uniform(0.6, 1.9)
    a = random.randint(22, 58)
    for dx in (-W, 0, W):
        for dy in (-H, 0, H):
            dr.ellipse([x+dx-r, y+dy-r, x+dx+r, y+dy+r], fill=(96, 84, 54, a))

# ---- 4) 短促枯草笔触 ----
for _ in range(160):
    x, y = random.uniform(0, W), random.uniform(0, H)
    h = random.uniform(3, 8)
    lean = random.uniform(-2.2, 2.2)
    a = random.randint(30, 70)
    c = (118, 108, 62, a) if random.random() < 0.6 else (92, 90, 52, a)
    wrap_line((x, y), (x + lean, y - h), c, 1)

img = Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")
img.save("assets/art/props/ground_wash.png")
print("ground_wash.png rev2 saved (blob mottling, no grid bands)")
