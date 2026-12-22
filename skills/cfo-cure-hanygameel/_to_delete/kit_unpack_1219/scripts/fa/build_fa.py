# -*- coding: utf-8 -*-
"""Refresh DATA.fa (Fixed Assets cost-centre review, Cure Riyadh only).
Pull (branch Riyadh, paged 1000 rows with ROW_NUMBER): sql/fa_pull.sql -> fa_pull.json {"assets":[{a,n,g,d,c,ac,dv,o}], "dist":[{a,o,t,s}]}
Usage: python3 build_fa.py <Desk html> <fa_pull.json> <last_period> <last_month YYYY-MM> <asof>
Depreciation period = last_period (period 91 = Jan 2026, +1 per month). Cost-centre names (orgs) and sub-group names (sg) are kept; new cost centres in the distribution are reported."""
import re, json, sys
p, pj, lp, lm, asof = sys.argv[1:6]
h = open(p, encoding='utf8').read(); m = re.search(r"^DATA\.fa\s*=\s*(.*);\s*$", h, re.M); F = json.loads(m.group(1))
P = json.load(open(pj, encoding='utf8')); dist = {}
for x in P['dist']: dist.setdefault(x['a'], []).append([x['o'], int(float(x['t'])), round(float(x['s']), 2)])
assets = [[x['a'], (x['n'] or '').strip(), int(float(x['g'])), x['d'], round(float(x['c']), 2), round(float(x['ac'] or 0), 2), round(float(x['dv'] or 0), 2), x['o'], dist.get(x['a'], [])] for x in P['assets']]
y, mo = map(int, lm.split('-')); ny, nm = (y + (mo == 12), mo % 12 + 1)
F.update(assets=assets, asof=asof, last_period=int(lp), last_month=lm, next_month=f'{ny}-{nm:02d}')
new = {o for a in assets for o, *_ in a[8]} - set(F['orgs']); print('cost centres without a name:', sorted(new))
h = h[:m.start()] + 'DATA.fa = ' + json.dumps(F, ensure_ascii=False, separators=(',', ':')) + ';' + h[m.end():]
open(p, 'w', encoding='utf8').write(h); print('fa:', len(assets), 'assets, cost', round(sum(a[4] for a in assets)), 'period', lp, lm)
