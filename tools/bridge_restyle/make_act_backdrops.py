"""v4.05: 从现有同源水墨远山派生两张新地区背景（ImageGen 服务不可用时的本地降级）。
保持 mountains.png 的钢笔淡彩笔触，只做色调偏移 + 叠加中景剪影，确保同关卡内风格统一。
输出：
  mountains_sanjianfang.png  三间房车站——冷蓝灰雪原 + 车站/水塔/电线杆剪影
  mountains_moguxi.png       蘑菇溪林地——暖灰雪原 + 白桦林线 + 溪沟
"""
from PIL import Image, ImageEnhance, ImageFilter
import numpy as np

SRC = "assets/art/backdrop/mountains.png"
OUT_DIR = "assets/art/backdrop"
base = Image.open(SRC).convert("RGBA")
W, H = base.size

def tint_shift(im, rgb_mul, mix=0.55):
    a = np.array(im).astype(np.float32)
    rgb = a[:, :, :3]
    target = rgb * np.array(rgb_mul, dtype=np.float32)
    target = np.clip(target, 0, 255)
    a[:, :, :3] = rgb * (1 - mix) + target * mix
    return Image.fromarray(a.astype(np.uint8), "RGBA")

def soft_alpha(im, alpha_scale):
    a = np.array(im).astype(np.float32)
    a[:, :, 3] *= alpha_scale
    return Image.fromarray(a.astype(np.uint8), "RGBA")

# ---------- 三间房车站：冷蓝灰 ----------
sjf = tint_shift(base, (0.86, 0.92, 1.05), 0.5)
sjf = ImageEnhance.Contrast(sjf).enhance(0.95)

# 中景：远景车站剪影（用现有 village.png 冷调缩小，压在山脚雪原带）
village = Image.open("assets/art/backdrop/village.png").convert("RGBA")
vw, vh = village.size
vscale = 0.42
village_s = village.resize((int(vw * vscale), int(vh * vscale)), Image.LANCZOS)
village_s = tint_shift(village_s, (0.78, 0.84, 0.94), 0.65)
village_s = soft_alpha(village_s, 0.72)
sjf.alpha_composite(village_s, (int(W * 0.10), int(H * 0.62)))
sjf.alpha_composite(village_s.transpose(Image.FLIP_LEFT_RIGHT), (int(W * 0.60), int(H * 0.64)))

# 水塔 + 电线杆：从 radio_station 裁顶部做极淡远景剪影（程序化细杆更干净，用 draw）
from PIL import ImageDraw
d = ImageDraw.Draw(sjf, "RGBA")
pole = (58, 66, 78, 120)
for px in (int(W * 0.30), int(W * 0.72), int(W * 0.86)):
    top = int(H * 0.50)
    d.line([(px, top), (px, H - 6)], fill=pole, width=2)
    d.line([(px - 9, top + 4), (px + 9, top + 4)], fill=pole, width=2)
    d.line([(px - 7, top + 11), (px + 7, top + 11)], fill=pole, width=2)
# 水塔（简笔圆柱 + 支架）
tx, ty = int(W * 0.47), int(H * 0.46)
d.ellipse([tx - 16, ty - 8, tx + 16, ty + 6], fill=(60, 68, 80, 120))
d.rectangle([tx - 15, ty, tx + 15, ty + 20], fill=(60, 68, 80, 110))
d.line([(tx - 12, ty + 20), (tx - 16, H - 6)], fill=pole, width=2)
d.line([(tx + 12, ty + 20), (tx + 16, H - 6)], fill=pole, width=2)
sjf.convert("RGB").save(f"{OUT_DIR}/mountains_sanjianfang.png")

# ---------- 蘑菇溪林地：暖灰 + 白桦林线 ----------
mgx = tint_shift(base, (1.05, 1.01, 0.92), 0.42)
mgx = ImageEnhance.Contrast(mgx).enhance(0.95)

# 白桦林线：tree_birch 缩放成远景林，沿山脚重复铺
birch = Image.open("assets/art/backdrop/tree_birch.png").convert("RGBA")
bw, bh = birch.size
bh_scale = 0.20
birch_s = birch.resize((int(bw * bh_scale), int(bh * bh_scale)), Image.LANCZOS)
birch_s = tint_shift(birch_s, (0.95, 0.98, 0.98), 0.5)
birch_s = soft_alpha(birch_s, 0.66)
for i in range(7):
    x = int(i * W / 6.5) - 40
    y = int(H * 0.66) + (i % 3) * 4
    mgx.alpha_composite(birch_s, (x, y))
    mgx.alpha_composite(birch_s.transpose(Image.FLIP_LEFT_RIGHT), (x + int(W * 0.06), y + 3))

# 溪沟：淡蓝灰折线，横贯雪原下缘
d2 = ImageDraw.Draw(mgx, "RGBA")
for k in range(3):
    pts = []
    for x in range(0, W, 24):
        y = int(H * 0.86) + int(np.sin(x * 0.008 + k) * 5) + k * 3
        pts.append((x, y))
    d2.line(pts, fill=(150, 168, 176, 60 - k * 12), width=3 - k)
mgx.convert("RGB").save(f"{OUT_DIR}/mountains_moguxi.png")

print("saved mountains_sanjianfang.png, mountains_moguxi.png", (W, H))
