#!/usr/bin/env python3
"""DATA.revt (Accounting Audit -> Revenue Trail) + invoice part files rev/<br>-<yymm>.js.
usage: build_revt.py <Desk.html> <results dir> <asof YYYY-MM-DD> <parts out dir>
Link used: RC_PATIENT_INVOICES.GL_VOUCHER_NO / RC_PATIENT_REFUND_INVOICES.GL_VOUCHER_NO -> the monthly HS revenue voucher; SHIFT_ID -> CASH_SHIFT_CONTROL.GL_VOUCHER_NO -> receipt voucher.
company net = amount-discount-patient share-VAT of lines billed to C/G; patient net = amount-discount-VAT of lines billed to P; gross = nets + discount. No patient names are read or kept."""
import sys, re, json, gzip, base64, os, collections as C
html, R, asof, pdir = sys.argv[1:5]; os.makedirs(pdir, exist_ok=True)
F = lambda x: float(x or 0); r2 = lambda x: round(x + 0.0, 2)
def J(j, b): return json.loads(json.load(open(f'{R}/{j}_{b}.json', encoding='utf8'))['result'])
def G(j, b):
    try: x = J(j, b); return x if isinstance(x, list) else []
    except (FileNotFoundError, json.JSONDecodeError): return []
BR = ['01', '02', '03', '04']; YY = asof[2:4]; AS = asof.replace('-', '')[2:]
MS = sorted({m.group(1) for f in os.listdir(R) for m in [re.match(r'inv(\d{4})_', f)] if m}); 
S = open(html, encoding='utf8').read()
name = {}
for b in BR:
    for x in G('sub', b): name.setdefault(str(x['k']), (x['nm'] or '').strip())
m = re.search(r'^DATA\.arstm = ', S, re.M)
if m:
    for c in json.JSONDecoder().raw_decode(S[m.end():])[0]['cust']: name[c[0]] = c[1]
W = lambda t: 'W' if t in 'XZIY' else t      # bank transfers
PK = 'CAWTPU'; nD = 35
day = C.defaultdict(lambda: [0] * 32); jl = C.defaultdict(lambda: [0] * 9); shp = C.defaultdict(lambda: C.defaultdict(float))
acc = []; aix = {}; exc = []; seq = {}; lag = C.defaultdict(float); parts = {}; zx = {}; zero = 0; late = 0; pm = [0, 0.0]; prior = [0, 0.0]; insm = C.defaultdict(lambda: [0, 0.0, 0.0, 0.0, 0.0]); allinv = {}; refs = C.defaultdict(list); total = 0
nums = C.defaultdict(set); shv = {}; shd = {}
for b in BR:
    for x in G('shf', b): s_, v_, d_, st_ = x['l'].split('|'); shv[(b, s_)] = v_; shd[(b, s_)] = d_
