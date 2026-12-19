#!/usr/bin/env python3
"""Make build_nph.py inputs from the Windows-runner pulls of runs/nph<date> (plan: taw, other, disp, glr, subs, grps on Rafha, fmt json).
Usage: python3 inputs_from_runner.py <res dir> <out dir>   then copy build_nph.py into <out dir>, run it, and replace DATA.nph with data_nph.json
(19 Dec 2026: 28 new notices -> full rebuild instead of roll_nph.py)."""
import json, sys, os
D, O = sys.argv[1:3]; os.makedirs(O, exist_ok=True)
j = lambda f: json.loads(json.load(open(os.path.join(D, f)))['result'])
def unpack(f):
    out = []
    for r in sorted(j(f), key=lambda r: int(r['b'][3:])): out += r['x'].split('~')
    return out
w = lambda n, x: json.dump(x, open(os.path.join(O, n), 'w'), ensure_ascii=False)
w('taw.json', unpack('taw_Rafha.json')); w('other.json', unpack('other_Rafha.json'))
w('disp.json', {str(int(float(x['pk']))): (x['disp'] or '') for x in j('disp_Rafha.json')})
w('ref.json', {'subs': {x['k']: {'name': x['nm']} for x in j('subs_Rafha.json')},
               'grps': {str(int(float(x['k']))): {'nph': x['nph'], 'en': x['en'], 'ar': x['ar']} for x in j('grps_Rafha.json')}})
G = j('glr_Rafha.json')
w('glr.json', [{'v': x['v'], 'd': x['d'], 'sub': x['sub'], 'amt': float(x['amt']), 'st': x['st']} for x in G])
w('gldesc.json', {x['v'] + '|' + x['sub']: {'desc': (x['ds'] or '').strip() + (' (Open)' if x['st'] == 'O' else ''), 'user': x['eu'] or ''} for x in G})
print('ok')
