#!/usr/bin/env python3
"""Real map shapes (Overture Maps) for the three areas of the app.
  python3 -I maps.py fetch   DIR [nan,mat [bld,roads]]     buildings, water, roads, places and land use into DIR/<area>_<kind>.json (all areas, or only those named)
  python3 -I maps.py outline DIR bar --name "Prem Sarovar"      outlines in app units, as offsets from their centre
  python3 -I maps.py outline DIR gov --near=-269,227 --within 12 --kind water,bld
  python3 -I maps.py compare DIR SHOTS out.jpg kusum,sarov      app from above (app.js top) beside the map, real water in red
  python3 -I maps.py sat     TILES SHOTS out.jpg shriji,kirti    app from above beside the satellite picture (--wide 2 shows twice the ground)
  python3 -I maps.py sat     TILES SHOTS out.jpg --at bar,-890,-1765,60       satellite picture alone: area, x, z, half width in app units
Satellite pictures (Esri World Imagery, about half a metre a dot) are for looking only: never put them in the app or the repo.
Needs: pyarrow shapely pillow. Downloaded data is only ever read (run with -I, from another folder).
Credit the data: Overture Maps Foundation, OpenStreetMap contributors (ODbL), Google Open Buildings, Microsoft."""
import sys, os, json, math, argparse
RELEASE = os.environ.get('OVERTURE_RELEASE', '2026-12-16.0')
KINDS = dict(bld='theme=buildings/type=building', water='theme=base/type=water', landuse='theme=base/type=land_use',
             infra='theme=base/type=infrastructure', roads='theme=transportation/type=segment', places='theme=places/type=place')
#            west   east   south  north                centre and enlargement in the app
AREAS = dict(gov=((77.415, 77.515, 27.455, 27.550), (0, 0, 1)),
             bar=((77.350, 77.405, 27.625, 27.675), (-890, -1765, 2.5)),
             vri=((77.640, 77.730, 27.545, 27.610), (2255, -985, 2.5)),
             nan=((77.365, 77.445, 27.695, 27.745), (-767, -2476, 2.5)),
             gok=((77.690, 77.775, 27.405, 27.485), (2533, 536, 2.5)),
             mat=((77.655, 77.705, 27.485, 27.530), (2120, -185, 2.5)),
             braj=((77.360, 77.780, 27.400, 27.750), (0, 0, 1)))    # the roads and the river between the towns

def app(area, lon, lat):
    """longitude, latitude -> app x, z. One unit is 10 m; Barsana and Vrindavan are drawn 2.5 times larger about their own centre."""
    x, z = (lon - 77.463) * 9870, -(lat - 27.488) * 11080
    cx, cz, k = AREAS[area][1]
    return cx + (x - cx) * k, cz + (z - cz) * k

def fetch(d, areas='', kinds=''):
    import pyarrow.dataset as ds, pyarrow.compute as pc, pyarrow.fs as fs, shapely
    kw = {}
    if os.environ.get('HTTPS_PROXY'): kw['proxy_options'] = os.environ['HTTPS_PROXY']
    if os.environ.get('SSL_CERT_FILE'): kw['tls_ca_file_path'] = os.environ['SSL_CERT_FILE']
    s3 = fs.S3FileSystem(anonymous=True, region='us-west-2', connect_timeout=20, request_timeout=60, **kw)
    os.makedirs(d, exist_ok=True); f = pc.field
    for kind, path in KINDS.items():
        if kinds and kind not in kinds.split(','): continue
        t = ds.dataset(f'overturemaps-us-west-2/release/{RELEASE}/{path}', filesystem=s3, format='parquet')
        cols = [c for c in ('names', 'class', 'subtype', 'categories', 'height', 'num_floors', 'geometry') if c in t.schema.names]
        for area, ((w, e, s, n), _) in AREAS.items():
            if areas and area not in areas.split(',') or area == 'braj' and kind not in ('roads', 'water'): continue
            hit = (f('bbox', 'xmin') < e) & (f('bbox', 'xmax') > w) & (f('bbox', 'ymin') < n) & (f('bbox', 'ymax') > s)
            rows = t.to_table(filter=hit, columns=cols).to_pylist()
            for r in rows: r['g'] = json.loads(shapely.to_geojson(shapely.from_wkb(r.pop('geometry'))))
            json.dump(rows, open(f'{d}/{area}_{kind}.json', 'w'), default=str, ensure_ascii=False); print(area, kind, len(rows))

