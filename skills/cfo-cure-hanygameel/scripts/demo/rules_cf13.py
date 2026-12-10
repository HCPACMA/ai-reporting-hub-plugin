"""cf13 (13-week cash flow): money everywhere except ratios/lags/shares/dates; lease names via txt."""
from smart import txt
def transform(d, A):
    S = A.S; o = dict(d)
    c = d['cash']; o['cash'] = {'total': S(c['total']), 'accts': [[a[0], a[1], S(a[2]), a[3]] for a in c['accts']], 'boxes': {k: S(v) for k, v in c['boxes'].items()}}
    o['hist'] = {k: {b: [S(x) for x in s] for b, s in v.items()} for k, v in d['hist'].items()}
    def cu(x):
        y = dict(x); y['n'] = A.names(x['n'])
        for k in ('bal', 'cr', 'bill', 'nov', 'rec6'):
            if isinstance(y.get(k), (int, float)): y[k] = S(y[k])
        y['open'] = [[m, S(a)] for m, a in x['open']]
        return y
    o['ar'] = {k: [cu(x) for x in v] for k, v in d['ar'].items()}
    o['unalloc'] = S(d['unalloc'])
    o['lease'] = [[l[0], l[1], l[2], txt(l[3], A, money=False), S(l[4]), txt(l[5], A, money=False)] for l in d['lease']]
    o['loan'] = {k: (S(v) if k in ('bal', 'inst', 'int') else v) for k, v in d['loan'].items()}
    return o
