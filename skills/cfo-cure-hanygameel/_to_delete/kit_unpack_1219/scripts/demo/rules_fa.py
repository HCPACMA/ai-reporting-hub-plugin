"""fa: assets [code, name, sub_group, date, cost, accum, monthly_dep, org, [[org, activity, share%]]] — money = cost/accum/dep."""
from smart import txt
import re
DRN = re.compile(r"\b(Dr\.?/?\s*)([A-Za-z][A-Za-z.\- ]*?)(\s+Clinic)\b", re.I)
def transform(d, A):
    o = dict(d)
    o['assets'] = [[a[0], txt(a[1], A, money=False), a[2], a[3], A.S(a[4]), A.S(a[5]), A.S(a[6]), a[7], a[8]] for a in d['assets']]
    o['orgs'] = {k: [DRN.sub(lambda m: m.group(1) + A.person(m.group(2).strip(), 'dr') + m.group(3), A.names(x)) if isinstance(x, str) else x for x in v] for k, v in d['orgs'].items()}
    return o
