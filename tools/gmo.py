"""Texture cells used by UI models. python tools/gmo.py -> work/source/tex/cells.json {texture digest: [[x0,y0,x1,y1,"part names"]...]}"""
import struct, json, glob, os, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
def kids(b, o, end):
    while o + 8 <= end:
        t, h, sz = struct.unpack_from('<HHI', b, o)
        if sz < 8 or o + sz > end: return
        yield t, h, o, sz; o += sz
def cells(b):
    """[(texture index, part name, x0,y0,x1,y1 as 0..1, model width, height)]"""
    out = []
    for t, h, o, sz in kids(b, 16, len(b)):
        if t != 2: continue
        for t1, h1, m, msz in kids(b, o + h, o + sz):
            if t1 != 3: continue
            mats = []; parts = []; O = (0, 0, 1, 1)
            for t2, h2, p, psz in kids(b, m + h1, m + msz):
                if t2 == 0x8015 and struct.unpack_from('<I', b, p + 8)[0] == 3: O = struct.unpack_from('<4f', b, p + 12)   # texture coordinate offset and scale
                if t2 == 8:
                    tex = None
                    for t3, h3, l, lsz in kids(b, p + h2, p + psz):
                        for t4, h4, q, qsz in kids(b, l + h3, l + lsz) if t3 == 9 else ():
                            if t4 == 0x8091: tex = struct.unpack_from('<H', b, q + 8)[0] | b[q+10] << 16; tex &= 0xff if False else 0xffff
                    mats.append((struct.unpack_from('<I', b, q + 8)[0] & 0xfff) if tex is not None else None)
                if t2 == 5: parts.append((b[p+16:p+h2].split(b'\0')[0].decode(), p, h2, psz))
            for name, p, h2, psz in parts:
                mat = []; arr = []
                for t3, h3, q, qsz in kids(b, p + h2, p + psz):
                    if t3 == 6: mat += [(b[z+8] | b[z+9] << 8) & 0xfff for t4, h4, z, zsz in kids(b, q + h3, q + qsz) if t4 == 0x8061]
                    if t3 == 7: arr.append((q + h3, q + qsz))
                for k, (a, e) in enumerate(arr):
                    fmt, _, stride, cnt = struct.unpack_from('<HBBH', b, a)
                    if stride < 4 or fmt & 3 != 2: continue
                    V = [struct.unpack_from('<HH', b, a + 16 + stride * i) for i in range(cnt) if a + 16 + stride * i + 4 <= e]
                    mi = mat[k] if k < len(mat) else mat[0] if mat else 0; tx = mats[mi] if mi < len(mats) else None
                    for i in range(0, len(V) - 5, 6):
                        q = V[i:i+6]; X = [v[0] / 32768 * O[2] + O[0] for v in q]; Y = [v[1] / 32768 * O[3] + O[1] for v in q]; out.append((tx, name, min(X), min(Y), max(X), max(Y)))
    return out
if __name__ == '__main__':
    from bnd import Bnd
    I = json.load(open('work/source/tex/index.json')); at = {a: h for h, v in I.items() for a in v['at']}; R = collections.defaultdict(dict); bnds = collections.defaultdict(set)
    for a in at:
        if '|' in a: bnds[a.split('|')[0]].add(a.split('|')[1].split('#')[0])
    seen = {}
    for f, ms in bnds.items():
        if not f.startswith('DATA/ui') : continue
        B = Bnd(open('work/source/cpk/' + f, 'rb').read())
        for e in B.files:
            if e['path'] not in ms or not e['path'].endswith('.gmo'): continue
            b = B.get(e); c = seen.get(b)
            if c is None: c = seen[b] = cells(b)
            for tx, n, *r in c:
                h = at.get('%s|%s#%s' % (f, e['path'], tx))
                if h: w, hh = I[h]['w'], I[h]['h']; R[h].setdefault((round(r[0]*w), round(r[1]*hh), round(r[2]*w), round(r[3]*hh)), set()).add(os.path.basename(e['path'])[:-4] + ':' + n)
    json.dump({h: sorted([*k, ' '.join(sorted(v))[:90]] for k, v in d.items()) for h, d in R.items()}, open('work/source/tex/cells.json', 'w'), indent=0); print(len(R), 'textures', sum(map(len, R.values())), 'cells')
