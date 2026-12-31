#!/usr/bin/env python3
"""Real map shapes (Overture Maps) for the three areas of the app.
  python3 -I maps.py fetch   DIR                          buildings, water, roads, places and land use into DIR/<area>_<kind>.json
  python3 -I maps.py outline DIR bar --name "Prem Sarovar"      outlines in app units, as offsets from their centre
  python3 -I maps.py outline DIR gov --near -269,227 --within 12 --kind water,bld
  python3 -I maps.py compare DIR SHOTS out.jpg kusum,sarov      app from above (app.js top) beside the map, real water in red
Needs: pyarrow shapely pillow. Downloaded data is only ever read (run with -I, from another folder).
Credit the data: Overture Maps Foundation, OpenStreetMap contributors (ODbL), Google Open Buildings, Microsoft."""
import sys, os, json, math, argparse
RELEASE = os.environ.get('OVERTURE_RELEASE', '2026-12-16.0')
KINDS = dict(bld='theme=buildings/type=building', water='theme=base/type=water', landuse='theme=base/type=land_use',
             infra='theme=base/type=infrastructure', roads='theme=transportation/type=segment', places='theme=places/type=place')
#            west   east   south  north                centre and enlargement in the app
AREAS = dict(gov=((77.415, 77.515, 27.455, 27.550), (0, 0, 1)),
             bar=((77.350, 77.405, 27.625, 27.675), (-890, -1765, 2.5)),
             vri=((77.640, 77.730, 27.545, 27.610), (2255, -985, 2.5)))

def app(area, lon, lat):
    """longitude, latitude -> app x, z. One unit is 10 m; Barsana and Vrindavan are drawn 2.5 times larger about their own centre."""
    x, z = (lon - 77.463) * 9870, -(lat - 27.488) * 11080
    cx, cz, k = AREAS[area][1]
    return cx + (x - cx) * k, cz + (z - cz) * k

def fetch(d):
    import pyarrow.dataset as ds, pyarrow.compute as pc, pyarrow.fs as fs, shapely
    kw = {}
    if os.environ.get('HTTPS_PROXY'): kw['proxy_options'] = os.environ['HTTPS_PROXY']
    if os.environ.get('SSL_CERT_FILE'): kw['tls_ca_file_path'] = os.environ['SSL_CERT_FILE']
    s3 = fs.S3FileSystem(anonymous=True, region='us-west-2', connect_timeout=20, request_timeout=60, **kw)
    os.makedirs(d, exist_ok=True); f = pc.field
    for kind, path in KINDS.items():
        t = ds.dataset(f'overturemaps-us-west-2/release/{RELEASE}/{path}', filesystem=s3, format='parquet')
        cols = [c for c in ('names', 'class', 'subtype', 'categories', 'height', 'num_floors', 'geometry') if c in t.schema.names]
        for area, ((w, e, s, n), _) in AREAS.items():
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

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); s = p.add_subparsers(dest='cmd', required=True)
q = s.add_parser('fetch'); q.add_argument('dir')
q = s.add_parser('outline'); q.add_argument('dir'); q.add_argument('area', choices=AREAS); q.add_argument('--name'); q.add_argument('--near'); q.add_argument('--within', type=float, default=10); q.add_argument('--kind', default='water,bld'); q.add_argument('--tidy', type=float, default=.35)
q = s.add_parser('compare'); q.add_argument('dir'); q.add_argument('shots'); q.add_argument('out'); q.add_argument('ids')
a = p.parse_args(); fetch(a.dir) if a.cmd == 'fetch' else outline(a) if a.cmd == 'outline' else compare(a)
