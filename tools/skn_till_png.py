#!/usr/bin/env python3
"""Hämtar Svenska kraftnäts transmissionsnät (WMS, CC BY 4.0) och sparar det som bg_stam.png i kartans bildyta.

  python3 tools/skn_till_png.py --lista                      # visar lagren på tjänsten
  python3 tools/skn_till_png.py --lager skn:NAMN [--skala 4] [--gra]
Tjänst: https://inspire-skn.metria.se/geoserver/skn/ows   Källa att ange i spelet: Svenska kraftnät (CC BY 4.0).
Bildytan beräknas ur map.js (proj: minx, maxy, k, sx) och hämtas i EPSG:4326 i delar (tiles) som sätts ihop.
--gra gör om ledningarna till samma grå ton som övriga bakgrundslager (alfakanalen behålls).
Kräver: pip install pillow   (och nätverk mot inspire-skn.metria.se)
"""
import argparse, json, math, os, io, urllib.request, urllib.parse, xml.etree.ElementTree as ET
from PIL import Image
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
URL = 'https://inspire-skn.metria.se/geoserver/skn/ows'
ap = argparse.ArgumentParser(); ap.add_argument('--lista', action='store_true'); ap.add_argument('--lager'); ap.add_argument('--stil', default='')
ap.add_argument('--skala', type=int, default=4); ap.add_argument('--gra', action='store_true'); ap.add_argument('--ut', default='bg_stam.png'); a = ap.parse_args()
def get(params):
    return urllib.request.urlopen(URL + '?' + urllib.parse.urlencode(params), timeout=120).read()
if a.lista:
    x = ET.fromstring(get({'service': 'WMS', 'version': '1.1.1', 'request': 'GetCapabilities'}))
    for l in x.iter('Layer'):
        n = l.find('Name'); t = l.find('Title')
        if n is not None: print(n.text, '-', t.text if t is not None else '')
    raise SystemExit
if not a.lager: raise SystemExit('Ange --lager (se --lista)')
M = json.loads(open(os.path.join(ROOT, 'map.js'), encoding='utf-8').read().split('const MAP=')[1].rsplit(';', 1)[0])
W, H, P = M['w'], M['h'], M['proj']
lon = lambda x: P['minx'] + x / (P['k'] * P['sx']); lat = lambda y: P['maxy'] - y / P['sx']
PW, PH = W * a.skala, H * a.skala; T = 2048
out = Image.new('RGBA', (PW, PH), (0, 0, 0, 0))
for ty in range(0, PH, T):
    for tx in range(0, PW, T):
        w, h = min(T, PW - tx), min(T, PH - ty)
        bbox = [lon(tx / a.skala), lat((ty + h) / a.skala), lon((tx + w) / a.skala), lat(ty / a.skala)]
        im = get({'service': 'WMS', 'version': '1.1.1', 'request': 'GetMap', 'layers': a.lager, 'styles': a.stil, 'srs': 'EPSG:4326',
                  'bbox': ','.join(f'{v:.7f}' for v in bbox), 'width': w, 'height': h, 'format': 'image/png', 'transparent': 'true'})
        out.paste(Image.open(io.BytesIO(im)).convert('RGBA'), (tx, ty))
if a.gra:
    al = out.getchannel('A').point(lambda v: min(255, int(v * 0.55)))
    out = Image.merge('RGBA', (Image.new('L', out.size, 154), Image.new('L', out.size, 160), Image.new('L', out.size, 168), al))
out.save(os.path.join(ROOT, a.ut), optimize=True); print(a.ut, out.size)
