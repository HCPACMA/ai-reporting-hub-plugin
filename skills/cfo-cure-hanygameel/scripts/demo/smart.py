import re
_AR = r'[ء-ي]'
DR = re.compile(r'(?:د|أ|ا|م|ل|المهندس|الاستاذ)\s?[/.]\s*' + _AR + r'+(?:\s+' + _AR + r'+){0,2}')
PATH = re.compile(r'^[A-Za-z]:\\|^[A-Za-z]:/')
NAMES = {}          # real string -> fake string (filled by rules)

def person_free(s, A):
    return DR.sub(lambda m: A.person(m.group(0), 'dr') if not m.group(0).strip().startswith('م/ ') else m.group(0), s)

def txt(s, A, money=True):
    if not isinstance(s, str) or not s: return s
    for k in sorted(NAMES, key=len, reverse=True):
        if k in s: s = s.replace(k, NAMES[k])
    if PATH.match(s):
        # keep drive + folder shape, mask Arabic company folders / file names
        s = A.text(s, money=False)
        return s
    s = A.text(s, money=money)
    return person_free(s, A)

def walk2(x, A, keep=(), money=True, path=(), strfn=None, nofn=None):
    """scale numbers except when the nearest dict key is in `keep`; strings via txt()."""
    sf = strfn or (lambda s, p: txt(s, A, money))
    if isinstance(x, dict):
        return {k: walk2(v, A, keep, money, path + (k,), strfn, nofn) for k, v in x.items()}
    if isinstance(x, list):
        return [walk2(v, A, keep, money, path + (i,), strfn, nofn) for i, v in enumerate(x)]
    if isinstance(x, bool) or x is None: return x
    if isinstance(x, (int, float)):
        key = next((p for p in reversed(path) if isinstance(p, str)), None)
        if key in keep or (nofn and nofn(path)): return x
        return A.S(x)
    if isinstance(x, str): return sf(x, path)
    return x

def fixpath(s):
    if not isinstance(s, str) or not PATH.match(s): return s
    d, _, b = s.replace('/', '\\').rpartition('\\')
    ext = ('.' + b.rsplit('.', 1)[1]) if '.' in b else ''
    stem = b[:-len(ext)] if ext else b
    stem = re.sub(r'[\w ()\-.]*[ء-ي][\wء-ي ()\-.]*', 'doc', stem)
    d = re.sub(r'[^\\]*[ء-ي][^\\]*', 'Folder', d)
    return d + '\\' + stem + ext

def variants(name):
    w = name.split()
    out = {name}
    if len(w) >= 3:
        out |= {' '.join(w[:2]), ' '.join(w[-2:]), w[0] + ' ' + w[-1]}
    return {v for v in out if len(v) >= 6}
