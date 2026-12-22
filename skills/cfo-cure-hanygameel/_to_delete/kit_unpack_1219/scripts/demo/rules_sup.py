import re
from smart import txt, NAMES
PRE = re.compile(r'^(شركة|مؤسسة|فرع|مصنع|مجموعة|معرض|مكتب)\s+')
def transform(d, A):
    S, D = A.S, A.digits
    fake = {}
    def sn(n, ar=True):
        if n not in fake: fake[n] = len(fake) + 1
        return ('مورد %04d' if ar else 'Supplier %04d') % fake[n]
    for r in d['rows']:
        real = r['n'].strip(); f_ar = sn(real)
        keys = {real, PRE.sub('', real).strip()}
        if r.get('en'): keys.add(r['en'].strip())
        for k in keys:
            if len(k) > 3: NAMES[k] = f_ar
        r['n'] = f_ar
        if r.get('en'): r['en'] = sn(real, False)
        r['iban'] = D(r['iban']) if r.get('iban') else r.get('iban')
        r['bank'] = A.names(r['bank']) if r.get('bank') else r.get('bank')
        r['acct'] = D(str(r['acct'])) if r.get('acct') else r.get('acct')
        r['op'] = S(r['op']); r['bal'] = S(r['bal'])
        for k, v in r['m'].items():
            for i in range(len(v)): v[i] = S(v[i])
    for ym, rr in d['rec'].items():
        for code, v in rr.items():
            v['stmt'] = S(v['stmt'])
            v['note'] = txt(v['note'], A, money=True)
            m = re.match(r'^(.*?)(\s+\d{1,2}/\d{1,2})?$', v['src'])
            v['src'] = 'Statement' + (m.group(2) or '')
    return d
