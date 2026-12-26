#!/usr/bin/env python3
"""Monthly-revenue screens after the insurer revenue of a month is posted (26 Dec 2026): DATA.docm (act, exp, ph, emp, pay), DATA.dref, DATA.dxg, DATA.arhis.
Usage: python3 build_monthly.py <Desk.html> <results dir of plan_monthly> <drev results dir dr_YYMM_BR.json> <last closed YYYY-MM> <asof>
Gate: the month before the last must be reproduced (prints differences) - the published figures of Oct 2026 were reproduced exactly on the first run.
ccm / cc / dept come from refresh.py build (cc_mon)."""
import sys, re, json, collections, subprocess, os, tempfile
html, R, DR, last, asof = sys.argv[1:6]
S = open(html, encoding='utf8').read()
def get(n): return json.loads(re.search(r'^DATA\.' + n + r'\s*=\s*(.*);\s*$', S, re.M).group(1))
def put(n, d):
    global S
    m = re.search(r'^DATA\.' + n + r'\s*=\s*(.*);\s*$', S, re.M); S = S[:m.start(1)] + json.dumps(d, ensure_ascii=False, separators=(',', ':')) + S[m.end(1):]
BN = {'01': 'Riyadh', '02': 'BUR1', '03': 'BUR2', '04': 'Rafha'}
def L(j, d=R):
    o = []
    for x in BN:
        f = f'{d}/{j}_{x}.json'
        if os.path.exists(f):
            r = json.load(open(f))['result']; o += [dict(z, _db=x) for z in (json.loads(r) if isinstance(r, str) else r)]
    return o
F = lambda v: float(v or 0); rnd = lambda v: int(round(v)) if abs(v - round(v)) < .005 else round(v, 2)
prev = f'{int(last[:4]) - (last[5:] == "01")}-{(int(last[5:]) - 2) % 12 + 1:02d}'
d = get('docm'); M = d['months']
if last not in M:
    M.append(last)
    for blk in ('exp',):
        for v in d[blk].values(): [a.append(0) for a in v.values()]
    for v in d['act'].values(): [a.append(0) for a in v.values()]
    for v in d['ph'].values(): [a.append(0) for a in v.values()]
    for v in d['pay'].values(): v.append(0)
    for v in d['emp'].values(): [e[3].append(0) for e in v]
    for v in d['sal'].values(): v.append(v[-1])
n = len(M); ix = {m: i for i, m in enumerate(M)}; il, ip = ix[last], ix[prev]
# --- act
K = 'pat vis ac ae ap al ax ao qc qe qp ql qx qo'.split(); chg = 0; same = 0; new = set()
for r in L('mact'):
    if r['m'] > last: continue
    v = [rnd(F(r[k])) for k in K]
    if r['o'] not in d['act']:
        new.add(r['o']); continue
    a = d['act'][r['o']].setdefault(r['pt'], [0] * n); i = ix[r['m']]; o = a[i] or [0] * 14
    if r['m'] == prev:
        ok = all(abs(x - y) < 2 for x, y in zip(o, v)); same += ok; chg += not ok
        if not ok and chg <= 4: print('  act', r['o'], r['pt'], o, '->', v)
    a[i] = v if any(v) else 0
print('docm.act', prev, 'equal', same, 'changed', chg, '| centres not in the screen', len(new))
# --- exp / ph : whole year of <last>
E = collections.defaultdict(float)
for r in L('mexp'): E[(r['c'], r['a'], r['m'])] += F(r['v'])
y0 = ix.get(last[:4] + '-01', 0)
for c, v in d['exp'].items():
    for a in {k[1] for k in E if k[0] == c and k[1][0] == '3'} - set(v): v[a] = [0] * n
    for a in v:
        for i in range(y0, n): v[a][i] = int(round(E.get((c, a, M[i]), 0)))
for c, v in d['ph'].items():
    for i in range(y0, n):
        for q, ac in (('c', '4100027'), ('r', '4200027')):
            x = rnd(-E.get((c, ac, M[i]), 0))
            if q in v or x: v.setdefault(q, [0] * n)[i] = x
nm = {k[1] for k in E if k[1][0] == '3'} - set(d['names'])
if nm: print('accounts without a name:', nm)
# --- payroll
P = collections.defaultdict(dict)
for r in L('mpay'):
    if r['ss'] == 'PR': P[(r['c'], r['m'])][str(r['s'])] = (F(r['cr']), F(r['b']))
