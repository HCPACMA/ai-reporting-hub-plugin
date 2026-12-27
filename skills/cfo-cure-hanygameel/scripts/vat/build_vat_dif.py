#!/usr/bin/env python3
"""Differences tab (27 Dec 2026): add to every DATA.vatr.dif row the statement's own «System» amounts and the returns that explain the timing.
Usage: python3 build_vat_dif.py <Desk.html> <results dir>  (after build_vat_screens.py; jobs zsys + zrft of plan_vat.py)
dif[14:23] = [sys zero-rated, sys taxable, sys VAT, later returns (0 %, 15 %, VAT), returns of earlier months' invoices made in this month (0 %, 15 %, VAT)]
Why: the summary covers the INVOICES of the month net of all their returns; the invoice-level sales (MV / ledger) take a return in the month it is MADE. Bupa Nov 2026 Riyadh: 791.09 shown, 763.96 of it was timing, real difference 27.13.
Gate: sys = book + later - earlier within 1 SAR per row, else the row is printed."""
import sys, re, json, collections
html, R = sys.argv[1:3]; F = lambda v: float(v or 0)
def load(j, b): x = json.load(open(f'{R}/{j}_{b}.json'))['result']; return json.loads(x) if isinstance(x, str) else x
S = open(html, encoding='utf8').read(); m = re.search(r'^DATA\.vatr\s*=\s*(.*);\s*$', S, re.M); V = json.loads(m.group(1))
SY, LAT, OLD = {}, collections.defaultdict(lambda: [0.0] * 3), collections.defaultdict(lambda: [0.0] * 3)
for b in ('01', '02', '03', '04'):
    for r in load('zsys', b): SY[(b, r['code'])] = [F(r['s0']), F(r['s15']), F(r['sv'])]
    for r in load('zrft', b):
        if r['k'] in ('R2', 'R3'):
            for q, k in ((LAT[(b, r['s'], r['om'])], 'l'), (OLD[(b, r['s'], r['dm'])], 'o')):
                for i, c in enumerate(('e0', 'e15', 'v')): q[i] += F(r[c])
T = collections.defaultdict(lambda: [0.0] * 4); miss = []
for d in V['dif']:
    del d[14:]
    s = SY.get((d[0], d[3])); k = (d[0], d[1], d[13])
    if not s: miss.append(d[3]); s = [round(d[4] - d[5] - d[6] - d[7] / .15, 2), round(d[7] / .15, 2), d[7]]
    d += [round(x, 2) for x in s + LAT[k] + OLD[k]]
    net = d[4] - d[5] - d[6]; book = d[11] - d[12]; oth = s[0] + s[1] - (book + sum(LAT[k][:2]) - sum(OLD[k][:2]))
    if abs(oth) > 1: print('  not explained', d[0], d[13], d[1], d[2], d[3], round(oth, 2))
    t = T[d[13]]; t[0] += net - book; t[1] += net - s[0] - s[1]; t[2] += d[7] - s[2]; t[3] += oth
if miss: print('no System amounts for', miss)
S = S[:m.start(1)] + json.dumps(V, ensure_ascii=False, separators=(',', ':')) + S[m.end(1):]; open(html, 'w', encoding='utf8').write(S)
print({k: dict(zip(('old diff', 'real diff', 'VAT', 'not explained'), [round(x, 2) for x in v])) for k, v in T.items()})
