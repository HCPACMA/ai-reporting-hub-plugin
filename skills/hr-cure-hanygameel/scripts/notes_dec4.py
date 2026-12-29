#!/usr/bin/env python3
"""29 Dec 2026 notes update: E07, E09 revised; E11, E12 added (idempotent)."""
import json, os, datetime as dt
P = 'data/payroll_notes.json'
N = json.load(open(P, encoding='utf8')); notes = N['notes']
base = os.path.expanduser('~/mnt/القرارت الادارية والأجازات اعتبارا من 01-03-2024/2026')
ex = next(n for n in notes if n['id'] == 'E07')['people'][0]['paths'][0]['win']
pre = ex[:ex.index('12-2026')]
def path(rel, last=True):
    mt = dt.datetime.fromtimestamp(os.path.getmtime(os.path.join(base, rel))).strftime('%Y-%m-%d %H:%M')
    return dict(rel=rel, win=pre + rel.replace('/', '\\'), lbl=os.path.basename(rel), mt=mt, cx=False, last=last)
def person(code, name, *rels): return dict(code=code, name=name, paths=[path(r, i == len(rels) - 1) for i, r in enumerate(rels)])
def mk(id_, pri, cat, emp, t, d, x, people, owner=('Payroll', 'الرواتب')):
    return dict(id=id_, month='2026-12', src='decadmin', cat=cat, pri=pri, emp=emp, amt=None, t=dict(en=t[0], ar=t[1]), d=dict(en=d[0], ar=d[1]), status='open', x=dict(en=x[0], ar=x[1]), owner=dict(en=owner[0], ar=owner[1]), closedIn=None, people=people)
notes[:] = [n for n in notes if n['id'] not in ('E11', 'E12')]
e7 = next(n for n in notes if n['id'] == 'E07')
e7['d'] = dict(en="Row still shows absence 2,667 (25 days) after the corrected letter of 27 Dec, which keeps start of work at 17 Dec 2026 (arrived 22 Nov; basic 3,200 + Friday 500 + food 300 + reward 1,000). Absence for 1 to 16 Dec is 16 days = 1,707, so the row is over-deducted by about 960. The earlier unexplained item 28 is gone; the row now carries loan item -1 of 1,065.", ar="الصف ما زال يُظهر غيابًا 2,667 (25 يومًا) رغم الخطاب المعدّل 27/12 الذي يثبّت المباشرة 17/12/2026 (وصلت 22/11؛ أساسي 3,200 + جمعة 500 + طعام 300 + مكافأة 1,000). الغياب من 1 إلى 16/12 هو 16 يومًا = 1,707 فالصف مخصوم زيادة بنحو 960. بند 28 غير المفسَّر اختفى والصف يحمل الآن بند سلفة -1 بقيمة 1,065.")
e7['x'] = dict(en="Reduce absence to 16 days (1,707) and confirm the 1,065 loan item before the December payroll is approved.", ar="خفض الغياب إلى 16 يومًا (1,707) وتأكيد بند السلفة 1,065 قبل اعتماد رواتب ديسمبر.")
e7['people'][0]['paths'].append(path('12-2026/27-12-2026/6164 - بعد التعديل.pdf'))
for p in e7['people'][0]['paths']: p['last'] = p['rel'].endswith('بعد التعديل.pdf')
e9 = next(n for n in notes if n['id'] == 'E09')
e9['emp'] = '4220'
e9['t'] = dict(en="Annual leave of 4220 (7 to 27 Jan 2027) is still not in Cure", ar="إجازة 4220 السنوية (7–27 يناير 2027) غير مسجلة في Cure بعد")
e9['d'] = dict(en="3038, 3145, 4309, 4409 and 3108 leaves were entered since 23 Dec and match the letters. Only the annual leave of 4220 (7 to 27 Jan 2027, last day 6 Jan) has no leave record.", ar="إجازات 3038 و3145 و4309 و4409 و3108 سُجلت منذ 23/12 وتطابق الخطابات. تبقى إجازة 4220 السنوية (07–27/01/2027، آخر يوم 06/01) بلا سجل في Cure.")
e9['x'] = dict(en="Enter the leave in Cure before 7 Jan.", ar="تسجيل الإجازة في Cure قبل 07/01.")
e9['people'] = [p for p in e9['people'] if p['code'] == '4220']
notes.append(mk('E11', 'H', 'att', '4330, 4375', ("Corrected lateness letters of 28 Dec change the December deduction for 4330 and 4375", "الخطابات المعدّلة 28/12 تغيّر خصم ديسمبر للموظفين 4330 و4375"),
  ("4330: corrected letters give 75% for 7 Dec and 50% for 10 Dec (175 total on a daily wage of 140); Cure absence 280 = 02/12 emergency day (140) plus 50% + 50%, so 07/12 needs +35. 4375: corrected letter gives 50% (67) for 7 Dec but Cure deducted about 100 (75%); also the 22 to 23 Dec emergency leave (2 days, about 267) is entered as leave but not in the absence amount. 4039, 4090 and 4286 corrected letters agree with Cure (204, 130, 47).", "4330: الخطابان المعدلان 75% ليوم 07/12 و50% ليوم 10/12 (175 على يومية 140)؛ غياب Cure 280 = يوم اضطرارية 02/12 (140) + 50% + 50% فيلزم +35 ليوم 07/12. 4375: الخطاب المعدّل 50% (67) ليوم 07/12 بينما خصم Cure نحو 100 (75%)؛ وإجازة 22–23/12 الاضطرارية (يومان ≈ 267) مسجّلة كإجازة ولا تظهر في مبلغ الغياب. خطابات 4039 و4090 و4286 المعدلة تتفق مع Cure (204 و130 و47)."),
  ("Recalculate payroll for 4330 and 4375 after correcting the steps and entering the two emergency days.", "إعادة احتساب راتبي 4330 و4375 بعد تصحيح النسبتين وإدخال يومي الاضطرارية."),
  [person('4330', 'رهف العتيبي', ' 12-2026/خطابات معدلة 28-12-2026/4330 رهف العتيبي - تأخير 07-12 (معدل).jpg'.strip(), '12-2026/خطابات معدلة 28-12-2026/4330 رهف العتيبي - تأخير 10-12 (معدل).jpg'),
   person('4375', 'هيفاء ابو ثنين', '12-2026/خطابات معدلة 28-12-2026/4375 هيفاء ابو ثنين - تأخير 07-12 (معدل).jpg', '12-2026/28-12-2026/4375.pdf')]))
