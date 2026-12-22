"""docm (Doctor Monthly Analysis): act[org][C|R|A][m] = [patients, visits, 6 category amounts (money), 6 category qty]; exp money;
pay[org][m] = [lines, nurses, doctors, doctor basic salary (money)]; emp [id, name, type, salary series]; ph/sal money; hr/names kept."""
def transform(d, A):
    S = A.S; o = dict(d)
    o['act'] = {org: {k: [[r[0], r[1]] + [S(x) for x in r[2:8]] + r[8:] if r else r for r in rows] for k, rows in v.items()} for org, v in d['act'].items()}
    o['exp'] = {org: {ac: [S(x) for x in s] for ac, s in v.items()} for org, v in d['exp'].items()}
    o['pay'] = {org: [p[:3] + [S(p[3])] + p[4:] if p else p for p in v] for org, v in d['pay'].items()}
    o['emp'] = {org: [[e[0], A.person(e[1], 'emp'), e[2], [S(x) for x in e[3]]] + e[4:] for e in v] for org, v in d['emp'].items()}
    o['ph'] = {org: {k: [S(x) for x in s] for k, s in v.items()} for org, v in d['ph'].items()}
    o['sal'] = {org: [S(x) for x in v] for org, v in d['sal'].items()}
    return o
