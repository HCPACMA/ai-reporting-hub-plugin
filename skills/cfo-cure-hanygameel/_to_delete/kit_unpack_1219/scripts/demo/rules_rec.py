"""rec (Receptionist day review): receptionist names -> fictional; money columns x6.25; counts/ids kept; patient files masked."""
import re
def transform(d, A):
    S = A.S; o = dict(d)
    o['nm'] = [[k, A.person(v, 'emp')] for k, v in d['nm']] if isinstance(d['nm'], list) else {k: A.person(v, 'emp') for k, v in d['nm'].items()}
    o['vch'] = [r[:7] + [S(x) for x in r[7:14]] + r[14:] for r in d['vch']]
    o['agg'] = [r[:5] + [S(r[5])] for r in d['agg']]
    o['refg'] = [r[:5] + [S(r[5])] for r in d['refg']]
    o['inv'] = [r[:4] + [S(r[4]), S(r[5])] + r[6:] for r in d['inv']]
    o['shc'] = [r[:2] + [S(x) for x in r[2:]] for r in d['shc']]
    pay = lambda s: '|'.join(p.split(':')[0] + ':' + ('%g' % S(float(p.split(':')[1]))) for p in s.split('|')) if s else s
    o['det'] = [r[:4] + [A.digits(str(r[4])) if r[4] else r[4]] + r[5:7] + [S(r[7]), S(r[8]), pay(r[9])] + r[10:] for r in d['det']]
    o['auth'] = [r[:6] + [S(x) for x in r[6:9]] + r[9:] for r in d['auth']]
    o['pc'] = {b: {k: A.names(v) for k, v in m.items()} for b, m in d['pc'].items()}
    return o
