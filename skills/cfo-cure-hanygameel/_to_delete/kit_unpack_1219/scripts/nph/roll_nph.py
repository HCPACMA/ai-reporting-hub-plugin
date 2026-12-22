#!/usr/bin/env python3
"""Roll DATA.nph (Payment Via NPHIES, Rafha) for new Rafha receipts on 1240007 when no new NPHIES notices arrived.
Usage: python3 roll_nph.py <Desk.html> <glnew.json> <asof>
glnew.json: [[voucher, date, sub, amt, status_word, desc, narration_month, matched_pk_or_null, user], ...]
 - a receipt matched to a pending notice (same amount/sub/month) flips that notice to bs 'booked' with gl [v, date, sub, 'single notice', 1]
 - others are added to DATA.nph.gl with st 'no_notice' (no NPHIES payment notice found for them).
Check first: SELECT PAYMENT_PK, PAYMENT_DATE, INSURER_ID, PAYMENT_AMOUNT FROM HS_NPHIES_PAYMENT_RECONCLATION WHERE PAYMENT_DATE >= <last range end> (Rafha);
if there are new notices, run the full build (build_nph.py with the packed pay.sql pulls)."""
import sys, re, json
html, f, asof = sys.argv[1:4]
S = open(html, encoding='utf8').read()
m = re.search(r'DATA\.nph\s*=\s*', S); d, e = json.JSONDecoder().raw_decode(S[m.end():]); e += m.end()
F = {k: i for i, k in enumerate(d['fields'])}; have = {g[0] for g in d['gl']}
for v, dt, sub, amt, st, desc, nm, pk, user in json.load(open(f)):
    if v in have: continue
    meta = None
    if pk:
        r = [r for r in d['rows'] if r[F['pk']] == pk][0]
        r[F['bs']] = 'booked'; r[F['gl']] = [v, dt, sub, 'single notice', 1]
        meta = {'pks': [pk], 'kind': 'single notice', 'ok': 1, 'ins': r[F['ins']], 'tot': amt, 'sm': [nm], 'mok': 1}; st = 'matched'
    d['gl'].append([v, dt, sub, amt, st, desc, nm, meta, user])
d['glN'] = len(d['gl']); d['asOf'] = asof
S = S[:m.end()] + json.dumps(d, ensure_ascii=False, separators=(',', ':')) + S[e:]
open(html, 'w', encoding='utf8').write(S); print('nph gl', d['glN'])
