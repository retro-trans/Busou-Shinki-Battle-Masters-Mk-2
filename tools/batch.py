"""Translation batches.
python tools/batch.py make            write work/source/batches/sNN.txt (scripts) and tNN.txt (tables), with sNN.ids.json
python tools/batch.py check sNN       check work/translation/en/raw/sNN.txt: every row answered once, markup, %s, width, stray Japanese
python tools/batch.py import [sNN..]  turn checked raw files into work/translation/en/{scripts,tables}/NN.json
python tools/batch.py pair sNN        side-by-side sheet work/source/review/sNN.txt for reviewers, with all corrections so far applied
Corrections of the review passes are separate files raw/sNN.r1.txt (accuracy), sNN.r2.txt (editorial and proof): changed rows only, same format; later files win.
Row format in a batch:  number|speaker|kind|Japanese  ('/' = line break; rows starting with '=' are repeats, context only).  Answer format:  number|English"""
import sys, os, json, re, glob, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import textlib as T
B, RAW = 'work/source/batches/', 'work/translation/en/raw/'
LIMIT = 24000; ROWS = 80
TYPES = 'hwl moc ach yda zln all ali ar2 st2 fbk euk ian tgr bkn bkr'.split()   # order in which battle_ura_mk2 gives one line per type of the player's Shinki
IDS = dict(id11='ar2', id12='st2', id4='hwl', id5='moc', id8='zln', id14='fbk', id7='ach', id13='yda', id9='all', id10='ali', id24='euk', id25='ian', id26='tgr', id27='bkn', id28='bkr')
def label(U):
    """u['who']: speaker for the translator; SHINKI:xxx = the player's own Shinki of type xxx"""
    run = []; prev = 0
    def flush():
        k = len(run) // 15
        if not k or len(run) % 15: return
        a = [run[k:2*k]]; q = [x for x in a[0] if '\u2026\u2026' != x['jp']]; cons = k == 1 or any('のだ' in x['jp'] for x in q) and not any('のだ' in x['jp'] for x in run[:k])
        for i, x in enumerate(run): x['who'] = 'SHINKI:' + TYPES[i // k if cons else i % 15]
    for u in U:
        f = os.path.basename(u['file'])[:-4]; u['who'] = u['sp']
        if u['sp'] in IDS: u['who'] = 'SHINKI:' + IDS[u['sp']]
        elif u['sp'] in ('SHINKI', '', 'id1001') and f.rsplit('_', 1)[-1] in TYPES: u['who'] = 'SHINKI:' + f.rsplit('_', 1)[-1] if u['sp'] != 'id1001' else 'SHINKI:various'
        if u['sp'] in ('id54', 'id55', 'id56'):
            w = int(u['id'].split(':')[1])
            if run and (w - prev > 400 or run[-1]['sp'] != u['sp']): flush(); run = []
            u['who'] = 'SHINKI:various'; run.append(u); prev = w
        elif run: flush(); run = []
        if u['sp'] == 'id29': u['who'] = 'UNNAMED SHINKI'
def groups():
    U = T.units(); label(U); g = collections.OrderedDict()
    big = {'battle_ura_mk2', 'battle_ura', 'event_all', 'battle_master002'}
    for u in U:
        n = os.path.basename(u['file'])[:-4]
        if n in ('event_all', 'battle_master002') or n.endswith(('_umd', '_ach_ach', '_popup_msg', '_all')) and n.startswith(('event_', 'op_')) and n != 'event_all' or n == 'event_log': k = '0event_all'
        elif n in big: k = '0' + n
        elif n.startswith('event_') or n.startswith('battle_contest_'): k = '1' + n.rsplit('_', 1)[1]
        else: k = '2'
        g.setdefault(k, []).append(u)
    return [g[k] for k in sorted(g)]
def make():
    os.makedirs(B, exist_ok=True); os.makedirs(RAW, exist_ok=True); first = {}; batches = []
    for G in groups():
        cur = []; size = 0; scenes = collections.OrderedDict()
        for u in G: scenes.setdefault((u['file'], u['scene']), []).append(u)
        total = sum(len(u['jp']) for u in G); lim = max(LIMIT, total / max(1, round(total / LIMIT)) * 1.02) if total > LIMIT else LIMIT * 1.5
        for s, us in scenes.items():
            n = sum(len(u['jp']) for u in us if T.key(u) not in first)
            if cur and size + n > lim: batches.append(cur); cur = []; size = 0
            cur.append((s, us)); size += n
            for u in us: first.setdefault(T.key(u), u['id'])
        batches.append(cur)
    # small neighbours are joined
    seen = set(); tot = 0
    for f in glob.glob(B + 's*'): os.remove(f)
    for i, b in enumerate(batches):
        ids = {}; out = []; n = 0; lastf = None
        for (f, s), us in b:
            if f != lastf: out.append('\n#### FILE ' + os.path.basename(f)[:-4]); lastf = f
            out.append('## scene')
            for u in us:
                t = u['jp'].replace('\n', '/'); k = T.key(u)
                if k in seen: out.append('=|%s|%s' % (u['who'], t)); continue
                seen.add(k)
                if n % ROWS == 0: out.append('---- slice %d ----' % (n // ROWS + 1))
                n += 1; ids[n] = u['id']; out.append('%d|%s|%s|%s' % (n, u['who'], {'page': 'p', 'choice': 'CHOICE', 'popup': 'POPUP', 'other': 'FULLSCREEN'}[u['k']], t))
        open(B + 's%02d.txt' % i, 'w', encoding='utf-8').write('\n'.join(out)); json.dump(ids, open(B + 's%02d.ids.json' % i, 'w')); tot += n
        print('s%02d' % i, n, 'rows', sum(len(l) for l in out), 'chars', os.path.basename(b[0][0][0]), '..', os.path.basename(b[-1][0][0]))
    print(tot, 'rows')
TGROUPS = [('system messages, menus, tutorials, tips', lambda f: f.endswith('.json') or f == 'tutorial.bin'), ('rival profiles, tournament and opponent names', lambda f: f.startswith('vscard')), ('Shinki News and player titles', lambda f: f in ('newslist.bin', 'playertitlelist.bin')),
    ('event log summaries', lambda f: f == 'eventloglist.bin'), ('rail actions', lambda f: f.startswith('railaction')), ('shop names: weapons, armour, parts, Shinki', lambda f: f.startswith('shop'))]
def make_tables():
    U = T.tables_units(); seen = set(); i = 0
    for f in glob.glob(B + 't*'): os.remove(f)
    for name, pred in TGROUPS:
        R = []
        for u in U:
            if pred(u['f']) and u['jp'] not in seen: seen.add(u['jp']); R.append(u)
        size = sum(len(u['jp']) for u in R); k = max(1, round(size / 16000)); part = -(-len(R) // k)
        for j in range(0, len(R), part):
            ids = {}; out = ['#### ' + name, '# format: number|kind and size limit|Japanese ("\\n" = line break)']; lf = None
            for n, u in enumerate(R[j:j+part], 1):
                if u['f'] != lf: out.append('## file ' + u['f']); lf = u['f']
                if (n - 1) % ROWS == 0: out.append('---- slice %d ----' % (n // ROWS + 1))
                q, w, l = T.limit(u); lim = {'line': '1 line, %d ch', 'hard': str(l) + ' lines of %d ch', 'auto': '%d ch in all'}[q] % (w / 6.7); ids[n] = u['id']; out.append('%d|%s|%s' % (n, lim, u['jp'].replace('\r', '').replace('\n', '\\n')))
            open(B + 't%02d.txt' % i, 'w', encoding='utf-8').write('\n'.join(out)); json.dump(ids, open(B + 't%02d.ids.json' % i, 'w')); print('t%02d' % i, len(ids), 'rows', sum(map(len, out)), 'chars', name); i += 1
def load_raw(n):
    d = {}; bad = []
    for l in open(RAW + n + '.txt', encoding='utf-8').read().lstrip('\ufeff').split('\n'):
        l = l.rstrip()
        if not l or l[0] in '#-=': continue
        m = re.match(r'(\d+)\|(.*)$', l)
        if not m: bad.append('unreadable row: ' + l[:80]); continue
        k = int(m[1])
        if k in d: bad.append('%d answered twice' % k)
        d[k] = m[2]
    for r in sorted(glob.glob(RAW + n + '.r?.txt')):
        for l in open(r, encoding='utf-8').read().lstrip('\ufeff').split('\n'):
            m = re.match(r'(\d+)\|(.*)$', l.rstrip())
            if m: d[int(m[1])] = m[2]
            elif l.strip() and l[0] not in '#-': bad.append(os.path.basename(r) + ' unreadable row: ' + l[:80])
    return d, bad
def check(n):
    ids = {int(k): v for k, v in json.load(open(B + n + '.ids.json')).items()}; d, bad = load_raw(n); A = T.adv()
    if n[0] == 's': src = {u['id']: u for u in T.units()}
    else: src = {u['id']: dict(u, k='table', sp='') for u in T.tables_units()}
    for k, i in ids.items():
        u = src.get(i)
        if u is None: continue   # record that no longer exists (old tokenizer)
        if k not in d: bad.append('%d missing' % k); continue
        e = T.norm(d[k]); 
        if not e.strip(): bad.append('%d empty' % k); continue
        if sorted(re.findall(r'%\d*[sdu]', e)) != sorted(re.findall(r'%\d*[sdu]', u['jp'])): bad.append('%d %%s/%%d differ from the source' % k)
        if e.count('{r}') != u['jp'].count('{r}') or e.count('{/r}') != u['jp'].count('{/r}'): bad.append('%d needs %d {r}..{/r} spans' % (k, u['jp'].count('{r}')))
        x = sorted({c for c in T.strip(e) if c not in A and c not in '\n♪★☆○×△□→←↑↓●◎■▲▼'}); 
        if x: bad.append('%d characters not allowed: %s' % (k, ' '.join(x)))
        if u['k'] == 'page':
            w = T.wrap_page(e); L = w.count('\n') + 1
            if L > T.PAGE_L: bad.append('%d too long: %d lines of text, 3 fit (cut about %d characters)' % (k, L, sum(len(z) for z in w.split('\n')[3:]) + 1))
            if any(l.count('%s') > 1 for l in w.split('\n')): bad.append('%d two %%s cannot be put on separate lines' % k)
        elif u['k'] == 'choice' and T.width(e) > T.CHOICE_W: bad.append('%d choice too wide by about %d characters' % (k, (T.width(e) - T.CHOICE_W) / 6.6 + 1))
        elif u['k'] == 'popup' and len(e) > 74: bad.append('%d popup over 74 characters' % k)
        elif u['k'] == 'table':
            q = T.table_problem(u, e.replace(' / ', '\n').replace('/', '\n') if False else e.replace('\\n', '\n'))
            if q: bad.append('%d %s' % (k, q))
    for k in d:
        if k not in ids: bad.append('%d is not a row of this batch' % k)
    return ids, d, bad
def pair(n):
    os.makedirs('work/source/review', exist_ok=True); d, bad = load_raw(n); out = []
    for l in open(B + n + '.txt', encoding='utf-8'):
        l = l.rstrip('\n'); out.append(l); m = re.match(r'(\d+)\|', l)
        if m: out.append('    > ' + d.get(int(m[1]), '(MISSING)'))
    open('work/source/review/%s.txt' % n, 'w', encoding='utf-8').write('\n'.join(out)); print('work/source/review/%s.txt' % n, len(d), 'rows')
def imp(ns):
    import polish; src = {u['id']: u for u in T.units()}
    for n in ns:
        ids, d, bad = check(n); sub = 'scripts' if n[0] == 's' else 'tables'
        json.dump({i: polish.polish(src[i], d[k]) if n[0] == 's' else d[k].replace('\\n', '\n') for k, i in ids.items() if d.get(k, '').strip()}, open(T.EN + sub + '/%s.json' % n, 'w', encoding='utf-8'), ensure_ascii=False, indent=0); print(n, len(ids), 'rows', len(bad), 'problems')
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8'); c = sys.argv[1]
    if c == 'make': make(); make_tables()
    elif c == 'check': ids, d, bad = check(sys.argv[2]); print('\n'.join(bad[:150])); print(len(d), 'of', len(ids), 'rows answered,', len(bad), 'problems')
    elif c == 'pair': [pair(n) for n in sys.argv[2:]]
    elif c == 'import': imp(sys.argv[2:] or sorted(os.path.basename(f)[:-4] for f in glob.glob(RAW + '*.txt') if not re.search(r'\.r\d\.txt$', f)))
