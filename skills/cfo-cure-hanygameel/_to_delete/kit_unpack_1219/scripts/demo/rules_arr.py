import re
from smart import walk2, txt, NAMES, fixpath
def transform(d, A):
    for a, b in [('Nasser', 'Signer A'), ('Mantash', 'Signer B')]:
        NAMES[a] = b
    keep = ('id', 'gno', 'n', 'both', 'traced', 'partial', 'none', 'files', 'low', 'flabel', 'open_months', 'stale', 'raw', 'tol',
            'chq', 'sub', 'code', 'rep', 'st', 'copies', 'open_m', 'overlaps', 'rej', 'acct')
    def strfn(s, p):
        if s and ('/' in s or '\\' in s) and (re.search(r'\.\w{3,4}$', s) or re.match(r'^[A-Z]:\\', s)):
            return A.names(s)
        if p and p[0] == 'xtpl': return s
        if p and p[-1] in ('acct',): return A.digits(s)
        return txt(s, A, money=True)
    out = walk2(d, A, keep=keep, strfn=strfn)
    out['xtpl'] = d['xtpl']
    return out
