"""Tips screens in English: work/translation/en/tips.json {"001": ["title", "body"]} -> work/translation/en/tips/tipsbgNNN.png
python tools/tips.py [NNN ...]    python tools/tips.py check"""
import json, os, sys, numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import labels as L, textlib as T
OUT = 'work/translation/en/'; TITLE = (6, 149, 384, 171); BODY = (18, 176, 478, 232); BW = 440
LONG = {'075', '077', '081', '095'}   # their Japanese titles run 2 pixels further
F = {}
def width(t, size, w): 
    f = F.setdefault((size, w), L.font(int(size * L.Z), w)); return f.getlength(t) / L.Z
def wrap(t, size=13.5, w=500):
    out = []
    for p in t.split('\n'):
        l = ''
        for x in p.split(' '):
            n = (l + ' ' + x).strip()
            if l and width(n, size, w) > BW: out.append(l); l = x
            else: l = n
        out.append(l)
    return out
def fill(a, box):
    """remove the white text: masked pixels are filled in from their surroundings"""
    x0, y0, x1, y1 = box; R = a[y0-2:y1+2, x0-2:x1+2].astype(float); v = R.min(2); bg = np.minimum(np.roll(v, 3, 1), np.roll(v, -3, 1)); m = (v > 105) & (v > np.median(v) + 35)
    q = L.grow(m.astype(float), 2) > .5; q[:2] = q[-2:] = 0; q[:, :2] = q[:, -2:] = 0; k = ~q
    med = np.array([np.median(R[y][k[y]], 0) if k[y].any() else np.median(R[k], 0) for y in range(len(R))]); R[q] = np.repeat(med[:, None], R.shape[1], 1)[q]
    for _ in range(60):
        s = (np.roll(R, 1, 0) + np.roll(R, -1, 0) + 3 * np.roll(R, 1, 1) + 3 * np.roll(R, -1, 1)) / 8; R[q] = s[q]
    a[y0-2:y1+2, x0-2:x1+2] = np.clip(R, 0, 255)
def render(n, title, body):
    a = np.asarray(Image.open('work/source/tips/tipsbg%s.png' % n).convert('RGBA'), float).copy(); rgb = a[..., :3]; fill(rgb, (6, 149, 386, 171) if n in LONG else TITLE); fill(rgb, BODY)
    def put(t, x, y, w, size, wgt):
        m = L.mask(t, w, 20, size, wgt, 0, 'l', 0, .8); q = a[y:y+20, x:x+w]; L.over(q, (0, 10, 30), L.blur(L.grow(m), .8, .9)); L.over(q, (255, 255, 255), m)
    put(title, 12, 149, 366, 15, 600)
    for i, l in enumerate(wrap(body)): put(l, 30, 174 + 18 * i, 446, 13.5, 500)
    os.makedirs(OUT + 'tips', exist_ok=True); Image.fromarray(np.clip(a, 0, 255).astype('uint8'), 'RGBA').save(OUT + 'tips/tipsbg%s.png' % n)
if __name__ == '__main__':
    D = json.load(open(OUT + 'tips.json', encoding='utf-8')); bad = [(n, 'body needs %d lines, 3 fit' % len(wrap(b))) for n, (t, b) in D.items() if len(wrap(b)) > 3] + [(n, 'title too wide') for n, (t, b) in D.items() if width(t, 15, 600) * .8 > 366]
    print(len(D), 'tips', bad)
    if 'check' not in sys.argv: [render(n, *D[n]) for n in (sys.argv[1:] or D)]
