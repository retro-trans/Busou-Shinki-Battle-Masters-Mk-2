"""SQU script files: 9-word header, 32-bit code words, footer table, UTF-16LE string pool.
A string operand is the word pair (0x2201, byte offset into the pool)."""
import struct
TAG = 0x2201
class Sqe:
    def __init__(s, b):
        s.b = b; h = struct.unpack_from('<9I', b, 0); assert h[0] == 0x555153 and h[4] == len(b), h
        s.h = h; s.code, s.foot, s.str, s.strn = h[5:9]
        s.words = struct.unpack_from('<%dI' % ((s.foot - s.code) // 4), b, s.code); s.pool = b[s.str:s.str+s.strn]
        s.strings = {}; p = 0
        while p < s.strn:
            q = p
            while s.pool[q:q+2] != b'\0\0': q += 2
            s.strings[p] = s.pool[p:q].decode('utf-16le'); p = q + 2
        s.refs = [(i + 1, s.words[i+1]) for i in range(len(s.words) - 1) if s.words[i] == TAG and s.words[i+1] in s.strings]
    def build(s, repl):
        """repl: {word index of reference: new text}. Unreplaced references keep their text; the pool is rebuilt with shared strings."""
        w = list(s.words); pool = bytearray(); at = {}
        for i, o in s.refs:
            t = repl.get(i, s.strings[o])
            if t not in at: at[t] = len(pool); pool += t.encode('utf-16le') + b'\0\0'
            w[i] = at[t]
        out = bytearray(s.b[:s.str]); struct.pack_into('<%dI' % len(w), out, s.code, *w); out += pool
        struct.pack_into('<I', out, 16, len(out)); struct.pack_into('<I', out, 32, len(pool)); return bytes(out)
