#!/usr/bin/env python3
"""Ritar spelets bakgrundslager som transparenta PNG-bilder i kartans koordinater (samma bildyta som kartan, MAP.w x MAP.h).

  python3 tools/bakgrund_till_png.py            -> bg_region.png (regionnät 25-200 kV + regionnätsstationer)
                                                   bg_stam.png   (stamnät, >200 kV + stamnätsstationer)
Underlag: lm_uppsala.json (Lantmäteriet Topografi 50, CC0). Stamnätet kan i stället hämtas från Svenska kraftnät,
se tools/skn_till_png.py (då ersätts bg_stam.png). Upplösning: --skala N (px per kartenhet, standard 4 = 3200x3700 px).
"""
import json, re, sys, os, argparse
from PIL import Image, ImageDraw
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
ap = argparse.ArgumentParser(); ap.add_argument('--skala', type=int, default=4); a = ap.parse_args()
S = a.skala; SS = 2                         # SS: översampling för mjuka kanter
MAPJ = json.loads(open(os.path.join(ROOT, 'map.js'), encoding='utf-8').read().split('const MAP=')[1].rsplit(';', 1)[0])
W, H = MAPJ['w'], MAPJ['h']
d = json.load(open(os.path.join(ROOT, 'lm_uppsala.json'), encoding='utf-8'))
def pts(dd):
    for ch in dd.split('M'):
        if not ch: continue
        p = [tuple(float(v) for v in q.strip().split(' ')) for q in ch.split('L')]
        yield [q for q in p if len(q) == 2]
def layer(stam):
    sc = S * SS; im = Image.new('RGBA', (W * sc, H * sc), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
    for l in d['lines']:
        v = float(l.get('v') or 0)
        if v <= 0 or (v >= 200) != stam: continue
        col, wd = ((154, 160, 168, 140), 2.0) if v >= 380 else ((154, 160, 168, 140), 1.4) if v >= 200 else ((154, 160, 168, 140), 1.1)
        if v >= 380: wd = 2.0
        for p in pts(l['d']):
            xy = [(x * sc, y * sc) for x, y in p]
            if len(xy) > 1: dr.line(xy, fill=col, width=max(1, round(wd * sc)), joint='curve')
    if stam:
        for x, y, *_ in d.get('stations', []):
            dr.rectangle([(x - 5) * sc, (y - 5) * sc, (x + 5) * sc, (y + 5) * sc], fill=(207, 211, 216, 255), outline=(138, 144, 153, 255), width=sc)
    else:
        for x, y, *_ in d.get('rstations', []):
            dr.ellipse([(x - 4) * sc, (y - 4) * sc, (x + 4) * sc, (y + 4) * sc], fill=(207, 211, 216, 255), outline=(138, 144, 153, 255), width=sc)
    return im.resize((W * S, H * S), Image.LANCZOS)
for name, stam in (('bg_region.png', False), ('bg_stam.png', True)):
    layer(stam).save(os.path.join(ROOT, name), optimize=True); print(name, os.path.getsize(os.path.join(ROOT, name)) // 1024, 'kB')
