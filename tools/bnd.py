"""BND bundles. Entry (16 bytes, sorted by hash): hash, name record, data offset, size. Name record: i8 level, 2 bytes, u32 entry address, name.
python tools/bnd.py list <bnd> | extract <bnd> <outdir>"""
import struct, sys, os
class Bnd:
    def __init__(s, b):
        assert b[:4] == b'BND\0'; s.b = b
        s.names_at, s.data_at = struct.unpack_from('<II', b, 0x10); s.n = struct.unpack_from('<I', b, 0x24)[0]; s.e = []
        for i in range(s.n):
            a = 0x28 + i*16; h, nm, off, sz = struct.unpack_from('<4I', b, a); lv = struct.unpack_from('<b', b, nm)[0]
            s.e.append(dict(at=a, hash=h, nm=nm, off=off, size=sz, level=lv, name=b[nm+7:b.index(b'\0', nm+7)].decode('cp932')))
        d = {}  # full path: walk name records in file order, positive level = directory
        for e in sorted(s.e, key=lambda e: e['nm']):
            l = abs(e['level']); e['dir'] = e['level'] > 0 and e['name'].endswith('/')
            e['path'] = ''.join(d.get(k, '') for k in range(1, l)) + e['name']
            if e['dir']: d[l] = e['name']; [d.pop(k) for k in list(d) if k > l]
        s.files = [e for e in sorted(s.e, key=lambda e: e['off']) if not e['dir'] and e['size']]
    def get(s, e): return s.b[e['off']:e['off']+e['size']]
    def build(s, repl):
        """repl {path: bytes}; data is laid out again in the original order with the original alignment."""
        if not repl: return s.b
        out = bytearray(s.b[:s.files[0]['off']])
        for e in s.files:
            al = 16
            while len(out) % al: out.append(0)
            d = repl.get(e['path'], s.get(e)); struct.pack_into('<II', out, e['at']+8, len(out), len(d)); out += d
        while len(out) % 16: out.append(0)
        return bytes(out)
if __name__ == '__main__':
    x = Bnd(open(sys.argv[2], 'rb').read())
    for e in x.files:
        if sys.argv[1] == 'list': print('%x' % e['off'], e['size'], e['level'], e['path'])
        else:
            q = os.path.join(sys.argv[3], e['path']); os.makedirs(os.path.dirname(q), exist_ok=True); open(q, 'wb').write(x.get(e))
