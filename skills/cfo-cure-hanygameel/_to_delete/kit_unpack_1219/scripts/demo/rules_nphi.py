from smart import txt
def transform(d, A):
    S, D = A.S, A.digits
    d['seller'] = A.names(d['seller'])
    for r in d['inv']:
        for k in ('net', 'vat', 'ap', 'pay', 'payO', 'tot'): r[k] = S(r[k])
        for k in ('acc', 'pays'):
            for e in r[k]:
                for i, v in enumerate(e):
                    if isinstance(v, (int, float)) and not isinstance(v, bool): e[i] = S(v)
    for p in d['pdf']:
        for k in ('unit', 'disc', 'net', 'vat', 'tot', 'due_amt', 'd_net', 'd_tot'):
            if k in p: p[k] = S(p[k])
        p['buyer'] = A.names(p['buyer']); p['seller'] = A.names(p['seller'])
        p['city'] = A.names(p['city'])
    for a in d['act']:
        for k in ('co', 'net', 'gross', 'fee', 'perClaim', 'estClaim', 'estPct'): a[k] = S(a[k])
        for t in a['types'].values():
            for st in t.values():
                st[1] = S(st[1]); st[2] = S(st[2]); st[3] = S(st[3])
    d['medClaim'] = S(d['medClaim'])
    for m, rows in d['ins'].items():
        for r in rows:
            r[0] = r[0]; r[4] = S(r[4]); r[5] = S(r[5])
    for m, rows in d['clm'].items():
        for r in rows:
            r[3] = D(str(r[3]))
            for i in (8, 9, 10, 11): r[i] = S(r[i])
    d['subs'] = {k: A.names(v) for k, v in d['subs'].items()}
    return d
