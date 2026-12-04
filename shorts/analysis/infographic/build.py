"""Инфографика по прогнозам: python3 build.py <путь к btc.json> -> index.html"""
import json, sys, datetime as dt
rows = json.load(open(sys.argv[1]))
pts = [(dt.datetime.fromtimestamp(r[0]/1000, dt.UTC).date(), float(r[4]), float(r[2]), float(r[3])) for r in rows]
pts = [p for p in pts if dt.date(2026,6,1) <= p[0] <= dt.date(2026,12,4)]
EPS = ['06-06','06-13','06-20','06-28','07-04','07-11','07-16','07-22','07-26','08-01','08-09','08-15','08-23','08-30','09-06',
       '09-19','09-26','10-04','10-10','10-17','11-01','11-07','11-15','11-21','11-29']
W, H, L, R, T, B = 960, 470, 70, 36, 30, 50
d0, d1 = pts[0][0], pts[-1][0]; y0, y1 = 40000, 92000
X = lambda d: L + (d - d0).days / (d1 - d0).days * (W - L - R)
Y = lambda v: T + (y1 - v) / (y1 - y0) * (H - T - B)
close = {p[0]: p[1] for p in pts}
line = " ".join(f"{X(d):.1f},{Y(c):.1f}" for d, c, *_ in pts)
svg = [f'<rect x="{X(d0):.0f}" y="{T}" width="{X(dt.date(2026,9,12))-X(d0):.0f}" height="{H-T-B}" fill="var(--late)" opacity=".07"/>',
       f'<rect x="{X(dt.date(2026,9,12)):.0f}" y="{T}" width="{X(d1)-X(dt.date(2026,9,12)):.0f}" height="{H-T-B}" fill="var(--ok)" opacity=".07"/>']
for v in range(40000, 92001, 10000):
    svg.append(f'<line x1="{L}" x2="{W-R}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" class="grid"/><text x="{L-12}" y="{Y(v)+7:.1f}" class="ax" text-anchor="end">{v//1000}k</text>')
for m, name in [(6,'июн'),(7,'июл'),(8,'авг'),(9,'сен'),(10,'окт'),(11,'ноя'),(12,'дек')]:
    x = X(dt.date(2026, m, 1)); svg.append(f'<text x="{x+6:.1f}" y="{H-14}" class="ax">{name}</text><line x1="{x:.1f}" x2="{x:.1f}" y1="{H-B}" y2="{H-B+8}" class="grid"/>')
svg.append(f'<polyline points="{line}" fill="none" stroke="var(--ink)" stroke-width="3" stroke-linejoin="round"/>')
for i, e in enumerate(EPS):
    d = dt.date(2026, int(e[:2]), int(e[3:])); x, y = X(d), Y(close[d])
    if i < 15: svg.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="9" fill="var(--late)" stroke="var(--bg)" stroke-width="3"/>')
    else: svg.append(f'<rect x="{x-9:.1f}" y="{y-9:.1f}" width="18" height="18" rx="3" fill="var(--ok)" stroke="var(--bg)" stroke-width="3" transform="rotate(45 {x:.1f} {y:.1f})"/>')
for d, v, txt, dy in [(dt.date(2026,9,21), 87400, 'вершина 87.4k · 21.09', -22), (dt.date(2026,12,4), 44800, '44.8k · 04.12', 34)]:
    svg.append(f'<text x="{X(d) - (0 if d.month==9 else 4):.1f}" y="{Y(v)+dy:.1f}" class="ann" text-anchor="{"middle" if d.month==9 else "end"}">{txt}</text>')
html = open('template.html', encoding='utf-8').read().replace('<!--CHART-->', "\n".join(svg)).replace('VIEWBOX', f'0 0 {W} {H}')
open('index.html', 'w', encoding='utf-8').write(html); print('ok', len(pts))
