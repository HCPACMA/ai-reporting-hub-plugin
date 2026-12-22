#!/usr/bin/env python3
"""Gate: DATA.arstm per customer and DATA.arrstl per customer x branch must equal the 1240007 ledger (status<>'C', TRUNC(VM_DATE)<=asof).
Usage: python3 tie_ar.py <Desk.html> <ledger.json>   ledger.json = saved cure_run_query result {s, b, _branch} (branch ALL, GROUP BY SUB_ACCOUNT_NO)."""
import sys, re, json, collections
S = open(sys.argv[1], encoding='utf8').read()
L = json.loads(json.load(open(sys.argv[2]))['result'])
BR = {'الرياض': 'Riyadh', 'بريدة 1': 'BUR1', 'بريدة 2': 'BUR2', 'رفحاء': 'Rafha'}
led = collections.defaultdict(float); ledb = {}
for x in L: led[x['s']] += float(x['b']); ledb[(x['s'], BR[x['_branch']])] = float(x['b'])
def get(nm):
    m = re.search(r'DATA\.' + nm + r'\s*=\s*', S); return json.JSONDecoder().raw_decode(S[m.end():])[0]
d = get('arstm'); s = collections.defaultdict(float)
for l in d['lines']: s[d['cust'][l[0]][0]] += l[8]
bad = [(c, round(s[c], 2), round(led.get(c, 0), 2)) for c in s if abs(s[c] - led.get(c, 0)) > 0.02]
a = get('arrstl'); C = {c: i for i, c in enumerate(a['cols'])}
bad2 = [(r[C['code']], r[C['br']], r[C['now']], ledb.get((r[C['code']], r[C['br']]))) for r in a['rows'] if abs(r[C['now']] - ledb.get((r[C['code']], r[C['br']]), 0)) > 0.02]
print('arstm customers', len(s), 'off:', bad); print('arrstl rows', len(a['rows']), 'off:', bad2)
print('not in arstm (ledger codes with balance):', sorted(c for c in led if c not in s and abs(led[c]) > 1))
