"""v4.05: 站房贴图 alpha 二值化，清除所有半透明残留（用户截图4的'不完整透明'）。
阈值 128：>= 保留为 255，< 归 0。随后 1px 轻微羽化消锯齿。"""
from PIL import Image, ImageFilter
import numpy as np

P = "assets/art/props/train_station.png"
PREV = "tools/bridge_restyle/previews/v405_station_clean_blue.png"

im = Image.open(P).convert("RGBA")
a = np.array(im)
al = a[:, :, 3]
before = round(float(((al > 0) & (al < 255)).mean()), 4)
al2 = np.where(al >= 128, 255, 0).astype(np.uint8)
a[:, :, 3] = al2
out = Image.fromarray(a, "RGBA")
# 轻微羽化 alpha 消锯齿
alpha = out.getchannel("A").filter(ImageFilter.GaussianBlur(0.6))
alpha = alpha.point(lambda v: 255 if v >= 140 else (0 if v < 90 else v))
out.putalpha(alpha)
out.save(P)

bg = Image.new("RGBA", out.size, (90, 150, 180, 255))
bg.alpha_composite(out)
bg.convert("RGB").save(PREV)
al3 = np.array(out)[:, :, 3]
print("partial-alpha before:", before, "after:",
      round(float(((al3 > 0) & (al3 < 255)).mean()), 4))
print("saved", P, PREV)