for b in BR:
    for ym in MS:
        zz = {x['i']: int(F(x['h'])) for x in G('zx' + ym, b)}; cols = [[] for _ in range(20)]; vix = {}; vl = []; rix = {}; rl = []; lo = hi = 0
        recs = [('I', r.split('|')) for g in G('inv' + ym, b) for r in (g.get('l') or g.get('L')).split(';')] + [('R', (g.get('l') or g.get('L')).split('|')) for g in G('rfd' + ym, b)]
        for k, f in recs:
            f = f + [''] * (20 - len(f)); no, dt, ty, fl, ep, st, ac, nc, vc, np_, vp, ds, py, sh, v, tx, cr, bt, oi, od = f
            if st != 'P': continue
            total += 1; late += bool(cr)
            nc, vc, np_, vp, ds = map(F, (nc, vc, np_, vp, ds)); g = 1 if k == 'I' else -1; net = nc + np_; vat = vc + vp; cls = 1 if ty == 'R' else 0; d = ym + dt[:2]
            a = day[(b, d, cls)]
            pays = [(p[0], F(p[1:])) for p in py.split(',') if p]
            pm[0] += abs(sum(x for _, x in pays) - np_ - vp) > .06; pm[1] += sum(x for _, x in pays) - np_ - vp
            if k == 'I':
                a[0] += 1; a[1] += abs(net) < .005; base = 3; pb = 15
                a[27] += bool(tx); 
                if not tx and abs(net) > .005: a[28] += 1; a[29] += net
                nums[b].add(int(no.split('-')[-1])); allinv[(b, no)] = (net, v, ym, ac)
                if no in zz: zx[(b, no)] = [b, no, d, r2(net), zz[no], tx]
            else:
                a[2] += 1; base = 9; pb = 21; refs[(b, oi)].append((no, d, v, net)); 
                if od[:2] == YY: lag[(ym, od[:4])] += net
                else: prior[0] += 1; prior[1] += net
            for i, x in enumerate((net + ds, ds, np_, vp, nc, vc)): a[base + i] += x
            for t, x in pays:
                a[pb + PK.index(W(t))] += x
                if t != 'P': shp[(b, sh)][W(t)] += g * x
            if not v: a[30] += 1; a[31] += g * net
            else:
                q = jl[(b, v)]; q[0] += k == 'I'; q[1] += k == 'R'; q[2] += g * net; q[3] += g * vat; q[4] += g * (nc + vc); q[5] += g * (net + ds); q[6] += g * ds; q[7] += g * (np_ + vp)
            if cls:
                z = insm[(b, ym, ac)]; z[0] += k == 'I'; z[1] += g * nc; z[2] += g * vc; z[3] += g * np_; z[4] += 0 if v else g * (nc + vc)
            if ac and ac not in aix: aix[ac] = len(acc); acc.append(ac)
            if v and v not in vix: vix[v] = len(vl); vl.append(v)
            rv = shv.get((b, sh), '') if any(t in 'CAWT' for t in map(lambda q: W(q[0]), pays)) else ''
            if rv and rv not in rix: rix[rv] = len(rl); rl.append(rv)
            if k == 'I': n_ = int(no.split('-')[-1]); lo = min(lo or n_, n_); hi = max(hi, n_)
            zf = '' if k == 'R' or not tx else ('0' if no in zz else '1')
            n4 = lambda x: ('%.4f' % x).rstrip('0').rstrip('.') if x else ''
            for c, x in zip(cols, (k, no, dt, ty, fl, ep, aix.get(ac, ''), n4(nc), n4(vc), n4(np_), n4(vp), n4(ds), ','.join(t + n4(x) for t, x in pays), sh, vix.get(v, ''), tx, zf, oi, od, rix.get(rv, ''))): c.append(str(x))
        # delta-encode the two long numeric columns to shrink the file
        for ci in (13, 15):
            p = 0; o = []
            for x in cols[ci]:
                if x == '': o.append('')
                else: n = int(float(x)); o.append(str(n - p)); p = n
            cols[ci] = o
        blob = '\x02'.join(['|'.join(vl), '|'.join(rl)] + ['\n'.join(c) for c in cols])
        z = base64.b64encode(gzip.compress(blob.encode(), 9, mtime=0)).decode()
        open(f'{pdir}/{b}-{ym}.js', 'w').write(f'(window.__revp=window.__revp||{{}})["{b}-{ym}"]="{z}";'); parts[f'{b}-{ym}'] = [len(cols[0]), len(z), lo, hi]
