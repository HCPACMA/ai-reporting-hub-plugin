MONEY = [8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 22, 23, 24]
def transform(d, A):
    out = dict(d)
    rows = []
    for r in d['rows']:
        r = list(r)
        for i in MONEY: r[i] = A.S(r[i])
        r[2] = A.names(r[2]); r[3] = A.names(r[3]); r[5] = A.names(r[5])
        rows.append(r)
    out['rows'] = rows
    out['bd'] = {A.names(k): v for k, v in d['bd'].items()}
    return out
