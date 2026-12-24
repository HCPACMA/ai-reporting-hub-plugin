#!/usr/bin/env python3
"""Plan for «Insurance price review» (sec ar-price). Usage: python3 plan_arprice.py <out dir> <first month YYYY-MM> <asof YYYY-MM-DD>
First build: first month = 2026-01. Refresh: previous month (keep the older apl_* files in the results folder); apt/apk always cover the whole year."""
import sys, os, json
out, a, asof = sys.argv[1:4]; K = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
Q = lambda n: '\n'.join(l for l in open(f'{K}/sql/arprice_{n}.sql', encoding='utf8').read().split('\n') if not l.startswith('--'))
os.makedirs(out + '/sql', exist_ok=True); items = []
def add(job, br, nm, s):
    f = f'{job}_{br}.sql'; open(f'{out}/sql/{f}', 'w', encoding='utf8').write(s); items.append({'job': job, 'br': br, 'branch': nm, 'sql': f, 'fmt': 'json'})
for b, nm in {'01': 'Riyadh', '02': 'BUR1', '03': 'BUR2', '04': 'Rafha'}.items():
    y, m = map(int, a.split('-'))
    while f'{y}-{m:02d}' <= asof[:7]:
        y2, m2 = (y + 1, 1) if m == 12 else (y, m + 1)
        add(f'apl_{y % 100}{m:02d}', b, nm, Q('lines').replace('{D0}', f'{y}-{m:02d}-01').replace('{D1}', f'{y2}-{m2:02d}-01')); y, m = y2, m2
    for j, n in (('apt', 'tot'), ('apk', 'ok'), ('apn', 'tar')): add(j, b, nm, Q(n).replace('{D0}', '2026-01-01'))
json.dump({'items': items}, open(out + '/plan.json', 'w')); print(len(items), 'items')
