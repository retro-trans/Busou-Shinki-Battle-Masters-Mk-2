"""Japanese beside our English, from your own disc (run tools/setup.py first).
python tools/compare.py "burning souls"     rows whose English, Japanese or id contains the text (ids look like battle_contest_ach:2053)
python tools/compare.py --all               everything -> work/source/compare.txt (local only: it holds the Japanese script)"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import textlib as T
def rows():
    en = T.load_en('scripts'); first = {}
    for u in T.units():
        k = first.setdefault(T.key(u), u['id']); yield u['id'], k, u.get('sp') or u['k'], u['jp'], en.get(u['id'], en.get(k))
    en = T.load_en('tables'); tu = T.tables_units(); by = {}
    for u in tu:
        if u['id'] in en: by.setdefault(u['jp'], u['id'])
    for u in tu: k = u['id'] if u['id'] in en else by.get(u['jp']); yield u['id'], k, u['f'], u['jp'], en.get(k)
def show(r): return '%s%s  [%s]\n  JP  %s\n  EN  %s\n' % (r[0], '' if r[1] in (None, r[0]) else '  (stored as %s)' % r[1], r[2], r[3].replace('\n', ' / '), (r[4] or '-- no text of its own --').replace('\n', ' / '))
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    if len(sys.argv) != 2: sys.exit(__doc__)
    if sys.argv[1] == '--all':
        with open('work/source/compare.txt', 'w', encoding='utf-8') as f: n = [f.write(show(r) + '\n') for r in rows()]
        print(len(n), 'rows -> work/source/compare.txt')
    else:
        q = sys.argv[1].lower(); m = [r for r in rows() if q in r[0].lower() or q in r[3].lower() or q in (r[4] or '').lower().replace('\n', ' ')]
        print('\n'.join(map(show, m[:60]))); print(len(m), 'rows' + (', first 60 shown' if len(m) > 60 else ''))
