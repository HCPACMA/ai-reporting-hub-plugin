#!/usr/bin/env python3
"""Step before receipts_from_pull (added 21 Dec 2026): pick out PERIOD settlement payments and rejection CLOSURES so they are not
forced onto one narration month. Usage: python3 split_period.py <ar_cm.json> <ar_jv.json> '<created after>' <period.json> <skip.txt> [already-applied receipts.json]
- CM narration with «تصفية|ضريبة» and «عن الفترة من <شهر> <سنة> الى <شهر> <سنة>» -> period payment (col pay) over those months, branch = DB branch.
- JV narration with «اقفال مرفوضات» -> closure (col rej) over every open line of the customer, all branches pro-rata; arrstl on DB branch.
- skip.txt = vouchers to pass to receipts_from_pull as skip (period/closure + already applied).
Then: receipts_from_pull ... $(cat skip.txt) -> roll_arstm -> roll_arrstl -> apply_period.py <Desk> period.json <asof> -> tie_ar.py."""
import sys, re, json
cmf, jvf, after, pf, sf = sys.argv[1:6]
done = {r[5] for r in json.load(open(sys.argv[6]))} if len(sys.argv) > 6 else set()
BR = {'الرياض': 'Riyadh', 'بريدة 1': 'BUR1', 'بريدة 2': 'BUR2', 'رفحاء': 'Rafha'}
MO = {'يناير': 1, 'فبراير': 2, 'مارس': 3, 'ابريل': 4, 'أبريل': 4, 'مايو': 5, 'يونيو': 6, 'يوليو': 7, 'اغسطس': 8, 'أغسطس': 8, 'سبتمبر': 9, 'اكتوبر': 10, 'أكتوبر': 10, 'نوفمبر': 11, 'ديسمبر': 12}
def ld(f):
    x = json.load(open(f)); return json.loads(x['result']) if isinstance(x, dict) else x
cm = ld(cmf); jv = ld(jvf); per = []; skip = set(done)
pat = re.compile(r'عن الفترة من\s+(\S+)\s+(\d{4})\s*م?\s+(?:الى|إلى|الي)\s+(\S+)\s+(\d{4})')
for x in cm:
    if x['v'] in done or x['st'] == 'C' or x['cr'] < after: continue
    m = pat.search(x['ds'])
    if m and re.search('تصفية|ضريبة', x['ds']):
        f = f"{m.group(2)}-{MO[m.group(1)]:02d}"; t = f"{m.group(4)}-{MO[m.group(3)]:02d}"
        per.append({'sub': x['s'], 'br': BR[x['_branch']], 'dbbr': BR[x['_branch']], 'from': f, 'to': t, 'amt': float(x['amt']), 'col': 'pay', 'v': x['v'], 'd': x['d'], 'note': f'سداد تصفية/ضريبة عن الفترة {f} حتى {t}'})
        skip.add(x['v'])
for x in jv:
    if x['v'] in done or x['st'] == 'C' or x['c'] < after: continue
    if 'اقفال مرفوضات' in x['ds'] or 'إقفال مرفوضات' in x['ds']:
        per.append({'sub': x['s'], 'br': '*', 'dbbr': BR[x['_branch']], 'from': None, 'to': None, 'amt': round(float(x['cr']) - float(x['dr']), 2), 'col': 'rej', 'v': x['v'], 'd': x['d'], 'note': 'إقفال مرفوضات (موزع على الفروع بنسبة المتبقي)'})
        skip.add(x['v'])
json.dump(per, open(pf, 'w'), ensure_ascii=False, indent=0); open(sf, 'w').write(' '.join(sorted(skip)))
for p in per: print(p['v'], p['sub'], p['br'], p['from'], p['to'], p['amt'], p['col'])
