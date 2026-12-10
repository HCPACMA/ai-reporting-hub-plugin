#!/usr/bin/env python3
"""Add (or update by id) Lease Audit findings in DATA.lease.findings from a json list. Usage: python3 lease_add_finding.py <Desk.html> <findings.json> <asof>"""
import sys, re, json
html, f, asof = sys.argv[1:4]
S = open(html, encoding='utf8').read()
m = re.search(r'DATA\.lease\s*=\s*', S); d, e = json.JSONDecoder().raw_decode(S[m.end():]); e += m.end()
for x in json.load(open(f)):
    old = [y for y in d['findings'] if y['id'] == x['id']]
    if old: old[0].update(x)
    else: d['findings'].append(x)
d['asof'] = asof
S = S[:m.end()] + json.dumps(d, ensure_ascii=False, separators=(',', ':')) + S[e:]
open(html, 'w', encoding='utf8').write(S); print('lease findings', len(d['findings']))
