#!/usr/bin/env python3
"""Roll DATA.sup (Supplier Dues) forward with a fresh pull of supplier ledger 2122001 by month.
Usage: python3 roll_sup.py <Desk.html> <pull.json> <asof> <from_ym>
pull.json = cure_run_query result (branch ALL) of:
  SELECT g.SUB_ACCOUNT_NO c, TO_CHAR(g.VM_DATE,'YYYY-MM') m, SUBSTR(g.VOUCHER_NO,1,2) p, CASE WHEN b.v IS NULL THEN 0 ELSE 1 END bk, SUM(CR) cr, SUM(DR) dr
  FROM GL_TRANSACTIONS_DETAILS g LEFT JOIN (vouchers having a 121*/122* line) b ... WHERE ACCOUNT_NO='2122001' AND STATUS<>'C' AND VM_DATE>=<from-2 months>
Month array = [invoices CR, returned transfers CR (BR/CR vouchers), payments DR (bank/cash vouchers), other DR].
The original builder split some bank-voucher debits line by line (e.g. a commission line as 'other'); so for each supplier-month
in [from_ym ..] the published split is KEPT when its net equals the new net, and REPLACED by the new values when the net changed
(new / changed postings). New months are appended to DATA.sup.months; DATA.sup.last stays the last CLOSED month."""
import sys, re, json, collections
html, pf, asof, fy = sys.argv[1:5]
S = open(html, encoding='utf8').read()
m = re.search(r'DATA\.sup\s*=\s*', S); d, e = json.JSONDecoder().raw_decode(S[m.end():]); e += m.end()
P = collections.defaultdict(lambda: [0.0, 0.0, 0.0, 0.0])
for x in json.loads(json.load(open(pf))['result']):
    a = P[(x['c'], x['m'])]; cr = float(x['cr']); dr = float(x['dr'])
    a[1 if x['p'] in ('BR', 'CR') else 0] += cr; a[2 if x['bk'] == '1.0' else 3] += dr
yms = sorted({ym for _, ym in P if ym >= fy})
for ym in yms:
    if ym not in d['months']: d['months'].append(ym)
net = lambda a: a[0] + a[1] - a[2] - a[3]
chg = []
for r in d['rows']:
    for ym in yms:
        old = r['m'].get(ym, [0, 0, 0, 0]); new = [round(v, 2) for v in P.get((r['c'], ym), [0, 0, 0, 0])]
        if abs(net(old) - net(new)) > 0.01:
            chg.append((r['c'], ym, round(net(new) - net(old), 2)))
            if any(new): r['m'][ym] = new
            else: r['m'].pop(ym, None)
d['asof'] = asof
S = S[:m.end()] + json.dumps(d, ensure_ascii=False, separators=(',', ':')) + S[e:]
open(html, 'w', encoding='utf8').write(S)
print('sup months', d['months'][-3:], 'last', d['last'], '| changed', len(chg)); [print('  ', c) for c in chg]
new_codes = sorted({c for c, _ in P} - {r['c'] for r in d['rows']}); print('codes not in the sheet (ignored):', new_codes)
