def transform(d, A):
    out = {'nm': {k: A.text(v, money=False) for k, v in d['nm'].items()}, 'mv': {}, 'gl': {}}
    for b, rows in d['mv'].items():
        out['mv'][b] = [r[:6] + [A.S(r[6]), A.S(r[7])] for r in rows]
    for b, rows in d['gl'].items():
        out['gl'][b] = [r[:4] + [A.S(r[4]), A.S(r[5]), A.text(r[6], money=False)] for r in rows]
    return out