def load(d, area, kind):
    p = f'{d}/{area}_{kind}.json'; return json.load(open(p)) if os.path.exists(p) else []

def rings(g):
    from shapely.geometry import shape
    g = shape(g); return [q for q in ([g] if g.geom_type == 'Polygon' else getattr(g, 'geoms', [])) if q.geom_type == 'Polygon']

def name(r): return ((r.get('names') or {}).get('primary')) or ''

def outline(a):
    from shapely.geometry import Polygon, Point
    near = Point([float(v) for v in a.near.split(',')]) if a.near else None
    for kind in a.kind.split(','):
        for r in load(a.dir, a.area, kind):
            if a.name and a.name not in name(r): continue
            for q in rings(r['g']):
                P = Polygon([app(a.area, *c[:2]) for c in q.exterior.coords]); c = P.centroid
                if near and (P.distance(near) > a.within or P.area < 2): continue
                m = list(P.minimum_rotated_rectangle.exterior.coords); w, h = math.dist(m[0], m[1]), math.dist(m[1], m[2])
                turn = math.degrees(math.atan2(-(m[1][1] - m[0][1]), m[1][0] - m[0][0]))
                g = ','.join(f'[{x - c.x:.1f},{y - c.y:.1f}]' for x, y in list(P.simplify(a.tidy).exterior.coords)[:-1])
                print(f"{kind} {name(r) or '-'}  centre ({c.x:.1f},{c.y:.1f})  box {w:.1f} x {h:.1f}, first side turned {turn:.0f} deg\n   [{g}]")

def compare(a):
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.load_default(13); N = 520; out = []; M = {m['id']: m for m in json.load(open(a.shots + '/meta.json'))}
    for i in a.ids.split(','):
        m = M[i]; ar = m['reg']; h = m['h']
        P = lambda c: ((app(ar, *c[:2])[0] - m['cx'] + h) / (2 * h) * N, (app(ar, *c[:2])[1] - m['cz'] + h) / (2 * h) * N)
        seen = lambda L: any(-N < x < 2 * N and -N < y < 2 * N for x, y in L)
        A = Image.open(f'{a.shots}/{i}.jpg').convert('RGB'); B = Image.new('RGB', (N, N), '#efe8da'); da, db = ImageDraw.Draw(A), ImageDraw.Draw(B)
        for r in load(a.dir, ar, 'roads'):
            g = r['g']
            for l in ([g['coordinates']] if g['type'] == 'LineString' else g['coordinates'] if g['type'] == 'MultiLineString' else []):
                L = [P(c) for c in l]
                if seen(L): db.line(L, fill='#ffffff', width=5)
        for kind, fill in (('bld', '#a99f92'), ('water', '#6fa8d8')):
            for r in load(a.dir, ar, kind):
                for q in rings(r['g']):
                    L = [P(c) for c in q.exterior.coords]
                    if not seen(L): continue
                    db.polygon(L, fill='#e08a3c' if kind == 'bld' and name(r) else fill, outline='#5b554d')
                    if kind == 'water': da.line(L + L[:1], fill='#ff2020', width=2)
                    if name(r): db.text(P(q.centroid.coords[0]), name(r)[:26], fill='#10264a', font=font, anchor='mm')
        for r in load(a.dir, ar, 'places'):
            x, y = P(r['g']['coordinates'])
            if 0 < x < N and 0 < y < N and name(r): db.ellipse((x - 2, y - 2, x + 2, y + 2), fill='#b00020'); db.text((x + 4, y - 7), name(r)[:26], fill='#7a0014', font=font)
        k = AREAS[ar][1][2]; da.text((5, 4), f'{i}: {20 * h / k:.0f} m wide', fill='black', font=font); out.append((A, B))
    c = min(2, len(out)); W = Image.new('RGB', (c * (2 * N + 8), -(-len(out) // c) * (N + 4)))
    for n, (A, B) in enumerate(out): x, y = n % c * (2 * N + 8), n // c * (N + 4); W.paste(A, (x, y)); W.paste(B, (x + N + 2, y))
    W.save(a.out, quality=86); print(a.out, W.size)

def lonlat(area, x, z):
    cx, cz, k = AREAS[area][1]; return (cx + (x - cx) / k) / 9870 + 77.463, 27.488 - (cz + (z - cz) / k) / 11080

def tile(d, z, x, y):
    import urllib.request, time
    from PIL import Image
    p = f'{d}/{z}_{x}_{y}.jpg'
    if not os.path.exists(p):
        u = f'https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}'
        open(p, 'wb').write(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'map-check'}), timeout=25).read()); time.sleep(.05)
    return Image.open(p).convert('RGB')

