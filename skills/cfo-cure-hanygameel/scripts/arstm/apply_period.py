#!/usr/bin/env python3
"""Apply PERIOD payments and CLOSING entries to DATA.arstm + DATA.arrstl (Hany rule 2: a payment / rejection closure / rebate for a
PERIOD is spread over the REMAINING of the period's month lines, pro-rata to each month's remaining). Added 21 Dec 2026 so the
refresh handles «سداد تصفية ... عن الفترة من يناير 2026 الى سبتمبر 2026» and «اقفال مرفوضات» without a full rebuild.
Usage: python3 apply_period.py <Desk.html> <period.json> <asof>
period.json rows: {"sub","br" (Riyadh|BUR1|BUR2|Rafha or "*" = all branches of the customer), "dbbr" (database branch of the voucher,
                   for DATA.arrstl, which ties to the ledger by database), "from","to" ('YYYY-MM'; null = every open line),
                   "amt" (+ = reduces the balance), "col" ("pay" | "rej"), "v", "d", "note"}
- arstm: lines of the customer/branch with month in [from, to]; months <= the settlement date D are the branch opening line.
  Amount spread pro-rata to positive remaining (col 8); paid (col 6) for pay, other (col 7) for rej; the voucher is written in the
  line's note so every figure is provable (rule 5).
- arrstl: row (sub, dbbr): pay or rej += amt, now -= amt, pin/plater by the period end vs D; identity kept (asserted).
GATE afterwards: tie_ar.py (customer and customer x branch = ledger)."""
import sys, re, json
html, pf, asof = sys.argv[1:4]
S = open(html, encoding='utf8').read()
def get(nm):
    m = re.search(r'DATA\.' + nm + r'\s*=\s*', S); d, e = json.JSONDecoder().raw_decode(S[m.end():]); return d, m.end(), m.end() + e
d, k0, e0 = get('arstm')
ci = {c[0]: i for i, c in enumerate(d['cust'])}; bi = {b: i for i, b in enumerate(d['br'])}
P = json.load(open(pf, encoding='utf8'))
for x in P:
    c = ci[x['sub']]; D = d['cust'][c][5] or '0000-00-00'
    brs = range(len(d['br'])) if x['br'] == '*' else [bi[x['br']]]
    def inrange(l):
        if x['from'] is None: return True
        ym = l[2][:7]
        if l[2] == '2000-01-01': return x['from'] <= D[:7]
        return x['from'] <= ym <= x['to']
    L = [l for l in d['lines'] if l[0] == c and l[1] in brs and l[4] == 0 and inrange(l)]
    base = sum(max(l[8], 0) for l in L)
    if base <= 0: raise SystemExit(f"nothing open to spread {x['v']} {x['sub']} {x['br']} {x['from']}..{x['to']}")
    left = round(x['amt'], 2); pos = [l for l in L if l[8] > 0]
    for i, l in enumerate(pos):
        a = left if i == len(pos) - 1 else round(x['amt'] * l[8] / base, 2); left = round(left - a, 2)
        col = 6 if x['col'] == 'pay' else 7
        l[col] = round(l[col] + a, 2); l[8] = round(l[8] - a, 2)
        tag = f"{x['note']}: {x['v']} ({x['d']}) {a:,.2f}"
        l[9] = (l[9] + ' | ' if l[9] else '') + tag
    print('arstm', x['v'], x['sub'], x['br'], x['from'], x['to'], x['amt'], 'over', len(pos), 'lines; open before', round(base, 2))
d['asof'] = asof
S = S[:k0] + json.dumps(d, ensure_ascii=False, separators=(',', ':')) + S[e0:]
a, k1, e1 = get('arrstl'); C = {c: i for i, c in enumerate(a['cols'])}
def unl(r): return round(sum(r[C[k]] for k in ('bal', 'inv')) - sum(r[C[k]] for k in ('pay', 'rej', 'vol', 'ear', 'pen', 'oth', 'later', 'prov', 'glx', 'now')), 2)
for x in P:
    rr = [r for r in a['rows'] if r[C['code']] == x['sub'] and r[C['br']] == x['dbbr']]
    if len(rr) != 1: raise SystemExit(f"arrstl: no unique row {x['sub']} {x['dbbr']}")
    r = rr[0]; u0 = unl(r)
    r[C[x['col']]] = round(r[C[x['col']]] + x['amt'], 2); r[C['now']] = round(r[C['now']] - x['amt'], 2)
    if x['col'] == 'pay':
        r[C['plater' if (x['to'] or '9999-12') > (r[C['D']] or '0000-00')[:7] else 'pin']] += x['amt']
        r[C['lastpay']] = max(r[C['lastpay']] or '', x['d'])
    assert abs(unl(r) - u0) < 0.01, (x['sub'], x['dbbr'])
a['asof'] = asof
S = S[:k1] + json.dumps(a, ensure_ascii=False, separators=(',', ':')) + S[e1:]
b, k2, e2 = get('arr')
for y in b['export']:
    for r in a['rows']:
        if r[C['code']] == y['code'] and r[C['br']] == y['br']: y['bal'] = r[C['now']]; y['mv'] = r[C['lastpay']]
S = S[:k2] + json.dumps(b, ensure_ascii=False, separators=(',', ':')) + S[e2:]
open(html, 'w', encoding='utf8').write(S); print('period rows applied', len(P))
