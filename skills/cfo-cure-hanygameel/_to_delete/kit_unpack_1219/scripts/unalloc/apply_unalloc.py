# -*- coding: utf-8 -*-
"""Apply a fresh build_unalloc.py result (drv/unalloc.json) to the Desk.
If the group totals and the open list (count + amount) are identical to the published payload, only `asof` is moved (rows keep their full bank text / pairing);
otherwise DATA.unalloc is replaced by the new build. Usage: python3 apply_unalloc.py <Desk html> <unalloc.json>"""
import re, json, sys
p, nj = sys.argv[1:3]; h = open(p, encoding='utf8').read()
m = re.search(r"^DATA\.unalloc\s*=\s*(.*);\s*$", h, re.M); o = json.loads(m.group(1)); n = json.load(open(nj, encoding='utf8'))
op = lambda U: (sum(1 for r in U['rows'] if 'm' not in r), round(sum(r['a'] for r in U['rows'] if 'm' not in r), 2))
same = o['bydb'] == n['bydb'] and o['tot'] == n['tot'] and op(o) == op(n)
if same: o['asof'] = n['asof']; res = o; print('unalloc: unchanged since', m.group(0)[:0] or 'last build; asof ->', n['asof'], '· open', op(o))
else: res = n; print('unalloc: REPLACED · open', op(n), 'tot', n['tot'])
h = h[:m.start()] + 'DATA.unalloc = ' + json.dumps(res, ensure_ascii=False, separators=(',', ':')) + ';' + h[m.end():]
open(p, 'w', encoding='utf8').write(h)
