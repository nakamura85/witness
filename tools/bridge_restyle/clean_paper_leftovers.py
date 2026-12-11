# v4.06: 清理道具贴图中「封闭的不透明纸底/烘焙棋盘格假透明」残留。
# 判据：不透明(alpha>40) + 纸色(亮/低饱和) 或 均匀浅灰(棋盘格) 的连通片，
# 不接触图像边界（=被主体墨线包围，外层 flood-fill 当年够不到），
# 面积>150 且 bbox 短边>18（排除 legit 的细高光条）→ alpha=0 并羽化 1px。
import glob, os
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

os.makedirs('tools/bridge_restyle/previews', exist_ok=True)

def clean(path):
    im = Image.open(path).convert('RGBA')
    a = np.array(im)
    al = a[:, :, 3].astype(int)
    rgb = a[:, :, :3].astype(int)
    if (al == 0).sum() == 0:
        return None
    lum = rgb.mean(2)
    sat = rgb.max(2) - rgb.min(2)
    op = al > 40
    suspect = op & (((lum > 196) & (sat < 26)) | ((lum > 170) & (lum < 216) & (sat < 14)))
    lab, n = ndi.label(suspect)
    border = set(lab[0, :]) | set(lab[-1, :]) | set(lab[:, 0]) | set(lab[:, -1])
    clear = np.zeros_like(op)
    hits = []
    for i in range(1, n + 1):
        if i in border:
            continue
        m = lab == i
        sz = int(m.sum())
        if sz < 150:
            continue
        ys, xs = np.where(m)
        if min(xs.max() - xs.min() + 1, ys.max() - ys.min() + 1) < 18:
            continue
        clear |= m
        hits.append((sz, (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max()))))
    if not clear.any():
        return []
    # 清除 + 1px 羽化（消除白边）
    clear_d = ndi.binary_dilation(clear, iterations=1)
    a[:, :, 3][clear_d] = 0
    out = Image.fromarray(a)
    out.save(path)
    return hits

for p in sorted(glob.glob('assets/art/props/*.png')):
    try:
        hits = clean(p)
    except Exception as e:
        print(p, 'ERR', e)
        continue
    if hits:
        print('CLEANED', p.split('/')[-1], hits)
