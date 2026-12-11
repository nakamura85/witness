"""v4.05: 把断轨贴图下半部矩形焦土带做左右下三边羽化，消除方块硬切。
上半部钢轨断头保留不透明；下半部焦土向两侧和底部融进地面。"""
from PIL import Image
import numpy as np

SRC = "assets/art/props/rail_blast_wash.png"
DST = "assets/art/props/rail_blast_wash.png"
PREV = "tools/bridge_restyle/previews/v405_blast_feathered.png"

im = Image.open(SRC).convert("RGBA")
a = np.array(im).astype(np.float32)
al = a[:, :, 3]
h, w = al.shape

# 逐像素羽化 mask
yy, xx = np.mgrid[0:h, 0:w]
mask = np.ones((h, w), dtype=np.float32)

# 下半部（y > 0.52h）左右各 46px 淡入
lower = yy > 0.52 * h
edge = 46.0
left = np.clip(xx / edge, 0, 1)
right = np.clip((w - 1 - xx) / edge, 0, 1)
side = np.minimum(left, right)
# smoothstep
side = side * side * (3 - 2 * side)
mask = np.where(lower, mask * side, mask)

# 底部 72px 淡出（贴地融合，避免硬切边）
bot = 72.0
bf = np.clip((h - 1 - yy) / bot, 0, 1)
bf = bf * bf * (3 - 2 * bf)
mask = mask * bf

# 应用
new_al = al * mask
a[:, :, 3] = np.clip(new_al, 0, 255)
out = Image.fromarray(a.astype(np.uint8), "RGBA")
out.save(DST)

# 预览：游戏地面底色
bg = Image.new("RGBA", out.size, (150, 138, 108, 255))
bg.alpha_composite(out)
bg.convert("RGB").save(PREV)

# 统计
print("alpha>128 frac before/after:",
      round(float((al > 128).mean()), 3), round(float((new_al > 128).mean()), 3))
print("saved", DST, PREV)
