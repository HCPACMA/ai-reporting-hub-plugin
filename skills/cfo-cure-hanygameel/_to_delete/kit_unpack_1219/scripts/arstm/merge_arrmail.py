#!/usr/bin/env python3
"""Merge new/updated settlement-mail items into DATA.arrmail (never replaces the list).
Usage: python3 merge_arrmail.py <Desk.html> <items.json> <asof>
items.json: {"req":[{t,ins,br,a,z,req,rep,note,url}], "appr":[{ins,br,a,z,d,note,url}]}  - an item with an existing t (thread id) updates it.
Source: Gmail search after:<last asof> (مخالصة OR مخالصات OR reconciliation OR settlement OR تسوية), read each thread in full."""
import sys, re, json
html, f, asof = sys.argv[1:4]
S = open(html, encoding='utf8').read()
m = re.search(r'DATA\.arrmail\s*=\s*', S); d, e = json.JSONDecoder().raw_decode(S[m.end():]); e += m.end()
new = json.load(open(f))
for x in new.get('req', []):
    old = [r for r in d['req'] if r.get('t') == x['t']]
    if old: old[0].update(x)
    else: d['req'].insert(0, x)
for x in new.get('appr', []): d['appr'].insert(0, x)
d['asof'] = asof
S = S[:m.end()] + json.dumps(d, ensure_ascii=False, separators=(',', ':')) + S[e:]
open(html, 'w', encoding='utf8').write(S); print('arrmail', len(d['req']), 'req', len(d['appr']), 'appr; asof', asof)
