#!/usr/bin/env python3
"""Plan for the VAT Audit sub-tabs (Summary invoices, Differences, ZATCA Status, Double Reporting) + return composition.
Usage: python3 plan_vat.py <out plan dir> <asof YYYY-MM-DD> [d0=2026-09-01]   -> run with CFO-Cure-Kit/scripts/run_plan_win.py, then build_vat_screens.py."""
import sys, os, json, datetime as dt
out, asof = sys.argv[1:3]; d0 = sys.argv[3] if len(sys.argv) > 3 else '2026-09-01'
K = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'sql', 'vat')
os.makedirs(os.path.join(out, 'sql'), exist_ok=True)
BR = {'01': 'Riyadh', '02': 'BUR1', '03': 'BUR2', '04': 'Rafha'}
def sql(n, **kw):
    s = '\n'.join(l for l in open(os.path.join(K, n + '.sql'), encoding='utf8').read().split('\n') if not l.strip().startswith('--'))
    for k, v in kw.items(): s = s.replace('{' + k + '}', v)
    return s
items = []
def add(job, br, s):
    f = f'{job}_{br}.sql'; open(os.path.join(out, 'sql', f), 'w', encoding='utf8').write(s)
    items.append({'job': job, 'br': br, 'branch': BR[br], 'sql': f, 'fmt': 'json'})
end = dt.date.fromisoformat(asof) + dt.timedelta(days=1); a = dt.date.fromisoformat(d0)
for br in BR:
    for n in ('zsum', 'zsumd', 'zagg', 'zprob', 'zunsent', 'mvacc', 'zfagg', 'zcov', 'zsys', 'zrft'): add(n, br, sql(n, D0=d0))
    add('zopen', br, sql('zopen', D0=asof[:4] + '-01-01' if asof[5:7] > '03' else str(int(asof[:4]) - 1) + '-10-01'))
    add('zcnl', br, sql('zcnl', D0=d0))
    x = a; k = 0                                   # invoice list of the double-reported ones, 10-day windows (runner cap 20,000 rows)
    while x < end: y = min(x + dt.timedelta(days=10), end); add(f'zunc{k:02d}', br, sql('zunc', D0=str(x), D1=str(y))); x = y; k += 1
    add('zfeed', br, sql('zfeed', D0=d0, D1=str(end)))
json.dump({'items': items}, open(os.path.join(out, 'plan.json'), 'w'))
print(len(items), 'items')
