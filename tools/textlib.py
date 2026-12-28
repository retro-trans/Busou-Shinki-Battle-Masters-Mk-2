"""Shared text helpers: unit keys, translation lookup, pixel widths, wrapping."""
import json, os, glob, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
PAGE_W, PAGE_L, CHOICE_W, NAME_W, VAR_W = 356, 3, 250, 118, 60   # pixels / lines measured in the original windows; VAR_W = room kept for %s
UNITS, EN = 'work/source/units/', 'work/translation/en/'
_adv = None
def adv():
    global _adv
    if _adv is None:
        import font; S = 'work/source/cpk/DATA2/font/himeFont.'; _adv = font.install(font.Font(open(S+'gim', 'rb').read(), open(S+'fnt', 'rb').read()))
    return _adv
NORM = {'\u2212': '-', '\u2015': '\u2014', '\u00a0': ' ', '\u2010': '-', '\u2011': '-', '\u301c': '~', '\uff5e': '~', '\u266a': '\u266a'}
def norm(t): return ''.join(NORM.get(c, c) for c in t)
def strip(t): return re.sub(r'\{/?r\}', '', t)
def width(t):
    A = adv(); t = strip(t); v = len(re.findall(r'%\d*[sdu]', t)); t = re.sub(r'%\d*[sdu]', '', t); return v * VAR_W + sum(A.get(c, 14) for c in t)
def wrap(t, w):
    out = []
    for para in t.split('\n'):
        line = ''
        for word in para.split(' '):
            n = word if not line else line + ' ' + word
            if line and width(n) > w: out.append(line); line = word
            else: line = n
        out.append(line)
    return '\n'.join(out)
def wrap_page(t):
    """dialogue page: like wrap, but two %s never share a line (the engine prints one name per call, and calls end at line ends)"""
    w = wrap(t, PAGE_W)
    while True:
        bad = next((l for l in w.split('\n') if l.count('%s') > 1), None)
        if bad is None: return w
        a = bad.index('%s') + 2; b = bad.index('%s', a); m = [x.end() for x in re.finditer(r'[.!?,]["\']? ', bad[a:b])]; c = a + m[-1] if m else bad.rfind(' ', 0, b) + 1
        if c <= 0 or c <= a - 2: return w   # nowhere to break: reported by the caller
        i = w.index(bad); head = w[:i] + bad[:c].rstrip(' '); tail = bad[c:] + w[i+len(bad):].replace('\n', ' '); w = head + '\n' + wrap(tail, PAGE_W)
def key(u): return u['k'] + '|' + u['sp'] + '|' + u['jp']
def units(): return json.load(open(UNITS + 'scripts.json', encoding='utf-8'))
def tables_units(): return json.load(open(UNITS + 'tables.json', encoding='utf-8'))
def limit(u):
    """(kind, pixels, lines) of a table text. kind: 'line' one line; 'hard' lines broken by the tool; 'auto' paragraph broken by the game, pixels = total length allowed"""
    f, t = u['f'], u['jp'].replace('\r', ''); L = t.split('\n'); own = max(len(x) for x in L) * 14; tot = len(t) * 14
    if f.startswith('shop_catalogue'): return 'line', max(224, own), 1
    if f.startswith('vscard'): return ('auto', max(840, tot), 5) if '\n' in t or len(t) > 13 else ('line', max(140 if 'マッチ' in t or 'バトル' in t or '予選' in t else 126, own), 1)
    if f == 'eventloglist.bin': return ('hard', 196, 12) if '\n' in t or len(t) > 11 else ('line', 150, 1)
    if f == 'newslist.bin': return ('auto', max(1300, tot), 8) if '\n' in t or len(t) > 11 else ('line', 154, 1)
    if f == 'playertitlelist.bin': return ('line', 154, 1) if len(t) <= 11 else ('auto', max(340, tot), 2)
    if f.startswith('railactionlist'): return ('auto', max(2800, tot), 12) if '\n' in t else ('line', max(210, own), 1)
    if f == 'tutorial.bin': return ('hard', PAGE_W, 3) if '\n' in t or len(t) > 14 else ('line', max(own, 140), 1)   # shown in the dialogue window
    if len(L) > 1: return 'hard', own + 14, len(L)
    return 'line', int(own * (1.7 if len(t) <= 4 else 1.4 if len(t) <= 8 else 1.15)), 1
def table_problem(u, en):
    k, w, n = limit(u); t = norm(en)
    if k == 'line': return None if '\n' not in t and width(t) <= w + 4 else 'too long: 1 line of about %d characters' % (w / 6.7)
    if k == 'hard': W = wrap(t, w).split('\n'); return None if len(W) <= n else 'too long: %d lines, %d lines of about %d characters fit' % (len(W), n, w / 6.7)
    return None if width(t.replace('\n', '')) <= w and t.count('\n') < n + (u['jp'].count('\n') >= n) * 9 else 'too long: about %d characters in all fit' % (w / 6.7)
PANEL_W, PANEL_L = 240, 4   # item / Rail Action panel: 4 lines per page, pages separated by a form feed
def pages(t, w=PANEL_W, n=PANEL_L):
    L = wrap(t, w).split('\n'); return '\x0c'.join('\n'.join(L[i:i+n]) for i in range(0, len(L), n))
def table_text(u, en):
    k, w, n = limit(u); t = norm(en)
    if u['f'].startswith('railactionlist') and '\n' in u['jp']: return pages(t)
    if k == 'hard': t = wrap(t, w)
    return t.replace('\n', '\r\n') if '\r\n' in u['jp'] else t
def load_en(sub):
    """all translations of a kind: {first id: text}; later files (fix*.json sorted last) win"""
    d = {}
    F = glob.glob(EN + sub + '/*.json'); F = [f for f in F if not (f.endswith('.en.json') and f[:-8] + '.json' in F)]   # the .en.json copy counts only where the working file is missing (fresh clone)
    for f in sorted(F, key=lambda f: ('fix' in os.path.basename(f), f)): d.update(json.load(open(f, encoding='utf-8')))
    return d
def glossary(): 
    p = 'work/glossary/glossary.json'; p = p if os.path.exists(p) else p + '.pilot'; return {g['jp']: g['en'] for g in json.load(open(p, encoding='utf-8'))} if os.path.exists(p) else {}
