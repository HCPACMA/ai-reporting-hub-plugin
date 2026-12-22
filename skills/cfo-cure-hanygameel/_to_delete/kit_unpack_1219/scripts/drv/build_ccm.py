# -*- coding: utf-8 -*-
"""Rebuild DATA.ccm (clinic cost-centre monthly: [cash revenue 41* ex 4100027, credit revenue 42* ex 4200027, expenses 3*] per 9-digit cost centre).
Usage (run in drv/): python3 build_ccm.py <Desk html>   -> writes ccm.json
Input: ccm_pull_*.json in drv/ (latest) = rows {cc, ym, cash, cred, exp} pulled on branch ALL for months >= window start (SQL in sql/ccm_pull.sql).
Months before the window start are kept as published; months from the window start are REPLACED (cells with no ledger line become 0)."""
import re, json, sys, glob, os
html = open(sys.argv[1], encoding='utf8').read()
ccm = json.loads(re.search(r"^DATA\.ccm\s*=\s*(.*);\s*$", html, re.M).group(1))
pulls = sorted(glob.glob('ccm_pull_*.json')); assert pulls, 'ccm_pull_*.json missing in drv/'
rows = json.load(open(pulls[-1], encoding='utf8')); M = ccm['months']; mi = {m: i for i, m in enumerate(M)}
for r in rows:
    r['mo'] = r['ym'][:4] + '-' + r['ym'][4:]
start = min(r['mo'] for r in rows); s0 = mi[start]
new = {}
for r in rows:
    if r['mo'] not in mi: continue
    a = new.setdefault(r['cc'], [[0.0] * len(M) for _ in range(3)]); i = mi[r['mo']]
    a[0][i] += float(r['cash']); a[1][i] += float(r['cred']); a[2][i] += float(r['exp'])
out = {}
for cc, arr in ccm['rows'].items():
    n = new.get(cc)
    out[cc] = [list(a) for a in arr]
    for k in range(3):
        for i in range(s0, len(M)): out[cc][k][i] = round(n[k][i], 2) if n else 0
skipped = sorted(set(new) - set(out))   # cost centres not in the published list are not clinics (or are new clinics: add them to the list on purpose)
if skipped: print('not in published clinic list, skipped:', len(skipped), skipped[:10])
# revenue is 'loaded' for a month only once insurer (42*) revenue is posted company-wide: a month whose 42* credit is < 25% of the previous month is left without revenue (expenses stay), as in earlier builds
tot = {}
for r in rows:
    if r['mo'] in mi: tot[r['mo']] = tot.get(r['mo'], 0) + max(float(r['cred']), 0)
prev = None
for mo in sorted(tot):
    if prev and tot[mo] < 0.25 * tot[prev]:
        for cc in out:
            for i in range(mi[mo], len(M)): out[cc][0][i] = 0; out[cc][1][i] = 0
        print('revenue not loaded from', mo, '(insurer revenue not posted yet; expenses kept)'); break
    prev = mo
ccm['rows'] = out
json.dump(ccm, open('ccm.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print(f'ccm: {len(out)} cost centres, months >= {start} replaced; last month {M[-1]}')
