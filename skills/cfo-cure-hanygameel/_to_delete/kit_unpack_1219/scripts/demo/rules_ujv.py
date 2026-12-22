from smart import walk2, txt
def transform(d, A):
    keep = ('tn', 'vn', 'n', 'fl', 'ok', 'total')
    money_keys = {'tdr','tvat','ttot','vdr','vvat','vtot','dr','vat'}
    def rec(x, key=None):
        if isinstance(x, dict):
            return {k: rec(v, k) for k, v in x.items()}
        if isinstance(x, list):
            return [rec(v, key) for v in x]
        if isinstance(x, bool) or x is None: return x
        if isinstance(x, (int, float)):
            return A.S(x) if key in money_keys else x
        if isinstance(x, str):
            if key == 'eu': return A.person(x, 'user')
            if key == 'taxno': return A.digits(x)
            if key in ('ds',): return txt(x, A, money=False)
            return A.names(x)
        return x
    return rec(d)
