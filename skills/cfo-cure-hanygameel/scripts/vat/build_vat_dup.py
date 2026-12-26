#!/usr/bin/env python3
"""Double Reporting tab, invoice level (26 Dec 2026). Usage: python3 build_vat_dup.py <Desk.html> <results dir>  (after build_vat_screens.py; jobs zuncNN + zcnl of plan_vat.py)
DATA.vatr.dup.un   = [br, ym, buyer VAT, class O/R, n, n15, n0, t15, t0, vat] detailed 388 accepted with no credit note (still reported twice)
DATA.vatr.dup.unf  = the invoices themselves (gzip+base64, same line format as 'feed')
DATA.vatr.dup.cnl  = settlement / discount credit notes 381 (SOURCE_TRX_TYPE CN): not double reporting
Gate: for the insurers with a summary of the month the counts must equal the coverage table (dup.cn.rows: accepted - credited)."""
import sys, re, json, glob, gzip, base64, collections, os
html, R = sys.argv[1:3]; BR = ['01', '02', '03', '04']; F = lambda v: float(v or 0); s_ = lambda v: '' if v is None else str(v)
def load(f):
    x = json.load(open(f))['result']; return json.loads(x) if isinstance(x, str) else x
S = open(html, encoding='utf8').read(); m = re.search(r'^DATA\.vatr\s*=\s*(.*);\s*$', S, re.M); V = json.loads(m.group(1)); D = V['dup']
SM = {(r[0], r[1], r[2]) for r in D['sum'] if not r[13]}; A = collections.defaultdict(lambda: [0, 0, 0, 0.0, 0.0, 0.0]); G = collections.defaultdict(dict); chk = collections.Counter()
for br in BR:
    fs = sorted(glob.glob(f'{R}/zunc[0-9][0-9]_{br}.json'))
    if not fs: sys.exit('zunc results missing for ' + br)
    for f in fs:
        L = load(f)
        if len(L) >= 20000: sys.exit('row cap reached: ' + f)
        for r in L:
            ym, v, c = r['d'][:6], s_(r['v']), 'R' if int(F(r['tr'])) > 1 else 'O'
            if (br, ym, v) not in SM: continue            # insurer not billed by a summary of that month: detailed only, not double
            if s_(r['sn']) in G[(br, v)]: continue
            a = A[(br, ym, v, c)]; t15, t0, vt = F(r['t15']), F(r['t0']), F(r['vt'])
            a[0] += 1; a[1] += t15 != 0; a[2] += t0 != 0; a[3] += t15; a[4] += t0; a[5] += vt; chk[(br, ym)] += 1; G[(br, v)][s_(r['sn'])] = r
for r in D['cn']['rows']:
    if r[2] - r[5] != chk[(r[0], r[1])]: print('GATE DIFF', r[0], r[1], 'coverage', r[2] - r[5], 'list', chk[(r[0], r[1])])
lines = []
for (br, v), Q in sorted(G.items()):
    prev = 0; tk = []
    for sn, r in sorted(Q.items(), key=lambda z: int(z[0])):
        n = int(sn); tk.append(';'.join([str(n - prev), r['d'], s_(r['it']), s_(r['src']), s_(r['doc']), str(round(F(r['t15']) * 100)), str(round(F(r['t0']) * 100)), str(round(F(r['vt']) * 100)), 'Y' + ('R' if int(F(r['tr'])) > 1 else 'O'), ''])); prev = n
    lines.append(f'{br}|{v}|' + '~'.join(tk))
D['un'] = [list(k) + [x if isinstance(x, int) else round(x, 2) for x in a] for k, a in sorted(A.items())]
D['unf'] = base64.b64encode(gzip.compress('\n'.join(lines).encode(), 9)).decode()
D['cnl'] = sorted([[br, r['d'][:6], s_(r['v']), s_(r['sn']), r['d'], s_(r['vn']), s_(r['f']), s_(r['t']), F(r['t15']), F(r['t0']), F(r['vt']), s_(r['ss']), s_(r['ds']).strip()] for br in BR for r in load(f'{R}/zcnl_{br}.json')], key=lambda r: (r[0], r[4], r[3]))
S = S[:m.start(1)] + json.dumps(V, ensure_ascii=False, separators=(',', ':')) + S[m.end(1):]; open(html, 'w', encoding='utf8').write(S)
t = collections.defaultdict(lambda: [0, 0.0, 0.0])
for r in D['un']: x = t[r[1]]; x[0] += r[4]; x[1] += r[7] + r[8]; x[2] += r[9]
print('still double', {k: [v[0], round(v[1], 2), round(v[2], 2)] for k, v in t.items()}, '| list bytes', len(D['unf']), '| settlement credit notes', len(D['cnl']))
