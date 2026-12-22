# -*- coding: utf-8 -*-
"""Refresh DATA.dxg (Doctor expenses without revenue): per 9-digit clinic cost centre and month [41* credit, 41* debit, 42* credit, 42* debit], pharmacy accounts 4100027/4200027 excluded.
Usage: python3 build_dxg.py <Desk html> <pull.json ...>  (rows {c, m YYMM, a, b, c2, d}); months from the earliest pulled month are replaced, earlier months kept. Writes drv/dxg.json and patches the Desk."""
import re, json, sys
p = sys.argv[1]; h = open(p, encoding='utf8').read()
mm = re.search(r"^DATA\.dxg\s*=\s*(.*);\s*$", h, re.M); D = json.loads(mm.group(1)); M = D['months']; mi = {m: i for i, m in enumerate(M)}
rows = []
for f in sys.argv[2:]: rows += json.load(open(f, encoding='utf8'))
mo = lambda ym: '20' + ym[:2] + '-' + ym[2:]
s0 = min(mi[mo(r['m'])] for r in rows); new = {}
for r in rows:
    i = mi.get(mo(r['m']))
    if i is None: continue
    a = new.setdefault(r['c'], [[0.0] * len(M) for _ in range(4)])
    for k, key in enumerate(('a', 'b', 'c2', 'd')): a[k][i] += float(r[key])
for cc, arr in D['rows'].items():
    n = new.get(cc)
    for k in range(4):
        for i in range(s0, len(M)): arr[k][i] = round(n[k][i]) if n else 0
tot = {}
for r in rows: tot[mo(r['m'])] = tot.get(mo(r['m']), 0) + float(r['c2'])
prev = None
for m_ in sorted(tot):
    if prev and tot[m_] < 0.25 * tot[prev]:
        for arr in D['rows'].values():
            for k in range(4):
                for i in range(mi[m_], len(M)): arr[k][i] = 0
        print('revenue not loaded from', m_, '(insurer revenue not posted yet)'); break
    prev = m_
print('dxg:', len(D['rows']), 'clinics; months >=', M[s0], 'replaced; skipped (not in list):', len(set(new) - set(D['rows'])))
h = h[:mm.start()] + 'DATA.dxg = ' + json.dumps(D, ensure_ascii=False, separators=(',', ':')) + ';' + h[mm.end():]
open(p, 'w', encoding='utf8').write(h)
