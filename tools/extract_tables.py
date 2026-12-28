"""Extracts data tables and JSON messages into work/source/units/tables.json: {id: "<file>#<offset>", f, jp}. Equal files in several bundles are listed once."""
import json, os, sys, glob, collections
sys.path.insert(0, 'tools'); import tables
SKIP = {'mi_sbcardbustuplayout.json', 'status.json', 'vscard_fcontest_params.json', 'skeleton_s.bin', 'vpartslist.bin', 'master_list.bin', 'shinkitest.bin', 'event_log.sqe'} # no text on screen, or a copy of tutorial.bin
EXTRA = ['work/source/cpk/DATA2/common/commonMsg.json', 'work/source/cpk/DATA/common/messagelogwindow.json'] + sorted(glob.glob('work/source/disc/PSP_GAME/USRDIR/**/shinkitv/*.json', recursive=True))
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8'); out = []; tot = collections.Counter()
    for f in sorted(glob.glob('work/source/uniq/*')) + EXTRA:
        n = os.path.basename(f)
        if n in SKIP: continue
        b = open(f, 'rb').read(); S = {k: v[0] for k, v in tables.strings(b).items()} if f.endswith('.bin') else tables.json_strings(b)
        for k in sorted(S): out.append(dict(id='%s#%x' % (n, k), f=n, jp=S[k]))
        print(n, len(S), sum(map(len, S.values())), end='; ')
    D = {}
    for u in out: D.setdefault(u['jp'], u)
    print('\n', len(out), 'unique', len(D), 'chars', sum(map(len, D))); json.dump(out, open('work/source/units/tables.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    c = collections.Counter()
    for u in D.values(): c[u['f']] += len(u['jp'])
    print(c)
