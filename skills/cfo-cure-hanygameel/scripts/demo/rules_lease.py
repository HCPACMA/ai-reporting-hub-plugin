import re
from smart import walk2, txt, NAMES, fixpath, variants
def transform(d, A):
    n = 0
    def lab(nm, kind):
        nonlocal n
        n += 1
        return ('مؤجر %02d' if kind == 'l' else 'مستأجر %02d') % n
    seen = {}
    for c in d['contracts']:
        p = c['party']
        if p not in seen: seen[p] = lab(p, 'l' if c['kind'] == 'debit' else 't')
    for c in d['debit']:
        for k in ('landlord', 'sup_name'):
            p = c.get(k)
            if p and p not in seen: seen[p] = lab(p, 'l')
    for full, f in seen.items():
        for v in variants(full) | {re.sub(r'\s*-?ايجارات$', '', full).strip()}:
            if len(v) >= 6: NAMES[v] = f
    for a, b in [('غداف', 'ديمو فارما'), ('Ghadaf', 'Demo Pharma'), ('(شمس)', '(نور)'), ('Shams', 'Noor'),
                 ('الصقعبي', 'مؤجر'), ('Al-Saqaabi', 'Landlord'), ('Al-Balawi', 'Landlord'), ('البلوي', 'مؤجر'), ('Lafi', 'Landlord'), ('Manazelna', 'Related Co'), ('Awqaf', 'Endowment'), ('Fayziyah', 'Garden'), ('Al-Jarboa', 'Landlord'), ('أم عبدالعزيز', 'مؤجر'), ('ام عبد العزيز', 'مؤجرة'), ('أبو فهد', 'مؤجر'), ('القبيسي', 'مؤجر'), ('فهد الحربي', 'مؤجر'), ('لافي الفريدي', 'مؤجر'), ('زهرة الروضة', 'الروضة الخضراء'), ('أسامة', 'طبيب')]:
        NAMES[a] = b
    TITLE = re.compile(r"\b(Dr|Mr|Mrs|Eng|Ms)\.?\s+[A-Z][A-Za-z'\-]+(?:\s+(?:Al[\- ])?[A-Z][A-Za-z'\-]+){0,2}")
    TAIL = re.compile(r"(— )(?:Al-)?[A-Z][\w'\-]+(?: (?:Al-)?[A-Z][\w'\-]+){1,2}$")
    def en_scrub(s):
        s = TITLE.sub(lambda m: A.person(m.group(0), 'dr').replace('د. ديمو', 'Dr. Demo'), s)
        s = TAIL.sub(lambda m: m.group(1) + 'Landlord', s)
        s = re.sub(r"\(Umm [A-Z][a-z]+\)", "(Landlord)", s)
        return s
    def strfn(s, p):
        if s and (s[:2] in ('R:', 'X:') or re.match(r'^[A-Z]:\\', s)): return fixpath(A.names(s))
        if p and p[0] == 'xlsx': return ''
        return en_scrub(txt(s, A, money=True))
    keep = ('days', 'lag', 'paylag', 'gap', 'late', 'n_credit', 'n_debit', 'n_find', 'high', 'y')
    d = walk2(d, A, keep=keep, strfn=strfn)
    d['xlsx'] = ''
    return d