notes.append(mk('E12', 'L', 'att', '4404, 6010, 6367, 4316, 4310, 6023, 4286', ("Smaller points from the 23 to 28 Dec letters", "ملاحظات أصغر من خطابات 23–28 ديسمبر"),
  ("4404 ended probation (last day 21 Dec) with no December row and no settlement yet. 6010: permission of 6 hours dated 08/10/2026 (odd date) to be deducted in December; Cure absence 212 vs about 174 to 195 expected for 6 + 3 hours. 6367: one emergency day on 23 Dec but Cure absence 190 vs about 133. 4316: 3-hour permission, Cure 78 vs about 44 to 50. 4310: 2-hour permission cannot be separated from the 1,703 absence that includes 11 annual-leave days. 6023: Cure leave starts 02/01 and ends 31/01, letter says 03/01 to 01/02. File 24-12/4286.pdf is a copy of the 4192 letter and 28-12/4192 - مكرر is a duplicate.", "4404 انتهت تجربتها (آخر يوم 21/12) بلا صف في ديسمبر ولا قيد تسوية بعد. 6010: إذن 6 ساعات بتاريخ 08/10/2026 (تاريخ غير معتاد) يُخصم في ديسمبر؛ غياب Cure 212 مقابل نحو 174–195 لـ6+3 ساعات. 6367: يوم اضطراري 23/12 وغياب Cure 190 مقابل نحو 133. 4316: إذن 3 ساعات وCure 78 مقابل نحو 44–50. 4310: لا يمكن فصل إذن الساعتين عن غياب 1,703 الذي يشمل 11 يوم إجازة سنوية. 6023: إجازة Cure من 02/01 إلى 31/01 والخطاب 03/01 إلى 01/02. ملف 24-12/4286.pdf نسخة من خطاب 4192 و«4192 - مكرر» نسخة مطابقة."),
  ("Check each amount in Cure, enter the 4404 settlement, rename or remove the duplicate files.", "مطابقة كل مبلغ في Cure وقيد تسوية 4404 وتصحيح أو حذف الملفين المكررين."),
  [person('4404', 'منيره السبيعي', '12-2026/23-12-2026/4404.pdf'), person('6010', 'Elaine Madrona Bacan', '12-2026/28-12-2026/6010.pdf'), person('6367', 'دينا ياسر', '12-2026/26-12-2026/6367.pdf'), person('4316', 'ريم الحربي', '12-2026/23-12-2026/4316.pdf'), person('4310', 'رحاب عيد راكان', '12-2026/27-12-2026/4310.pdf'), person('6023', 'ماري كريس بابلو', '12-2026/28-12-2026/6023.pdf'), person('4286', 'منيفه الشمري', '12-2026/24-12-2026/4286.pdf', '12-2026/خطابات معدلة 28-12-2026/4286 منيفه الشمري - إذن 02-12 (معدل).jpg')]))
json.dump(N, open(P, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(len(notes), 'notes')
