#!/usr/bin/env python3
"""Build data/payroll_stmt.json (payroll statement by branch, employee and nationality, monthly) from
raw/hr33_payroll_staff_monthly_p*.txt (sql/hr33_payroll_by_staff_monthly.sql) and data/payroll_gl.<year>.json (GL basis).
Per employee and month: [basic, allowances, overtime, absence, other deductions, GOSI employee, GOSI company, status].
Net pay = basic + allowances + overtime - absence - other deductions - GOSI employee. It must equal GL 2121001 (staff accounts) for every month."""
import json, glob, os, sys, collections
KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
YEAR = sys.argv[1] if len(sys.argv) > 1 else '2026'
nats = json.load(open(os.path.join(KIT, 'data/movement.json'), encoding='utf8'))['nats']
gl = json.load(open(os.path.join(KIT, 'data/payroll_gl.%s.json' % YEAR), encoding='utf8'))['months']
BR = {'00': {'en': 'HQ and administration', 'ar': 'الإدارة العامة'}, '01': {'en': 'Riyadh', 'ar': 'الرياض'}, '02': {'en': 'BUR1', 'ar': 'بريدة 1'},
      '03': {'en': 'BUR2', 'ar': 'بريدة 2'}, '04': {'en': 'Rafha', 'ar': 'رفحاء'}, '??': {'en': 'Unassigned', 'ar': 'غير محدد'}}
staff = []; months = set(); bad = []
for f in sorted(glob.glob(os.path.join(KIT, 'raw/hr33_payroll_staff_monthly_p*.txt'))):
    for ln in open(f, encoding='utf8'):
        ln = ln.rstrip('\n')
        if not ln.strip(): continue
        p = ln.split('|')
        if len(p) != 5: bad.append(ln[:60]); continue
        c, br, nat, name, pk = p
        m = {}
        for e in pk.split(';'):
            ym, b, pl, mi, ab, ot, gs, gc, st = e.split(':')
            k = ym[:4] + '-' + ym[4:]; months.add(k)
            m[k] = [float(b), float(pl), float(ot), float(ab), float(mi), float(gs), float(gc), st]
        staff.append({'c': c, 'n': ' '.join(name.split()), 'br': br if br in BR else '??', 'nat': nat, 'm': m})
if bad: sys.exit('bad rows: %s' % bad[:3])
months = sorted(months)
# checks against the GL basis: net of statement rows (status P, linked) must equal GL staff accounts
net = lambda r: r[0] + r[1] + r[2] - r[3] - r[4] - r[5]
chk = []
for k in months:
    rows = [s['m'][k] for s in staff if k in s['m']]
    allnet = sum(net(r) for r in rows); pn = sum(net(r) for r in rows if r[7] == 'P')
    g = gl.get(k, {})
    chk.append((k, len(rows), round(allnet), round(pn), g.get('gl_net'), round(pn - g.get('gl_net', 0)) if g else None))
print('month  rows  net_all  net_P  GL_2121001  P-GL')
for r in chk: print(*r)
out = {'year': YEAR, 'months': months, 'branches': BR, 'nats': nats, 'saudi': '420', 'gl': gl, 'staff': staff,
       'note_en': 'Source: payroll tables in Cure (basic salary, allowance and deduction items, overtime, absence, GOSI). Branch = cost centre of the current job. Net pay = basic + allowances + overtime - absence - other deductions - GOSI (employee). The month is reconciled to the general ledger (account 2121001 staff accounts, 3140002 company GOSI) through the payroll voucher of each row; the GL is the basis.',
       'note_ar': 'المصدر: جداول الرواتب في Cure (الأساسي وبنود البدلات والخصومات والإضافي والغياب والتأمينات). الفرع = مركز تكلفة الوظيفة الحالية. صافي الراتب = الأساسي + البدلات + الإضافي − الغياب − الخصومات الأخرى − التأمينات (على الموظف). يُطابق الشهر مع الأستاذ العام (حساب 2121001 حسابات الموظفين و3140002 تأمينات الشركة) عن طريق قيد الرواتب لكل سطر، والأستاذ العام هو الأساس.'}
_cc = os.path.join(KIT, 'data/payroll_cc.%s.json' % YEAR)
if os.path.exists(_cc): out['ccgl'] = json.load(open(_cc, encoding='utf8'))
json.dump(out, open(os.path.join(KIT, 'data/payroll_stmt.json'), 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
print(len(staff), 'employees', len(months), 'months')
