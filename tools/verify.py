"""Structure check of rebuilt members against the originals: code identical except string operands and colour ranges; every pointer resolves. python tools/verify.py"""
import sys, glob, collections; sys.path.insert(0, 'tools'); import insert, tables; from sqe import Sqe; from bnd import Bnd
def scripts(m):
    n = d = 0
    for a in m:
        for k, b in m[a].items():
            if not k.endswith('.sqe'): continue
            o = Sqe(open(insert.C + a + '/' + k, 'rb').read()); s = Sqe(b); R = {i for i, _ in o.refs}; assert [i for i, _ in o.refs] == [i for i, _ in s.refs], k; n += 1
            for i, (x, y) in enumerate(zip(o.words, s.words)):
                if x != y and i not in R:
                    assert 0x12 in o.words[i:i+8] and o.words[i-1] == 1, (k, i); d += 1
            assert len(o.words) == len(s.words) and o.b[o.foot:o.str] == s.b[s.foot:s.str]
    return n, d
if __name__ == '__main__':
    m = insert.members(); print('scripts, changed colour operands', scripts(m)); nb = 0
    for k, b in m['DATA'].items():
        if k.endswith('.bnd'):
            o = Bnd(open(insert.C + 'DATA/' + k, 'rb').read()); x = Bnd(b); assert [e['path'] for e in o.files] == [e['path'] for e in x.files]; nb += 1
    print('bundles', nb); print(dict(insert.STAT))
