"""Static analysis of the decrypted EBOOT (fixed address ELF: address = file offset - 0x1018 + 0x08804040... see OFF) and the overlay ELFs.
python tools/mips.py dis <mod> <addr> [n]   | str <mod> <regex>   | xref <mod> <addr>   | calls <mod> <addr>     mod = eboot menu battle shinkiedit matching"""
import sys, struct, re, os
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MOD = dict(eboot=('work/source/eboot/EBOOT.dec.bin', 0x1018, 0x08804040, 0x1a82ac)); 
for m, n in (('menu', 0x141d54), ('battle', 0xef108), ('shinkiedit', 0x3aca4), ('matching', 0x21e84)): MOD[m] = ('work/source/disc/PSP_GAME/USRDIR/%s.elf' % m, 0x54, 0x089ac2f0, n)
def load(m): p, o, a, n = MOD[m]; return open(os.path.join(R, p), 'rb').read()[o:o+n], a
def cs():
    import capstone as C
    x = C.Cs(C.CS_ARCH_MIPS, C.CS_MODE_MIPS32 + C.CS_MODE_LITTLE_ENDIAN); x.skipdata = True; return x
def refs(m):
    """(code address, target) of every lui+addiu/ori/load pair (linear scan) and every pointer word"""
    b, base = load(m); hi = {}; out = []
    for i in range(0, len(b) & ~3, 4):
        w = struct.unpack_from('<I', b, i)[0]; op = w >> 26; rs = w >> 21 & 31; rt = w >> 16 & 31; im = w & 0xffff; s = im - 65536 if im & 0x8000 else im
        if op == 15: hi[rt] = im << 16
        elif op == 9 and rs in hi: out.append((base+i, hi[rs]+s & 0xffffffff)); 
        elif op == 13 and rs in hi: out.append((base+i, hi[rs] | im))
        elif op in (32, 33, 35, 36, 37, 40, 41, 43, 49, 57) and rs in hi: out.append((base+i, hi[rs]+s & 0xffffffff))
        if 0x08804000 <= w < 0x08c00000 and w % 1 == 0: out.append((base+i, w))
        if op == 9 and rt in hi and rt != rs: hi.pop(rt, None)
    return out
def dis(m, a, n):
    b, base = load(m)
    for i in cs().disasm(b[a-base:a-base+4*n], a): print('%08x %08x %-8s %s' % (i.address, struct.unpack_from('<I', b, i.address-base)[0], i.mnemonic, i.op_str))
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8'); c, m = sys.argv[1:3]; b, base = load(m)
    if c == 'dis': dis(m, int(sys.argv[3], 16), int(sys.argv[4]) if len(sys.argv) > 4 else 40)
    elif c == 'str':
        rr = {}
        for a, t in refs(m): rr.setdefault(t, []).append(a)
        for q in re.finditer(rb'[\x20-\x7e]{3,}', b):
            if re.search(sys.argv[3].encode(), q.group()): print('%x' % (base+q.start()), q.group().decode(), ['%x' % x for x in rr.get(base+q.start(), [])])
    elif c == 'xref':
        t = int(sys.argv[3], 16); print(['%x' % a for a, x in refs(m) if x == t])
    elif c == 'calls':
        t = 0x0c000000 | (int(sys.argv[3], 16) >> 2 & 0x3ffffff); print(['%x' % (base+i) for i in range(0, len(b) & ~3, 4) if struct.unpack_from('<I', b, i)[0] == t])
