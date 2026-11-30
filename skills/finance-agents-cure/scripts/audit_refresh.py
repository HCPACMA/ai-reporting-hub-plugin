#!/usr/bin/env python3
"""Desk Refresh Auditor - static part.
usage: python3 audit_refresh.py [page.html] [YYYY-MM-DD today] [last_refresh_ts 'YYYY-MM-DD HH:MM']
 1. every DATA.<key> block: latest date inside it (as-of) vs today  -> STALE if older than 1 day (months-only keys judged on month)
 2. every Desk screen (SECTIONS) and the DATA keys it reads (approximate: keys referenced near its sec-<id> code)
 3. prints the modified-voucher SQL (UPDATE_DATE) that the agent must run on every branch through cure_run_query
Exit 0 always; the report is the product (audit/report_<today>.md)."""
import re, sys, json, datetime, os
page = sys.argv[1] if len(sys.argv)>1 else '/home/claude/work/desk_full.html'
today = datetime.date.fromisoformat(sys.argv[2]) if len(sys.argv)>2 else datetime.date.today()
since = sys.argv[3] if len(sys.argv)>3 else (today-datetime.timedelta(days=1)).isoformat()+' 00:00'
S = open(page, encoding='utf-8').read(); L = S.split('\n')
keys = {}
for l in L:
    m = re.match(r'DATA\.(\w+) = ', l)
    if m: keys[m.group(1)] = l
rD = re.compile(r'20\d\d-[01]\d-[0-3]\d'); rM = re.compile(r'"(20\d\d-[01]\d)"')
def asof(txt):
    best = None
    for d in set(rD.findall(txt)):
        try: dd = datetime.date.fromisoformat(d)
        except: continue
        if dd <= today and (best is None or dd > best): best = dd
    mm = None
    for m in set(rM.findall(txt)):
        y, mo = int(m[:4]), int(m[5:])
        if (y, mo) <= (today.year, today.month) and (mm is None or (y, mo) > mm): mm = (y, mo)
    return best, mm
rows = []
for k, l in sorted(keys.items()):
    d, m = asof(l[:len(l)])
    age = (today-d).days if d else None
    st = 'NO-DATE' if (d is None and m is None) else ('OK' if (age is not None and age <= 1) else ('MONTH-ONLY ' + ('%04d-%02d' % m if m else '') if d is None else 'STALE'))
    rows.append((k, d.isoformat() if d else '', '%04d-%02d' % m if m else '', age, st, len(l)))
secs = re.findall(r"\{id:'([\w-]+)', label:'([^']+)'", S[S.find('const SECTIONS'):][:12000])
def reads(sid):
    ks = set()
    for m in re.finditer(r"sec-%s\b" % re.escape(sid), S):
        w = S[max(0, m.start()-4000): m.start()+8000]
        ks |= set(re.findall(r'DATA\.(\w+)', w))
    return sorted(k for k in ks if k in keys)
out = ['# Desk refresh audit · %s' % today, '', 'Modified-voucher window: UPDATE_DATE >= %s' % since, '', '## DATA blocks', '', '| key | latest day | latest month | age d | status | bytes |', '|---|---|---|---|---|---|']
for r in rows: out.append('| ' + ' | '.join(str(x) for x in r) + ' |')
bad = {r[0] for r in rows if r[4] == 'STALE'}
out += ['', '## Screens (approximate key map)', '', '| screen | label | keys read | stale keys |', '|---|---|---|---|']
for sid, lab in secs:
    ks = reads(sid); sk = [k for k in ks if k in bad]
    out.append('| %s | %s | %s | %s |' % (sid, lab, ' '.join(ks), ' '.join(sk) or '-'))
out += ['', '## Modified-voucher SQL (run per branch, ALL)', '', 'See modcheck_sql() in modcheck.py; replace {SINCE}.']
os.makedirs(os.path.join(os.path.dirname(__file__), 'audit'), exist_ok=True)
fn = os.path.join(os.path.dirname(__file__), 'audit', 'report_%s.md' % today)
open(fn, 'w', encoding='utf-8').write('\n'.join(out))
print('\n'.join(out[:6])); print('stale:', sorted(bad)); print('no-date:', [r[0] for r in rows if r[4] == 'NO-DATE']); print('month-only:', [(r[0], r[2]) for r in rows if r[4].startswith('MONTH')]); print('report ->', fn)
