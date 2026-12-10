"""arhis: 'yymmdd:amount:vat,...' strings per branch|customer — both amounts scaled."""
def transform(d, A):
    o = dict(d)
    def f(s):
        out = []
        for p in s.split(','):
            q = p.split(':')
            out.append(':'.join([q[0]] + [('%g' % A.S(float(x))) if x not in ('', '-') else x for x in q[1:]]))
        return ','.join(out)
    o['d'] = {k: f(v) if isinstance(v, str) else v for k, v in d['d'].items()}
    return o
