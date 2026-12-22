#!/usr/bin/env python3
"""Refresh DATA.rec (Receptionist day review) from Cure. Rebuilt 10 Dec 2026 (old SQL lost); verified on 29 Nov-1 Dec (inv exact; agg exact
except later edits; vch r7-r11 exact). Usage: python3 build_rec.py <Desk.html> <dir: q_agg q_inv q_vch q_shc .json> <from_day>
Rows for days >= from_day are replaced; shc upserted by shift. det/auth/lim/nm/pc are kept (det = invoice lines of a few sample days).
 agg/refg [br, day(shift start), user(shift USER_NAME), payment_code, n, amount]  <- RC_CASH_SHIFT_BY_PAYMENTS (+ / - amounts)
 inv      [br, day(invoice date), STAFF_ID, n(total>0), total, discount, 0...]   <- RC_PATIENT_INVOICES
 vch      [br, voucher date, CR voucher, shift, user, start, end, cash due (CR 1310000), SPAN (DR 1224*), transfers (DR other 122*),
           shortage (DR 1265*), excess (CR 4xxx), cash received (DR 121*), cash received (DR 121*), status, closed_by]
           <- GL lines of CR vouchers, shift id parsed from 'FOR_SHIFT n' in the narration
 shc      [br, shift, cash+, SPAN+, other, cash refunds, SPAN refunds, unpaid] <- RC_CASH_SHIFTS"""
import sys, re, json
html, D, d0 = sys.argv[1:4]
S = open(html, encoding='utf8').read()
m = re.search(r'DATA\.rec\s*=\s*', S); d, e = json.JSONDecoder().raw_decode(S[m.end():]); e += m.end()
BR = {'الرياض': '01', 'بريدة 1': '02', 'بريدة 2': '03', 'رفحاء': '04'}
L = lambda f: json.loads(json.load(open(f'{D}/{f}.json'))['result'])
I = lambda v: int(float(v)) if v not in (None, '') else 0
F = lambda v: round(float(v or 0), 2)
d['agg'] = [r for r in d['agg'] if r[1] < d0]; d['refg'] = [r for r in d['refg'] if r[1] < d0]
for x in L('q_agg'):
    if x['d'] < d0: continue
    row = [BR[x['_branch']], x['d'], I(x['u']), I(x['pc']), I(x['n']), abs(F(x['a']))]
    (d['agg'] if float(x['sg']) > 0 else d['refg']).append(row)
d['inv'] = [r for r in d['inv'] if r[1] < d0]
for x in L('q_inv'):
    if x['d'] >= d0: d['inv'].append([BR[x['_branch']], x['d'], I(x['u']), I(x['n']), F(x['t']), F(x['dsc']), 0, 0, 0, 0, 0, 0, 0])
d['vch'] = [r for r in d['vch'] if r[1] < d0]
for x in L('q_vch'):
    if x['d'] >= d0:
        d['vch'].append([BR[x['_branch']], x['d'], x['v'], I(x['sh']), I(x['u']), x.get('s0') or '', x.get('s1') or '', F(x['ex']), F(x['atm']), F(x['trf']),
                         F(x['sh_']), F(x['xs']), F(x['csh']), F(x['csh']), x['st'], str(x.get('cb') or '').replace('EXSYS', '')])
idx = {(r[0], r[1]): i for i, r in enumerate(d['shc'])}
for x in L('q_shc'):
    row = [BR[x['_branch']], I(x['s']), F(x['c1']), F(x['c2']), F(x['c3']), F(x['c4']), F(x['c5']), F(x['c6'])]
    k = (row[0], row[1])
    if k in idx: d['shc'][idx[k]] = row
    else: idx[k] = len(d['shc']); d['shc'].append(row)
for k in ('agg', 'refg', 'inv', 'vch'): d[k].sort(key=lambda r: (r[1], r[0], str(r[2])))
S = S[:m.end()] + json.dumps(d, ensure_ascii=False, separators=(',', ':')) + S[e:]
open(html, 'w', encoding='utf8').write(S)
print('rec days to', max(r[1] for r in d['inv']), '| vch to', max(r[1] for r in d['vch']), '| rows', {k: len(d[k]) for k in ('agg', 'refg', 'inv', 'vch', 'shc')})
