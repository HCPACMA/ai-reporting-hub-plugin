# -*- coding: utf-8 -*-
"""Payer of a 1240005 bank line (Hany 28 Dec 2026): the bank that sends the money is NOT the insurer. «... SARJHI THE COMPANY FOR COOPERATIVE IN» = Tawuniya paying through Al Rajhi Bank.
payer(ds) -> payer name for the CITY / SARJHI / SABSFR lines, None = keep the sender already found. FIXED: payer names that name one insurer (sub-account of 1240007), used before the history.
CLI: python3 payer.py <Desk.html>  re-labels the rows already published (p) and sets k on the fixed ones. Run after apply_unalloc.py in every refresh."""
import re, sys, json
FIXED = [(r'THE COMPANY FOR COOPERATIVE|التعاونية للتأمين|TAWUNIYA', 'Tawuniya', '100001'), (r'AL[ -]?RAJHI TAKAFUL|الراجحي للتامين|الراجحي للتأمين', 'Al Rajhi Takaful', '100026')]
def payer(ds):
    ds = ds or ''
    m = re.search(r'\b(SARJHI|SABSFR)\s+(\D.*)$', ds) if ds.startswith('CITY') else re.search(r'\b(RJHISARI)\s+(\D.*?)(?:\s+EXTN\w*)?$', ds)
    if not m or re.match(r'SA\d', m.group(2)): return None, None
    bank = 'SAB' if m.group(1) == 'SABSFR' else 'Al Rajhi Bank'; name = m.group(2).strip()
    for pat, nm, k in FIXED:
        if re.search(pat, name, re.I): return f'{nm} · via {bank}', k
    return f'{name.title()} · via {bank}', None
def relabel(rows):
    n = 0
    for r in rows:
        p, k = payer(r['ds'])
        if p and (r['p'] != p or r.get('k') != k): n += 1; r['p'] = p
        if k: r['k'] = k
        else: r.pop('k', None)
    return n
if __name__ == '__main__':
    h = open(sys.argv[1], encoding='utf8').read(); m = re.search(r"^DATA\.unalloc\s*=\s*(.*);\s*$", h, re.M); U = json.loads(m.group(1)); n = relabel(U['rows'])
    bad = [(r['v'], r['a'], r['k'], r['m']['ins']) for r in U['rows'] if r.get('k') and r.get('m') and [x[0] for x in r['m']['ins']] != [r['k']]]
    a = re.search(r'^DATA\.arstm\s*=\s*', h, re.M); C = {c[0]: c[1] for c in json.JSONDecoder().raw_decode(h[a.end():])[0]['cust']}   # names of insurers met only in newer reversals
    for k in {k for r in U['rows'] if r.get('m') for k, _ in r['m']['ins']} - set(U['names']): U['names'][k] = [C.get(k, k)] * 2
    h = h[:m.start(1)] + json.dumps(U, ensure_ascii=False, separators=(',', ':')) + h[m.end(1):]; open(sys.argv[1], 'w', encoding='utf8').write(h)
    print('payer: relabelled', n, '· fixed payer', sum(1 for r in U['rows'] if r.get('k')), '· GATE allocated to another insurer:', bad)
