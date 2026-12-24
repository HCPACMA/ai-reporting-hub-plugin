#!/usr/bin/env python3
"""DATA.arprice — insurance price review (section ar-price): billed unit price vs the contract tariff, and services billed at zero.
Usage: python3 build_arprice.py <Desk.html> <results dir (apl_YYMM_BB, apt_BB, apk_BB, apn_BB)> <asof>
Categories: Z contract price is 0 | D 100% discount in the contract tariff | Y zero and no tariff | H above / L below the contract's current price |
B old price: billed before the current tariff price was first used, or no contract period covers the date (EXSYS overwrote it at renewal) | N no 2026 invoice at the current price yet | X priced but the service has no contract tariff.
Customers: kit/cache/customers.json (code -> [name, group no, group name]; refresh it from cure_customers when the builder reports a missing code)."""
import sys, re, json, glob, os, datetime as dt
html, res, asof = sys.argv[1:4]; K = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
def L(f):
    r = json.loads(json.load(open(f, encoding='utf8'))['result'])
    if len(r) == 20000: raise SystemExit(f'{f}: 20,000-row cap reached — split the month')
    return r
F = lambda x: 0.0 if x in (None, '') else float(x)
I = lambda x: str(int(float(x))) if x not in (None, '') else ''
S = open(html, encoding='utf8').read()
CU = json.load(open(K + '/cache/customers.json', encoding='utf8'))
m = re.search(r'DATA\.arstm\s*=\s*', S); A = {c[0]: c for c in json.JSONDecoder().raw_decode(S[m.end():])[0]['cust']}
B = ['01', '02', '03', '04']; D0 = dt.date(2026, 1, 1)
ok = {(b, r['tid'], r['pc']): r for b in B for r in L(f'{res}/apk_{b}.json')}
tar = {f"{i}|{I(r['tid'])}": (r['nm'] or '').strip() for i, b in enumerate(B) for r in L(f'{res}/apn_{b}.json')}
cus, ci, svc, si, lines, used, miss = [], {}, [], {}, [], set(), set()
def cust(a):
    if a not in ci:
        ci[a] = len(cus); x = A.get(a); c = CU.get(a)
        if not c and not x: miss.add(a)
        cus.append([a, x[1] if x else c[0] if c else a, x[2] if x else c[1] if c else '', x[3] if x else c[2] if c else 'Other'])
    return ci[a]
for f in sorted(glob.glob(f'{res}/apl_*_*.json')):
    b = f[-7:-5]; bi = B.index(b)
    for r in L(f):
        tp, q, pr = F(r['tp']), F(r['q']), r['pr']; net = None if pr is None else round(F(pr) - F(r['ds']), 4)
        if tp <= .004: c = 'Y' if net is None else 'D' if F(pr) > .004 and net <= .004 else 'Z' if net <= .004 else 'L'
        elif net is None: c = 'X'
        else:
            o = ok.get((b, r['tid'], r['pc'])); f1 = o and o['f']
            c = 'B' if (f1 and r['d'] < f1) or int(F(r['fb'])) else 'N' if not f1 else 'H' if tp > net else 'L'
        if r['pc'] not in si: si[r['pc']] = len(svc); svc.append([r['pc'], (r['nm'] or r['pc']).strip(), 1 if F(r['sp']) == 30 else 0])
        used.add(f"{bi}|{I(r['tid'])}")
        lines.append([bi, cust(r['acc']), (dt.date.fromisoformat(r['d']) - D0).days, r['inv'], si[r['pc']], round(q, 2), round(F(r['std']), 2), round(tp, 3), None if net is None else round(net, 3), c, I(r['tid']), I(r['ct'])])
lines.sort(key=lambda l: (-l[2], l[0], l[3]))
tot = [[bi, int(r['m'][5:]), cust(r['acc']), int(F(r['n'])), int(F(r['iv'])), round(F(r['a']), 2)] for bi, b in enumerate(B) for r in L(f'{res}/apt_{b}.json')]
last = max(r['l'] for b in B for r in L(f'{res}/apt_{b}.json'))
P = {'asof': asof, 'last': last, 'd0': '2026-01-01', 'cus': cus, 'svc': svc, 'tar': {k: v for k, v in tar.items() if k in used}, 'tot': tot, 'L': lines}
txt = 'DATA.arprice = ' + json.dumps(P, ensure_ascii=False, separators=(',', ':')) + ';'
if re.search(r'^DATA\.arprice = ', S, re.M): S = re.sub(r'^DATA\.arprice = .*$', lambda _: txt, S, count=1, flags=re.M)
else: S = re.sub(r'^DATA\.drev = ', lambda _: txt + '\nDATA.drev = ', S, count=1, flags=re.M)
open(html, 'w', encoding='utf8').write(S)
import collections
print('lines', len(lines), dict(collections.Counter(l[9] for l in lines)), '| reviewed', sum(t[3] for t in tot), '| services', len(svc), '| last invoice', last, '| bytes', len(txt))
if miss: print('CUSTOMER CODES MISSING in kit/cache/customers.json:', sorted(miss))
