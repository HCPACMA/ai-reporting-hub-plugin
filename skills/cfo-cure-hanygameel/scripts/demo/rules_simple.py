from smart import walk2
def gen(keep=(), money=True, extra=None):
    def transform(d, A):
        d = walk2(d, A, keep=keep, money=money)
        return extra(d, A) if extra else d
    return transform
