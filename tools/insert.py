"""Puts the English text into scripts, tables, JSON files and the bundles that hold copies. members(adv) -> {archive: {member: bytes}}"""
import os, sys, glob, json, collections, struct, re
import textlib as T, tables
from sqe import Sqe
from bnd import Bnd
C = 'work/source/cpk/'
# name plates hold about 125 pixels
PLATE = {'Chitose Kobayakawa': 'Kobayakawa', 'Sachiko Ogasawara': 'Ogasawara', 'Yoshifumi Tokugawa': 'Tokugawa', 'Kenshin Hyakutake': 'Hyakutake', 'Shinsengumi Member': 'Shinsengumi'}
STAT = collections.Counter(); PROBLEMS = []
def page(u, en):
    """English page -> (list of texts for the line references, [(start, end)] 1-based inclusive)"""
    t = T.wrap_page(T.norm(en))
    if u['jp'].startswith('\u3000\n') and not t.startswith('\n'): t = '\n' + t
    if t.count('\n') + 1 > T.PAGE_L or any(T.width(l) > T.PAGE_W + 6 for l in t.split('\n')): PROBLEMS.append((u['id'], 'too long', t))
    spans = []; o = ''; a = None
    for x in re.split(r'(\{/?r\})', t):
        if x == '{r}': a = len(o)
        elif x == '{/r}': spans.append((a + 1, len(o)))
        else: o += x
    if len(spans) != len(u['col']): PROBLEMS.append((u['id'], 'colour spans', t))
    if o.count('%s') != u['jp'].count('%s'): PROBLEMS.append((u['id'], '%s count', t))
    R = u['refs']; F = [i for i, r in enumerate(R) if r[1]]; out = [''] * len(R)
    if not F: out[0] = o; return out, spans
    # formatted calls take exactly one %s each; the rest of the page follows line by line
    L = o.split('\n'); k = 0; cur = 0
    for n, i in enumerate(F):
        last = n == len(F) - 1; part = []
        while cur < len(L):
            nx = sum(x.count('%s') for x in part) + L[cur].count('%s')
            if nx > 1 and any('%s' in x for x in part) and not last: break
            part.append(L[cur]); cur += 1
            if not last and any('%s' in x for x in part): break
        out[i] = '\n'.join(part)
        if out[i].count('%s') != 1: PROBLEMS.append((u['id'], '%s must be on separate lines', t))
    return out, spans
def script(raw, U, en, names):
    s = Sqe(raw); rep = {}; words = {}
    for i, o in s.refs:
        if s.words[i+1:i+4] == (4, 5, 0xfe02): rep[i] = names.get(s.strings[o], s.strings[o])
    for u in U:
        t = en.get(u['key'])
        if t is None: STAT['missing ' + u['k']] += 1; continue
        STAT[u['k']] += 1
        if u['k'] == 'page':
            p, sp = page(u, t)
            for (i, f), x in zip(u['refs'], p): rep[i] = x
            for c, (a, b) in zip(u['col'], sp): words[c[0]] = a; words[c[1]] = b
        else: rep[u['refs'][0][0]] = T.norm(t)
    s.words = list(s.words)
    for i, v in words.items(): s.words[i] = v
    return s.build(rep)
def shinkitv():
    """title and description of the opening movie, kept in its own archive: {archive: {member: bytes}}"""
    from cpk import CPK
    out = {}
    for n, t in json.load(open('work/translation/en/shinkitv.json', encoding='utf-8')).items():
        c = CPK('work/source/disc/PSP_GAME/USRDIR/%s.CPK' % n); m = 'shinkitv/%s.json' % n; b = c.read(next(e for e in c.files if e['name'] == m)).decode('utf-8')
        for k, v in t.items(): b, x = re.subn(r'("%s" : ")[^"]*(")' % k, lambda q: q[1] + v.replace('\n', '\r\n' if '\r\n' in b else '\n') + q[2], b); assert x == 1, k; STAT['shinki tv'] += 1
        out[n] = {m: b.encode('utf-8')}
    return out
