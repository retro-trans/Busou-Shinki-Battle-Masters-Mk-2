"""Compiles tools/vwf (Rust, no_std) to a flat binary for a fixed address. build(adv) -> (code bytes, {symbol: address}, size of the zeroed buffers)"""
import json, os, subprocess, struct, glob
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = os.path.join(R, 'tools', 'vwf'); T = os.path.join(R, 'work', 'vwf_target', 'direct')
BASE, END = 0x08916c80, 0x08917c94
LAB = ((0x08915f60, 0x0891601c), (0x08916124, 0x0891622c)) # bodies of the original set_text16 and set_text8, dead since their first two words jump to the new ones
BSS = 0x08b7f040 # just past the end of the original data segment (0x08aee1e4 + 0x90e4c); tools/patch_code.py grows p_memsz over it
def adv_rs(adv):
    t = [adv.get(chr(c), 0) for r in ((0x20, 0x80), (0xa0, 0x100), (0x2010, 0x2030)) for c in range(*r)]
    return 'pub static ADV: [u8; 224] = %r;\n' % t
def build(adv):
    p = os.path.join(D, 'src', 'adv.rs'); s = adv_rs(adv)
    if not os.path.exists(p) or open(p).read() != s: open(p, 'w').write(s)
    env = dict(os.environ, RUSTC_BOOTSTRAP='1'); root = subprocess.run(['rustc', '--print', 'sysroot'], capture_output=True, text=True).stdout.strip(); os.makedirs(T, exist_ok=True)
    def run(*a):
        r = subprocess.run(a, env=env, capture_output=True, text=True)
        if r.returncode: raise SystemExit(r.stderr[-6000:])
    flags = ['--crate-type', 'rlib', '--target', 'mipsel-sony-psp', '-C', 'panic=abort', '--out-dir', T]
    if not os.path.exists(os.path.join(T, 'libcore.rlib')): # cargo's build-std needs downloads, plain rustc does not
        run('rustc', '--edition', '2024', '--crate-name', 'core', '-C', 'opt-level=s', '-Z', 'force-unstable-if-unmarked', '--cap-lints', 'allow', *flags, root + '/lib/rustlib/src/rust/library/core/src/lib.rs')
        run('rustc', '--edition', '2021', '--crate-name', 'compiler_builtins', '-Z', 'force-unstable-if-unmarked', '--extern', 'core=' + os.path.join(T, 'libcore.rlib'), *flags, os.path.join(D, 'cb_stub.rs'))
    syms = ['set_text16', 'set_text16n', 'set_text8', 'page_add', 'page_show', 'choice_add', 'name_set', 'draw', 'label_width', 'label_fit']; out = os.path.join(T, 'vwf.elf')
    run('rustc', '--edition', '2021', '--crate-name', 'vwf', '--crate-type', 'rlib', '--emit', 'obj=' + os.path.join(T, 'vwf.o'), '--target', 'mipsel-sony-psp', '-C', 'opt-level=s', '-C', 'panic=abort', '-C', 'relocation-model=static', '-C', 'codegen-units=1', '-C', 'overflow-checks=off', '--extern', 'core=' + os.path.join(T, 'libcore.rlib'), '-L', T, os.path.join(D, 'src', 'lib.rs'))
    lld = glob.glob(root + '/lib/rustlib/*/bin/rust-lld.exe')[0]
    run(lld, '-flavor', 'gnu', '--gc-sections', '--defsym', 'BASE=0x%x' % BASE, '--defsym', 'BSS=0x%x' % BSS, '--defsym', 'LAB1=0x%x' % LAB[0][0], '--defsym', 'LAB2=0x%x' % LAB[1][0], '-T', os.path.join(D, 'link.ld'), '-e', 'draw', '-o', out, *['--undefined=' + x for x in syms], os.path.join(T, 'vwf.o'), os.path.join(T, 'libcore.rlib'))
    e = open(out, 'rb').read(); sh, n, si = struct.unpack_from('<I', e, 0x20)[0], *struct.unpack_from('<HH', e, 0x30)
    S = [struct.unpack_from('<10I', e, sh + 40 * i) for i in range(n)]; nm = S[si][4]
    name = lambda b, o: e[b+o:e.index(b'\0', b+o)].decode()
    tx = next(s for s in S if name(nm, s[0]) == '.text'); st = next(s for s in S if s[1] == 2); ss = S[st[6]][4]; sym = {}
    for i in range(0, st[5], 16):
        a, v, sz, inf, oth, shn = struct.unpack_from('<IIIBBH', e, st[4] + i)
        if a: sym[name(ss, a)] = v
    b = e[tx[4]:tx[4]+tx[5]] if tx[1] != 8 else b''; assert tx[3] == BASE and len(b) <= END - BASE, (hex(tx[3]), len(b), END - BASE)
    json.dump({k: '0x%x' % v for k, v in sym.items() if LAB[0][0] <= v < BSS + 4096}, open(os.path.join(T, '..', 'symbols.json'), 'w'), indent=0)
    bs = next(s for s in S if name(nm, s[0]) == '.bss'); assert bs[3] == BSS
    extra = []
    for k, (a, z) in enumerate(LAB): q = next(s for s in S if name(nm, s[0]) == '.lab%d' % (k + 1)); assert q[3] == a and q[5] <= z - a, (hex(q[3]), q[5]); extra.append((a, e[q[4]:q[4]+q[5]]))
    return b, {k: sym[k] for k in syms}, bs[5], extra
if __name__ == '__main__':
    import sys; sys.path.insert(0, os.path.join(R, 'tools')); from font import Font, install
    S = os.path.join(R, 'work/source/cpk/DATA2/font/himeFont.'); F = Font(open(S+'gim', 'rb').read(), open(S+'fnt', 'rb').read())
    b, s, z, x = build(install(F)); print([(hex(a), len(d)) for a, d in x], 'bss', z, len(b), 'of', END - BASE, {k: hex(v) for k, v in s.items()})
