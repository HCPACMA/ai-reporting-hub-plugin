def transform(d, A):
    out = dict(d)
    out['d'] = {b: {c: [[x[0], x[1], A.S(x[2])] for x in lst] for c, lst in m.items()} for b, m in d['d'].items()}
    out['s'] = {b: [[r[0], r[1], r[2]] + [A.S(v) for v in r[3:]] for r in rows] for b, rows in d['s'].items()}
    out['n'] = {k: A.text(v, money=False) for k, v in d['n'].items()}
    return out
