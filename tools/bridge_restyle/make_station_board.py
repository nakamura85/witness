# -*- coding: utf-8 -*-
# v4.10: 柳条湖站牌 rev2——用户反馈「字体不工整、小字贴底边潦草、没二战感觉」：
#   ① 字体 黑体(simhei) → 楷体(simkai)——民国/满洲时期站牌的标准字样，工整带笔锋；
#   ② 「南满铁路」小字上移，底边留 22px 边距（rev1 画在 226、板底 252 直接裁字）；
#   ③ 水渍全部避开文字区、四角铆钉、双线细框——满铁白瓷站牌形制。
# 钢笔淡彩做旧：奶白瓷板罩染 + 手绘墨框 + 木纹立柱，四边透明。
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import random

random.seed(19310918)
W, H = 480, 560
img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
d = ImageDraw.Draw(img)

BOARD = (24, 30, 456, 252)          # 板面 432x222
POSTS = [(64, 252, 100, 552), (380, 252, 416, 552)]
wood = (0x6b, 0x4d, 0x2c, 255)
wood_d = (0x4a, 0x33, 0x1c, 255)
ink = (0x1c, 0x15, 0x0e, 255)

# —— 立柱（先画，板压柱顶）——
for (x0, y0, x1, y1) in POSTS:
    d.rectangle((x0, y0, x1, y1), fill=wood, outline=ink, width=3)
    for gy in range(y0 + 18, y1 - 10, 26):   # 木纹
        d.line((x0 + 4, gy, x1 - 4, gy + random.randint(-2, 2)), fill=wood_d, width=2)

# —— 板面：奶白瓷板 + 淡彩罩染水渍（只走边角，避开文字区）——
d.rectangle(BOARD, fill=(0xf1, 0xe9, 0xd6, 255))
for _ in range(12):
    x = random.choice([BOARD[0] + random.randint(0, 70), BOARD[2] - random.randint(0, 70)])
    y = random.choice([BOARD[1] + random.randint(0, 36), BOARD[3] - random.randint(0, 20)])
    r = random.randint(8, 28)
    c = random.choice([(0xb8, 0xa8, 0x8a, 11), (0x9a, 0x9f, 0x8a, 9), (0xc9, 0xb6, 0x92, 10)])
    d.ellipse((x - r, y - r, x + r, y + r), fill=c)

# 手绘感墨框（轻抖动，工整为先）+ 内侧细双线——满铁瓷牌的双框形制
def wobble_line(p0, p1, width=5, amp=1):
    pts = []
    for i in range(25):
        t = i / 24
        x = p0[0] + (p1[0] - p0[0]) * t + random.randint(-amp, amp)
        y = p0[1] + (p1[1] - p0[1]) * t + random.randint(-amp, amp)
        pts.append((x, y))
    d.line(pts, fill=ink, width=width, joint="curve")

wobble_line((BOARD[0], BOARD[1]), (BOARD[2], BOARD[1]))
wobble_line((BOARD[2], BOARD[1]), (BOARD[2], BOARD[3]))
wobble_line((BOARD[2], BOARD[3]), (BOARD[0], BOARD[3]))
wobble_line((BOARD[0], BOARD[3]), (BOARD[0], BOARD[1]))
inner = (BOARD[0] + 10, BOARD[1] + 10, BOARD[2] - 10, BOARD[3] - 10)
d.rectangle(inner, outline=(0x2a, 0x22, 0x18, 200), width=2)

# 四角铆钉
for (rx, ry) in [(BOARD[0]+18, BOARD[1]+18), (BOARD[2]-18, BOARD[1]+18),
                 (BOARD[0]+18, BOARD[3]-18), (BOARD[2]-18, BOARD[3]-18)]:
    d.ellipse((rx-5, ry-5, rx+5, ry+5), fill=(0x33, 0x2a, 0x1e, 255))
    d.ellipse((rx-3, ry-3, rx+1, ry+1), fill=(0x8a, 0x80, 0x70, 180))

def load_font(size):
    # v4.10: 楷体优先——民国站牌标准字样；仿宋/宋体兜底
    for f in (r"C:\Windows\Fonts\simkai.ttf", r"C:\Windows\Fonts\KAIU.TTF",
              r"C:\Windows\Fonts\simfang.ttf", r"C:\Windows\Fonts\simsun.ttc",
              r"C:\Windows\Fonts\simhei.ttf"):
        try:
            return ImageFont.truetype(f, size)
        except Exception:
            pass
    return ImageFont.load_default()

# —— 主字「柳条湖」：楷体 96，居中偏上 ——
f_main = load_font(96)
txt = "柳条湖"
bb = d.textbbox((0, 0), txt, font=f_main)
tw, th = bb[2] - bb[0], bb[3] - bb[1]
tx = (BOARD[0] + BOARD[2] - tw) // 2 - bb[0]
ty = BOARD[1] + 30 - bb[1]
d.text((tx + 2, ty + 2), txt, font=f_main, fill=(0x3a, 0x30, 0x22, 70))   # 极淡影
d.text((tx, ty), txt, font=f_main, fill=(0x17, 0x12, 0x0c, 255))

# —— 分隔细线 + 小字「南满铁路」：楷体 30，底边留 22px 边距（rev1 裁字修复）——
ly = BOARD[1] + 152
d.line((BOARD[0] + 120, ly, BOARD[2] - 120, ly), fill=(0x2a, 0x22, 0x18, 190), width=2)

f_sub = load_font(30)
sub = "南满铁路"
bb = d.textbbox((0, 0), sub, font=f_sub)
sw = bb[2] - bb[0]
sy = ly + 12 - bb[1]
d.text(((BOARD[0] + BOARD[2] - sw) // 2 - bb[0], sy), sub,
       font=f_sub, fill=(0x1c, 0x15, 0x0e, 255))
# 小字底边校验：sy + 字高 ≤ BOARD[3] - 22
print("sub bottom y =", sy + (bb[3] - bb[1]), " board bottom margin =", BOARD[3] - (sy + (bb[3] - bb[1])))

# 边角磨损：白漆剥落（只碰四角，不碰文字）
for _ in range(7):
    x = random.choice([BOARD[0] + random.randint(0, 34), BOARD[2] - random.randint(0, 34)])
    y = random.choice([BOARD[1] + random.randint(0, 22), BOARD[3] - random.randint(0, 22)])
    r = random.randint(5, 13)
    d.ellipse((x - r, y - r, x + r, y + r), fill=(0xd8, 0xcc, 0xb2, 170))

img = img.filter(ImageFilter.GaussianBlur(0.35))
out = r"C:\Users\nakam\Downloads\FeiniuSync\witness\assets\art\props\liutiaohu_station_board.png"
img.save(out)
print("station board ok", img.size)
