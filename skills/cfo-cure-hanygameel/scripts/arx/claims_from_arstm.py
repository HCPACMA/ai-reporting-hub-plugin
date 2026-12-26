#!/usr/bin/env python3
"""Claims of the newly billed months for the PC AR-Audit base (arx_cure.json 'claims'), taken from DATA.arstm (26 Dec 2026).
Usage: python3 claims_from_arstm.py <Desk.html> <from YYYY-MM> <out claims_add.json>  -> {branch:{account:{YYYYMM:[claim,0]}}}; merge_<date>.py loads it before match.py."""
import sys, re, json
html, frm, out = sys.argv[1:4]
S = open(html, encoding='utf8').read(); m = re.search(r'DATA\.arstm\s*=\s*', S); s, _ = json.JSONDecoder().raw_decode(S[m.end():]); T = {}
for l in s['lines']:
    if l[4] == 0 and l[2][:7] >= frm:
        a = T.setdefault(s['br'][l[1]], {}).setdefault(s['cust'][l[0]][0], {}); k = l[2][:4] + l[2][5:7]; a[k] = [round(a.get(k, [0, 0])[0] + l[5], 2), 0]
json.dump(T, open(out, 'w')); print({b: sum(len(x) for x in v.values()) for b, v in T.items()})
