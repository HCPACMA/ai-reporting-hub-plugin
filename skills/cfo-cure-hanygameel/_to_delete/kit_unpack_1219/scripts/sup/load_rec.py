#!/usr/bin/env python3
"""Load the AP department's statement reconciliation into DATA.sup.rec[<due month>] (15 Dec 2026).
Usage: python3 load_rec.py <Desk.html> <statement_rec_YYYY-MM.csv> <due month YYYY-MM> <asof>
CSV = Finance-Dept/runs/<month>/ap-supplier-accountant/statement_rec_<month>.csv (supplier, code, statement_date, statement_balance,
cure_balance_same_date, difference_stmt_minus_cure, explanation_ar, ...). Rows without a statement balance (invoices only) are skipped.
st = 'M' when |difference| <= 1, else 'D'. Screen rule (Hany): a due is shown only for a matched statement; unmatched -> 'غير مطابق' + difference."""
import csv, json, re, sys
html, f, ym, asof = sys.argv[1:5]
R = {}
for x in csv.DictReader(open(f, encoding='utf-8-sig')):
    if not x['statement_balance']: continue
    sb = float(x['statement_balance']); cb = float(x['cure_balance_same_date']); df = round(sb - cb, 2); dd = x['statement_date']
    R[x['code']] = {'st': 'M' if abs(df) <= 1 else 'D', 'stmt': sb, 'diff': df, 'cure': cb, 'date': dd, 'note': x['explanation_ar'],
                    'src': f"كشف {x['supplier']} حتى {dd[8:10]}/{dd[5:7]}"}
S = open(html, encoding='utf8').read(); m = re.search(r'DATA\.sup\s*=\s*', S); d, e = json.JSONDecoder().raw_decode(S[m.end():]); e += m.end()
d['rec'][ym] = R; d['recAsof'] = asof
open(html, 'w', encoding='utf8').write(S[:m.end()] + json.dumps(d, ensure_ascii=False, separators=(',', ':')) + S[e:])
print('sup.rec', ym, len(R), {k: v['diff'] for k, v in R.items() if v['st'] == 'D'})
