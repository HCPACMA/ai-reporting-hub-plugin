#!/usr/bin/env python3
"""Build the VAT Audit sub-tab data (DATA.vatr.inv/.cm/.dif/.zat/.dup) and compose the sales boxes of the return (DATA.vatr.ret)
for every month from Sep 2026 with the insurer monthly summary invoices. Runs on every refresh (Hany, 21 Dec 2026).
Usage: python3 build_vat_screens.py <Desk.html> <results dir of plan_vat.py> <asof YYYY-MM-DD>
Return composition (same rule as the validated Sep 2026): per branch x month, insurer accounts with an issued (status P) summary 388
replace their invoice-level SI/SR rows of the MV by the summary (box 1 = VAT/0.15, box 3 = ex-VAT - VAT/0.15); individual credit memos
(CN), patient share and direct customers stay at invoice level. Purchase boxes 6/9/10 are kept from the refresh (vat_ret)."""
import sys, os, re, json, glob, gzip, base64, collections
html, rd, asof = sys.argv[1:4]
S = open(html, encoding='utf8').read()
m = re.search(r'DATA\.vatr\s*=\s*', S); V, e = json.JSONDecoder().raw_decode(S[m.end():]); e += m.end()
BR = ['01', '02', '03', '04']
def load(job, br):
    f = os.path.join(rd, f'{job}_{br}.json')
    x = json.load(open(f, encoding='utf8'))['result']; x = json.loads(x) if isinstance(x, str) else x
    if len(x) >= 20000: raise SystemExit(f'{f}: 20,000 rows = truncated by the runner; split its window in plan_vat.py and re-run it')
    return [{k.lower(): v for k, v in r.items()} for r in x]
F = lambda v: float(v or 0); I = lambda v: int(float(v or 0)); s_ = lambda v: '' if v is None else str(v)
# ---------- MV by account ----------
MV = {}; NM = {}
for br in BR:
    for r in load('mvacc', br):
        MV.setdefault(br, {}).setdefault(r['ym'], {}).setdefault(r['acc'], []).append((I(r['ln']), r['tt'], F(r['amt']), F(r['vat'])))
        if r.get('nm'): NM[r['acc']] = str(r['nm'])
for r in V.get('inv', []): NM.setdefault(r[6], r[7])
def led(br, ym, acc):   # invoice-level sales of an insurer account: L1 ex, L1 VAT, L3 ex, SI, SR (CN excluded)
    o = dict(l1=0.0, l1v=0.0, l3=0.0, si=0.0, sr=0.0, vat=0.0)
    for ln, tt, amt, vat in MV.get(br, {}).get(ym, {}).get(acc, []):
        if tt == 'SI': x = amt - vat; o['si'] += x
        elif tt == 'SR': x = -(amt + vat); o['sr'] += amt + vat
        else: continue
        o['vat'] += vat
        if ln == 1: o['l1'] += x; o['l1v'] += vat
        elif ln == 3: o['l3'] += x
    return {k: round(v, 2) for k, v in o.items()}