# ---- exceptions: entries of posted months without a revenue voucher
posted = C.defaultdict(set); jv = []
for b in BR:
    vm = {x['v']: x for x in G('vmm', b)}; H = C.defaultdict(list)
    for x in G('hs', b): H[x['v']].append(x)
    for v, L in sorted(H.items()):
        o = dict(b=b, v=v, d=L[0]['d'], st=L[0]['st'], per=(L[0]['p'] or '').strip('@ ').strip(), k='C' if any(x['a'][:2] == '41' for x in L) else 'R')
        rev = vat = ar = 0; ln = C.defaultdict(lambda: [0, 0, 0, 0]); ins = C.defaultdict(float)
        for x in L:
            dr, cr, a = F(x['dr']), F(x['cr']), x['a']; q = ln[a]; i = 0 if x['k'] != 'R' else 2; q[i] += dr; q[i + 1] += cr
            if a[:2] in ('41', '42'): rev += cr - dr
            elif a == '21230071': vat += cr - dr
            elif a in ('1240001', '1240002', '1240007'): ar += dr - cr; ins[str(x['sa'] or '')] += dr - cr
            name.setdefault('A' + a, x['an'])
        o.update(rev=r2(rev), vat=r2(vat), ar=r2(ar), ln=[[a] + [r2(z) for z in q] for a, q in sorted(ln.items())], ins=[[s, r2(z)] for s, z in sorted(ins.items(), key=lambda t: -t[1])])
        w = vm.get(v, {}); o.update(cd=w.get('cd') or '', pd=w.get('pd') or '', eu=w.get('eu') or '', pu=w.get('pu') or '', li=[r2(z) for z in jl.get((b, v), [0] * 9)[:8]]); jv.append(o); posted[(b, o['k'])].add(v[:0] + L[0]['d'][:4])
un = []
for b in BR:
    for ym in MS: pass
for (b, no), (net, v, ym, ac) in allinv.items():
    if v or ym not in posted[(b, 'R')]: continue
    rr = refs.get((b, no), []); rs = sum(x[3] for x in rr)
    c = 'Z' if abs(net) < .005 else 'P' if rr and abs(rs - net) < .01 and not any(x[2] for x in rr) else 'N'
    un.append([b, 'I', no, ym, r2(net), c, rr[0][0] if rr else '', rr[0][1] if rr else '', ac])
for (b, oi), L in refs.items():
    for no, d, v, net in L:
        if v or d[:4] not in posted[(b, 'R')]: continue
        o = allinv.get((b, oi)); c = 'Z' if abs(net) < .005 else 'P' if o and not o[1] else 'N'
        un.append([b, 'R', no, d[:4], r2(-net), c, oi, o[2] if o else '', o[3] if o else ''])
# ---- receipt vouchers
CA = {'1310000': 'C', '1320000': 'A', '1330000': 'A', '1350000': 'W', '1400000': 'T'}
rcv = {}
for b in BR:
    for x in G('rcl', b):
        q = rcv.setdefault((b, x['v']), dict(d=x['d'], s=set(), g=C.defaultdict(float), st=x['st'])); q['s'].add(x['s']); a = x['a']; v = F(x['x'])
        if a in CA: q['g'][CA[a]] -= v
        elif a == '121': q['g']['dc'] += v
        elif a in ('1224', '122'): q['g']['db'] += v
        elif a[:4] == '1240': q['g']['dt'] += v
        elif a[:4] == '1265': q['g']['sh'] += v
        elif a[:2] == '43': q['g']['ov'] -= v
        else: q['g']['ot'] += v
rc = []; used = C.defaultdict(lambda: C.defaultdict(float)); ns = []
for k, p in shp.items():
    v = shv.get(k, '')
    if v:
        for t, x in p.items(): used[(k[0], v)][t] += x
    elif any(abs(p[t]) > .01 for t in 'CAWT'): ns.append([k[0], k[1], shd.get(k, '')] + [r2(p[t]) for t in 'CAWTU'])
for (b, v), q in sorted(rcv.items(), key=lambda t: (t[1]['d'], t[0])):
    if q['d'][:2] != YY: continue
    g = q['g']; u = used.get((b, v), {}); rc.append([b, v, q['d'], len(q['s'])] + [r2(u.get(t, 0)) for t in 'CAWT'] + [r2(g[t]) for t in ('C', 'A', 'W', 'T', 'dc', 'db', 'dt', 'sh', 'ov', 'ot')])
for (b, v), u in used.items():
    if (b, v) not in rcv: ns.append([b, v, ''] + [r2(u[t]) for t in 'CAWTU'])
