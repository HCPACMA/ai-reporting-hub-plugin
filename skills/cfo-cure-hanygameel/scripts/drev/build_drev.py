#!/usr/bin/env python3
"""Build DATA.drev (Doctor revenue from invoices sub-tab) from the runner results of kit/sql/doc_rev_daily.sql.
Usage: python3 build_drev.py <Desk.html> <results dir with dr_YYMM_BB.json> <asof YYYY-MM-DD> [d0=2025-01-01]
Plan: one item per branch x month (jobs dr_YYMM, br 01..04, fmt json) -> run_plan_win.py on the PC.
DATA.drev = {d0, asof, days, o:{org:{r:[[day, cashNoPh, cashPh, insNoPh, insPh, visCashAll, visInsAll, visCashNoPh, visInsNoPh]], a:[[day, spec, net, qty]]}}}
Only clinic cost centres listed in DATA.cc are kept (the tab further filters doctor clinics)."""
import sys, re, json, glob, os, datetime as dt, collections
html, rd, asof = sys.argv[1:4]; d0 = sys.argv[4] if len(sys.argv) > 4 else '2025-01-01'
S = open(html, encoding='utf8').read()
def get(nm):
    m = re.search(r'DATA\.' + nm + r'\s*=\s*', S); d, e = json.JSONDecoder().raw_decode(S[m.end():]); return d, m.start(), m.end() + e
cc, _, _ = get('cc'); ORGS = {r['org_no'] for r in cc['cost_centers']}
D0 = dt.date.fromisoformat(d0); days = (dt.date.fromisoformat(asof) - D0).days + 1
R = collections.defaultdict(lambda: [0]*9); A = collections.defaultdict(lambda: [0, 0]); n = 0
for f in sorted(glob.glob(os.path.join(rd, 'dr_*.json'))):
    x = json.load(open(f, encoding='utf8'))['result']; x = json.loads(x) if isinstance(x, str) else x
    for r in x:
        o = r['o']
        if o not in ORGS: continue
        di = (dt.date.fromisoformat(r['d']) - D0).days
        if di < 0 or di >= days: continue
        a, b = float(r['a'] or 0), float(r['b'] or 0); n += 1
        if r['k'] == 'L':
            g, p = r['g'], r['p']; row = R[(o, di)]
            base = 1 if p == 'C' else 3
            row[base + (1 if g == 'P' else 0)] += a
            if g in ('26', '28', '29', '44', '47'): A[(o, di, g)][0] += a; A[(o, di, g)][1] += b
        else:
            row = R[(o, di)]; c = r['p'] == 'C'
            row[5 if c else 6] += int(a); row[7 if c else 8] += int(b)
O = {}
for (o, di), v in sorted(R.items()):
    if any(abs(z) > 0.004 for z in v): O.setdefault(o, {'r': [], 'a': []})['r'].append([di] + [round(z, 2) if i < 4 else int(z) for i, z in enumerate(v[1:])])
for (o, di, g), (a, b) in sorted(A.items()):
    if abs(a) > 0.004 or b: O.setdefault(o, {'r': [], 'a': []})['a'].append([di, g, round(a, 2), round(b)])
DATA = {'d0': d0, 'asof': asof, 'days': days, 'o': O}
js = 'DATA.drev = ' + json.dumps(DATA, ensure_ascii=False, separators=(',', ':')) + ';'
m = re.search(r'DATA\.drev\s*=\s*', S)
if m:
    _, e = json.JSONDecoder().raw_decode(S[m.end():]); e += m.end(); e += 1 if S[e:e+1] == ';' else 0; S = S[:m.start()] + js + S[e:]
else:
    m = re.search(r'DATA\.docm\s*=\s*', S); _, e = json.JSONDecoder().raw_decode(S[m.end():]); e += m.end(); e += 1 if S[e:e+1] == ';' else 0
    S = S[:e] + '\n' + js + S[e:]
open(html, 'w', encoding='utf8').write(S)
tot = sum(r[1]+r[2]+r[3]+r[4] for v in O.values() for r in v['r'])
print('rows', n, 'orgs', len(O), 'day rows', sum(len(v['r']) for v in O.values()), 'anc rows', sum(len(v['a']) for v in O.values()), 'bytes', len(js), 'net all', round(tot))
