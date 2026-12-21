#!/usr/bin/env python3
"""Bupa early-payment rule (Hany, 21 Dec 2026) — applies to Bupa only (100006, and 100007 when Bupa pays as TPA).
Bupa pays 75% of the claim AFTER a 4% early-payment (تعجيل سداد) discount on amount and VAT:
    expected = claim total (incl. VAT) x (1 - 4%) x 75%   (= claim x 72%)
If |paid - expected| is immaterial (<= 1% of expected and <= 1,000 SAR) the 'pct' finding is cleared and replaced by a note
showing the calculation; otherwise it stays with the 72% basis. Rows whose claim total was not read stay as they are.
Usage: python3 bupa_early_pay.py <Desk.html>   (run after the AR Audit deep rows are refreshed, every refresh)"""
import sys, re, json
html = sys.argv[1]; S = open(html, encoding='utf8').read()
m = re.search(r'DATA\.arx\s*=\s*', S); d, e = json.JSONDecoder().raw_decode(S[m.end():]); e += m.end()
BUPA = {'100006', '100007'}; n = 0
for x in d['rows']:
    if x['sub'] not in BUPA or not any(i['code'] == 'pct' for i in x['iss']): continue
    cl = next((k.get('cl') for k in x['docs'] if k['k'] == 'claim' and k.get('cl')), None)
    if not cl: continue
    exp = round(cl * 0.96 * 0.75, 2); diff = round(x['amt'] - exp, 2)
    calc = f"Bupa: claim {cl:,.2f} − 4% early-payment discount {cl*0.04:,.2f} = {cl*0.96:,.2f} × 75% = {exp:,.2f}; paid {x['amt']:,.2f}; difference {diff:,.2f}"
    if abs(diff) <= min(1000, exp * 0.01):
        x['iss'] = [i for i in x['iss'] if i['code'] != 'pct'] + [dict(code='note', sev=0, en=calc + ' — immaterial, accepted')]
    else:
        for i in x['iss']:
            if i['code'] == 'pct': i['en'] = calc + ' — material, review'
    x['sev'] = max([i['sev'] for i in x['iss']] + [0]); n += 1
    print(x['v'], x['sub'], exp, diff, 'sev', x['sev'])
S = S[:m.end()] + json.dumps(d, ensure_ascii=False, separators=(',', ':')) + S[e:]
open(html, 'w', encoding='utf8').write(S); print('bupa rows', n)