# ---- control accounts, other vouchers on 41/42, customers
ctl = C.defaultdict(lambda: [0, 0, 0, 0])
for b in BR:
    for x in G('ctl', b): ctl[(b, x['a'], x['m'])][{'HS': 0, 'CM': 1}.get(x['ss'], 2)] += F(x['dr']) - F(x['cr']); name.setdefault('A' + x['a'], x['an'])
def cn(d): return 'V' if 'REVERSAL' in d else 'E' if 'تعجيل' in d else 'D' if 'حجم' in d else 'J' if 'مرفوض' in d else 'O'
oth = []
for b in BR:
    q = C.OrderedDict()
    for x in G('oth', b):
        o = q.setdefault(x['v'], [b, x['v'], x['d'], x['st'], x['ss'], 'M' if x['ss'] == 'GL' and x['a'] == '4200027' else cn(x['ds'] or '') if x['ss'] == 'AR' else 'O', 0, 0, re.sub(r'\s+', ' ', x['ds'] or '')[:120]]); v = F(x['cr']) - F(x['dr'])
        o[7 if x['a'] == '4200027' else 6] += v; name.setdefault('A' + x['a'], x['an'])
    oth += [[*o[:6], r2(o[6]), r2(o[7]), o[8]] for o in q.values()]
arm = C.defaultdict(lambda: [0] * 6)
for b in BR:
    for x in G('arc', b):
        i = 0 if x['m'] == '0' else {'HS': 1, 'AR': 2, 'CM': 3}.get(x['ss'], 4); arm[(b, x['m'])][i] += F(x['dr']) - F(x['cr'])
gaps = {}
for b in BR:
    s = nums[b]; g = [i for i in range(1, max(s)) if i not in s]; gaps[b] = [len(s), max(s), g]
D = dict(tol=1, asof=asof, yy=YY, months=MS, br=BR, brn=['Riyadh', 'Buraydah 1', 'Buraydah 2', 'Rafha'], bra=['الرياض', 'بريدة 1', 'بريدة 2', 'رفحاء'], total=total, late=late, pm=[pm[0], r2(pm[1])], prior=[prior[0], r2(prior[1])],
  day=[[b, d, c] + [round(x, 4) if isinstance(x, float) else int(x) for x in a] for (b, d, c), a in sorted(day.items())], jv=jv, un=sorted(un), rc=rc, ns=sorted(ns, key=lambda x: x[2]), ctl=[[*k, *[r2(z) for z in v[:3]]] for k, v in sorted(ctl.items())],
  oth=oth, arm=[[*k, *[r2(z) for z in v[:5]]] for k, v in sorted(arm.items())], ins=[[b, y, aix[a] if a in aix else -1, v[0], r2(v[1]), r2(v[2]), r2(v[3]), r2(v[4])] for (b, y, a), v in sorted(insm.items())], lag=[[a, b, r2(v)] for (a, b), v in sorted(lag.items())],
  gaps=gaps, zx=sorted(zx.values()), acc=acc, nm={k: v for k, v in name.items() if k in aix or k[0] == 'A' or any(k == s for o in jv for s, _ in o['ins'])}, parts=parts)
line = 'DATA.revt = ' + json.dumps(D, ensure_ascii=False, separators=(',', ':')) + ';'
if re.search(r'^DATA\.revt = ', S, re.M): S = re.sub(r'^DATA\.revt = .*$', lambda _: line, S, count=1, flags=re.M)
else:
    m = re.search(r'^DATA\.arstm = .*$', S, re.M); S = S[:m.end()] + '\n' + line + S[m.end():]
open(html, 'w', encoding='utf8').write(S)
print('records', total, '| jv', len(jv), 'max diff', max(abs(o['rev'] - o['li'][2]) for o in jv), '| unlinked', len(un), C.Counter(x[5] for x in un), '| rc', len(rc), 'ns', len(ns), '| oth', len(oth), '| zx', len(zx), '| DATA', len(line) // 1024, 'KB | parts', sum(p[1] for p in parts.values()) // 1024, 'KB max', max(p[1] for p in parts.values()) // 1024)
for b in BR: assert len(refs) > 0
