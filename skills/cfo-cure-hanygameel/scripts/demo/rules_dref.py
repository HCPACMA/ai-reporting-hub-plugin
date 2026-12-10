"""dref: {clinic: {specialty: [money series, count series]}}"""
def transform(d, A):
    return {c: {s: [[A.S(x) for x in v[0]], v[1]] + v[2:] for s, v in sp.items()} for c, sp in d.items()}
