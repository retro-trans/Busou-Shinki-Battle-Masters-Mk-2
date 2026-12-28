"""Extracts dialogue from every script into work/source/units/scripts.json (local only, contains Japanese).
Unit: {id: "<script>:<word>", k: page|choice|popup|name, sp: speaker, jp, refs: [[word, formatted?]..], col: [[word of the end push, start, end]..], scene}
Pages are what the window shows at once: the consecutive lines up to the wait call. python tools/extract.py"""
import sys, os, glob, json, re, collections
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R); sys.path.insert(0, 'tools')
from sqe import Sqe
JP = re.compile('[\u3040-\u30ff\u3400-\u9fff\uff01-\uff9f]')
def scripts():
    for a in ('DATA', 'DATA2'):
        for f in sorted(glob.glob('work/source/cpk/%s/**/*.sqe' % a, recursive=True)):
            f = f.replace('\\', '/'); yield a, f.split('/%s/' % a)[1], f
def sig(w, i): return w[i+1:i+4]
def back(w, j):
    """pushed constants right before word j, last first; None for anything else"""
    t = []
    while w[j-2] in (1, 0x1001, 0x2201): t.append((j - 1, w[j-1]) if w[j-2] == 1 else (j - 1, None)); j -= 2
    return t
def parse(path):
    s = Sqe(open(path, 'rb').read()); w = s.words; R = {i: s.strings[o] for i, o in s.refs}; names = {}; U = []; other = []; cur = None; pend = []; sp = ''; last = 0; scene = 0; i = 0; n = len(w)
    def close():
        nonlocal cur
        if cur:
            t = cur['jp']; m = []
            for c in cur['col']: # 1-based, inclusive
                a, e = c[2] - 1, c[3]
                if a >= len(t.rstrip()): c.append('beyond'); continue
                while a < len(t) and t[a] in '\n\u3000': a += 1
                m += [(min(e, len(t)), '{/r}'), (a, '{r}')]
            for q, x in sorted(m, key=lambda y: -y[0]): t = t[:q] + x + t[q:]
            cur['jp'] = t; U.append(cur); cur = None
    while i < n:
        if w[i] == 4 and i + 2 < n and w[i+2] == 0xfe02 and w[i+3] == 0xffffffff:
            c = w[i+1]; b = back(w, i)
            if c == 0xf and b and b[0][1] is not None: close(); sp = b[0][1]
            elif c in (0x10,): close(); sp = 'SHINKI'
            elif c == 0x1c or c == 0xd: close()
            elif c == 0x12: pend.append([b[1][0], b[0][0], b[1][1], b[0][1]]) # word of the start operand, of the end operand, start, end
            i += 4; continue
        if i in R:
            t = R[i]; f = sig(w, i)
            if f == (4, 5, 0xfe02): names[w[i-2]] = (i, t)
            elif f == (4, 9, 0xfe02) or ('%' in t and call_after(w, i) == 0xa):
                if i - last > 260: scene += 1
                if not cur: cur = dict(at=i, k='page', sp=sp, jp='', refs=[], col=pend, scene=scene); pend = []
                cur['jp'] += ('\n' if cur['refs'] else '') + t; cur['refs'].append([i, f[1] != 9]); last = i
            elif call_after(w, i) in (0xb, 0xc) and JP.search(t): close(); U.append(dict(at=i, k='choice', sp='PLAYER', jp=t, refs=[[i, 0]], col=[], scene=scene)); last = i
            elif JP.search(t): close(); U.append(dict(at=i, k='popup' if call_after(w, i) == 0x21e else 'other', sp='', jp=t, refs=[[i, 0]], col=[], scene=scene, call=call_after(w, i)))
        i += 1
    close()
    for u in U: u['sp'] = names.get(u['sp'], (0, 'id%s' % u['sp']))[1] if isinstance(u['sp'], int) else u['sp']
    return s, names, U, other
def call_after(w, i):
    for j in range(i + 1, min(i + 24, len(w) - 2)):
        if w[j] == 4 and w[j+2] == 0xfe02: return w[j+1]
        if w[j] == 0x2201 and j > i + 1: return None
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8'); out = []; N = {}; C = collections.Counter(); O = collections.Counter(); bad = []
    for a, rel, p in scripts():
        s, names, U, oth = parse(p); short = rel.split('/')[-1][:-4] if '/event_log' not in rel else rel.split('/')[-1][:-4]; used = set()
        for i, t in names.values(): N.setdefault(t, []).append(rel); used.add(i)
        for u in U: u['id'] = '%s:%d' % (short, u.pop('at')); u['file'] = a + '/' + rel; out.append(u); C[u['k']] += 1; used |= {r[0] for r in u['refs']}
        for u in U:
            if u['k'] == 'other': O[u['call']] += 1; bad.append((u['id'], u['call'], u['jp'][:30]))
        for i, o in s.refs:
            if i not in used and JP.search(s.strings[o]): bad.append(('UNUSED', rel, i, s.strings[o][:30]))
        for x in oth: bad.append((rel,) + x)
    assert len({u['id'] for u in out}) == len(out), 'duplicate id'
    os.makedirs('work/source/units', exist_ok=True); json.dump(out, open('work/source/units/scripts.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0); json.dump(sorted(N), open('work/source/units/names.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    D = {(u['sp'], u['jp'], u['k']) for u in out}; print(dict(C), 'names', len(N), 'unique', len(D), 'chars', sum(len(x[1]) for x in D), 'coloured', sum(1 for u in out if u['col'])); print(O.most_common(20), len(bad)); [print(b) for b in bad[:40]]
