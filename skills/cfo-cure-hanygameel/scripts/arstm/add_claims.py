#!/usr/bin/env python3
"""Add new monthly claim JVs on 1240007 («مريض خارجى آجل ... @ dd-mm-yyyy - dd-mm-yyyy») to DATA.arstm and DATA.arrstl (23 Dec 2026).
Usage: python3 add_claims.py <Desk.html> <ar_jv.json> '<created after YYYY-MM-DD HH:MI>' <asof> [--out added.json]
ar_jv rows {v,st,d,s,dr,cr,ds,c,_branch}. Claim net = DR - CR per customer x branch (DB of the voucher) x month of the period start.
arstm: a claim line (kind 0) for that customer/branch/month is created, or the claim added to an existing one (claim col 5, remaining col 8).
arrstl: inv += net, now += net (identity unchanged). A voucher already applied (its number in the line note) is skipped.
Run BEFORE receipts/period steps of the same refresh, then tie_ar.py."""
import sys, re, json, collections, calendar
html, fj, after, asof = sys.argv[1:5]
S = open(html, encoding='utf8').read()
def get(nm):
    m = re.search(r'DATA\.' + nm + r'\s*=\s*', S); d, e = json.JSONDecoder().raw_decode(S[m.end():]); return d, m.end(), m.end() + e
BR = {'الرياض': 'Riyadh', 'بريدة 1': 'BUR1', 'بريدة 2': 'BUR2', 'رفحاء': 'Rafha'}
J = json.load(open(fj)); R = json.loads(J['result']) if isinstance(J, dict) else J
pat = re.compile(r'مريض\s*خارج[ىي]\s*(?:آ|ا)جل.*@\s*(\d{2})-(\d{2})-(\d{4})\s*-\s*(\d{2})-(\d{2})-(\d{4})')
tr = re.compile(r'مريض\s*خارج[ىي]\s*(?:آ|ا)جل.*@\s*(\d{2})-(\d{2})-(\d{4}).*تحويل المطالبات')
G = collections.defaultdict(float); V = collections.defaultdict(set)
for r in R:
    if (r.get('c') or '') <= after or r['st'] == 'C': continue
    m = pat.search(r['ds'] or ''); t = None if m else tr.search(r['ds'] or '')   # tr = claims moved between two customer codes (Tawuniya <-> Tamaya, 26 Dec 2026)
    if not m and not t: continue
    ym = f'{m.group(3)}-{m.group(2)}' if m else f'{t.group(3)}-{t.group(2)}'; k = (r['s'], BR[r['_branch']], ym)
    G[k] += float(r['dr'] or 0) - float(r['cr'] or 0); V[k].add(r['v'])
d, k1, e1 = get('arstm'); ci = {c[0]: i for i, c in enumerate(d['cust'])}; bi = {b: i for i, b in enumerate(d['br'])}
added = []; miss = []
for (s, b, ym), net in sorted(G.items()):
    net = round(net, 2); vs = ' '.join(sorted(V[(s, b, ym)]))
    if s not in ci: miss.append((s, b, ym, net)); continue
    st = ym + '-01'; en = f'{ym}-{calendar.monthrange(int(ym[:4]), int(ym[5:]))[1]:02d}'
    hit = [l for l in d['lines'] if l[0] == ci[s] and l[1] == bi[b] and l[2] == st and l[4] == 0]
    if hit and vs in (hit[0][9] or ''): continue
    if hit: l = hit[0]; l[5] = round(l[5] + net, 2); l[8] = round(l[8] + net, 2); l[9] = ((l[9] or '') + ' ' + vs).strip()
    else: d['lines'].append([ci[s], bi[b], st, en, 0, net, 0.0, 0.0, net, vs, ''])
    added.append([s, b, ym, net, vs])
d['asof'] = asof
S = S[:k1] + json.dumps(d, ensure_ascii=False, separators=(',', ':')) + S[e1:]
a, k2, e2 = get('arrstl'); C = {c: i for i, c in enumerate(a['cols'])}
for s, b, ym, net, vs in added:
    rr = [r for r in a['rows'] if r[C['code']] == s and r[C['br']] == b]
    if not rr and any(r[C['code']] == s for r in a['rows']):      # first claim of a known customer in this branch -> new zero row
        n = list(next(r for r in a['rows'] if r[C['code']] == s))
        for c in ('bal','inv','pay','rej','vol','ear','pen','oth','later','prov','glx','now','unl','pin','plater','punk'): n[C[c]] = 0.0
        n[C['br']] = b; n[C['D']] = None; n[C['signed']] = 0; n[C['lastpay']] = '-'; a['rows'].append(n); rr = [n]
    if len(rr) != 1: miss.append((s, b, ym, net, 'arrstl row')); continue
    r = rr[0]; r[C['inv']] = round(r[C['inv']] + net, 2); r[C['now']] = round(r[C['now']] + net, 2)
S = S[:k2] + json.dumps(a, ensure_ascii=False, separators=(',', ':')) + S[e2:]
open(html, 'w', encoding='utf8').write(S)
print(f'claims added: {len(added)} lines, total {round(sum(x[3] for x in added), 2)}; by branch',
      {b: round(sum(x[3] for x in added if x[1] == b), 2) for b in sorted({x[1] for x in added})})
if miss: print('NOT APPLIED (customer/row missing):', miss)
if '--out' in sys.argv: json.dump(added, open(sys.argv[sys.argv.index('--out') + 1], 'w'), ensure_ascii=False)