# ---------- summaries ----------
SUMS = {br: load('zsum', br) for br in BR}; SD = {br: {s_(r['pk']): r for r in load('zsumd', br)} for br in BR}
inv, dif, cm, sums, rps, INS = [], [], [], [], [], {}
VALID = collections.defaultdict(lambda: [0.0, 0.0])   # (br, ym, acc) -> [ex, vat] of issued summaries
months = set()
for br in BR:
    code_of = {s_(r['pk']): r['code'] for r in SUMS[br] if r['pk'] is not None}
    sn_of = {s_(r['sn']): r for r in SUMS[br]}
    for r in sorted(SUMS[br], key=lambda r: (r['d'], s_(r['code']), r['it'])):
        acc, ym, cg = s_(r['acc']), s_(r['ym']), I(r['cg']); nm = NM.get(acc, s_(r['vn']))[:32]
        if r['v']: INS.setdefault(r['v'], [s_(r['vn']), set()])[1].add(str(cg))
        if r['it'] == '388' and r['pk'] is not None:
            canc = (r['st'] == 'C') or (r.get('pst') == 'C'); months.add(ym)
            if canc: inv.append([br, r['code'], s_(r['sn']), r['d'], '388', 'C', acc, nm, F(r['ex']), F(r['vat']), None, None, cg, ym])
            else:
                L = led(br, ym, acc); VALID[(br, ym, acc)][0] += F(r['ex']); VALID[(br, ym, acc)][1] += F(r['vat'])
                inv.append([br, r['code'], s_(r['sn']), r['d'], '388', s_(r['st']), acc, nm, F(r['ex']), F(r['vat']), round(L['si'] - L['sr'], 2), round(L['vat'], 2), cg, ym])
                d = SD[br].get(s_(r['pk']))
                if d: dif.append([br, acc, nm, r['code'], F(d['g']), F(d['ds']), F(d['dd']), F(r['vat']), L['l1'], L['l1v'], L['l3'], L['si'], L['sr'], ym])
            sums.append([br, ym, s_(r['v']), str(cg), r['code'], s_(r['sn']), r['d'].replace('-', ''), s_(r['sf']), s_(r['ss']), I(r['tr']), F(r['t15']), F(r['t0']), F(r['vat']), 1 if canc else 0, s_(r['er'])])
        elif r['it'] == '381':
            ref = sn_of.get(s_(r['bref'])); code = code_of.get(s_(r['rpk'])) or (ref and ref['code']) or ''
            inv.append([br, code, s_(r['sn']), r['d'], '381', 'CN', acc, nm, -abs(F(r['ex'])), -abs(F(r['vat'])), None, None, cg, ym])
            rps.append([br, s_(r['sn']), r['d'].replace('-', ''), s_(r['v']), s_(r['bref']), F(r['t15']), F(r['t0']), F(r['vat'])])
SM = sorted(months)
# credit memos of the summary insurers (stay at invoice level)
for br in BR:
    for ym in SM:
        for acc in sorted({a for (b, y, a) in VALID if b == br and y == ym}):
            n = v = 0.0
            for ln, tt, amt, vat in MV.get(br, {}).get(ym, {}).get(acc, []):
                if tt == 'CN': n -= amt + vat; v += vat
            if abs(n) > 0.004: cm.append([br, acc, NM.get(acc, acc)[:32], round(n, 2), round(v, 2), ym])
# ---------- return composition (sales boxes 1-5) ----------
for br in BR:
    R = V['ret'].setdefault(br, {})
    for ym, accs in MV.get(br, {}).items():
        if ym < '202609': continue
        box = {}
        for acc, rows in accs.items():
            summ = (br, ym, acc) in VALID
            for ln, tt, amt, vat in rows:
                if summ and tt in ('SI', 'SR'): continue
                d = box.setdefault(ln, [0.0, 0.0, 0.0])
                if tt == 'SI': d[0] += amt - vat
                else:
                    d[0] -= amt + vat
                    if tt == 'CN': d[2] += amt + vat
                d[1] += vat
        sx = sum(v[0] for (b, y, a2), v in VALID.items() if b == br and y == ym); sv = sum(v[1] for (b, y, a2), v in VALID.items() if b == br and y == ym)
        if sx or sv:
            tb = round(sv / 0.15, 2); d1 = box.setdefault(1, [0.0, 0.0, 0.0]); d3 = box.setdefault(3, [0.0, 0.0, 0.0])
            d1[0] += tb; d1[1] += sv; d3[0] += sx - tb
        T = R.setdefault(ym, {})
        for k in [k for k in T if int(k) <= 5]: del T[k]
        for ln, v in box.items(): T[str(ln)] = [round(x, 2) for x in v]
# ---------- ZATCA status ----------
agg, prob, unsent = [], [], []
for br in BR:
    for r in load('zagg', br):
        agg.append([br, r['ym'], r['k'], s_(r['tc']), s_(r['trx']), s_(r['sf']), s_(r['ss']), s_(r['rc']), I(r['hs']), I(r['er']), I(r['wr']), I(r['rt']), I(r['n']), F(r['ex']), F(r['vat'])])
    for r in load('zprob', br):
        prob.append([br, s_(r['sn']), r['d'], s_(r['tc']), s_(r['trx']), s_(r['src']), s_(r['doc']), s_(r['sf']), s_(r['ss']), s_(r['rc']), I(r['tr']), F(r['ex']), F(r['vat']), s_(r['er'])[:200], s_(r['wr'])[:200], r['k']])
    for r in load('zunsent', br): unsent.append([br, r['d'], I(r['n']), F(r['vat'])])
