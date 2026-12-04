"""Карточка 2: таблица выпусков. python3 build_table.py <btc.json> <eth.json> -> table.html"""
import json, sys, datetime as dt
def load(f): return {dt.datetime.fromtimestamp(r[0]/1000, dt.UTC).date(): (float(r[2]), float(r[3]), float(r[4])) for r in json.load(open(f))}
D = {'btc': load(sys.argv[1]), 'eth': load(sys.argv[2])}
EPS = ['06-06','06-13','06-20','06-28','07-04','07-11','07-16','07-22','07-26','08-01','08-09','08-15','08-23','08-30','09-06',
       '09-19','09-26','10-04','10-10','10-17','11-01','11-07','11-15','11-21','11-29']
def stats(n, d):
    ks = [k for k in sorted(D[n]) if k > d]; c = D[n][d][2]
    mx = max(D[n][k][0] for k in ks if k <= d + dt.timedelta(60)); mn = min(D[n][k][1] for k in ks)
    return c, 100 * (mx / c - 1), 100 * (mn / c - 1)
fmt = lambda v: f"{v:,.0f}".replace(',', ' ')
rows = []
for i, e in enumerate(EPS):
    d = dt.date(2026, int(e[:2]), int(e[3:])); bc, bu, bd = stats('btc', d); ec, eu, ed = stats('eth', d)
    ok = i >= 15
    if i in (0, 15):
        rows.append(f'<tr class="sec"><td colspan="7">{"Лето · сбылось позже" if i == 0 else "Осень · сбылось в срок"}</td></tr>')
    up = lambda u: f'<td class="{"hot" if u >= 20 else ""}">+{u:.0f}%</td>'
    rows.append(f'<tr><td><i class="{"ok" if ok else "late"}"></i>{e[3:]}.{e[:2]}</td><td>{fmt(bc)}</td>{up(bu)}<td class="dn">{bd:.0f}%</td>'
                f'<td>{fmt(ec)}</td>{up(eu)}<td class="dn">{ed:.0f}%</td></tr>'.replace('-', '−').replace('class="ok"', 'class="ok"'))
html = open('table_template.html', encoding='utf-8').read().replace('<!--ROWS-->', "\n".join(rows))
open('table.html', 'w', encoding='utf-8').write(html); print('ok')
