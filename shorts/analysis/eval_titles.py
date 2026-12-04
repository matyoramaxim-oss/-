import json, sys, datetime as dt
W = sys.argv[1]
def load(f): return {dt.datetime.utcfromtimestamp(k[0]/1000).date(): (float(k[2]), float(k[3]), float(k[4])) for k in json.load(open(f"{W}/{f}"))}
btc = load("btc.json"); eth = load("eth.json")
days = sorted(btc)
def ret(d, a, b):
    ds = [x for x in days if x >= d]
    if len(ds) <= b: return None
    c0 = btc[ds[a]][2]; c1 = btc[ds[b]][2]
    return (c1 / c0 - 1) * 100
def ext(d, a, b):
    ds = [x for x in days if x >= d][a:b+1]
    c0 = btc[[x for x in days if x >= d][a]][2]
    return (max(btc[x][0] for x in ds)/c0-1)*100, (min(btc[x][1] for x in ds)/c0-1)*100
# (дата, id, тезис, ожидание: down / up / down>up / up>down, приблизительная дата?)
C = [
 ("2026-06-05","H0h98CUAP5U","BTC и ETH продолжат падать?","down",1),
 ("2026-06-10","xF5XApoIcZ8","Крипта готовит финальный пролив?","down>up",1),
 ("2026-06-16","9bO2GwuPHmg","Коррекция по крипте уже близко?","down",1),
 ("2026-06-29","cb060uPk-fE","Крипта под давлением","down",1),
 ("2026-07-28","05LM9ppgFDM","Финальная распродажа перед разворотом?","down>up",0),
 ("2026-07-30","pmixJLrO7YI","Биткоин готовит перелой","down",0),
 ("2026-08-09","CjsgpqKlgo0","Биткоин готовится к падению?","down",0),
 ("2026-08-19","x-v8YRtQ6T0","BTC вверх","up",0),
 ("2026-09-16","dqi4gOyCNVw","Рынок перед новой волной роста","up",0),
 ("2026-09-19","xApzVg1pVUw","Крипта готовит финальный рост, дальше коррекция?","up>down",0),
 ("2026-09-30","b1EljQqmqUM","BTC перед коррекцией","down",0),
 ("2026-10-17","anhCeQ154Vs","Крипта и золото пойдут вниз?","down",0),
 ("2026-11-01","Q7kD9jmtptM","Отскок перед новым падением?","up>down",0),
 ("2026-11-11","uqQeD__WSfY","TRX вырастет, пока остальная крипта падает","down",0),
 ("2026-11-21","wlZtYSj8D28","Крипта уходит в 4-ю волну (отскок), дальше 5-я вниз","up>down",0),
]
TH = 2.0
def judge(r, want):
    if r is None: return "ещё рано"
    if abs(r) < TH: return "≈ флэт"
    return "✅" if (r < 0) == (want == "down") else "❌"
print("дата | тезис | BTC 7д | BTC 14д | max/min 14д | итог")
for d, vid, txt, want, approx in C:
    d0 = dt.date.fromisoformat(d)
    r7, r14 = ret(d0, 0, 7), ret(d0, 0, 14)
    hi, lo = ext(d0, 0, 14) if r14 is not None else (None, None)
    if ">" in want:
        a, b = want.split(">")
        p1 = ret(d0, 0, 7); p2 = ret(d0, 7, 21)
        v = f"фаза1 {judge(p1, a)} ({p1:+.1f}%), фаза2 {judge(p2, b) if p2 is not None else 'ещё рано'}" + (f" ({p2:+.1f}%)" if p2 is not None else "")
    else:
        v = judge(r7, want)
    f = lambda x: "—" if x is None else f"{x:+.1f}%"
    print(f"{d}{'~' if approx else ' '} | {txt} [{want}] | {f(r7)} | {f(r14)} | {f(hi)}/{f(lo)} | {v}")
print()
for m in ["2026-06-01","2026-07-01","2026-08-01","2026-09-01","2026-10-01","2026-11-01","2026-12-01", max(days).isoformat()]:
    d0 = dt.date.fromisoformat(m); x = [y for y in days if y >= d0][0]
    print(m, "BTC", round(btc[x][2]), "ETH", round(eth[x][2]))
mx = max(days, key=lambda x: btc[x][0]); mn = min([x for x in days if x >= dt.date(2026,6,1)], key=lambda x: btc[x][1])
print("BTC max", mx, round(btc[mx][0]), "| min since Jun", mn, round(btc[mn][1]))
