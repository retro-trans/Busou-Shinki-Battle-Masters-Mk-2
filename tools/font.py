"""himeFont: 44 pages of 128x128 4-bit swizzled GIM pictures (each with the same 16-colour palette) and a 9-byte-per-glyph table
(u16 code, x, y, w, h, x offset, y offset, page); footer: u16 glyph count... see docs/formats.md."""
import struct, numpy as np
PG = 0x20F0
class Font:
    def __init__(s, gim, fnt):
        s.g = bytearray(gim); s.f = bytes(fnt); s.n = (len(gim) - 0x20) // PG; s.count = (len(fnt) - 3) // 9
        s.rec = {}
        for i in range(s.count): r = struct.unpack_from('<HBBBBBBB', s.f, i*9); s.rec[r[0]] = list(r[1:])
        s.tail = s.f[s.count*9:]
        s.pages = [s.get(i) for i in range(s.n)]
    def base(s, i): return 0x20 + i*PG
    def get(s, i):
        p = s.base(i) + 0x10 + 0x50; a = np.frombuffer(bytes(s.g[p:p+8192]), np.uint8).reshape(16, 4, 8, 16).transpose(0, 2, 1, 3).reshape(128, 64)
        o = np.zeros((128, 128), np.uint8); o[:, 0::2] = a & 15; o[:, 1::2] = a >> 4; return o
    def pal(s, i=0): p = s.base(i) + 0x10 + 0x2050 + 0x50; return np.frombuffer(bytes(s.g[p:p+64]), np.uint8).reshape(16, 4)
    def put(s, i, a, ramp=False):
        """store a 128x128 index array in page i (appended when i == n); ramp: linear alpha palette"""
        if i == s.n: s.g[s.base(i):s.base(i)] = s.g[s.base(0):s.base(1)]; s.n += 1; s.pages.append(None)
        b = (a[:, 0::2] | a[:, 1::2] << 4).astype(np.uint8).reshape(16, 8, 4, 16).transpose(0, 2, 1, 3).tobytes(); p = s.base(i) + 0x60; s.g[p:p+8192] = b
        if ramp:
            p = s.base(i) + 0x20B0
            for k in range(16): s.g[p+4*k:p+4*k+4] = bytes((255, 255, 255, k * 17))
        s.pages[i] = a
    def build(s):
        # block headers: 0x10 = root (type 2: size of everything below)
        struct.pack_into('<I', s.g, 0x14, 0x10 + s.n * PG)
        codes = sorted(s.rec); f = b''.join(struct.pack('<HBBBBBBB', c, *s.rec[c]) for c in codes)
        return bytes(s.g), f + s.f[s.count*9:]
CHARS = [chr(c) for c in range(0x21, 0x7f)] + list('‘’“”…—–·éèêàáâäçíïñóôöúûüÉ')
SIZE, WGHT, BASE = 13, 540, 13  # pixel size, weight, baseline row inside the 14-pixel line
def latin(size=SIZE, wght=WGHT):
    from PIL import Image, ImageDraw, ImageFont
    f = ImageFont.truetype('C:/Windows/Fonts/NotoSansJP-VF.ttf', size * 8); f.set_variation_by_axes([wght]); out = {}
    dig = max(f.getlength(d) for d in '0123456789') / 8
    for ch in CHARS:
        w = f.getlength(ch) / 8; adv = max(2, round(dig if ch.isdigit() else w + .15)); pad = 2
        im = Image.new('L', ((adv + 2 * pad) * 8, 18 * 8)); ox = pad * 8 + round((adv - w) * 4)
        ImageDraw.Draw(im).text((ox, BASE * 8), ch, font=f, fill=255, anchor='ls')
        a = np.asarray(im).reshape(18, 8, -1, 8).mean((1, 3)) / 255; a = np.clip(a * 1.25, 0, 1); q = np.round(a * 15).astype(np.uint8); q[q < 2] = 0
        ys = np.nonzero(q.any(1))[0]; xs = np.nonzero(q.any(0))[0]; y0, y1 = ys[0], ys[-1] + 1
        x0, x1 = min(pad, xs[0]), max(xs[-1] + 1, pad + 1); out[ch] = (q[y0:y1, x0:x1], y0, adv, x0 - pad)
    return out
def install(F, size=SIZE, wght=WGHT):
    """draw the Latin set on a new page; record: x offset field = ADVANCE for codes below 0x3000 (read by the new text code)"""
    G = latin(size, wght); pg = np.zeros((128, 128), np.uint8); x = y = 1; rh = 0; idx = F.n; adv = {' ': 4}
    for ch, (q, y0, a, sh) in sorted(G.items(), key=lambda t: -t[1][0].shape[0]):
        h, w = q.shape
        if x + w + 1 > 128: x = 1; y += rh + 1; rh = 0
        assert y + h < 128; pg[y:y+h, x:x+w] = q; F.rec[ord(ch)] = [x, y, w, h, a, y0, idx]; x += w + 1; rh = max(rh, h); adv[ch] = a
    F.put(idx, pg, True); F.rec[0x20] = [127, 127, 1, 1, adv[' '], 12, idx]
    for c, r in F.rec.items():
        if c < 0x3000 and chr(c) not in adv: r[4] = 14; adv[chr(c)] = 14
    return adv
def draw(F, text, adv):
    """preview: pen positions as the patched game computes them (scale 1)"""
    from PIL import Image
    W = 340; L = text.split('\n'); o = np.zeros((16 * len(L) + 2, W))
    for k, l in enumerate(L):
        x = 0
        for ch in l:
            r = F.rec.get(ord(ch), F.rec[0x2d]); X, Y, w, h, a, yo, p = r; lat = ord(ch) < 0x3000
            px = x if lat else x + ((14 - w) // 2 if w > 7 else a); al = F.pal(p)[F.pages[p][Y:Y+h, X:X+w]][..., 3]
            s = o[k*16+yo:k*16+yo+h, px:px+w]; np.maximum(s, al[:s.shape[0], :s.shape[1]], out=s); x += adv.get(ch, a) if lat else 14
    return o
if __name__ == '__main__':
    import sys, json; from PIL import Image
    S = 'work/source/cpk/DATA2/font/himeFont.'; T = "Alright, first we need to get you a Shinki.\nYou pay with the Shinki Points you just\nregistered. “Wow!” Quick jumps… (1,234 spt)\nHauling型 LP: 450 / ATK: 45 Mk.2 & 100%"
    ims = []
    for sz, wg in ((13, 520), (14, 520), (14, 620)):
        F = Font(open(S+'gim', 'rb').read(), open(S+'fnt', 'rb').read()); adv = install(F, sz, wg); ims.append(draw(F, T, adv)); print(sz, wg, sum(adv[c] for c in 'the quick brown fox jumps over it') / 33)
    a = np.concatenate(ims); im = Image.fromarray((40 + a * .84).astype('uint8')); im.resize((im.width * 3, im.height * 3), 0).save('work/shots/font1.png')
