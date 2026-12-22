def transform(d, A):
    rows = []
    for r in d['rows']:
        r = list(r); r[5] = A.S(r[5]); r[6] = A.S(r[6]); rows.append(r)
    return {'rows': rows, 'nm': {k: A.names(v) for k, v in d['nm'].items()}, 'gp': {k: A.names(v) for k, v in d['gp'].items()}}
