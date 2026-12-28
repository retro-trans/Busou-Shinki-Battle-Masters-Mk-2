"""Redraws the Japanese labels of the UI textures in English. python tools/labels.py -> work/translation/en/tex/<digest>.png
Spec: work/translation/en/labels.json {digest prefix: {"comment":.., "style": default style, "rows": [[x0,y0,x1,y1,"text", align?, style?]]}}
align l/c/r. Styles: w white, wi white italic, wb white bold, wbi, neon (black on white outline + glow in the colour found in the row), blue (cyan outline), orange (big title), icon (light blue)
Cells come from tools/gmo.py (work/source/tex/cells.json): text must stay inside the cell the model draws."""
import json, glob, os, sys, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FONT = 'C:/Windows/Fonts/NotoSansJP-VF.ttf'; Z = 8; OUT = 'work/translation/en/'
def font(size, w):
    f = ImageFont.truetype(FONT, size); f.set_variation_by_axes([w]); return f
def mask(text, w, h, size, weight, italic=0, align='c', pad=1, minsq=.62):
    """anti-aliased text mask of w x h, one baseline for all labels of a size; squeezed horizontally, then shrunk, until it fits"""
    while True:
        f = font(int(size * Z), weight); L = f.getlength(text) + italic * size * Z * .75; room = (w - 2 * pad) * Z
        if L * minsq <= room or size < 7: break
        size -= .5
    M = Image.new('L', (int(L) + 8 * Z, h * Z)); d = ImageDraw.Draw(M); base = (h / 2 + size * .36) * Z; d.text((3 * Z, base), text, font=f, fill=255, anchor='ls')
    if italic: M = M.transform(M.size, Image.AFFINE, (1, italic, -italic * base, 0, 1, 0), Image.BICUBIC)
    b = M.getbbox()
    if not b: return np.zeros((h, w))
    M = M.crop((b[0], 0, b[2], h * Z)); s = min(1, room / M.width); nw = max(1, round(M.width * s)); M = M.resize((nw, h * Z), Image.LANCZOS)
    C = Image.new('L', (w * Z, h * Z)); x = {'l': pad * Z, 'c': (w * Z - nw) // 2, 'r': w * Z - nw - pad * Z}[align]; C.paste(M, (x, 0)); return np.asarray(C.resize((w, h), Image.BOX), float) / 255
def over(dst, rgb, a):
    """alpha blend colour over an RGBA float array"""
    A = dst[..., 3:] / 255; a = a[..., None]; o = a + A * (1 - a); c = np.where(o > 0, (np.array(rgb, float) * a + dst[..., :3] * A * (1 - a)) / np.maximum(o, 1e-6), dst[..., :3]); dst[..., :3] = c; dst[..., 3:] = o * 255
def blur(m, r, k=1): return np.clip(np.asarray(Image.fromarray((np.clip(m, 0, 1) * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(r)), float) / 255 * k, 0, 1)
def grow(m, n=1):
    q = Image.fromarray((np.clip(m, 0, 1) * 255).astype('uint8'))
    for _ in range(n): q = q.filter(ImageFilter.MaxFilter(3))
    return np.asarray(q, float) / 255
def draw(a, row, style):
    x0, y0, x1, y1, t = row[:5]; al = row[5] if len(row) > 5 else 'c'; st = row[6] if len(row) > 6 else style; size = row[7] if len(row) > 7 else None; w, h = x1 - x0, y1 - y0; R = a[y0:y1, x0:x1].copy(); op = R[R[..., 3] > 60]
    if st != 'paint': R[:] = 0
    if not t: a[y0:y1, x0:x1] = R; return
    if st in ('w', 'wi', 'wb', 'wbi'):
        R[..., :3] = 255; over(R, (255, 255, 255), mask(t, w, h, size or min(12.5, h * .86), 700 if 'b' in st else 500, .22 if 'i' in st else 0, al))
    elif st == 'red':   # white line with a red {r}part{/r}
        import re; q = re.split(r'\{/?r\}', t); m = mask(''.join(q), w, h, size, 500, 0, 'c'); f = font(int(size * Z), 500); xs = np.nonzero(m.max(0) > 0)[0]; k = [f.getlength(x) for x in (q[0], q[1])]; tot = f.getlength(''.join(q)); a0 = xs[0] + (xs[-1] - xs[0]) * k[0] / tot; a1 = xs[0] + (xs[-1] - xs[0]) * (k[0] + k[1]) / tot + 2; v = np.zeros(w, bool); v[int(a0):int(a1)] = 1; over(R, (255, 255, 255), m * ~v); over(R, (255, 0, 0), m * v)
    elif st == 'neon':
        s = op[:, :3].max(1) - op[:, :3].min(1); c = op[s >= np.percentile(s, 85), :3].mean(0) if len(op) else (90, 200, 255); m = mask(t, w, h, size or 13, 800, .2, al, 5); over(R, c, blur(grow(m, 2), 1.6, 1.5)); over(R, (255, 255, 255), blur(grow(m), .5, 1.25)); over(R, (16, 16, 16), m)
    elif st == 'blue': m = mask(t, w, h, size or 13, 700, 0, al, 4); over(R, (0, 190, 220), blur(grow(m, 1), 1.0, 1.5)); over(R, (0, 20, 40), blur(m, .7, 1.6)); over(R, (255, 255, 255), m)
    elif st == 'orange': m = mask(t, w, h, size or 32, 900, .18, al, 5); over(R, (70, 20, 0), blur(grow(m, 1), 1.2, 1.5)); g = np.linspace(0, 1, h)[:, None, None]; col = np.array([255, 214, 70]) * (1 - g) + np.array([250, 120, 0]) * g; q = R.copy(); over(q, (255, 255, 255), m); k = m[..., None]; R[..., :3] = q[..., :3] * (1 - k) + col * k; R[..., 3] = q[..., 3]
    elif st == 'icon': m = mask(t, w, h, size or 10, 800, 0, al, 0); over(R, (60, 170, 255), m)
    elif st == 'paint':   # white text on a painted panel: rows of the panel are refilled from their left and right neighbours first
        for y in range(h):
            l, r = a[y0+y, x0-1, :3], a[y0+y, min(x1, a.shape[1]-1), :3]; k = np.linspace(0, 1, w)[:, None]; R[y, :, :3] = l * (1 - k) + r * k
        over(R, (255, 255, 255), mask(t, w, h, size or 11, 600, .2, al))
    a[y0:y1, x0:x1] = R
def main():
    spec = json.load(open(OUT + 'labels.json', encoding='utf-8')); os.makedirs(OUT + 'tex', exist_ok=True); n = 0
    for p, s in spec.items():
        f = glob.glob('work/source/tex/%s*.png' % p); assert len(f) == 1, p
        a = np.asarray(Image.open(f[0]).convert('RGBA'), float).copy()
        for r in s['rows']: draw(a, r, s.get('style', 'w')); n += 1
        Image.fromarray(np.clip(a, 0, 255).astype('uint8'), 'RGBA').save(OUT + 'tex/' + os.path.basename(f[0]))
    print(len(spec), 'textures', n, 'labels')
if __name__ == '__main__': main()
