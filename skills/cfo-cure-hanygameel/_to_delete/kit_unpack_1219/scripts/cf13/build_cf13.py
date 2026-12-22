#!/usr/bin/env python3
"""Refresh DATA.cf13 (13-week cash flow) in place.  Usage:
   python3 build_cf13.py <Desk.html> <cash_pull.json> <wk_acct_pull.json> <asof YYYY-MM-DD> <loan_bal> <loan_last YYYY-MM-DD> [unalloc_open]
Basis (agreed with Hany 10 Dec 2026): opening cash = ledger balance of accounts 121*/122* summed over the 4 databases,
status<>'C', VM_DATE<=asof (legacy 1221* net to zero and drop out).
History: weeks >= first Monday of the weekly pull are re-derived from voucher counter-accounts (rules in cf_rules.cat);
older weeks stay as published.  AR block (insurer/corporate by customer) is carried unchanged unless replaced later.
cash_pull rows: [acct, branch(B1|B2|R|F), balance, last_date]; wk_acct_pull = cure_run_query json (wk,a,amt,_branch).
"""
import sys, json, re, collections
html, cashf, wkf, asof, lbal, llast = sys.argv[1:7]
unal = float(sys.argv[7]) if len(sys.argv) > 7 else None
S = open(html, encoding='utf8').read()
k = S.find('DATA.cf13 = ') + len('DATA.cf13 = ')
d, e = json.JSONDecoder().raw_decode(S[k:])
def cat(a):
    if a in ('1320000','1310000','1350000'): return 'r_pat'
    if a in ('1400000','124000401'): return 'r_inst'
    if a in ('1240007','1240005'): return 'r_ins'
    if a == '1240001': return 'r_corp'
    if a == '2121001': return 'd_pay'
    if a == '2123201': return 'd_gosi'
    if a == '21230072': return 'd_vat'
    if a == '2122001': return 'd_sup'
    if a == '2113002': return 'd_loan'
    if a.startswith('2126') or a == '12460001': return 'd_owner'
    if a.startswith('314'): return 'd_gov'
    if a == '3320004': return 'd_insfee'
    if a.startswith('11'): return 'd_capex'
    if a == '3230000': return 'd_rent'
    if a == '3200000': return 'd_board'
    if a == '2123003': return 'd_zak'
    if a.startswith('319'): return 'd_staff'
    if a[0] in '3' or a.startswith('12') or a[0] == '2': return 'd_opex'
    return 'r_oth'
# ---- cash
rows = json.load(open(cashf))
tot = collections.defaultdict(float); last = {}; box = collections.defaultdict(float)
BR = {'R':'01','B1':'02','B2':'03','F':'04'}
for a, b, bal, dt in rows:
    tot[a] += bal; last[a] = max(last.get(a, ''), dt)
    if a.startswith('1210'): box[BR[b]] += bal
accts = [[a, '', round(v, 2), last[a]] for a, v in sorted(tot.items()) if abs(v) > 0.5]
d['cash'] = {'total': round(sum(x[2] for x in accts), 2), 'accts': accts, 'boxes': {k: round(v, 2) for k, v in sorted(box.items())}}
# ---- weekly history
r = json.loads(json.load(open(wkf))['result'])
BRK = {'الرياض':'01','بريدة 1':'02','بريدة 2':'03','رفحاء':'04'}
W = collections.defaultdict(lambda: collections.defaultdict(float)); WB = collections.defaultdict(lambda: collections.defaultdict(float))
for x in r:
    c = cat(x['a']); W[x['wk']][c] += float(x['amt']); WB[(x['wk'], c)][BRK[x['_branch']]] += float(x['amt'])
weeks = d['weeks']
if weeks[-1] < max(W): weeks.append(max(W))      # a new Monday has started
first = min(W)
for w in weeks:
    if w < first: continue
    i = weeks.index(w)
    for key in set(list(d['hist'].keys()) + list(next(iter([k for k in W[w]]), []) and W[w].keys())):
        pass
keys = set(d['hist'].keys()) | {c for w in W for c in W[w]}
for key in keys:
    h = d['hist'].setdefault(key, {'ALL': [0] * len(weeks)})
    for b in list(h.keys()):
        while len(h[b]) < len(weeks): h[b].append(0)
    for w in weeks:
        if w < first: continue
        i = weeks.index(w)
        h['ALL'][i] = round(W[w].get(key, 0), 2)
        if key.startswith('r_') and key != 'r_rent':
            for b in ('01','02','03','04'):
                v = WB.get((w, key), {}).get(b, 0)
                if v or b in h: h.setdefault(b, [0] * len(weeks))[i] = round(v, 2)
d['asof'] = asof
d['loan']['bal'] = float(lbal); d['loan']['last'] = llast
if unal is not None: d['unalloc'] = unal
import os
for cid in [x for x in os.environ.get('CF13_DROP_LEASE', '').split(',') if x]:   # lease items now posted in the ledger. CHECK the period in the row text first: on 10 Dec D09 was wrongly dropped (the posted JV1-26/02853 was the PREVIOUS instalment 21/05-20/11/2026; the 21/11/2026 one is still unrecorded)
    d['lease'] = [l for l in d['lease'] if not (l[2] == cid and l[1] == 'out' and l[0] <= asof)]
new = json.dumps(d, ensure_ascii=False, separators=(',', ':'))
S = S[:k] + new + S[k + e:]
open(html, 'w', encoding='utf8').write(S)
print('cash total', d['cash']['total'], 'weeks', len(weeks), 'from', first, 'asof', asof)