eq = ne = 0; unk = []
for c, l in d['emp'].items():
    known = {e[0]: e for e in l}
    for s in P.get((c, last), {}):
        if s not in known:
            t = next((e for x in d['emp'].values() for e in x if e[0] == s), None)
            if t is None: unk.append((c, s)); t = [s, s, '-', 0]
            known[s] = [s, t[1], t[2], [0] * n]; l.append(known[s])
    extra = 0; ukp = set()
    for m in (prev, last):
        q = P.get((c, m), {}); i = ix[m]
        for e in l: e[3][i] = rnd(q.get(e[0], (0, 0))[0])
        isD = lambda e: e[2] == 'D' or bool(re.fullmatch(r'3\d{3}|7080', e[0])); D = [e for e in l if isD(e) and e[0] in q]; uk = {e[0] for e in l if e[2] == '-' and not isD(e) and e[0] in q}
        w = [len(q), sum(1 for e in l if e[2] == 'N' and e[0] in q), len(D), rnd(sum(q[e[0]][1] for e in D))] if q else 0
        o = d['pay'].setdefault(c, [0] * n)
        if m == prev and o[i] and w: extra = o[i][1] - w[1]; ukp = uk; w[1] = o[i][1]      # staff whose type is not in RC_CLINICAL_STAFF ('-'): the published nurse count of the month before decides how many of them are nurses
        elif m == last and w:
            w[1] += extra if uk == ukp else min(max(extra, 0), len(uk))
            if uk != ukp: print('  staff of unknown type changed', c, sorted(uk - ukp), 'left', sorted(ukp - uk), '-> nurses', w[1])
        if m == prev:
            z = o[i] == w or (o[i] and w and all(abs(x - y) < 1 for x, y in zip(o[i], w))); eq += bool(z); ne += not z
            if not z: print('  pay', c, m, o[i], '->', w); continue
        o[i] = w
print('docm.pay', prev, 'equal', eq, 'different (published kept)', ne, '| staff without a name', unk)
put('docm', d)
# --- dref (ancillary referrals per doctor) from the doctor-revenue results
D = get('dref'); sm = collections.defaultdict(lambda: [0.0, 0.0])
for m in (prev, last):
    for r in L('dr_' + m[2:4] + m[5:], DR):
        if r['k'] == 'L' and r['g'] in ('26', '28', '29', '44', '47'): x = sm[(r['o'], r['g'], r['d'][:7])]; x[0] += F(r['a']); x[1] += F(r['b'])
i0 = ix[prev]; ln = max(len(a[0]) for v in D.values() for a in v.values()); eq = ne = 0
for (o, g, m), (a, q) in sm.items():
    if o not in D: continue
    A = D[o].setdefault(g, [[0] * ln, [0] * ln]); i = ix[m]
    for z in A: z.extend([0] * (n - len(z)))
    if m == prev: k = abs(A[0][i] - a) < 2; eq += k; ne += not k
    A[0][i] = round(a); A[1][i] = rnd(q)
put('dref', D); print('dref', prev, 'equal', eq, 'changed', ne)
# --- arhis (company share by original invoice date), whole year of <last>
A = get('arhis'); H = collections.defaultdict(dict); y = last[2:4] + '0101'; end = last[2:4] + last[5:] + '31'
for r in L('mhis'):
    if r['d'] <= end: H[BN[r['_db']] + '|' + str(r['s'])][r['d']] = (F(r['t']), F(r['v']))
g = lambda v: f'{v:.2f}'.rstrip('0').rstrip('.') or '0'
for k in set(A['d']) | set(H):
    old = [x for x in A['d'].get(k, '').split(',') if x and x[:6] < y]
    nw = [f'{t}:{g(v[0])}:{g(v[1])}' for t, v in sorted(H.get(k, {}).items()) if abs(v[0]) > .004]
    if old or nw: A['d'][k] = ','.join(old + nw)
import calendar
A['asof'] = asof; A['to'] = f'{calendar.monthrange(int(last[:4]), int(last[5:]))[1]}-{last[5:]}-{last[:4]}'; put('arhis', A)
t = collections.Counter()
for k, v in H.items():
    for x, z in v.items():
        if x[:4] == last[2:4] + last[5:]: t[k.split('|')[0]] += z[0]
print('arhis to', A['to'], len(A['d']), 'keys |', last, {k: round(v, 2) for k, v in t.items()})
open(html, 'w', encoding='utf8').write(S)
# --- dxg
f = tempfile.mktemp('.json'); json.dump([{k: r[k] for k in ('c', 'm', 'a', 'b', 'c2', 'd')} for r in L('mdxg')], open(f, 'w'))
print(subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'drv', 'build_dxg.py'), html, f], capture_output=True, text=True).stdout)
