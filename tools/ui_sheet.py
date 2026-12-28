"""Reference of the menu pictures. python tools/ui_sheet.py -> work/ui/textures/<id>.png (every label area framed and numbered, 3x) and work/ui/ui_elements.json (id, text, x, y, width, height, alignment)"""
import glob, json, os
from PIL import Image, ImageDraw, ImageFont
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); OUT = 'work/ui/'; os.makedirs(OUT + 'textures', exist_ok=True); Z = 3
spec = json.load(open('work/translation/en/labels.json', encoding='utf-8')); f = ImageFont.load_default(); E = []
for k, v in spec.items():
    p = glob.glob('work/translation/en/tex/%s*.png' % k)
    if not p: print('no picture for', k); continue
    im = Image.open(p[0]).convert('RGBA'); bg = Image.new('RGBA', im.size, (60, 64, 72, 255)); bg.alpha_composite(im); S = bg.resize((im.width * Z, im.height * Z), Image.NEAREST).convert('RGB'); d = ImageDraw.Draw(S); L = []
    for n, r in enumerate(v['rows'], 1):
        x0, y0, x1, y1, t = r[:5]; d.rectangle((x0 * Z, y0 * Z, x1 * Z - 1, y1 * Z - 1), outline=(255, 80, 80)); d.text((x0 * Z + 2, y0 * Z + 1), str(n), fill=(255, 230, 0), font=f)
        L.append(dict(n=n, text=t, x=x0, y=y0, width=x1 - x0, height=y1 - y0, align=r[5] if len(r) > 5 else 'c'))
    name = os.path.basename(p[0])[:-4]; S.save(OUT + 'textures/%s.png' % name); E.append(dict(id=name, width=im.width, height=im.height, style=v.get('style'), labels=L))
W = [dict(id='dialogue_page', x=62, y=209, width=356, lines=3, note='text area; 3 lines'), dict(id='choice', width=250, lines=3, note='longest choice'), dict(id='popup', characters=74, note='confirm box, centred'), dict(id='name_plate', width=118, note='speaker name'), dict(id='tips_list', characters=29, note='title in the tips list')]
json.dump(dict(screen=[480, 272], windows=W, textures=E), open(OUT + 'ui_elements.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print(len(E), 'pictures', sum(len(e['labels']) for e in E), 'labels')
