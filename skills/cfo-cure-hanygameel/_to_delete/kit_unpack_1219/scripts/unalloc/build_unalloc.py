# -*- coding: utf-8 -*-
"""DATA.unalloc (AR · Unallocated Transfers, control account 1240005).
Inputs (JSON lists, branch ALL):  lines.json  = [{v,d,st,dr,cr,ds,_branch}]  all lines on 1240005 (STATUS<>'C') since 2026-01-01
                                  counter.json = [{v,d,st,a,s,net,_branch}]   other lines of the vouchers that debit 1240005 (net = CR-DR)
Usage: python3 build_unalloc.py <Desk html> <lines.json> <counter.json> <asof YYYY-MM-DD> -> prints JSON to unalloc.json
Rules: credits only in Riyadh; each reversal debit (any DB) is paired with the earliest unmatched credit of exactly the same amount (same bank text preferred);
unmatched credits = still without details. Existing rows keep their sender/hint fields (p, bd, pm); new rows get them from the bank text."""
import re, json, sys, collections
html, lf, cf, asof = sys.argv[1:5]
U = json.loads(re.search(r"^DATA\.unalloc\s*=\s*(.*);\s*$", open(html, encoding='utf8').read(), re.M).group(1))
def _rows(p):   # accepts a decoded list or the raw cure_run_query / Windows-runner result {"result": "<json>"}
    x = json.load(open(p, encoding='utf8'))
    return json.loads(x['result']) if isinstance(x, dict) else x
L = _rows(lf); C = _rows(cf)
BR = {'الرياض': '01', 'بريدة 1': '02', 'بريدة 2': '03', 'رفحاء': '04'}
f = lambda x: round(float(x), 2)
cred = [dict(v=r['v'], d=r['d'], a=f(r['cr']), ds=(r['ds'] or '').strip(), st=r['st']) for r in L if f(r['cr']) > 0 and BR[r['_branch']] == '01']
deb = [dict(v=r['v'], d=r['d'], a=f(r['dr']), ds=(r['ds'] or '').strip(), st=r['st'], b=BR[r['_branch']]) for r in L if f(r['dr']) > 0]
bydb = {k: [0, 0] for k in BR.values()}
for r in L:
    b = BR[r['_branch']]; bydb[b][0] = round(bydb[b][0] + f(r['cr']), 2); bydb[b][1] = round(bydb[b][1] + f(r['dr']), 2)
old = {(r['v'], r['a'], r['ds'][:80]): r for r in U['rows']}
cn = collections.defaultdict(list)
for r in C: cn[(r['v'], BR[r['_branch']])].append(r)
def ins_of(v, b):
    agg = collections.OrderedDict()
    for r in cn.get((v, b), []):
        k = r['s'] if (r['a'] == '1240007' and r['s']) else r['a']
        agg[k] = round(agg.get(k, 0) + f(r['net']), 2)
    return [[k, x] for k, x in agg.items()]
cred.sort(key=lambda r: (r['d'], r['v'])); used = set(); rows = []; orph = []
for dline in sorted(deb, key=lambda r: (r['d'], r['v'])):
    cand = [i for i, c in enumerate(cred) if i not in used and c['a'] == dline['a']]
    same = [i for i in cand if cred[i]['ds'][:60] == dline['ds'][:60]]
    pick = (same or cand or [None])[0]
    if pick is None: orph.append(dict(v=dline['v'], d=dline['d'], a=dline['a'], b=dline['b'])); continue
    used.add(pick); cred[pick]['m'] = dict(v=dline['v'], d=dline['d'], b=dline['b'], st=dline['st'], ins=ins_of(dline['v'], dline['b']))
def sender(ds):
    m = re.search(r'CHNL:\s*SNB Payment Systems\s+(?:[A-Za-z]{3}-\d{2}\s+OUT\s+\d+\s+)?(.{0,18})', ds)
    if ds.startswith('CITY') and m: return 'SNB · ' + m.group(1).strip()
    s = re.sub(r'^.*?CHNL:\s*', '', ds)
    s = re.split(r'\s+(?:SA\d{20,}|\d{9,}|SABB\s|BUSINESS|Invoice|INVOICE)', s)[0]
    return s[:48].strip()
for c in cred:
    o = old.get((c['v'], c['a'], c['ds'][:80]))
    c['p'] = o['p'] if o else sender(c['ds']); c['bd'] = o['bd'] if o else None; c['pm'] = o['pm'] if o else None
    rows.append({k: c[k] for k in ('v', 'd', 'a', 'ds', 'p', 'bd', 'pm', 'st') } | ({'m': c['m']} if 'm' in c else {}))
U.update(bydb=bydb, asof=asof, rows=rows, orph=orph, tot=dict(cr=round(sum(c['a'] for c in cred), 2), dr=round(sum(d['a'] for d in deb), 2)))
ks = {k for r in rows if 'm' in r for k, _ in r['m']['ins']} - set(U['names'])
for k in ks: print('no name for', k)
json.dump(U, open('unalloc.json', 'w'), ensure_ascii=False, separators=(',', ':'))
op = [r for r in rows if 'm' not in r]
print(f"unalloc: {len(rows)} credits {U['tot']['cr']:,.2f} · {len(deb)} reversals {U['tot']['dr']:,.2f} · open {len(op)} = {sum(r['a'] for r in op):,.2f} · orphan reversals {len(orph)} · by db {bydb}")
