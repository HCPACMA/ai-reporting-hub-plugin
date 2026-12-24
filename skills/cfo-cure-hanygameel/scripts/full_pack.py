#!/usr/bin/env python3
"""One combined runner pack for a full refresh (21 Dec 2026): standard refresh.py plan + own-step SQL (p2 template) + dmv delta +
VAT sub-tabs (plan_vat.py) + doctor revenue (last 2 months). Usage: python3 full_pack.py <run id YYYYMMDD> <prev asof> <asof> <out dir>
Date shifts in the p2 template are relative to its own dates (template = kit/refresh/runs/p2_20261219): AR/ujv/vchmod 'created after' = prev asof,
cash/rec from 2 days before prev asof to asof+1, ar_tie/cf13 = asof."""
import json, os, shutil, sys, subprocess, datetime as dt
rid, prev, asof, out = sys.argv[1:5]
K = '/home/claude/work/kit'; R = K + '/refresh/runs'
D = lambda s: dt.date.fromisoformat(s); a = D(asof); p = D(prev)
shutil.rmtree(out, ignore_errors=True); os.makedirs(out + '/sql'); items = []
for it in json.load(open(f'{R}/{rid}/plan.json'))['items']:
    f = os.path.basename(it['sql']); shutil.copy(it['sql'], f'{out}/sql/{f}'); items.append(dict(it, sql=f))
rep = {'ar_cm': [('2026-12-12', str(p - dt.timedelta(days=5)))], 'ar_jv': [('2026-12-12', str(p - dt.timedelta(days=5)))], 'ar_tie': [('2026-12-19', asof)],
       'cash': [('2026-12-12', str(p - dt.timedelta(days=2))), ('2026-12-20', str(a + dt.timedelta(days=1)))], 'rec': [('2026-12-12', str(p - dt.timedelta(days=2))), ('2026-12-20', str(a + dt.timedelta(days=1)))],
       'cf13': [('2026-12-19', asof), ('2026-10-19', str(a - dt.timedelta(days=61)))], 'ujv': [('2026-12-14', prev)], 'vchmod': [('2026-12-14', prev)]}
for it in json.load(open(f'{R}/p2_20261219/plan.json'))['items']:
    s = open(f"{R}/p2_20261219/sql/{it['sql']}").read()
    for k, rs in rep.items():
        if it['job'].startswith(k):
            for x, y in rs: s = s.replace(f"DATE '{x}'", f"DATE '{y}'")
    f = 'p2_' + it['sql']; open(f'{out}/sql/{f}', 'w').write(s); items.append(dict(it, sql=f, job='p2_' + it['job']))
for it in json.load(open(f'{R}/dmv20261219/plan.json'))['items']:
    s = open(f"{R}/dmv20261219/sql/{it['sql']}").read().replace("DATE '2026-12-20'", f"DATE '{a + dt.timedelta(days=1)}'")
    open(f"{out}/sql/{it['sql']}", 'w').write(s); items.append(it)
vp = out + '_vat'; subprocess.run(['python3', K + '/scripts/vat/plan_vat.py', vp, asof], check=True)
for it in json.load(open(vp + '/plan.json'))['items']:
    shutil.copy(f"{vp}/sql/{it['sql']}", f"{out}/sql/v_{it['sql']}"); items.append(dict(it, sql='v_' + it['sql'], job='v_' + it['job']))
s0 = '\n'.join(l for l in open(K + '/sql/doc_rev_daily.sql').read().split('\n') if not l.startswith('--'))
m1 = a.replace(day=1); m0 = (m1 - dt.timedelta(days=1)).replace(day=1); m2 = (m1 + dt.timedelta(days=32)).replace(day=1)
for x, y in ((m0, m1), (m1, m2)):
    for b, nm in {'01': 'Riyadh', '02': 'BUR1', '03': 'BUR2', '04': 'Rafha'}.items():
        f = f'dr_{x:%y%m}_{b}.sql'; open(f'{out}/sql/{f}', 'w').write(s0.replace('{D0}', str(x)).replace('{D1}', str(y))); items.append({'job': f'dr_{x:%y%m}', 'br': b, 'branch': nm, 'sql': f, 'fmt': 'json'})
ap = out + '_ap'; subprocess.run(['python3', K + '/scripts/arprice/plan_arprice.py', ap, f'{m0:%Y-%m}', asof], check=True)
for it in json.load(open(ap + '/plan.json'))['items']: shutil.copy(f"{ap}/sql/{it['sql']}", f"{out}/sql/{it['sql']}"); items.append(it)
s1 = '\n'.join(l for l in open(K + '/sql/nphinv_lines.sql').read().split('\n') if not l.startswith('--')).replace('{D0}', str(m0))
open(f'{out}/sql/nphreg_01.sql', 'w').write(s1); items.append({'job': 'nphreg', 'br': '01', 'branch': 'Riyadh', 'sql': 'nphreg_01.sql', 'fmt': 'json'})
json.dump({'items': items}, open(out + '/plan.json', 'w')); print(len(items), 'items')
