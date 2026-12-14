#!/usr/bin/env python3
"""Roll DATA.arrstl (Settlement balance) + DATA.arr.export forward for receipts posted after the last build.
Usage: python3 roll_arrstl.py <Desk.html> <receipts.json> <asof>
receipts.json rows: [sub_account, branch(Riyadh|BUR1|BUR2|Rafha), 'YYYY-MM' narration month, amount, 'YYYY-MM-DD' voucher date]
Per row: pay += amt; now -= amt; lastpay = max(lastpay, date); split: plater if month > settlement date D, pin if <= D.
Identity unl = bal+inv-pay-rej-vol-ear-pen-oth-later-prov-glx-now stays unchanged (asserted).
Only valid when no new settlement letters (check the two settlement folders for files newer than the last asof) and no
new closing/credit-note JVs on 1240007; otherwise re-run the full settlement queries."""
import sys, re, json
html, rf, asof = sys.argv[1:4]
S = open(html, encoding='utf8').read()
def get(nm):
    m = re.search(r'DATA\.' + nm + r'\s*=\s*', S); d, e = json.JSONDecoder().raw_decode(S[m.end():]); return d, m.end(), m.end() + e
a, k1, e1 = get('arrstl'); C = {c: i for i, c in enumerate(a['cols'])}
def unl(r): return round(sum(r[C[x]] for x in ('bal','inv')) - sum(r[C[x]] for x in ('pay','rej','vol','ear','pen','oth','later','prov','glx','now')), 2)
for row in json.load(open(rf)):
    sub, br, ym, amt, dt = row[:5]
    rr = [r for r in a['rows'] if r[C['code']] == sub and r[C['br']] == br]
    if len(rr) != 1: raise SystemExit(f'no unique row {sub} {br}')
    r = rr[0]; u0 = unl(r)
    r[C['pay']] = round(r[C['pay']] + amt, 2); r[C['now']] = round(r[C['now']] - amt, 2)
    col = 'plater' if ym > (r[C['D']] or '0000-00')[:7] else 'pin'     # no settlement date -> every month is after it (14 Dec 2026)
    r[C[col]] = round(r[C[col]] + amt, 2)
    r[C['lastpay']] = max(r[C['lastpay']] or '', dt)
    assert abs(unl(r) - u0) < 0.01, (sub, br)
a['asof'] = asof
S = S[:k1] + json.dumps(a, ensure_ascii=False, separators=(',', ':')) + S[e1:]
b, k2, e2 = get('arr')
for x in b['export']:
    for r in a['rows']:
        if r[C['code']] == x['code'] and r[C['br']] == x['br']: x['bal'] = r[C['now']]; x['mv'] = r[C['lastpay']]
b['asof'] = asof
S = S[:k2] + json.dumps(b, ensure_ascii=False, separators=(',', ':')) + S[e2:]
open(html, 'w', encoding='utf8').write(S); print('arrstl/arr rolled to', asof)
