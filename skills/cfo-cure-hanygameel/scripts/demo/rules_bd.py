from smart import walk2
def transform(d, A):
    return walk2(d, A, keep=('last',), nofn=lambda p: p and p[0] == 'open' and len(p) > 2 and p[2] == 'n')