def ground(d, area, cx, cz, h, N, z=18):
    """satellite picture of a square of the app, N dots wide, north up"""
    from PIL import Image
    n = 2 ** z * 256
    def px(X, Z): lo, la = lonlat(area, X, Z); return (lo + 180) / 360 * n, (1 - math.asinh(math.tan(math.radians(la))) / math.pi) / 2 * n
    (x0, y0), (x1, y1) = px(cx - h, cz - h), px(cx + h, cz + h); tx, ty = int(x0 // 256), int(y0 // 256)
    M = Image.new('RGB', ((int(x1 // 256) - tx + 1) * 256, (int(y1 // 256) - ty + 1) * 256))
    for i in range(M.width // 256):
        for j in range(M.height // 256): M.paste(tile(d, z, tx + i, ty + j), (i * 256, j * 256))
    return M.resize((N, N), Image.LANCZOS, box=(x0 - tx * 256, y0 - ty * 256, x1 - tx * 256, y1 - ty * 256))

def sat(a):
    from PIL import Image, ImageDraw, ImageFont
    os.makedirs(a.tiles, exist_ok=True); font = ImageFont.load_default(14); N = a.dots; out = []
    def label(I, t): d = ImageDraw.Draw(I); d.rectangle((0, 0, 9 + 7.4 * len(t), 20), fill='white'); d.text((4, 2), t, fill='black', font=font); return I
    if a.at:
        ar, x, z, h = a.at.split(','); h = float(h); out = [(label(ground(a.tiles, ar, float(x), float(z), h, N), f'{x},{z}: {20 * h / AREAS[ar][1][2]:.0f} m wide'),)]
    else:
        M = {m['id']: m for m in json.load(open(a.shots + '/meta.json'))}
        for i in a.ids.split(','):
            m = M[i]; h = m['h'] * a.wide
            out.append((label(Image.open(f'{a.shots}/{i}.jpg').convert('RGB').resize((N, N)), f'{i}: ours'), label(ground(a.tiles, m['reg'], m['cx'], m['cz'], h, N), f"real, {20 * h / AREAS[m['reg']][1][2]:.0f} m wide")))
    k = len(out[0]); c = min(2 if k > 1 else 3, len(out)); W = Image.new('RGB', (c * (k * (N + 2) + 6), -(-len(out) // c) * (N + 4)))
    for n, r in enumerate(out):
        for j, I in enumerate(r): W.paste(I, (n % c * (k * (N + 2) + 6) + j * (N + 2), n // c * (N + 4)))
    W.save(a.out, quality=88); print(a.out, W.size)

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); s = p.add_subparsers(dest='cmd', required=True)
q = s.add_parser('fetch'); q.add_argument('dir'); q.add_argument('areas', nargs='?', default=''); q.add_argument('kinds', nargs='?', default='')
q = s.add_parser('outline'); q.add_argument('dir'); q.add_argument('area', choices=AREAS); q.add_argument('--name'); q.add_argument('--near'); q.add_argument('--within', type=float, default=10); q.add_argument('--kind', default='water,bld'); q.add_argument('--tidy', type=float, default=.35)
q = s.add_parser('compare'); q.add_argument('dir'); q.add_argument('shots'); q.add_argument('out'); q.add_argument('ids')
q = s.add_parser('sat'); q.add_argument('tiles'); q.add_argument('shots'); q.add_argument('out'); q.add_argument('ids', nargs='?'); q.add_argument('--wide', type=float, default=1); q.add_argument('--at'); q.add_argument('--dots', type=int, default=520)
a = p.parse_args(); dict(fetch=lambda a: fetch(a.dir, a.areas, a.kinds), outline=outline, compare=compare, sat=sat)[a.cmd](a)
