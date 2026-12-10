#!/usr/bin/env python3
"""Roll DATA.ujv (Unlinked JV / tax vouchers) with tax masters created/updated since the last asOf.
Usage: python3 roll_ujv.py <Desk.html> <delta.json> <asof>
delta.json: {new:[tno...created since asOf], rows:[[src,br,tno,v,st,d,tdr,vst,vdr,eu,ds]...], notes:{tno:text}}
Pull: DBMS_XMLGEN over GL_VOUCHER_TAX_MASTER / CM_VOUCHER_TAX_MASTER with CREATION_DATE or UPD||ATE_DATE >= asOf, joined to
VOUCHER_MASTERS / CM_VOUCHER_MASTER status and GL_TRANSACTIONS_DETAILS DR total of the posted voucher (status<>'C').
Rules: posted + voucher posted + equal DR -> clean (counted ok, removed from the flagged list); open -> open_pending; cancelled -> counted only;
posted with voucher missing/cancelled/amount diff -> flagged; notes add a flag - it MUST be a key of the screen's T table (orphan, orphan_cm, duplicate, jv_cancelled, jv_missing, posted_nojv, system, amt_diff, open_pending); an unknown key crashes the whole Desk (10 Dec: 'dup_invoice')."""
import sys, re, json
html, f, asof = sys.argv[1:4]
S = open(html, encoding='utf8').read()
m = re.search(r'DATA\.ujv\s*=\s*', S); d, e = json.JSONDecoder().raw_decode(S[m.end():]); e += m.end()
D = json.load(open(f)); new = set(D['new']); notes = D.get('notes', {})
flag = {t['tno']: t for t in d['tx']}
for src, br, tno, v, st, dt, tdr, vst, vdr, eu, ds in D['rows']:
    k = f'{src}|{br}|{st}'
    if tno in new: d['total'] += 1; d['n'][k] = d['n'].get(k, 0) + 1
    elif tno in flag:
        ok_ = flag[tno]; kold = f"{src}|{br}|{ok_['st']}"; d['n'][kold] -= 1; d['n'][k] = d['n'].get(k, 0) + 1
    fl = []
    if st == 'O': fl.append('open_pending')
    elif st == 'P':
        if not v: fl.append('posted_nojv')
        elif vst == 'C': fl.append('jv_cancelled')
        elif vdr is None or abs((vdr or 0) - tdr) > 0.01: fl.append('amt_diff')
        elif tno in new or tno in flag: d['ok'] += 1
    if tno in notes:
        k = notes[tno].split(':')[0]; assert k in ('orphan','orphan_cm','duplicate','jv_cancelled','jv_missing','posted_nojv','system','amt_diff','open_pending'), k; fl.append(k)
    if fl and st != 'C':
        row = {'src': src, 'br': br, 'tno': tno, 'v': v, 'st': st, 'd': dt, 'tdr': tdr, 'tvat': None, 'tn': None, 'ttot': None, 'vst': vst, 'vdr': vdr,
               'vvat': None, 'vn': None, 'vtot': None, 'eu': eu, 'ds': (notes.get(tno, '').split(':', 1)[-1].strip() + ' — ' if tno in notes else '') + ds, 'fl': fl}
        if tno in flag: flag[tno].update(row)
        else: d['tx'].append(row)
    elif tno in flag: d['tx'] = [t for t in d['tx'] if t['tno'] != tno]
d['asOf'] = asof
S = S[:m.end()] + json.dumps(d, ensure_ascii=False, separators=(',', ':')) + S[e:]
open(html, 'w', encoding='utf8').write(S)
import collections; print('ujv total', d['total'], 'ok', d['ok'], 'flagged', len(d['tx']), collections.Counter(tuple(t['fl']) for t in d['tx']))
