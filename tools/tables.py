"""Binary data tables (.bin) with a UTF-8 string pool addressed by absolute file offsets.
strings(b) -> {string offset: (text, [offsets of the pointers])};  build(b, {pointer offset: new text}) appends the new strings and redirects the pointers."""
import struct, re, sys, glob, os, json
JP = re.compile('[\u3040-\u30ff\u3400-\u9fff\uff01-\uff9f\u2460-\u2473]')
def strings(b):
    n = len(b) // 4; w = struct.unpack_from('<%dI' % n, b, 0); S = {}; tut = w[0] == 22 and w[1] == 12784
    m = re.search(rb'(?:[\xe3-\xef][\x80-\xbf][\x80-\xbf]){2}', b); lo = b.rfind(b'\0', 0, m.start()) + 1 if m else len(b)
    PT = {v for v in w if lo - 64 <= v < n * 4}
    def mods(u, v): return v - u in range(2, 50, 2) and all(b[k] < 0x60 for k in range(u, v, 2))   # list of (stat, signed value) pairs that runs right up to the name at v
    for i, v in enumerate(w):
        if not lo - 64 <= v < len(b) - 2 and not (tut and v >= 0x18): continue
        if tut and not (i * 4 > 0x3180 and w[i-3] == 3 and w[i-1] == 1): continue # text command: 3, 0/1, 1, pointer
        if not tut and i * 4 > v: continue
        if b[v-1] >= 0x20 and not (v == w[3] and i > 3) and not any(v - k in PT and mods(v - k, v) for k in range(2, 50, 2)): continue
        if b[v] < 0x60 and any(v + k in PT and mods(v, v + k) and b.find(b'\0', v) > v + k for k in range(2, 50, 2)): continue  # the modifier list itself, not a text
        r = b[v:b.index(b'\0', v)] if b.find(b'\0', v) >= 0 else b''
        try: t = r.decode('utf-8')
        except UnicodeDecodeError: continue
        if JP.search(t): S.setdefault(v, (t, []))[1].append(i * 4)
    return S
def build(b, repl):
    """repl: {pointer offset: text}. New strings go into the room of the replaced ones; only what does not fit there is added at the end, so that the file
    keeps (nearly) its size: the game loads tables into buffers of fixed size."""
    out = bytearray(b); S = strings(b); n = len(b) // 4; words = struct.unpack_from('<%dI' % n, b, 0); known = {p for v in S.values() for p in v[1]}; free = []
    other = {v for i, v in enumerate(words) if i * 4 not in known}   # any other word that could point into a text keeps that text alive
    for o, (t, P) in S.items():
        e = o + len(t.encode('utf-8')) + 1
        if all(p in repl for p in P) and not any(k in other for k in range(o, e)):
            while e < len(b) and e % 4 and b[e] == 0: e += 1
            free.append([o, e])
    free.sort(); m = []
    for o, e in free:
        if m and m[-1][1] == o: m[-1][1] = e
        else: m.append([o, e])
    for o, e in m: out[o:e] = bytes(e - o)
    at = {}
    for t in sorted(set(repl.values()), key=lambda t: (-len(t.encode('utf-8')), t)):   # ties by text: the same input always gives the same image
        d = t.encode('utf-8') + b'\0'; c = [x for x in m if x[1] - x[0] >= len(d)]
        if c: x = min(c, key=lambda x: x[1] - x[0]); at[t] = x[0]; out[x[0]:x[0]+len(d)] = d; x[0] += len(d)
        else: at[t] = len(out); out += d
    for p, t in repl.items(): struct.pack_into('<I', out, p, at[t])
    return bytes(out)
TOK = re.compile(r'//[^\n]*|/\*.*?\*/|"((?:[^"\\]|\\.)*)"', re.S)
def _json(b):
    """[(character offset, raw length, decoded text)] of every Japanese string value outside comments"""
    t = b.decode('utf-8'); R = [(m.start(1), len(m.group(1)), json.loads('"%s"' % m.group(1), strict=False)) for m in TOK.finditer(t) if m.group(1) is not None]
    return [x for x in R if JP.search(x[2])]
def json_strings(b): return {o: t for o, n, t in _json(b)}
def json_build(b, repl):
    """repl: {offset: text}, plain text (escaped here)"""
    t = b.decode('utf-8'); S = {o: n for o, n, x in _json(b)}
    for o in sorted(repl, reverse=True): t = t[:o] + json.dumps(repl[o], ensure_ascii=False)[1:-1] + t[o+S[o]:]
    d = t.encode('utf-8'); return d + b' ' * (len(b) - len(d))   # same length as the original: files behind it in a bundle must not move
if __name__ == '__main__':
    import collections
    for f in sorted(glob.glob('work/source/uniq/*.bin')):
        b = open(f, 'rb').read(); S = strings(b)
        if not S: print(os.path.basename(f), 'no strings'); continue
        no = [(hex(k), v[0][:20]) for k, v in S.items() if not v[1]]; P = sorted(p for v in S.values() for p in v[1]); step = collections.Counter(y - x for x, y in zip(P, P[1:]))
        print(os.path.basename(f), len(S), 'strings', sum(len(v[0]) for v in S.values()), 'chars; pointers', len(P), 'first/last', hex(P[0]) if P else None, hex(P[-1]) if P else None, 'pool', hex(min(S)), 'no pointer', len(no), no[:4], 'steps', step.most_common(6))
