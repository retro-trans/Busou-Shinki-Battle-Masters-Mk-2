"""Code patches: text engine blob, hooks, bigger text objects. build(adv, text) -> {iso path: bytes}. Every patch checks the original word first."""
import struct, sys, os
import vwf_build
EB, MN = 'PSP_GAME/SYSDIR/EBOOT.BIN', 'PSP_GAME/USRDIR/menu.elf'
J = lambda t: 0x08000000 | t >> 2 & 0x3ffffff
JAL = lambda t: 0x0c000000 | t >> 2 & 0x3ffffff
R = dict(zero=0, a0=4, a1=5, a2=6, a3=7)
def sll(d, t, n): return R[t] << 16 | R[d] << 11 | n << 6
def sh(t, o, b): return 0x29 << 26 | R[b] << 21 | R[t] << 16 | o
def sb(t, o, b): return 0x28 << 26 | R[b] << 21 | R[t] << 16 | o
def ori(t, s, n): return 0x0d << 26 | R[s] << 21 | R[t] << 16 | n
class Mod:
    def __init__(s, path, off, base): s.b = bytearray(open(path, 'rb').read()); s.off, s.base = off, base
    def at(s, a): return a - s.base + s.off
    def get(s, a): return struct.unpack_from('<I', s.b, s.at(a))[0]
    def w(s, a, new, old=None):
        o = s.at(a); cur = struct.unpack_from('<I', s.b, o)[0]
        if old is not None: assert cur == old, (hex(a), hex(cur), hex(old))
        struct.pack_into('<I', s.b, o, new)
def big_object(m, a_cap, a_zero, a_own):
    """text object constructor: capacity = 4 x columns (the column count itself stays)"""
    m.w(a_cap, sb('zero', 0x24, 'a1'), sh('a2', 6, 'a1')); m.w(a_zero, sll('a0', 'a2', 2), ori('a0', 'zero', 0)); m.w(a_own, sh('a0', 6, 'a1'), sb('a0', 0x24, 'a1'))
def build(adv, text=True):
    e = Mod('work/source/eboot/EBOOT.dec.bin', 0x1018, 0x08804040); m = Mod('work/source/disc/PSP_GAME/USRDIR/menu.elf', 0x54, 0x089ac2f0)
    code, sym, bss, extra = vwf_build.build(adv)
    for a, d in [(vwf_build.BASE, code)] + extra: o = e.at(a); e.b[o:o+len(d)] = d
    for a, f in ((0x08915f54, 'set_text16'), (0x0891601c, 'set_text16n'), (0x0891611c, 'set_text8'), (0x08916c74, 'draw')): e.w(a, J(sym[f])); e.w(a + 4, 0)
    ph = struct.unpack_from('<I', e.b, 0x1c)[0] + 32; assert struct.unpack_from('<I', e.b, ph + 8)[0] == 0x08aee1e4
    struct.pack_into('<I', e.b, ph + 20, vwf_build.BSS + bss + 15 - 0x08aee1e4 & ~15)
    big_object(e, 0x088184ec, 0x0881851c, 0x08818524)
    for t in ((0x08adf1b4, 0x08adf1e4, 0x08adf1ec), (0x08ae0914, 0x08ae0948, 0x08ae0950), (0x08ae1ec0, 0x08ae1ef0, 0x08ae1ef8)): big_object(m, *t)
    m.w(0x08adff98, sll('a3', 'a1', 2), 0x30a5ffff); m.w(0x08adffa0, sh('a3', 6, 'a2'), sh('a1', 6, 'a2'))
    for a, f in ((0x08ad36e8, 'page_add'), (0x08ad37b0, 'choice_add'), (0x08ad3888, 'name_set')): m.w(a, J(sym[f])); m.w(a + 4, 0)
    for a in (0x08ad2ac0, 0x08ad9d00): m.w(a, JAL(sym['page_show']), JAL(0x08ae029c))
    m.w(0x08ad3b90, 0x340b00ff, 0x340b004b)  # colour reset covers 255 characters instead of 75
    m.w(0x08ae090c, 0x3406000a, 0x34060008); m.w(0x08ae0ae4, 0x3c04c130, 0x3c044080)  # x +4 -> -11 keeps the centre; speaker plate: 10 columns (140 px) instead of 8, or names wrap out of the plate
    m.w(0x08ad2704, 0x3405001a, 0x34050050)  # dialogue columns 80 -> 26: the engine wraps by itself when a long player name overflows a line
    # an installed copy (INSTALL on the title menu) of DATA.CPK / AVATAR.CPK holds the Japanese data: these two are always read from the disc
    e.w(0x08810044, 0x14400024, 0x14400029); e.w(0x08810058, 0x1440001f, 0x14400024)
    # menu labels: centring and automatic line breaks use pixel widths instead of the number of characters
    for a, new, old in ((0x088f23a0, JAL(sym['label_width']), 0x00a42023), (0x088f23a4, 0x02a03025, None), (0x088f23a8, 0x44826800, None), (0x088f23ac, 0x46806b60, None), (0x088f23b0, 0x10000013, None), (0x088f23b4, 0xc7ac0000, 0x2c850002),
                        (0x088f1cb0, 0x10800009, 0x10800008), (0x088f1cb8, 0x8ea40000, 0x8fa4003c), (0x088f1cbc, 0x02202825, 0x0092282b), (0x088f1cc0, 0x02403825, None), (0x088f1cc4, JAL(sym['label_fit']), 0xafa00000),
                        (0x088f1cc8, 0x8fa6003c, None), (0x088f1ccc, 0x00409025, 0x34170000), (0x088f1cd0, 0x0232a021, None), (0x088f1cd4, 0x0060b825, 0xafa00000)): e.w(a, new, old)
    m.w(0x08a14fd0, 0x2c44001f, 0x2c44000e); m.w(0x08a14fec, 0xa7a0013a, 0xa7a0011a)  # tips list: titles are cut after 29 characters instead of 13
    if text:
        import elf_text; elf_text.apply(e, m)
    return {EB: bytes(e.b), MN: bytes(m.b)}