def members(adv=None):
    names = T.glossary(); names = {k: PLATE.get(v, v) for k, v in names.items()}; en = T.load_en('scripts'); ten = T.load_en('tables'); out = collections.defaultdict(dict); by = collections.defaultdict(list); first = {}
    for u in T.units(): u['key'] = first.setdefault(T.key(u), u['id']); by[u['file']].append(u)
    new = {}  # original bytes of a member -> new bytes, used for copies inside bundles
    for f in sorted(glob.glob(C + 'DATA*/script/adv/**/*.sqe', recursive=True)):
        r = f.replace('\\', '/')[len(C):]; a, m = r.split('/', 1); raw = open(f, 'rb').read(); d = script(raw, by.get(r, []), en, names)
        if d != raw: out[a][m] = d; new[raw] = d
    q = 'work/glossary/default_names.json'; DEF = json.load(open(q, encoding='utf-8')) if os.path.exists(q) else {}; assert all(len(v) <= 8 for v in DEF.values())
    assert len(ten['mi_shinkieditmessage.json#31b']) <= 6, 'default gear set name + 2 digits must be <= 8 letters: the game rejects the whole save as corrupted (menu.elf 0x089b2ee8)'
    tu = T.tables_units(); tf = {}; per = collections.defaultdict(dict)
    for u in tu:   # a text is translated once; the answer may be filed under any of its occurrences (own id wins)
        if u['id'] in ten: tf.setdefault(u['jp'], u['id'])
    for u in tu:
        t = ten.get(u['id'], ten.get(tf.get(u['jp'])))
        if t is None: STAT['missing table'] += 1; continue
        if u['f'].startswith('shop_catalogue') and u['jp'] in DEF: t = DEF[u['jp']]   # default name of a new Shinki: 8 letters at most (keyboard limit)
        STAT['table'] += 1; q = T.table_problem(u, t); PROBLEMS.append((u['id'], q, t)) if q else None; per[u['f']][int(u['id'].split('#')[1], 16)] = T.table_text(u, t)
    src = {os.path.basename(f): f for f in glob.glob('work/source/uniq/*')}; src['commonMsg.json'] = C + 'DATA2/common/commonMsg.json'; src['messagelogwindow.json'] = C + 'DATA/common/messagelogwindow.json'
    for f, rep in per.items():
        raw = open(src[f], 'rb').read()
        if f.endswith('.bin'): S = tables.strings(raw); d = tables.build(raw, {p: t for k, t in rep.items() for p in S[k][1]})
        else: d = tables.json_build(raw, rep)
        new[raw] = d
    for f, m in (('commonMsg.json', ('DATA2', 'common/commonMsg.json')), ('messagelogwindow.json', ('DATA', 'common/messagelogwindow.json'))):
        raw = open(src[f], 'rb').read()
        if raw in new: out[m[0]][m[1]] = new[raw]
    for m in ('avatar/shop_catalogue.bin', 'battle/tutorial.bin'):
        raw = open(C + 'AVATAR/' + m, 'rb').read(); STAT['avatar copy ' + ('ok' if raw in new else 'NOT FOUND')] += 1
        if raw in new: out['AVATAR'][m] = new[raw]
    import images; pics = images.load()   # {original picture bytes digest: ...} handled by images.apply
    for f in sorted(glob.glob(C + 'DATA/**/*.bnd', recursive=True)):
        B = Bnd(open(f, 'rb').read()); rep = {}
        for e in B.files:
            raw = B.get(e)
            d = new.get(raw) or images.apply(raw, pics)
            if d is not None and d != raw: rep[e['path']] = d
        if rep: out['DATA'][f.replace('\\', '/')[len(C)+5:]] = B.build(rep)
    out['DATA'].update(images.cpk_members(pics)); return out
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8'); m = members(); print(dict(STAT)); print({k: len(v) for k, v in m.items()}); print(len(PROBLEMS), 'problems'); [print(p) for p in PROBLEMS[:20]]
