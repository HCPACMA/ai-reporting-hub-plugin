"""arprice: {cus, svc, tar, tot:[[br,m,cus,lines,invoices,value]], L:[[br,cus,day,inv,svc,qty,list,billed,contract,finding,tariff,contract]]} -> prices scaled, counts kept.
Insurers keep their names; other companies (group 1: families, charities, employers) become 'Company <code>'."""
def transform(d, A):
    out = dict(d)
    out['cus'] = [[c[0], f'Company {c[0]}' if c[2] == '1' else A.names(c[1]), c[2], A.names(c[3])] for c in d['cus']]
    corp = {c[0] for c in d['cus'] if c[2] == '1'}
    out['tar'] = {k: (A.names(v) if any(w in v.upper() for w in ('NEW', 'INSUR', 'CARE', 'MED', 'LIST', 'CASH')) else 'Company price list') for k, v in d['tar'].items()}
    out['tot'] = [t[:5] + [A.S(t[5])] for t in d['tot']]
    out['L'] = [l[:6] + [A.S(l[6]), A.S(l[7]), None if l[8] is None else A.S(l[8])] + l[9:] for l in d['L']]
    return out
