def transform(d, A):
    out = dict(d)
    out['cust'] = [[c[0], A.names(c[1]), c[2], A.names(c[3]), A.names(c[4]) if c[4] else c[4], c[5], c[6]] for c in d['cust']]
    out['lines'] = [[l[0], l[1], l[2], l[3], l[4], A.S(l[5]), A.S(l[6]), A.S(l[7]), A.S(l[8]), A.text(l[9], money=True) if l[9] else l[9], A.text(l[10], money=False) if l[10] else l[10]] for l in d['lines']]
    if d.get('chk'): out['chk'] = {c: [k[0]] + [A.S(v) for v in k[1:]] for c, k in d['chk'].items()}   # was left unscaled until 27 Dec 2026
    return out
