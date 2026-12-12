# -*- coding: utf-8 -*-
"""
v4.12: 户外道具贴图去雪 —— sandbags.png / telcrate.png / crate.png 顶部
带大量积雪（实机截图里读成「白色石堆」「白色絮状残留」，用户七图反馈
旱地初秋场景细节不合理）。做法沿用 make_crate_indoor.py：检测「亮白低
饱和」雪像素，用其正下方最近非雪像素的颜色替换 + 每像素抖动保水彩颗粒；
alpha 不动。**覆盖原图**（用户惯例：图片一律覆盖不累加）。
江桥雪原（冬季）不受影响：雪顶是江桥美术的合理部分？——不，江桥雪原
地面本来就是雪，无雪顶箱子在那里读成干净箱子，两关共用贴图取旱地口径。
"""
from PIL import Image
import random
import sys

BASE = r"C:/Users/nakam/Downloads/FeiniuSync/witness/assets/art/props/"
TARGETS = ["sandbags.png", "telcrate.png", "crate.png"]
# 每个贴图的材质基准色（非雪部分的代表色），用于雪像素替换的色相偏移
TINT = {
    "sandbags.png": (10, -6, -22),   # 麻袋土黄方向
    "telcrate.png": (2, -4, -18),    # 风化木灰褐方向
    "crate.png": (12, -6, -24),      # 木箱暖木色方向
}

random.seed(19310918)


def is_snow(p):
    r, g, b, a = p
    if a < 10:
        return False
    mx, mn = max(r, g, b), min(r, g, b)
    return mx > 172 and (mx - mn) < 32


for name in TARGETS:
    path = BASE + name
    img = Image.open(path).convert("RGBA")
    W, H = img.size
    px = img.load()
    dr, dg, db = TINT[name]
    changed = 0
    for x in range(W):
        ref = None
        for y in range(H - 1, -1, -1):
            p = px[x, y]
            if not is_snow(p):
                ref = p
            elif ref is not None:
                r, g, b, a = ref
                j = random.randint(-9, 9)
                px[x, y] = (
                    max(0, min(255, r + j + dr)),
                    max(0, min(255, g + j + dg)),
                    max(0, min(255, b + j + db)),
                    a,
                )
                changed += 1
    img.save(path)
    print(f"{name}: {changed} snow px desnowed, size {img.size}")
