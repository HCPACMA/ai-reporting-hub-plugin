"""unalloc (1240005): amounts money; bank narration masked (refs/IBAN) + money in text scaled."""
from smart import txt
def transform(d, A):
    o = dict(d); S = A.S
    o['bydb'] = {k: [S(x) for x in v] for k, v in d['bydb'].items()}
    o['tot'] = {k: S(v) for k, v in d['tot'].items()} if isinstance(d.get('tot'), dict) else d.get('tot')
    rows = []
    for r in d['rows']:
        r = dict(r); r['a'] = S(r['a']); r['ds'] = txt(r.get('ds'), A); r['p'] = txt(r.get('p'), A, money=False)
        if r.get('m'):
            m = dict(r['m']); m['ins'] = [[c, S(a)] for c, a in m.get('ins', [])]
            for k in list(m):
                if k in ('amt', 'a', 'tot'): m[k] = S(m[k])
            r['m'] = m
        for k in ('bd', 'pm'):
            if isinstance(r.get(k), (int, float)): r[k] = S(r[k])
        rows.append(r)
    o['rows'] = rows
    o['orph'] = [ (dict(x, a=S(x['a'])) if isinstance(x, dict) and 'a' in x else x) for x in d.get('orph', []) ]
    o['names'] = {k: [A.names(x) if isinstance(x, str) else x for x in v] for k, v in d['names'].items()}
    for k, v in d.items():
        if k not in o or k in ('open', 'openAmt'):
            o[k] = S(v) if isinstance(v, (int, float)) and k not in ('n',) else v
    return o
