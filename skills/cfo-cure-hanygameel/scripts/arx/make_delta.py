#!/usr/bin/env python3
"""Write _arx_review\\delta_<date>.py for merge_<date>.py from the p2 pulls (19 Dec 2026).
Usage: python3 make_delta.py <arx_cure.json (staged from the PC)> <ar_cm.json> <ar_br.json> <out delta_<date>.py>
NEW = BR receipts on 1240007 not yet in arx_cure. VT_ADD = shared remittances: voucher total (ar_br 'a') differs from the 1240007 part
(e.g. BR2-26/00301: 855.85 BUR1 + 184.74 Riyadh in one ASICO transfer of 1,040.59) - without it match.py reports 'amount not in attachment'.
UPD is left empty: ar_br amounts are voucher totals, not the 1240007 part, so they are not compared."""
import json, sys
cf, cmf, brf, out = sys.argv[1:5]
V = {v['v'] for v in json.load(open(cf, encoding='utf-8'))['vouchers']}
rows = lambda f: json.loads(json.load(open(f))['result'])
br = {x['v']: x for x in rows(brf)}
BRN = {'الرياض': 'Riyadh', 'بريدة 1': 'BUR1', 'بريدة 2': 'BUR2', 'رفحاء': 'Rafha'}
L = ["NEW=[]", "def add(br,v,dt,st,ac,am,cr,up,ub,eu,desc): NEW.append((br,v,dt,st,ac,am,cr,up,ub,eu,desc))"]; vt = {}
for x in sorted((x for x in rows(cmf) if x['v'] not in V and x['st'] != 'C'), key=lambda x: x['cr']):
    b = br.get(x['v']) or {}; am = float(x['amt'])
    L.append('add(%r,%r,%r,%r,%r,%s,%r,%r,%r,%r,%r)' % (BRN[x['_branch']], x['v'], x['d'], x['st'], x['s'], am, x['cr'], x['up'], b.get('ub') or 'EXSYS' + (x['eu'] or ''), x['eu'], x['ds']))
    if b and abs(float(b['a']) - am) > 0.005: vt[x['v']] = float(b['a'])
L += ['UPD={}', 'ML_ADD={}', 'VT_ADD=' + json.dumps(vt)]
open(out, 'w', encoding='utf-8').write('\n'.join(L) + '\n'); print(len(L) - 5, 'new', 'VT_ADD', vt)
