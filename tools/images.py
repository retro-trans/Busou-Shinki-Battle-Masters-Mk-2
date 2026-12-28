"""English pictures: work/translation/en/tex/<digest>.png replaces the UI texture with that digest (see work/source/tex/index.json); tips/tipsbgNNN.png replaces a tips screen."""
import glob, os, hashlib, concurrent.futures as cf, numpy as np, gim
EN = 'work/translation/en/'
def load():
    from PIL import Image
    return {os.path.basename(f)[:-4]: np.asarray(Image.open(f).convert('RGBA')) for f in glob.glob(EN + 'tex/*.png')}
def digest(a): return hashlib.md5(a.tobytes() + bytes(str(a.shape), 'ascii')).hexdigest()[:10]
CACHE = 'work/build/cache/pic_'; _V = {}
def _cached(key, make):
    """result of make() kept on disk; an empty file stands for None"""
    p = CACHE + hashlib.sha1(key).hexdigest()
    if os.path.exists(p): return open(p, 'rb').read() or None
    d = make(); os.makedirs(os.path.dirname(CACHE), exist_ok=True); open(p + '.tmp', 'wb').write(d or b''); os.replace(p + '.tmp', p); return d
def _version(pics):
    if 'v' not in _V: _V['v'] = hashlib.sha1(open(gim.__file__, 'rb').read() + b''.join(k.encode() + pics[k].tobytes() for k in sorted(pics))).digest()
    return _V['v']
def apply(raw, pics):
    if not pics or gim.MAGIC not in raw: return None
    return _cached(b'a' + _version(pics) + raw, lambda: _apply(raw, pics))
def _apply(raw, pics):
    b = None
    for o in gim.find(raw):
        g = gim.Gim(raw, o); p = pics.get(digest(g.rgba()))
        if p is not None: b = b or bytearray(raw); g.b = b; g.put(p, newpal='auto')
    return bytes(b) if b else None
def _tip(f):
    from PIL import Image
    n = os.path.basename(f)[:-4]; raw = open('work/source/tips/%s.gim' % n, 'rb').read()
    def make(): b = bytearray(raw); g = gim.Gim(b, b.find(gim.MAGIC)); g.put(np.asarray(Image.open(f).convert('RGBA')), newpal=True); return bytes(b)
    return 'tipsbg/%s.gim' % n, _cached(b't' + open(gim.__file__, 'rb').read() + open(f, 'rb').read() + raw, make)
def cpk_members(pics):
    with cf.ThreadPoolExecutor(6) as ex: return dict(ex.map(_tip, sorted(glob.glob(EN + 'tips/*.png'))))
