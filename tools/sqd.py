"""Readable dump of a script: python tools/sqd.py <file.sqe> [first word] [count]"""
import sys; sys.path.insert(0, 'tools'); from sqe import Sqe
if __name__ == '__main__':
    s = Sqe(open(sys.argv[1], 'rb').read()); w = s.words; a = int(sys.argv[2]) if len(sys.argv) > 2 else 0; n = int(sys.argv[3]) if len(sys.argv) > 3 else 200; R = dict(s.refs); i = a; L = []
    while i < min(a + n, len(w)):
        if w[i] == 0x2201 and i + 1 in R: L.append('%d STR %r' % (i, s.strings[w[i+1]])); i += 2
        elif w[i] == 1: L.append('%d push %x' % (i, w[i+1])); i += 2
        elif w[i] == 4 and w[i+2] == 0xfe02: L.append('%d CALL %x' % (i, w[i+1])); i += 4
        else: L.append('%d %x' % (i, w[i])); i += 1
    print(' | '.join(L))
