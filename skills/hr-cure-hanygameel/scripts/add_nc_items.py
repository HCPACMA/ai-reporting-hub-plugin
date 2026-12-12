#!/usr/bin/env python3
"""Add 'not recorded in Cure' deduction rows to review_screens.items from letters.
Rule (Hany 12 Dec 2026): a penalty/permission letter must be posted as an item -7 on the
additions-and-deductions screen and then deducted from payroll. If it is not posted, the items
screen shows the row flagged nc=1 ('not recorded in Cure'). Idempotent: drops old nc rows first.
usage: add_nc_items.py [review.json]"""
import json,sys,re
p=sys.argv[1] if len(sys.argv)>1 else 'data/review_screens.json'
R=json.load(open(p))
R['items']=[r for r in R['items'] if not r.get('nc')]
TYPES=('تأخير','غياب')
add=0
for L in R['letters']:
    t=L['type']; s=L['sys']
    if not (t in TYPES or t.startswith('إذن')): continue
    if not (('لا يوجد بند -7' in s) or ('لا يوجد -7' in s) or ('لا بند -7 ليوم' in s)): continue
    if L['mo'] not in ('2026-11','2026-12'): continue
    R['items'].append({'st':L['st'],'name':L['name'],'item':'-7','amt':0,'flag':'N','note':L['letter'],
      'ls':L['s'],'lc':1,'pg':L.get('pg',''),'kind':'deduct','mo':L['mo'],'nc':1,'lday':L['day'],'vf':'nc'})
    add+=1
json.dump(R,open(p,'w'),ensure_ascii=False,indent=1)
print('nc rows',add,'total items',len(R['items']))
