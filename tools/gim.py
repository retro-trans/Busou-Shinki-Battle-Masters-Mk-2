"""GIM pictures, alone or embedded in GMO models. find(b) -> offsets of 'MIG.00.1PSP'; Gim(b, off): .w .h .rgba() .put(rgba) (keeps size, format, swizzle; quantizes to the stored palette size)"""
import struct, numpy as np
MAGIC = b'MIG.00.1PSP'
def find(b):
    o, i = [], b.find(MAGIC)
    while i >= 0: o.append(i); i = b.find(MAGIC, i + 1)
    return o
BPP = {0: 16, 1: 16, 2: 16, 3: 32, 4: 4, 5: 8, 6: 16, 7: 32}
def unpack_color(d, f):
    if f == 3: return np.frombuffer(d, np.uint8).reshape(-1, 4).copy()
    v = np.frombuffer(d, '<u2').astype(int); o = np.zeros((len(v), 4), np.uint8)
    if f == 0: o[:, 0] = (v & 31) * 255 // 31; o[:, 1] = (v >> 5 & 63) * 255 // 63; o[:, 2] = (v >> 11) * 255 // 31; o[:, 3] = 255
    elif f == 1: o[:, 0] = (v & 31) * 255 // 31; o[:, 1] = (v >> 5 & 31) * 255 // 31; o[:, 2] = (v >> 10 & 31) * 255 // 31; o[:, 3] = (v >> 15) * 255
    else: o[:, 0] = (v & 15) * 17; o[:, 1] = (v >> 4 & 15) * 17; o[:, 2] = (v >> 8 & 15) * 17; o[:, 3] = (v >> 12) * 17
    return o
def pack_color(c, f):
    c = c.astype(int)
    if f == 3: return c.astype(np.uint8).tobytes()
    q = lambda x, n: (x * n + 127) // 255
    if f == 0: v = q(c[:, 0], 31) | q(c[:, 1], 63) << 5 | q(c[:, 2], 31) << 11
    elif f == 1: v = q(c[:, 0], 31) | q(c[:, 1], 31) << 5 | q(c[:, 2], 31) << 10 | (c[:, 3] >= 128) << 15
    else: v = q(c[:, 0], 15) | q(c[:, 1], 15) << 4 | q(c[:, 2], 15) << 8 | q(c[:, 3], 15) << 12
    return v.astype('<u2').tobytes()
class Gim:
    def __init__(s, b, off=0):
        s.b = b; s.off = off; s.img = s.pal = None; s._walk(off + 16)
        o = s.img; s.fmt, s.swz, s.w, s.h, s.bpp, s.pw, s.ph = struct.unpack_from('<4x7H', b, o + 16)
        s.data = o + 16 + struct.unpack_from('<I', b, o + 16 + 0x1c)[0]; s.stride = (s.w * BPP[s.fmt] // 8 + 15) // 16 * 16; s.rows = (s.h + s.ph - 1) // s.ph * s.ph
        s.levels = struct.unpack_from('<H', b, o + 16 + 0x2c)[0]
        if s.fmt in (4, 5):
            p = s.pal; s.pf, _, s.pn = struct.unpack_from('<4xHHH', b, p + 16); s.pdata = p + 16 + struct.unpack_from('<I', b, p + 16 + 0x1c)[0]
    def _walk(s, o):
        t, _, n, nx, hd = struct.unpack_from('<HHIII', s.b, o); e = o + n
        if t == 4 and s.img is None: s.img = o
        if t == 5 and s.pal is None: s.pal = o
        if t in (2, 3):
            q = o + nx
            while q + 16 <= e and q < len(s.b):
                n2 = struct.unpack_from('<I', s.b, q + 4)[0]; s._walk(q)
                if n2 < 16: break
                q += n2
    def _raw(s):
        a = np.frombuffer(bytes(s.b[s.data:s.data + s.stride * s.rows]), np.uint8)
        if s.swz: a = a.reshape(s.rows // 8, s.stride // 16, 8, 16).transpose(0, 2, 1, 3)
        return a.reshape(s.rows, s.stride)
    def index(s):
        a = s._raw(); return (np.stack([a & 15, a >> 4], -1).reshape(s.rows, -1) if s.fmt == 4 else a)[:s.h, :s.w]
    def palette(s): n = s.pn * (4 if s.pf == 3 else 2); return unpack_color(bytes(s.b[s.pdata:s.pdata + n]), s.pf)
    def rgba(s):
        if s.fmt in (4, 5): return s.palette()[s.index() % s.pn]
        a = s._raw(); return unpack_color(a.tobytes(), s.fmt).reshape(s.rows, -1, 4)[:s.h, :s.w]
    def _store(s, a):
        r = np.zeros((s.rows, s.stride), np.uint8); r[:a.shape[0], :a.shape[1]] = a
        if s.swz: r = r.reshape(s.rows // 8, 8, s.stride // 16, 16).transpose(0, 2, 1, 3)
        s.b[s.data:s.data + s.stride * s.rows] = r.tobytes()
    def put(s, im, newpal=False):
        """write an RGBA array of the same size into s.b (bytearray)"""
        assert im.shape == (s.h, s.w, 4)
        if s.fmt not in (4, 5): return s._store(np.frombuffer(pack_color(im.reshape(-1, 4), s.fmt), np.uint8).reshape(s.h, -1))
        n = min(s.pn, 16 if s.fmt == 4 else 256)
        if newpal == 'auto':   # keep the old palette unless some colour of the new picture is far from every entry
            q = s.palette()[:n].astype(int); u = np.unique(im.reshape(-1, 4) // 8 * 8, axis=0).astype(int); u[:, :3] = u[:, :3] * u[:, 3:] // 255; q[:, :3] = q[:, :3] * q[:, 3:] // 255
            newpal = max((((u[k:k+4096, None] - q[None]) ** 2).sum(-1).min(1).max() for k in range(0, len(u), 4096)), default=0) > (4000 if s.fmt == 5 else 9000)
        if newpal:
            from PIL import Image
            q = Image.fromarray(im, 'RGBA').quantize(n, method=Image.Quantize.FASTOCTREE, dither=0); p = np.array(q.palette.getdata()[1][:n*4] if False else list(q.palette.palette), np.uint8).reshape(-1, 4)[:n]; p = np.vstack([p, np.zeros((s.pn - len(p), 4), np.uint8)]); d = pack_color(p, s.pf); s.b[s.pdata:s.pdata + len(d)] = d
        pal = s.palette()[:n].astype(int); pm = pal.copy(); pm[:, :3] = pal[:, :3] * pal[:, 3:] // 255; f = im.reshape(-1, 4).astype(int); fm = f.copy(); fm[:, :3] = f[:, :3] * f[:, 3:] // 255
        u, inv = np.unique(fm, axis=0, return_inverse=True); ix = np.concatenate([((u[k:k+4096, None] - pm[None]) ** 2).sum(-1).argmin(1) for k in range(0, len(u), 4096)])[inv.ravel()].astype(np.uint8).reshape(s.h, s.w)
        if s.fmt == 4:
            if s.w % 2: ix = np.pad(ix, ((0, 0), (0, 1)))
            ix = ix[:, 0::2] | ix[:, 1::2] << 4
        s._store(ix)
