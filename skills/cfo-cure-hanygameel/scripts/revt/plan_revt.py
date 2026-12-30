#!/usr/bin/env python3
"""Revenue trail (DATA.revt): plan for run_plan_win.py. usage: plan_revt.py <out dir> <year> <last day YYYY-MM-DD> [first month 1..12]
Jobs per branch x month: inv (invoices), rfd (refunds), zx (tax invoices not accepted by ZATCA). Per branch x year: shf (shift -> receipt voucher),
rcl (receipt voucher lines per shift), hs (HS revenue vouchers by account), oth (other vouchers touching 41/42), ctl (control accounts), vmm (voucher master), con (contracts->customer), sts (invoice status / voucher counts)."""
import sys, os, json, datetime as dt
out, Y, asof = sys.argv[1], int(sys.argv[2]), sys.argv[3]; m0 = int(sys.argv[4]) if len(sys.argv) > 4 else 1
end = dt.date.fromisoformat(asof) + dt.timedelta(days=1)
os.makedirs(out + '/sql', exist_ok=True); P = []
BR = [('01', 'Riyadh'), ('02', 'BUR1'), ('03', 'BUR2'), ('04', 'Rafha')]
def add(job, sql):
    for b, n in BR:
        open(f'{out}/sql/{job}.sql', 'w', encoding='utf8').write(sql); P.append(dict(job=job, br=b, branch=n, sql=f'sql/{job}.sql', fmt='json'))
SQ = {k: open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'sql', 'revt', k + '.sql'), encoding='utf8').read() for k in ('inv', 'rfd', 'zx', 'shf', 'rcl', 'hs', 'oth', 'ctl', 'vmm', 'sts', 'arc', 'seq', 'sub')}
for k in ('shf', 'hs', 'oth', 'ctl', 'vmm', 'rcl', 'sts', 'arc', 'seq', 'sub'): add(k, SQ[k].replace('{D0}', f'{Y}-01-01').replace('{D1}', str(end)))
for m in range(m0, 13):
    a = dt.date(Y, m, 1); b = dt.date(Y + m // 12, m % 12 + 1, 1)
    if a >= end: break
    b = min(b, end)
    for k in ('inv', 'rfd', 'zx'): add(f'{k}{Y%100:02d}{m:02d}', SQ[k].replace('{D0}', str(a)).replace('{D1}', str(b)))
json.dump(dict(items=P), open(out + '/plan.json', 'w')); print(len(P), 'items')
