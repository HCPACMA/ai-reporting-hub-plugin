#!/usr/bin/env python3
"""Load supplier ledger LINES (account 2122001, ALL branches, STATUS<>'C') into DATA.sup.lp for the Supplier Dues screen.
Rule (Hany, 16 Dec 2026): an invoice booked AFTER the cut-off that already got its own payment (same amount, paid on/after
the invoice date, e.g. accrual + payment in the same JV) is not old balance -> that payment does NOT reduce the due.
Usage: python3 load_lp.py <Desk.html> <lines.json> <from_date YYYY-MM-DD>
lines.json = cure_run_query (branch ALL, json) of kit/sql/supplier_ledger_lines.sql -> rows {"r": "sub|date|voucher|inv|rt|pay|oth"}
   (the raw tool result {"result": "..."} or the already-decoded list are both accepted).
DATA.sup.lp = {code: [[date, voucher, inv, pay], ...]} keeping only lines with inv>0 or pay>0."""
import sys, re, json, collections
html, lf, d0 = sys.argv[1:4]
raw = json.load(open(lf, encoding='utf8'))
rows = json.loads(raw['result']) if isinstance(raw, dict) else raw
LP = collections.defaultdict(list)
for x in rows:
    c, d, v, inv, rt, pay, oth = x['r'].split('|')
    inv, pay = round(float(inv), 2), round(float(pay), 2)
    if d >= d0 and (inv > 0 or pay > 0):
        LP[c].append([d, v, inv, pay])
for c in LP: LP[c].sort()
S = open(html, encoding='utf8').read()
m = re.search(r'DATA\.sup\s*=\s*', S); d, e = json.JSONDecoder().raw_decode(S[m.end():]); e += m.end()
d['lp'] = dict(LP); d['lpFrom'] = d0
S = S[:m.end()] + json.dumps(d, ensure_ascii=False, separators=(',', ':')) + S[e:]
open(html, 'w', encoding='utf8').write(S)
print('sup.lp suppliers', len(LP), 'lines', sum(len(v) for v in LP.values()), 'from', d0)
