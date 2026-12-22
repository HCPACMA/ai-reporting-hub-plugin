#!/usr/bin/env python3
"""Turn the p2 AR pulls (ar_cm = BR receipts on 1240007, ar_jv = JV lines on 1240007) into receipts.json for roll_arstm.py / roll_arrstl.py.
Usage: python3 receipts_from_pull.py <ar_cm.json> <ar_jv.json> <created_after 'YYYY-MM-DD HH:MI'> <out.json> [skip voucher ...]
Month = month named in the narration (Arabic month + year); branch = database of the voucher. JV credit = receipt/credit note (+), JV debit = reversal (-).
Prints every row so the run log shows what was applied; rows whose month cannot be read abort."""
import sys, json, re
cmf, jvf, after, out = sys.argv[1:5]; skip = set(sys.argv[5:])
BR = {'الرياض': 'Riyadh', 'بريدة 1': 'BUR1', 'بريدة 2': 'BUR2', 'رفحاء': 'Rafha'}
MON = {'يناير': 1, 'فبراير': 2, 'مارس': 3, 'ابريل': 4, 'أبريل': 4, 'إبريل': 4, 'مايو': 5, 'يونيو': 6, 'يونيه': 6, 'يوليو': 7, 'يوليه': 7, 'اغسطس': 8, 'أغسطس': 8,
       'سبتمبر': 9, 'اكتوبر': 10, 'أكتوبر': 10, 'نوفمبر': 11, 'ديسمبر': 12}
def ym(ds):
    m = re.search(r'(' + '|'.join(MON) + r')\s*(\d{4})', ds)
    if m: return f'{m.group(2)}-{MON[m.group(1)]:02d}'
    m = re.search(r'FROM\s+\d\d-(\d\d)-(\d{4})', ds)
    if m: return f'{m.group(2)}-{m.group(1)}'
    raise SystemExit('month not found: ' + ds)
rows = []
JV = json.loads(json.load(open(jvf))['result']); byv = {x['v']: x for x in JV}
def ymx(x):   # a reversal 'REVERSAL OF ... VOUCHER JV1-26/03482' takes the month of the voucher it reverses
    m = re.search(r'VOUCHER\s+(\S+)', x['ds'])
    return ym(byv[m.group(1)]['ds']) if m and m.group(1) in byv and 'REVERSAL' in x['ds'].upper() else ym(x['ds'])
for x in json.loads(json.load(open(cmf))['result']):
    if x['cr'] <= after or x['v'] in skip or x['st'] == 'C': continue
    rows.append([x['s'], BR[x['_branch']], ym(x['ds']), round(float(x['amt']), 2), x['d'], x['v']])
for x in JV:
    if x['c'] <= after or x['v'] in skip or x['st'] == 'C': continue
    amt = round(float(x['cr'] or 0) - float(x['dr'] or 0), 2)
    rows.append([x['s'], BR[x['_branch']], ymx(x), amt, x['d'], x['v']])
json.dump(rows, open(out, 'w'), ensure_ascii=False)
for r in rows: print(*r)
print(len(rows), 'rows', round(sum(r[3] for r in rows), 2))
