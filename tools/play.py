"""Playtest driver that reads the dialogue text from game memory (patched builds only).
python tools/play.py newgame [name]       boot -> shop clerk's first line
python tools/play.py text                 print speaker, page and choices now in memory
python tools/play.py talk N [out.png]     advance N pages, print each; a contact sheet if a file is given
Set BS_SPEED before starting the emulator (600 is fine)."""
import sys, os, time, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ppsspp_ctl as P, dbg, walk
NAME, PAGE, CHOICE = 0x8b7f040, 0x8b7f080, 0x8b7f478
def s16(b): return b.decode('utf-16le', 'replace').split('\0')[0]
def text(ws):
    b = dbg.read(ws, NAME, 0x5c0); f = lambda a, n: s16(b[a-NAME:a-NAME+n]); return f(NAME, 64), f(PAGE, 1016).rstrip('\n'), [f(CHOICE + 128 * i, 128) for i in range(3)]
def tap(ws, k, w=.3): ws.call('input.buttons.send', buttons={k: True}); time.sleep(.03); ws.call('input.buttons.send', buttons={k: False}); time.sleep(w)
def newgame(ws):
    t0 = time.time()
    tap(ws, 'start', 1.6); tap(ws, 'start', 1.0); tap(ws, 'circle', .8); tap(ws, 'down', .4); tap(ws, 'circle', 1)
    while not text(ws)[1]:
        if time.time() - t0 > 24: return False
        tap(ws, 'circle', .5)
    return True
def talk(ws, n, out=None):
    im = []
    from PIL import Image
    for i in range(n):
        time.sleep(.35); print(i, text(ws))
        if out: q = out[:-4] + '_t.png'; P.shot(ws, q); im.append(Image.open(q).convert('RGB').copy()); os.remove(q)
        a = text(ws)[1]
        for _ in range(4):
            tap(ws, 'circle', .3)
            if text(ws)[1] != a: break
    if im: W, H = im[0].size; S = Image.new('RGB', (4 * W, (len(im) + 3) // 4 * H)); [S.paste(x, (k % 4 * W, k // 4 * H)) for k, x in enumerate(im)]; S.save(out)
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8'); ws = P.connect(20); c = sys.argv[1]
    if c == 'newgame': print(newgame(ws), text(ws))
    elif c == 'text': print(text(ws))
    elif c == 'talk': talk(ws, int(sys.argv[2]), sys.argv[3] if len(sys.argv) > 3 else None)
