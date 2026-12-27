#!/usr/bin/env python3
"""Plan: credit notes to insurers, VAT not reclaimed (no TAX flag) by patient nationality. Usage: plan_cn.py <out dir> [first year] [last year]"""
import sys, os, json
out = sys.argv[1]; y0, y1 = int((sys.argv[2:3] or ['2022'])[0]), int((sys.argv[3:4] or ['2026'])[0])
K = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'sql', 'cn'); os.makedirs(out + '/sql', exist_ok=True); it = []
def sql(n): return '\n'.join(l for l in open(f'{K}/{n}.sql', encoding='utf8').read().split('\n') if not l.startswith('--'))
def add(j, b, B, s): open(f'{out}/sql/{j}_{b}.sql', 'w', encoding='utf8').write(s); it.append({'job': j, 'br': b, 'branch': B, 'sql': f'{j}_{b}.sql', 'fmt': 'json'})
P = {'01': 'EXSYS', '02': 'FY2', '03': 'FY3', '04': 'FY4'}
for b, B in {'01': 'Riyadh', '02': 'BUR1', '03': 'BUR2', '04': 'Rafha'}.items():
    for j in ('cnhdr', 'cnsa', 'cnsp'): add(j, b, B, sql(j))
    for y in range(y0, y1 + 1): add(f'cnnat{y}', b, B, sql('cnnat').replace('{D0}', f'{y}-01-01').replace('{D1}', f'{y + 1}-01-01'))
json.dump({'items': it}, open(out + '/plan.json', 'w')); print(len(it))
