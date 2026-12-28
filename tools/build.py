"""Builds the English ISO.   python tools/build.py [--version 0.1.0] [--no-text] -> work/output/<name>.iso
Steps: font + text engine, code patches, translated scripts/tables/bundles, CPK archives, ISO. Unchanged members keep their original bytes."""
import sys, os, struct, json, hashlib, shutil, subprocess, threading, concurrent.futures as cf
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R); sys.path.insert(0, 'tools')
import font, vwf_build, patch_code, iso_patch
from cpk import CPK, UTF
SRC = 'Busou Shinki - Battle Masters Mk. 2 (Japan) [PSP].iso'; U = 'work/source/disc/PSP_GAME/USRDIR/'; B = 'work/build'; CACHE = 'work/build/cache'; LOCK = threading.Lock()
def pack(d):
    """CRILAYLA-compressed copy (cached by content), or the data itself when that is not smaller"""
    if len(d) < 1024: return d
    os.makedirs(CACHE, exist_ok=True); p = os.path.join(CACHE, hashlib.sha1(d).hexdigest())
    if not os.path.exists(p):
        exe = os.path.abspath('work/vwf_target/crilayla.exe')
        with LOCK:   # the first thread compiles it, the others wait
            if not os.path.exists(exe): os.makedirs('work/vwf_target', exist_ok=True); subprocess.run(['rustc', '-O', '-o', exe, 'tools/crilayla.rs'], check=True)
        t = p + '.%d.in' % threading.get_ident(); o = t[:-3] + '.tmp'; open(t, 'wb').write(d); subprocess.run([exe, t, o], check=True); os.remove(t)
        try: os.replace(o, p)
        except PermissionError: os.remove(o); assert os.path.exists(p)   # another thread is reading the same finished file
        #   # equal members may be packed at the same time
    z = open(p, 'rb').read(); return z if len(z) < len(d) * .97 else d
def cpk(name, repl):
    # a member the game stores unpacked stays unpacked: ui/title.bnd hangs the first loading screen when it is compressed
    c = CPK(f'{U}{name}.CPK'); plain = {f['name'] for f in c.files if f['size'] == f['full']}
    with cf.ThreadPoolExecutor(6) as ex: z = dict(zip(repl, ex.map(lambda k: repl[k] if k in plain else pack(repl[k]), repl)))
    out = f'{B}/{name}.CPK'; c.build({k: (z[k], len(repl[k])) for k in repl}, out); return (f'PSP_GAME/USRDIR/{name}.CPK', out)
def main(text=True, out='work/output/test.iso'):
    os.makedirs(B, exist_ok=True); os.makedirs('work/output', exist_ok=True); S = 'work/source/cpk/DATA2/font/himeFont.'
    F = font.Font(open(S+'gim', 'rb').read(), open(S+'fnt', 'rb').read()); adv = font.install(F); gim, fnt = F.build(); files = []
    code = patch_code.build(adv, text)
    for n, d in code.items(): p = f'{B}/{os.path.basename(n)}'; open(p, 'wb').write(d); files.append((n, p))
    repl = {'DATA2': {'font/himeFont.gim': gim, 'font/himeFont.fnt': fnt}, 'DATA': {}, 'AVATAR': {}}
    if text:
        import insert
        for a, r in insert.members(adv).items(): repl[a].update(r)
        repl.update(insert.shinkitv())
    for a, r in repl.items():
        if r: files.append(cpk(a, r)); print(a, len(r), 'members')
    iso_patch.patch(SRC, out, files); return out
if __name__ == '__main__': main('--no-text' not in sys.argv, *[a.split('=')[1] for a in sys.argv if a.startswith('--out=')])
