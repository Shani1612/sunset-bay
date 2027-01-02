"""The tables of PARKING_LOG.md (every car park, every barrier), out of city/assets/airport/parking.json.txt: written between the two marks in the log."""
import json, os, math
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'); J = json.load(open(os.path.join(R, 'city/assets/airport/parking.json.txt'))); f = os.path.join(R, 'PARKING_LOG.md')
NM = {'kerem': 'חניון כרם', 'pardes': 'חניון פרדס', 't1': 'חניון טרמינל 1, טווח קצר'}; K = {'in': 'כניסה', 'out': 'יציאה', 'chk': 'בידוק'}; o = []
area = lambda P: abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P, P[1:] + P[:1]))) / 2
G = {}
for g in J['gates']: G.setdefault(g['lot'], []).append(g)
cnt = lambda i: ' / '.join(str(sum(g['k'] == k for g in G.get(i, []))) for k in ('in', 'out'))
where = {'plaza': 1}
o += ['### חניונים רב-קומתיים', '| חניון | מקום במשחק (x, z) | קומות | מקומות שנבנו / במפה | שערים כניסה / יציאה | מקור |', '|---|---|---|---|---|---|']
for g in J['gar']: d = g['dk']; x = [p for p in d[1]['o']]; o.append(f"| {NM[g['id']]} | {round(sum(p[0] for p in x) / len(x))}, {round(sum(p[1] for p in x) / len(x))} | {len(d)} (קרקע + {len(d) - 1}) | {sum(len(q['b']) for q in d)} / {g['cap']} | {cnt(g['id'])} | OSM {g['src']} |")
o += ['', '### חניונים פתוחים', '| חניון | מקום (x, z) | שטח מ"ר | מקומות שנבנו / תג במפה | תאורה (עמודים) | שערים כניסה / יציאה | מקור |', '|---|---|---|---|---|---|---|']
for l in sorted(J['lots'], key=lambda l: -area(l['p'])):
    if len(l['b']) < 3: continue
    o.append(f"| {l['n'] or 'ללא שם במפה'} | {round(l['c'][0])}, {round(l['c'][1])} | {round(area(l['p'])):,} | {len(l['b']) // 3} / {l['cap'] or '-'} | {len(l['m'])} | {cnt(l['i'])} | OSM {l['i']}{'; מספר המקומות והסידור משוערים' if l['est'] else ''} |")
o += ['', '### מחסומים ושערי בידוק', '| מס\' | סוג | מקום (x, z) | כיוון נסיעה (מעלות מצפון) | חניון / שער | רוחב נתיב מ\' | מקור |', '|---|---|---|---|---|---|---|']
nm = {l['i']: l['n'] or 'ללא שם' for l in J['lots']} | NM
for i, g in enumerate(J['gates']): o.append(f"| {i} | {K[g['k']]} | {g['x']:.0f}, {g['z']:.0f} | {round(math.degrees(math.atan2(math.cos(g['a']), -math.sin(g['a'])))) % 360} | {g['n'] or nm.get(g['lot'], '-')} | {g['hw'] * 2:.1f} | {'משוער: אין במפה מחסום, והחניון בתשלום או פרטי' if g['src'] == 'est' else 'OSM ' + g['src']} |")
A, B = '<!-- tables -->', '<!-- /tables -->'; s = open(f).read(); i, j = s.index(A), s.index(B); open(f, 'w').write(s[:i + len(A)] + '\n' + '\n'.join(o) + '\n' + s[j:]); print(len(o), 'lines')
