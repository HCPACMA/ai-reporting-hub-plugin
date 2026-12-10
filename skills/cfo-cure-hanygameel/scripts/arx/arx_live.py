#!/usr/bin/env python3
"""Rebuild DATA.arx.live (AR Audit - insurance payments, all 2026 receipt vouchers) from the PC pipeline result.
PC chain (folder AI Reporting HUB\\_arx_review): delta_<date>.py + merge_<date>.py -> scan_files.ps1 -> ocr.py 4 / ocr2.py -> match.py,
then dump arx_results.json to _tmp/res_min.json (fields v br status date acct payer amt nfiles entry_user desc narr_month level issues notes) and stage it.
Usage: python3 arx_live.py <Desk.html> <res_min.json> <asof>
Mapping (reverse-engineered 10 Dec 2026 from the 5 Dec live layer, identical for all 1,131 rows):
 level سليم -> sev 0 ; ملاحظة -> notes split on ' | ' each {code note, sev 1} ; راجع يدويًا -> issues: 'لا يوجد مرفق' -> noproof sev 3, 'يتجاوز المطالبة' -> month sev 2.
 Open vouchers (status O) are 'under audit' (note 'القيد غير مرحل (O)'), never a finding."""
import sys, re, json
html, rf, asof = sys.argv[1:4]
S = open(html, encoding='utf8').read()
m = re.search(r'DATA\.arx\s*=\s*', S); d, e = json.JSONDecoder().raw_decode(S[m.end():]); e += m.end()
BR = {'Riyadh': 'RUH', 'BUR1': 'BUR1', 'BUR2': 'BUR2', 'Rafha': 'RAF'}
rows = []
for x in json.load(open(rf)):
    iss = []
    if x['level'] == 'راجع يدويًا':
        for t in [s.strip() for s in (x['issues'] or '').split(' | ') if s.strip()]:
            if 'لا يوجد مرفق' in t: iss.append({'code': 'noproof', 'sev': 3, 'en': t})
            elif 'يتجاوز المطالبة' in t: iss.append({'code': 'month', 'sev': 2, 'en': t})
            else: iss.append({'code': 'review', 'sev': 2, 'en': t})
    for t in [s.strip() for s in (x['notes'] or '').split(' | ') if s.strip()]:
        iss.append({'code': 'note', 'sev': 1, 'en': t})
    rows.append({'v': x['v'], 'br': BR[x['br']], 'st': x['status'], 'dt': x['date'], 'sub': x['acct'], 'cust': x['payer'], 'amt': x['amt'],
                 'att': x['nfiles'], 'user': x['entry_user'], 'desc': x['desc'], 'pv': x['narr_month'], 'iss': iss, 'sev': max([i['sev'] for i in iss] or [0])})
rows.sort(key=lambda r: (-r['sev'], r['v']))
old = {r['v']: r for r in d['live']['rows']}
d['live'] = {'asOf': asof, 'from_': d['live'].get('from_', '2026-01-01'), 'rows': rows,
             'summary': {'n': len(rows), 'open': sum(1 for r in rows if r['st'] == 'O'), 'flagged': sum(1 for r in rows if r['sev'] >= 2), 'amt': round(sum(r['amt'] for r in rows))}}
d['asOf'] = asof
GM = {'100014','100016','100017','100019','100183','100140','100160','100177','100189'}     # GlobeMed accounts (match.py GROUP)
up = [{'br': r['br'], 'sub': r['sub'], 'ins': r['cust'], 'm': r['pv'], 'rep': r['v'], 'held': 'Open (O) — under audit', 'amt': r['amt']} for r in rows if r['st'] == 'O' and r['sub'] in GM]
d['unposted'] = {'asOf': asof, 'mode': 'live', 'rows': up, 'total': round(sum(x['amt'] for x in up), 2)}
S = S[:m.end()] + json.dumps(d, ensure_ascii=False, separators=(',', ':')) + S[e:]
open(html, 'w', encoding='utf8').write(S)
new = [r['v'] for r in rows if r['v'] not in old]; gone = [v for v in old if v not in {r['v'] for r in rows}]
chg = [r['v'] for r in rows if r['v'] in old and (old[r['v']]['sev'] != r['sev'] or old[r['v']]['st'] != r['st'])]
print('live', d['live']['summary'], '| new', len(new), '| removed', gone, '| changed', chg)
