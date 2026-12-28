"""Unpacks your own disc image into work/source and draws the English pictures. Run once, before tools/build.py.   python tools/setup.py
Needs the Japanese ISO in the project folder and work/source/eboot/EBOOT.dec.bin, the decrypted EBOOT that PPSSPP dumps (see README). The ISO is only read."""
import glob, hashlib, json, os, subprocess, sys, concurrent.futures as cf
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R); sys.path.insert(0, 'tools')
SRC = 'Busou Shinki - Battle Masters Mk. 2 (Japan) [PSP].iso'; SHA = '28573dfb79a76d902c29576c585d9710861e21aa'
EBOOT = 'work/source/eboot/EBOOT.dec.bin'; EBOOT_SHA = '382f54392ec565b3d5f6262043ade165c7ae057b'
U = 'work/source/disc/PSP_GAME/USRDIR/'; C = 'work/source/cpk/'
def sha(p):
    h = hashlib.sha1()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 22), b''): h.update(b)
    return h.hexdigest()
def put(p, b): os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'wb').write(b)
def disc():
    import re, iso_extract
    with open(SRC, 'rb') as fh:
        for p, lba, n in iso_extract.files(SRC):
            if re.search(r'USRDIR/((DATA2?|AVATAR|STV01)\.CPK|\w+\.elf)', p): fh.seek(lba * 2048); put('work/source/disc' + p.replace(';1', ''), fh.read(n))
def archives():
    """DATA, DATA2 and the text files of AVATAR; the loading tips go to work/source/tips"""
    import gim; from cpk import CPK; from PIL import Image
    for a in ('DATA', 'DATA2', 'AVATAR'):
        c = CPK(U + a + '.CPK')
        for e in c.files:
            n = e['name']; d, x = os.path.dirname(n), n.rsplit('.', 1)[-1]
            if d == 'tipsbg':
                b = c.read(e); q = 'work/source/tips/' + os.path.basename(n); put(q, b); Image.fromarray(gim.Gim(b, b.find(gim.MAGIC)).rgba(), 'RGBA').convert('RGB').save(q[:-4] + '.png')
            elif a == 'AVATAR' and x not in ('bin', 'json') or d.startswith('sound') or d == 'bg': continue
            else: put(C + a + '/' + n, c.read(e))
def unique():
    """every table and message file once: equal copies sit in many bundles"""
    from bnd import Bnd; S = {}
    def add(n, b):
        if n.endswith('.bin') or n.startswith('mi_') and n.endswith('.json') or n in ('myroom_talk.json', 'event_log.sqe', 'status.json', 'vscard_fcontest_params.json'):
            assert S.setdefault(n, b) == b, 'two versions of ' + n
    for f in sorted(glob.glob(C + 'DATA*/**/*.bnd', recursive=True)):
        B = Bnd(open(f, 'rb').read())
        for e in B.files: add(os.path.basename(e['path']), B.get(e))
    for f in glob.glob(C + 'AVATAR/**/*', recursive=True):
        if os.path.isfile(f): add(os.path.basename(f), open(f, 'rb').read())
    for n, b in S.items(): put('work/source/uniq/' + n, b)
def textures():
    import gim; from bnd import Bnd; from PIL import Image; T = {}
    def add(at, b):
        for k, o in enumerate(gim.find(b)):
            g = gim.Gim(b, o); im = g.rgba(); h = hashlib.md5(im.tobytes() + bytes(str(im.shape), 'ascii')).hexdigest()[:10]
            if h not in T: Image.fromarray(im, 'RGBA').save('work/source/tex/%s.png' % h); T[h] = dict(w=g.w, h=g.h, fmt=g.fmt, at=[])
            T[h]['at'].append('%s#%d' % (at, k))
    os.makedirs('work/source/tex', exist_ok=True); rel = lambda f: os.path.relpath(f, 'work/source/cpk').replace('\\', '/')
    for f in sorted(glob.glob(C + 'DATA/**/*.bnd', recursive=True)):
        B = Bnd(open(f, 'rb').read())
        for e in B.files:
            if e['path'].endswith(('.gmo', '.gim')): add(rel(f) + '|' + e['path'], B.get(e))
    for f in glob.glob(C + 'DATA*/**/*.g[mi][mo]', recursive=True):
        if 'himeFont' not in f: add(rel(f), open(f, 'rb').read())
    json.dump(T, open('work/source/tex/index.json', 'w'), indent=0)
def run(*a): subprocess.run([sys.executable, 'tools/' + a[0], *a[1:]], check=True, stdout=subprocess.DEVNULL, env=dict(os.environ, PYTHONUTF8='1'))
if __name__ == '__main__':
    if not os.path.exists(SRC): sys.exit('Put your disc image here: ' + os.path.join(R, SRC))
    if not os.path.exists(EBOOT): sys.exit('Missing %s: dump it with PPSSPP, see README.md' % EBOOT)
    if sha(EBOOT) != EBOOT_SHA: sys.exit(EBOOT + ' is not the decrypted EBOOT of NPJH50453')
    if sha(SRC) != SHA: sys.exit('This is not the supported image (SHA-1 %s)' % SHA)
    print('disc'); disc(); print('archives'); archives(); unique(); textures(); os.makedirs('work/source/units', exist_ok=True); os.makedirs('work/translation/en/tex', exist_ok=True); os.makedirs('work/shots', exist_ok=True)
    print('text'); run('extract.py'); run('extract_tables.py'); run('gmo.py'); run('panels.py', 'boxes')
    print('pictures'); run('labels.py'); run('panels.py')
    N = sorted(json.load(open('work/translation/en/tips.json', encoding='utf-8')))
    with cf.ThreadPoolExecutor(4) as ex: list(ex.map(lambda k: run('tips.py', *N[k::4]), range(4)))
    print('ready: python tools/build.py')
