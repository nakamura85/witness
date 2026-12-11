# -*- coding: utf-8 -*-
# v4.08: 柳条湖站牌——满铁式车站名牌（白底墨字 + 木立柱），替代旧地名木牌。
# 用户反馈：牌子应该像火车站里表示「这是什么站」的站牌，而不是一块木牌。
# 钢笔淡彩做旧：奶白瓷板罩染水渍 + 手绘抖动墨框 + 木纹立柱，四边透明。
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import random

random.seed(19310918)
W, H = 480, 560
img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
d = ImageDraw.Draw(img)

BOARD = (24, 30, 456, 252)          # 板面
POSTS = [(64, 252, 100, 552), (380, 252, 416, 552)]
wood = (0x6b, 0x4d, 0x2c, 255)
wood_d = (0x4a, 0x33, 0x1c, 255)
ink = (0x1c, 0x15, 0x0e, 255)

# —— 立柱（先画，板压柱顶）——
for (x0, y0, x1, y1) in POSTS:
    d.rectangle((x0, y0, x1, y1), fill=wood, outline=ink, width=3)
    for gy in range(y0 + 18, y1 - 10, 26):   # 木纹
        d.line((x0 + 4, gy, x1 - 4, gy + random.randint(-2, 2)), fill=wood_d, width=2)

# —— 板面：奶白瓷板 + 淡彩罩染水渍 ——
d.rectangle(BOARD, fill=(0xf1, 0xe9, 0xd6, 255))
for _ in range(14):
    # 水渍靠边角走，避开中央文字区；大半径低alpha，只留淡淡的罩染痕
    x = random.choice([BOARD[0] + random.randint(0, 90), BOARD[2] - random.randint(0, 90)])
    y = random.choice([BOARD[1] + random.randint(0, 44), BOARD[3] - random.randint(0, 30)])
    r = random.randint(10, 34)
    c = random.choice([(0xb8, 0xa8, 0x8a, 13), (0x9a, 0x9f, 0x8a, 10), (0xc9, 0xb6, 0x92, 12)])
    d.ellipse((x - r, y - r, x + r, y + r), fill=c)

# 手绘感墨框（抖动线）
def wobble_line(p0, p1, width=6):
    pts = []
    for i in range(25):
        t = i / 24
        x = p0[0] + (p1[0] - p0[0]) * t + random.randint(-2, 2)
        y = p0[1] + (p1[1] - p0[1]) * t + random.randint(-2, 2)
        pts.append((x, y))
    d.line(pts, fill=ink, width=width, joint="curve")

wobble_line((BOARD[0], BOARD[1]), (BOARD[2], BOARD[1]))
wobble_line((BOARD[2], BOARD[1]), (BOARD[2], BOARD[3]))
wobble_line((BOARD[2], BOARD[3]), (BOARD[0], BOARD[3]))
wobble_line((BOARD[0], BOARD[3]), (BOARD[0], BOARD[1]))

def load_font(size):
    for f in (r"C:\Windows\Fonts\simhei.ttf", r"C:\Windows\Fonts\msyh.ttc",
              r"C:\Windows\Fonts\msyhbd.ttc", r"C:\Windows\Fonts\simsun.ttc"):
        try:
            return ImageFont.truetype(f, size)
        except Exception:
            pass
    return ImageFont.load_default()

f_main = load_font(104)
txt = "柳条湖"
bb = d.textbbox((0, 0), txt, font=f_main)
tw, th = bb[2] - bb[0], bb[3] - bb[1]
tx = (BOARD[0] + BOARD[2] - tw) // 2 - bb[0]
ty = BOARD[1] + 26 - bb[1]
d.text((tx + 3, ty + 3), txt, font=f_main, fill=(0x3a, 0x30, 0x22, 90))   # 淡影
d.text((tx, ty), txt, font=f_main, fill=(0x17, 0x12, 0x0c, 255))

f_sub = load_font(26)
sub = "· 南满铁路 ·"
bb = d.textbbox((0, 0), sub, font=f_sub)
sw = bb[2] - bb[0]
d.text(((BOARD[0] + BOARD[2] - sw) // 2 - bb[0], BOARD[1] + 196), sub,
       font=f_sub, fill=(0x2a, 0x22, 0x16, 230))

# 边角磨损：白漆剥落
for _ in range(9):
    x = random.choice([BOARD[0] + random.randint(0, 40), BOARD[2] - random.randint(0, 40)])
    y = random.choice([BOARD[1] + random.randint(0, 26), BOARD[3] - random.randint(0, 26)])
    r = random.randint(6, 16)
    d.ellipse((x - r, y - r, x + r, y + r), fill=(0xd8, 0xcc, 0xb2, 180))

img = img.filter(ImageFilter.GaussianBlur(0.4))
out = r"C:\Users\nakam\Downloads\FeiniuSync\witness\assets\art\props\liutiaohu_station_board.png"
img.save(out)
print("station board ok", img.size)
