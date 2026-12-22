#!/usr/bin/env python3
"""Refresh DATA.cash (Cash & Bank Audit) from Cure. Rebuilt 10 Dec 2026 (old SQL was lost); definitions verified on 1–28 Nov 2026.
Usage: python3 build_cash.py <Desk.html> <dir with q_shift.json q_inv.json q_gl.json q_dep.json q_ref.json> <from_day> <asof>
Days >= from_day are replaced/appended; older days are kept. SQL: kit/sql/cash_pull.sql (branch ALL, unprefixed).
Per branch x day (day = date of SHIFT_START; a GL voucher belongs to the day of its earliest shift):
 ns shifts, nc status C, nrec CLOSED_BY set, ngl GL_VOUCHER_NO set, nogl cash-in>0 without voucher, noend no SHIFT_END,
 sci/sco/anet/scr = CASH_SHIFT_CONTROL system cash in/out, actual net cash, system credit in;
 ni/cash/atm/oth/rcash/ratm/nref/unp = RC_CASH_SHIFTS (positive cash/atm = receipts, negative = refunds);
 gcash = net 121*, gnet = net 1224* (SPAN), gtrf = net other 122*, gshort = DR 1265* (staff shortage), goth = other credits (cash excess);
 dep = CP vouchers crediting 121* with a 122* debit (cash deposits).  ref = RC_PATIENT_REFUND_INVOICES rows.
 Known drift vs the lost builder: nref was counted slightly differently (kept for old days); gcash is NET of 121* credits."""
import sys, re, json, collections, datetime as dt
html, D, d0, asof = sys.argv[1:5]
S = open(html, encoding='utf8').read()
m = re.search(r'DATA\.cash\s*=\s*', S); d, e = json.JSONDecoder().raw_decode(S[m.end():]); e += m.end()
BR = {'الرياض': '01', 'بريدة 1': '02', 'بريدة 2': '03', 'رفحاء': '04'}
L = lambda f: json.loads(json.load(open(f'{D}/{f}'))['result'])
N = collections.defaultdict(dict)
for f in ('q_shift.json', 'q_inv.json', 'q_gl.json'):
    for x in L(f):
        for k, v in x.items():
            if k not in ('d', 'pad', '_branch', 'nr'): N[(BR[x['_branch']], x['d'])][k] = float(v or 0)
dep = json.load(open(f'{D}/q_dep.json'))
if isinstance(dep, dict): dep = [[BR[x['_branch']], x['d'], x['v'], round(float(x['a']), 2), (x['ds'] or '').strip(), x['st']] for x in json.loads(dep['result'])]   # raw query result accepted (14 Dec 2026)
have = {x[2] for x in d['dep']}
d['dep'] += [x for x in dep if x[2] not in have]; d['dep'].sort(key=lambda x: (x[1], x[0], x[2]))
DEP = collections.defaultdict(float)
for x in d['dep']: DEP[(x[0], x[1])] += x[3]
day = dt.date.fromisoformat(d0); end = dt.date.fromisoformat(asof)
while day <= end:
    s = str(day)
    if s not in d['days']:
        d['days'].append(s)
        for o in d['br'].values():
            for k in o: o[k].append(0)
    i = d['days'].index(s)
    for b, o in d['br'].items():
        n = N.get((b, s), {})
        for k in o:
            if k == 'dep': o[k][i] = DEP.get((b, s), 0)
            else: o[k][i] = round(n.get(k, 0), 2)
        o['nv'][i] = n.get('nv', 0)
    day += dt.timedelta(days=1)
rh = {r[1] for r in d['ref']}; add = 0
for x in L('q_ref.json'):
    if x['n'] in rh: continue
    rr = x.get('rr') or 0
    try: rr = int(float(rr))
    except: rr = 0
    d['ref'].append([BR[x['_branch']], x['n'], x['d'], x['i'], float(x['t'] or 0), float(x['ds'] or 0), x['u'], int(float(x['s'] or 0)), int(float(x['g'])), (x['rs'] or '').strip(), rr]); add += 1
S = S[:m.end()] + json.dumps(d, ensure_ascii=False, separators=(',', ':')) + S[e:]
pv = (end - dt.timedelta(days=2)).isoformat()
S = re.sub(r"const today = '\d{4}-\d\d-\d\d', PROV = '\d{4}-\d\d-\d\d';", f"const today = '{asof}', PROV = '{pv}';", S, count=1)
open(html, 'w', encoding='utf8').write(S)
print('cash days', d['days'][0], '->', d['days'][-1], '| dep', len(d['dep']), '| ref +', add, len(d['ref']))
