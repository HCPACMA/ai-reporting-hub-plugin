#!/usr/bin/env python3
"""One-off (10 Dec 2026): Bupa VAT credit note JV1-26/03218 (393,600, period 01-11-2025..31-12-2025, booked in Riyadh) was CANCELLED in Cure
(Hany had said it was made by mistake and would be deleted). Undo its pro-rata distribution in DATA.arstm and DATA.arrstl:
 - arstm: Nov/Dec 2025 Bupa lines in every branch get 'other' (col 7) back to the real 4% early-payment discount only, remaining recomputed;
   the overflow line (kind 3, 'إشعار دائن عن الفترة 01-11-2025 ...') is removed.
 - arrstl: Riyadh 100006 row inv += 393,600 and now += 393,600 (identity kept).
4% discounts from Cure: Riyadh JV1-26/00021 12,748.91 (Nov), JV1-26/00377 12,182.04 (Dec); BUR1 JV2-26/00001 4,550.06, JV2-26/00003 3,425.00;
BUR2 JV3-26/00001 4,671.31, JV3-26/00004 4,159.41; Rafha JV4-26/00001 4,754.94, JV4-26/00008 3,487.50.
Usage: python3 fix_bupa_cn_cancel.py <Desk.html>"""
import sys, re, json
html = sys.argv[1]; S = open(html, encoding='utf8').read()
def get(nm):
    m = re.search(r'DATA\.' + nm + r'\s*=\s*', S); d, e = json.JSONDecoder().raw_decode(S[m.end():]); return d, m.end(), m.end() + e
d, k, e = get('arstm')
ci = {c[0]: i for i, c in enumerate(d['cust'])}[ '100006' ]; bi = {b: i for i, b in enumerate(d['br'])}
DISC = {('Riyadh','2025-11'):12748.91, ('Riyadh','2025-12'):12182.04, ('BUR1','2025-11'):4550.06, ('BUR1','2025-12'):3425.00,
        ('BUR2','2025-11'):4671.31, ('BUR2','2025-12'):4159.41, ('Rafha','2025-11'):4754.94, ('Rafha','2025-12'):3487.50}
before = sum(l[8] for l in d['lines'] if l[0] == ci)
for (br, ym), disc in DISC.items():
    hit = [l for l in d['lines'] if l[0] == ci and l[1] == bi[br] and l[2] == ym + '-01' and l[4] == 0]
    assert len(hit) == 1, (br, ym)
    l = hit[0]; l[7] = disc; l[8] = round(l[5] - l[6] - l[7], 2)
d['lines'] = [l for l in d['lines'] if not (l[0] == ci and l[4] == 3 and l[2] == '2025-11-01' and l[3] == '2025-12-31')]
after = sum(l[8] for l in d['lines'] if l[0] == ci)
print('Bupa statement total', round(before, 2), '->', round(after, 2), 'delta', round(after - before, 2))
S = S[:k] + json.dumps(d, ensure_ascii=False, separators=(',', ':')) + S[e:]
a, k, e = get('arrstl'); C = {c: i for i, c in enumerate(a['cols'])}
r = [r for r in a['rows'] if r[C['code']] == '100006' and r[C['br']] == 'Riyadh'][0]
r[C['inv']] = round(r[C['inv']] + 393600, 2); r[C['now']] = round(r[C['now']] + 393600, 2)
S = S[:k] + json.dumps(a, ensure_ascii=False, separators=(',', ':')) + S[e:]
open(html, 'w', encoding='utf8').write(S)
