"""drev: {d0, asof, days, o:{clinic:{r:[[day, cash, cashPh, ins, insPh, v1..v4]], a:[[day, spec, net, qty]]}}} -> money scaled, counts kept"""
def transform(d, A):
    o = {c: {'r': [[r[0]] + [A.S(x) for x in r[1:5]] + r[5:] for r in v['r']], 'a': [[a[0], a[1], A.S(a[2]), a[3]] for a in v['a']]} for c, v in d['o'].items()}
    return {**d, 'o': o}
