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
# 27 Dec 2026: the «Check» box of every statement (page + Excel) reads DATA.arstm.chk. It was never rolled, so after new claims it showed a false difference
# (Malath 78,478.80 = the November claims). chk = [settlement date, ledger on that date, paid after it, opening remaining, LEDGER TODAY (this pull), same]; [1] is kept from the full build.
op = collections.defaultdict(lambda: [0.0, 0.0])
for l in d['lines']:
    if l[2] == '2000-01-01': o = op[d['cust'][l[0]][0]]; o[0] += l[6] + l[7]; o[1] += l[8]
chk = d.setdefault('chk', {}); n = 0
for c in d['cust']:
    if c[0] not in s: continue
    k = chk.setdefault(c[0], [c[5], 0.0, 0.0, 0.0, 0.0, 0.0]); new = [k[0], k[1], round(op[c[0]][0], 2), round(op[c[0]][1], 2)] + [round(led.get(c[0], 0), 2)] * 2
    if k[0] != c[5]: print('CHECK settlement date moved, set chk[0:2] from the ledger on that date:', c[0], k[0], '->', c[5])
    n += k != new; chk[c[0]] = new
m = re.search(r'DATA\.arstm\s*=\s*', S); e = json.JSONDecoder().raw_decode(S[m.end():])[1]
S = S[:m.end()] + json.dumps(d, ensure_ascii=False, separators=(',', ':')) + S[m.end() + e:]; open(sys.argv[1], 'w', encoding='utf8').write(S)
print('statement check box: ledger balances updated for', n, 'customers')
