"""Press buttons in the running emulator and collect a contact sheet.
python tools/walk.py out.png "cross" "~down 2" "wait 3" "stick0,1 2" ...   step = "<buttons joined by +> [seconds after]"; ~ = no picture; stickX,Y holds the analog stick"""
import sys, time, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ppsspp_ctl as P
from PIL import Image, ImageDraw
def run(out, steps, ws=None, cols=4):
    ws = ws or P.connect(20); im = []
    for n, st in enumerate(steps):
        q = st.startswith('~'); a = st.lstrip('~').split(); w = float(a[1]) if len(a) > 1 else 1.0; b = a[0]
        if b == 'wait': pass
        elif b.startswith('stick'):
            x, y = map(float, b[5:].split(',')); ws.call('input.analog.send', stick='left', x=x, y=y); time.sleep(w); ws.call('input.analog.send', stick='left', x=0, y=0); w = .2
        else: ws.call('input.buttons.send', buttons={k: True for k in b.split('+')}); time.sleep(float(os.environ.get('BS_HOLD', '.03'))); ws.call('input.buttons.send', buttons={k: False for k in b.split('+')})
        time.sleep(w)
        if not q: p = out[:-4] + '_tmp.png'; P.shot(ws, p); im.append((n, st, Image.open(p).convert('RGB').copy())); os.remove(p)
    if not im: return
    c = min(cols, len(im)); W, H = im[0][2].size; S = Image.new('RGB', (c * W, (len(im) + c - 1) // c * (H + 12))); d = ImageDraw.Draw(S)
    for i, (n, st, m) in enumerate(im): x, y = i % c * W, i // c * (H + 12); S.paste(m.resize((W, H)), (x, y + 12)); d.text((x + 2, y), '%d %s' % (n, st), fill='yellow')
    S.save(out); print(out, S.size)
if __name__ == '__main__': run(sys.argv[1], sys.argv[2:])
