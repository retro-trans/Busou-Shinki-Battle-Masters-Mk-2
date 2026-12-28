"""Pictures made of several tiles: caution screen and staff roll.
python tools/panels.py boxes   find the text boxes of the staff roll -> work/source/credits_boxes.json + numbered sheets work/shots/credN.png
python tools/panels.py         render work/translation/en/{caution,credits}.json into work/translation/en/tex/"""
import json, glob, os, sys, numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import labels as L
CRED = '899b9 c66d7 685a9 6f925 2f9b1 3cd52 8fa7c 797e4 bdd87 c1f26 2bce8 9fb7f b47cc 31d64 60654'.split(); CAUT = '7357b ffd99 43917 06a83 d1bb6 cba43 84ba3 d8383'.split(); OUT = 'work/translation/en/'
path = lambda p: glob.glob('work/source/tex/%s*.png' % p)[0]
def load(ps, cols):
    t = [np.asarray(Image.open(path(p)).convert('RGBA')) for p in ps]; return np.vstack([np.hstack(t[i:i+cols]) for i in range(0, len(t), cols)])
def save(a, ps, cols, h, w):
    for i, p in enumerate(ps): y, x = i // cols * h, i % cols * w; Image.fromarray(a[y:y+h, x:x+w], 'RGBA').save(OUT + 'tex/' + os.path.basename(path(p)))
def boxes():
    a = load(CRED, 1); m = a[..., 3] > 90; r = m.any(1); out = []; y = 0; H = len(r)
    while y < H:
        if not r[y]: y += 1; continue
        e = y
        while e < H and r[e]: e += 1
        # lines set 16 pixels apart touch each other: cut tall groups into equal lines
        n = max(1, round((e - y) / 16.2))
        for k in range(n):
            t, b = y + (e - y) * k // n, y + (e - y) * (k + 1) // n; c = m[t:b].any(0); xs = np.nonzero(c)[0]
            if not len(xs): continue
            s = xs[0]; p = s
            for x in list(xs[1:]) + [10 ** 6]:
                if x - p > 18: out.append([int(s), int(t), int(p) + 1, int(b)]); s = x
                p = x
        y = e
    json.dump(out, open('work/source/credits_boxes.json', 'w')); print(len(out), 'boxes'); bg = Image.new('RGBA', (560, H), (50, 50, 70, 255)); bg.alpha_composite(Image.fromarray(a), (48, 0)); d = ImageDraw.Draw(bg)
    for i, (x0, y0, x1, y1) in enumerate(out): d.text((x0 + 48 - 22, y0 + 2), str(i), fill=(255, 255, 0))
    for k in range(0, H, 1100): bg.crop((0, k, 560, min(H, k + 1100))).convert('RGB').resize((1120, 2 * (min(H, k + 1100) - k))).save('work/shots/cred%d.png' % (k // 1100))
C2 = 384   # stay within x 22-492: the screen shows 480 of the 512 pixels (Japanese text: 24-491). Second column of names, moved right from 362: English names are longer. "A / B" = two names of one box
def put(a, t, l, r, t0, t1, al):
    m = L.mask(t, r - l, 16, 13, 600, 0, al); w = a[t0:t1, l:r].copy(); L.over(w, (90, 190, 255), L.blur(m, .8, 1.3)); L.over(w, (255, 255, 255), m); a[t0:t1, l:r] = np.maximum(a[t0:t1, l:r], w) if a[t0:t1, l:r].any() else w
def credits():
    a = np.zeros((512 * len(CRED), 512, 4)); src = load(CRED, 1); B = json.load(open('work/source/credits_boxes.json')); T = json.load(open(OUT + 'credits.json', encoding='utf-8')); keep = {int(k) for k, v in T.items() if v == '='}
    for i, (x0, y0, x1, y1) in enumerate(B):
        t = T[str(i)]
        if i in keep: a[y0:y1, x0:x1] = src[y0:y1, x0:x1]; continue
        if not t: continue
        if 272 <= x0 <= 284: x0 -= 10   # company names stood back behind a bracket
        c = (x0 + x1) / 2; yc = (y0 + y1) // 2; t0, t1 = yc - 8, yc + 8; same = [b for j, b in enumerate(B) if j != i and abs((b[1] + b[3]) / 2 - yc) < 6]
        if not same and abs(c - 256) < 14: al, l, r = 'c', 22, 490
        elif x1 <= 248 and abs(x1 - 243) < 15: al, l, r = 'r', 22, 246
        else: al = 'l'; l = C2 if 355 <= x0 <= 372 else x0 - 1; r = C2 - 6 if l < C2 and (' / ' in t or any(355 <= b[0] <= 372 for b in same)) else min([b[0] - 6 for b in same if b[0] > x0] or [492])
        for t, l, r in zip(t.split(' / '), (l, C2), (r, 492)) if ' / ' in t else [(t, l, r)]: put(a, t, l, r, t0, t1, al)
    save(np.clip(a, 0, 255).astype('uint8'), CRED, 1, 512, 512)
def caution():
    a = np.full((256, 512, 4), 255.0)
    for y, size, wgt, parts in json.load(open(OUT + 'caution.json', encoding='utf-8')):
        t = ''.join(p[0] for p in parts); f = L.font(int(size * L.Z), wgt); W = f.getlength(t) / L.Z; x = 176 + 64 - W / 2 if False else 254 - W / 2
        im = Image.new('RGB', (512 * L.Z // 2, 40 * L.Z // 2), 'white'); d = ImageDraw.Draw(im); f = L.font(int(size * L.Z // 2), wgt)
        for s, c in parts: d.text((x * L.Z / 2, 28 * L.Z // 2), s, font=f, fill=tuple(c), anchor='ls'); x += f.getlength(s) / (L.Z / 2)
        q = np.asarray(im.resize((512, 40), Image.BOX), float); a[y-28:y+12, :, :3] = np.minimum(a[y-28:y+12, :, :3], q)
    a[80:82, 74:432, :3] = (255, 0, 0) if False else a[80:82, 74:432, :3]
    save(a.astype('uint8'), CAUT, 4, 128, 128)
if __name__ == '__main__':
    if sys.argv[1:] == ['boxes']: boxes()
    else:
        caution()
        if os.path.exists(OUT + 'credits.json'): credits()
