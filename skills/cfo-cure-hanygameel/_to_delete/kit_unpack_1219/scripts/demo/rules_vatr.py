import re
from smart import txt
_AR = re.compile(r'[ء-ي]')
def transform(d, A):
    S, D = A.S, A.digits
    sc = lambda x: [S(v) for v in x]
    d['ret'] = {b: {ym: {bx: sc(v) for bx, v in m.items()} for ym, m in y.items()} for b, y in d['ret'].items()}
    d['tb'] = {b: {a: {ym: sc(v) for ym, v in m.items()} for a, m in ac.items()} for b, ac in d['tb'].items()}
    d['adj'] = {b: {ym: {k: S(v) for k, v in m.items()} for ym, m in y.items()} for b, y in d['adj'].items()}
    d['names'] = {k: A.names(v) for k, v in d['names'].items()}
    d['note'] = A.text(d['note'], money=True)
    for r in d['inv']:
        r[2] = D(r[2]); r[7] = A.names(r[7])
        for i in (8, 9, 10, 11): r[i] = S(r[i])
    for r in d['cm']:
        r[2] = A.names(r[2]); r[3] = S(r[3]); r[4] = S(r[4])
    for r in d['dif']:
        r[2] = A.names(r[2])
        for i in range(4, 13): r[i] = S(r[i])
    d['cg'] = {k: A.names(v) for k, v in d['cg'].items()}
    z = d['zat']
    for r in z['agg']:
        r[13] = S(r[13]); r[14] = S(r[14])
    for r in z['prob']:
        r[1] = D(r[1]); r[11] = S(r[11]); r[12] = S(r[12])
        for i in (13, 14):
            if isinstance(r[i], str): r[i] = txt(r[i], A, money=False)
    for r in z.get('unsent', []):
        r[3] = S(r[3])
    return d