zat = dict(V.get('zat', {})); zat.update({'agg': sorted(agg), 'prob': sorted(prob, key=lambda r: (r[0], r[2])), 'unsent': sorted(unsent), 'asof': asof})
# ---------- Double reporting ----------
# zfagg: detailed insurer invoices by month x insurer x type x class; zcov: credit-note coverage; zfeed: invoices not accepted at the first try
def cls(r): return ('R' if I(r['tr']) > 1 else 'O') if s_(r['ss']) == '1' else 'E' if s_(r['er']) else 'Q' if s_(r['sf']) == 'N' else 'X'
SUMBY = collections.defaultdict(list)
for x in sums:
    if not x[13]: SUMBY[(x[0], x[1], x[2])].append(x)
dagg = []
for br in BR:
    for r in load('zfagg', br): dagg.append([br, r['ym'], s_(r['v']), s_(r['it']), r['c'], I(r['n']), I(r['n15']), I(r['n0']), F(r['t15']), F(r['t0']), F(r['vt'])])
dagg.sort()
cnrows, unc = [], []
for br in BR:
    COV = load('zcov', br)
    for ym in SM:
        cv = [r for r in COV if r['ym'] == ym and SUMBY.get((br, ym, s_(r['v'])))]
        sv = [x for (b, y, v), L in SUMBY.items() if b == br and y == ym for x in L]
        if not cv and not sv: continue
        sm = lambda k: round(sum(F(r[k]) for r in cv), 2)
        cnrows.append([br, ym, int(sm('n')), sm('ex'), sm('vt'), int(sm('ncr')), sm('cnex'), sm('cnvt'), len(sv), round(sum(x[10] + x[11] for x in sv), 2), round(sum(x[12] for x in sv), 2), sm('excr'), sm('vtcr')])
        for r in sorted(cv, key=lambda r: -F(r['nun'])):
            if I(r['nun']): unc.append([br, s_(r['v']), I(r['nun']), F(r['exun']), F(r['vtun']), s_(r['d0']), s_(r['d1']), ym])
lines = []; grp = collections.defaultdict(list)
for br in BR:
    for r in load('zfeed', br): r['c'] = cls(r); grp[(br, s_(r['v']))].append(r)
for (br, v), L in sorted(grp.items()):
    L.sort(key=lambda r: int(re.sub(r'\D', '', s_(r['sn'])) or 0)); prev = 0; toks = []
    for r in L:
        n = int(re.sub(r'\D', '', s_(r['sn'])) or 0)
        toks.append(';'.join([str(n - prev), r['d'], s_(r['it']), s_(r['src']), s_(r['doc']).replace(';', ' ').replace('~', ' ').replace('|', ' '), str(round(F(r['t15']) * 100)), str(round(F(r['t0']) * 100)), str(round(F(r['vt']) * 100)), (s_(r['sf']) or '-')[0] + r['c'], s_(r['er']).replace(';', ',').replace('~', ' ').replace('|', ' ').replace('\n', ' ')[:120]])); prev = n
    lines.append(f'{br}|{v}|' + '~'.join(toks))
feed = base64.b64encode(gzip.compress('\n'.join(lines).encode('utf8'))).decode()
FEED = [r for L in grp.values() for r in L]
dup = {'asof': asof, 'ins': {v: [x[0], sorted(x[1], key=int)] for v, x in INS.items()}, 'agg': dagg, 'sum': sums, 'rps': rps, 'feed': feed, 'fmt': 2,
       'cg': V.get('cg', {}), 'cn': {'asof': asof, 'rows': cnrows, 'unc': unc}}
V.update({'inv': inv, 'dif': dif, 'difo': [], 'cm': cm, 'zat': zat, 'dup': dup, 'sumasof': asof, 'summ': SM})
S = S[:m.end()] + json.dumps(V, ensure_ascii=False, separators=(',', ':')) + S[e:]
open(html, 'w', encoding='utf8').write(S)
print('summary months', SM, '| inv', len(inv), 'dif', len(dif), 'cm', len(cm), '| zat agg', len(agg), 'prob', len(prob), '| feed invoices', len(FEED), 'dup agg', len(dagg), 'cn', len(cnrows), 'unc', len(unc))
for br in BR:
    for ym in SM: print(br, ym, {k: [round(x) for x in v] for k, v in V['ret'][br].get(ym, {}).items() if int(k) <= 3})
