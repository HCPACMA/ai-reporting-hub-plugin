#!/usr/bin/env python3
"""Roll DATA.arstm (AR Accounts Statement) forward to a new as-of when only a few receipts were posted since the last full build.
Usage: python3 roll_arstm.py <Desk.html> <receipts.json> <asof>
receipts.json = [[sub_account, branch(Riyadh|BUR1|BUR2|Rafha), 'YYYY-MM' (month named in the narration), amount, (date, voucher)], ...]
Months <= the customer's settlement date go to that branch's opening line (2000-01-01). Negative = deduction (خصم من مطالبة).
Find the missing vouchers with CM_VOUCHER_MASTER.CREATION_DATE >= last asof (DBMS_XMLGEN, 1240007 lines) - VM_DATE alone misses back-dated receipts.
Each receipt is added to 'paid' (col 6) of that customer/branch/month line and subtracted from 'remaining' (col 8) - rule: allocate strictly to the narration month.
GATE: after applying, every customer's sum of col 8 must equal the ledger balance (check with the 1240007 sub-account query); any month line missing aborts.
This is NOT a rebuild: if new claims/credit notes/closing JVs/settlements posted, do a full rebuild (rules: project doc claude/ar-statement-settlement-rules-nov2026.md)."""
import sys, re, json
html, rf, asof = sys.argv[1:4]
S = open(html, encoding='utf8').read()
m = re.search(r'DATA\.arstm\s*=\s*', S); k = m.end()
d, e = json.JSONDecoder().raw_decode(S[k:])
ci = {c[0]: i for i, c in enumerate(d['cust'])}; bi = {b: i for i, b in enumerate(d['br'])}
miss = []
for row in json.load(open(rf)):
    sub, br, ym, amt = row[:4]
    D = d['cust'][ci[sub]][5]                       # settlement date: months <= D sit in the branch opening line
    key = '2000-01-01' if (ym + '-01') <= D else ym + '-01'
    hit = [l for l in d['lines'] if l[0] == ci[sub] and l[1] == bi[br] and l[2] == key and l[4] == 0]
    if len(hit) != 1: miss.append((sub, br, ym, amt, len(hit))); continue
    l = hit[0]; l[6] = round(l[6] + amt, 2); l[8] = round(l[8] - amt, 2)
if miss: raise SystemExit('no unique line for: ' + repr(miss))
d['asof'] = asof
S = S[:k] + json.dumps(d, ensure_ascii=False, separators=(',', ':')) + S[k + e:]
open(html, 'w', encoding='utf8').write(S); print('arstm rolled to', asof)
