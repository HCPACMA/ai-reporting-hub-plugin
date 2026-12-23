#!/usr/bin/env python3
"""Build roll_ujv.py's delta.json from the own-step pulls p2_ujv_gl / p2_ujv_cm (rows {src,tno,v,st,d,tdr,vst,vdr,eu,ds,cr,up,_branch}).
Usage: python3 delta_from_pull.py <Desk.html> <ujv_gl.json> <ujv_cm.json> <out delta.json>
'new' = tax numbers not yet in the screen's counts AND created after DATA.ujv.asOf (an item already counted is only re-flagged)."""
import sys, re, json
html, fg, fc, out = sys.argv[1:5]
S = open(html, encoding='utf8').read(); m = re.search(r'DATA\.ujv\s*=\s*', S); d, _ = json.JSONDecoder().raw_decode(S[m.end():])
BR = {'الرياض': 'Riyadh', 'بريدة 1': 'BUR1', 'بريدة 2': 'BUR2', 'رفحاء': 'Rafha'}
rows, new = [], []
asof = d.get('asOf') or d.get('asof') or ''
known = {t['tno'] for t in d.get('tx', [])} | set(d.get('seen', []))
for f in (fg, fc):
    j = json.load(open(f)); R = json.loads(j['result']) if isinstance(j, dict) else j
    for r in R:
        n = lambda k: None if r.get(k) in (None, '') else float(r[k])
        rows.append([r['src'], BR[r['_branch']], r['tno'], r['v'], r['st'], r['d'], n('tdr'), r['vst'], n('vdr'), r['eu'], r['ds']])
        if (r.get('cr') or '')[:10] >= asof[:10] and r['tno'] not in known: new.append(r['tno'])
json.dump({'new': new, 'rows': rows, 'notes': {}}, open(out, 'w'), ensure_ascii=False)
print(f'ujv delta: {len(rows)} rows, {len(new)} new (asOf {asof})')
