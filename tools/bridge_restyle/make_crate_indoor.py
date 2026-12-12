# -*- coding: utf-8 -*-
"""
v4.09: 室内木箱贴图 —— 从 crate.png（战壕弹药箱，顶部有积雪）派生一版
无雪的 crate_indoor.png，供屋内 DrawCrate 贴图化使用（用户反馈：
屋内四四方方的程序化盒子要换成图片生成贴图）。
做法：检测「亮白低饱和」的雪像素，用其正下方最近非雪像素的木色替换，
再叠一点每像素抖动，保持水彩颗粒感；alpha 不动。
"""
from PIL import Image
import random

SRC = r"C:/Users/nakam/Downloads/FeiniuSync/witness/assets/art/props/crate.png"
DST = r"C:/Users/nakam/Downloads/FeiniuSync/witness/assets/art/props/crate_indoor.png"

random.seed(19310918)
img = Image.open(SRC).convert("RGBA")
W, H = img.size
px = img.load()


def is_snow(p):
    r, g, b, a = p
    if a < 10:
        return False
    mx, mn = max(r, g, b), min(r, g, b)
    return mx > 175 and (mx - mn) < 30  # 亮白/浅灰蓝 = 雪


# 自底向上记录每列「最近的非雪像素颜色」，供上方雪像素借用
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
                max(0, min(255, r + j)),
                max(0, min(255, g + j - 3)),
                max(0, min(255, b + j - 6)),
                a,
            )

img.save(DST)
print("saved", DST, img.size)
