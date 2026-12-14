#!/usr/bin/env python3
"""Add 'not recorded in Cure' deduction rows to review_screens.items from letters.
Rule (Hany 12 Dec 2026): a penalty/permission letter must be posted as an item -7 on the
additions-and-deductions screen and then deducted from payroll. If it is not posted, the items
screen shows the row flagged nc=1 ('not recorded in Cure'). Idempotent: drops old nc rows first.
usage: add_nc_items.py [review.json]"""
import json,sys,re
p=sys.argv[1] if len(sys.argv)>1 else 'data/review_screens.json'
R=json.load(open(p))
R['items']=[r for r in R['items'] if not r.get('nc') and not r.get('via')]   # via rows are re-created below from the nc rows (keeps the script idempotent)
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
# --- Accountant reply 14 Dec 2026 + Cure check: November permission letters ---
# Deducted in November payroll through ABSENCE_DEDUCTION (GL 'خصم الغياب 11-2026'), not as item -7 -> via rows (not counted as items).
VIA={'4192':(23.33,'JV1-26/03270',23.0,'4192'),'4300':(31.86,'JV1-26/03270',64.0,'4300'),'4326':(17.28,'JV1-26/03269',17.0,'4326'),'4411':(44.44,'JV1-26/03269',89.0,'4411')}
for r in R['items']:
    if not r.get('nc') or r['mo']!='2026-11': continue
    st=r['st']
    if st in VIA:
        a,v,tot,_=VIA[st]
        r.pop('nc');r.pop('vf',None);r['via']=1;r['amt']=a;r['flag']='P';r['ls']='ok';r['vch']=v
        extra=' (يوم 07/11 وإذن 26/11 معًا)' if st=='4300' else (' (يوم 04/11 وإذن 23/11 معًا)' if st=='4411' else '')
        r['hn']={'en':'Deducted in November payroll inside the absence deduction (total %.2f SAR for the month%s), voucher %s. Not posted as item -7.'%(tot,'' if not extra else ', both permissions',v),
                 'ar':'مخصوم في مسير نوفمبر ضمن خصم الغياب (إجمالي الشهر %.2f ريال%s) بالقيد %s، وليس كبند -7.'%(tot,extra.replace(' (','، ').replace(')','') if extra else '',v)}
    elif st=='4374':
        r['mo']='2026-12';r['note']='إذن 2–4م يوم 30/11 (ساعتان) — وصل بعد مسير نوفمبر، يُخصم من راتب ديسمبر'
        r['hn']={'en':'Letter reached payroll after November was run; accountant confirms it will be deducted this month (December). Not yet in Cure.','ar':'الخطاب وصل بعد إغلاق مسير نوفمبر؛ أكد المحاسب أنه سيُخصم هذا الشهر (ديسمبر). لم يُسجَّل في Cure بعد.'}
    elif st=='4283':
        r['hn']={'en':'Employee left on 17 Nov 2026; settlement JV1-26/03272 (23 Nov) pays 17 days salary 2,550 in full with no permission deduction (2h45 is about 45.83 SAR). Accountant says it was taken in the dues sheet: confirm against the paid amount.','ar':'الموظفة انتهت خدمتها 17/11/2026؛ قيد التسوية JV1-26/03272 (23/11) سدّد راتب 17 يوم 2,550 كاملًا بلا خصم للإذن (ساعتان و45 دقيقة ≈ 45.83 ريال). يقول المحاسب إنه خُصم في ورقة المستحقات: يلزم مطابقته مع المبلغ المدفوع.'}
json.dump(R,open(p,'w'),ensure_ascii=False,indent=1)
print('nc rows',add,'total items',len(R['items']))
