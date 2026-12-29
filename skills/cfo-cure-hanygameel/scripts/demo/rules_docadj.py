"""docadj (report adjustments of Doctor Monthly): money scaled, voucher numbers and amounts of the notes removed."""
import re
def transform(d, A):
    S = A.S; o = []
    for x in d:
        x = dict(x)
        if 'amt' in x: x['amt'] = S(x['amt'])
        if 'pay' in x: x['pay'] = {m: p[:3] + [S(p[3])] for m, p in x['pay'].items()}
        if isinstance(x.get('emp'), dict): x['emp'] = {s: {m: S(v) for m, v in e.items()} for s, e in x['emp'].items()}
        if 'act' in x: x['act'] = {m: {k: r[:2] + [S(v) for v in r[2:8]] + r[8:] for k, r in g.items()} for m, g in x['act'].items()}
        if x['t'] == 'shift': x['note'] = 'November commission is booked in December and is shown in November.'; x['ar'] = 'نسبة نوفمبر مسجلة في ديسمبر ومعروضة في نوفمبر.'
        o.append(x)
    return o
