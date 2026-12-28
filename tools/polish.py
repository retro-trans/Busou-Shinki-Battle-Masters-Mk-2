# -*- coding: utf-8 -*-
"""Mechanical style rules applied to every dialogue row at import (after the review passes).   python tools/polish.py  = dry run with samples
polish(unit, english) -> english"""
import re, sys, os, json, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
KEEP = {'I', 'Master', 'Shinki', 'Mr', 'Ms', 'Miss', 'God', 'OK'}
_names = None
def names():
    global _names
    if _names is None:
        import textlib as T
        G = json.load(open('work/glossary/glossary.json', encoding='utf-8')); _names = set(KEEP)
        for g in G:
            if g.get('type') in ('person', 'shinki', 'shinki_type', 'place', 'group', 'series'): _names |= {w for w in re.findall(r"[A-Z][a-z]+", g['en'])}
        _names -= {'The', 'Big', 'Little', 'Old', 'Young', 'Boy', 'Girl', 'Man', 'Woman', 'What', 'No', 'Yes', 'We', 'You', 'Well', 'Where', 'Who', 'That', 'This', 'All', 'Black', 'White', 'Red', 'Dog', 'Cat'}
    return _names
def stutter(m):
    a, w = m.group(1), m.group(2)
    return m.group(0) if w in names() or w in ('I', "I'm", "I'll", "I've", "I'd") or w.isupper() and len(w) > 1 else a + w[0].lower() + w[1:]
def polish(u, t):
    jp = u['jp']
    t = re.sub(r'\.{4,}', '...', t); t = re.sub(r'\u2026+', '...', t)
    t = re.sub(r'^(?:\.\.\. )+(?:\.\.\.)?(?=[^\s.])', '...', t)  # no space after the pause that opens a page
    t = re.sub(r"\b((?:([A-Z])-)+)(\2[a-z']*)", lambda m: stutter(re.match(r"((?:[A-Z]-)+)([A-Z][a-z']*)$", m.group(0))) if re.match(r"((?:[A-Z]-)+)([A-Z][a-z']*)$", m.group(0)) else m.group(0), t)
    t = re.sub(r"\b([A-Z][a-z])-([A-Z][a-z']+)", lambda m: stutter(re.match(r'(.*-)(.*)', m[0])) if m[2].lower().startswith(m[1].lower()) else m[0], t); t = re.sub(r'\b([Ee])-mail', r'\1mail', t)
    t = re.sub(r'\b(the|an?|this|that|our|your|local|every) Arcade\b', r'\1 arcade', t)
    t = t.replace('Down Futon', 'Down Comforter').replace('down futon', 'down comforter').replace('Mister Friend', 'Mr. Friend')
    t = re.sub(r'\bShinki shop(s?)\b', r'Shinki Shop\1', t); t = re.sub(r'\bF([0-3]) champ(ion)?\b', lambda m: 'F%s Champ%s' % (m[1], m[2] or ''), t)
    t = re.sub(r'\?!!+', '?!', t); t = re.sub(r'!!!+', '!!', t); t = re.sub(r'(?<=[^\s({\'"\u201c}])\u266a', ' \u266a', t)
    if u['k'] == 'choice' and re.search(r'[^.]\.$', t) and not re.search(r'[.!?] ', t[:-1]) and not re.search(r'\b(Mr|Mrs|Ms|Dr)\.$', t): t = t[:-1]
    if u['k'] == 'page':
        # popups about the routes are worded alike in all of them
        q = jp.replace('\u3000', '').replace('\n', '')
        m = re.search('(\\d+|[\uff10-\uff19]+)\u4ee5\u4e0a\u306b\u306a\u308a', q)
        if m and 'LOVE' in t and 'reached' in t: t = re.sub(r'has reached (?:LOVE )?\d+(?: or (?:higher|more|above))?[.!]*', 'has reached %d or higher!' % int(m[1]), t)
        if re.match(r"\w[\w. ]* type's LOVE", t) and not t.startswith('The '): t = 'The ' + t
        t = re.sub(r"^(?:Congratulations! )?You(?:'ve| have)? cleared the first (?:part|half) of (.+?)(?:'s?)? events?[.!]*$", lambda x: "You have cleared the first part of %s's events!" % x[1].rstrip("'"), t)
        t = re.sub(r"^You(?:'ve| have)? cleared all (?:of )?(.+?)(?:'s?)? events?[.!]*$", lambda x: "You have cleared all of %s's events!" % x[1].rstrip("'"), t)
    return t
if __name__ == '__main__':
    import glob, batch, textlib as T
    sys.stdout.reconfigure(encoding='utf-8'); src = {u['id']: u for u in T.units()}; n = 0; S = collections.defaultdict(list); P = []
    for f in sorted(glob.glob(batch.RAW + 's??.txt')):
        b = os.path.basename(f)[:3]; d, _ = batch.load_raw(b); ids = json.load(open(batch.B + b + '.ids.json'))
        for k, i in ids.items():
            e = d.get(int(k))
            if not e: continue
            x = polish(src[i], e)
            if x != e:
                n += 1; a = [w for w in e.split() if w not in x.split()][:3]; S[b].append('%s %s | %s -> %s' % (b, k, ' '.join(a), ' '.join([w for w in x.split() if w not in e.split()][:3])))
            if re.search(r'cleared (all|the first)|LOVE has', x): P.append(b + ' ' + x)
    import random; random.seed(int(sys.argv[1]) if len(sys.argv) > 1 else 1); A = [x for v in S.values() for x in v]; print(n, 'rows change'); print('\n'.join(random.sample(A, min(45, len(A))))); print('\n'.join(P))
