"""Patch file for a build. python tools/package.py 0.1.0   (needs work/output/test.iso from tools/build.py; about 2-4 minutes: run in the background)
Writes work/output/Busou Shinki Battle Masters Mk 2 (English) v0.1.0.xdelta + .json, applies it to the original and compares checksums. Publishes nothing."""
import hashlib, json, os, sys, tempfile, time
from pathlib import Path
R = Path(__file__).resolve().parent.parent; sys.path.insert(0, os.environ.get('RETRO_TRANS_TOOLS', str(R.parent / 'retro-trans-tools')))   # github.com/retro-trans/retro-trans-tools, next to this folder
from retro_trans.core import ensure_engine, cache_directory, encode, decode
def sha(p):
    h = hashlib.sha1()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 22), b''): h.update(b)
    return h.hexdigest()
if __name__ == '__main__':
    v = sys.argv[1]; src = next(R.glob('*.iso')); iso = R / 'work/output/test.iso'; out = R / 'work/output' / ('Busou Shinki Battle Masters Mk 2 (English) v%s.xdelta' % v); t = time.time()
    s = sha(src); assert s == '28573dfb79a76d902c29576c585d9710861e21aa', 'wrong source image'; d = sha(iso); size = iso.stat().st_size; assert size <= 1_800_000_000, 'larger than a UMD: %d' % size
    if out.exists(): out.unlink()
    e = ensure_engine(None, cache_directory())
    try:
        encode(e, src, iso, out); tmp = R / 'work/build/verify.iso'
        if tmp.exists(): tmp.unlink()
        decode(e, src, out, tmp, size); ok = sha(tmp) == d; tmp.unlink()
    finally: e.unlink(missing_ok=True); e.parent.rmdir()
    assert ok, 'patched copy differs'
    json.dump(dict(version=v, source_sha1=s, output_sha1=d, output_size=size, patch=out.name, patch_size=out.stat().st_size, patch_sha1=sha(out)), open(out.with_suffix('.json'), 'w'), indent=1); print('verified', out.name, out.stat().st_size, 'bytes,', round(time.time() - t), 's')
