#!/usr/bin/env python3
"""Runner pack of the monthly-revenue screens (26 Dec 2026): docm (act, exp), dxg, arhis (kit/sql/{docm_act,docm_exp,docm_pay,dxg_pull,arhis_daily}.sql); dref comes from the doctor-revenue results.
Usage: python3 plan_monthly.py <out dir> <first month YYYY-MM> <month after the last YYYY-MM> ; one month before the wanted one is pulled too, to prove the SQL reproduces the published month.
Then run_plan_win.py on the PC and scripts/build_monthly.py <Desk> <results> <last closed YYYY-MM>."""
import os, sys, json
out, d0, d1 = sys.argv[1:4]; K = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.makedirs(out + '/sql', exist_ok=True); items = []
BR = {'01': 'Riyadh', '02': 'BUR1', '03': 'BUR2', '04': 'Rafha'}
SQL = {'mact': ('docm_act', d0), 'mexp': ('docm_exp', d0[:4] + '-01'), 'mdxg': ('dxg_pull', d0[:4] + '-01'), 'mhis': ('arhis_daily', d0[:4] + '-01'), 'mpay': ('docm_pay', d0)}
for j, (f, s) in SQL.items():
    if not os.path.exists(f'{K}/sql/{f}.sql'): continue
    q = '\n'.join(l for l in open(f'{K}/sql/{f}.sql').read().split('\n') if not l.startswith('--')).replace('{D0}', s + '-01').replace('{D1}', d1 + '-01')
    for b, nm in (BR.items() if j != 'mpay' else [('01', 'Riyadh')]): open(f'{out}/sql/{j}_{b}.sql', 'w').write(q); items.append({'job': j, 'br': b, 'branch': nm, 'sql': f'{j}_{b}.sql', 'fmt': 'json'})
json.dump({'items': items}, open(out + '/plan.json', 'w')); print(len(items), 'items')
