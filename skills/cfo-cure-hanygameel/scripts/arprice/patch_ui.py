#!/usr/bin/env python3
"""Install / replace the ar-price screen in a Desk html (idempotent). Usage: python3 patch_ui.py <Desk.html>"""
import sys, os
p = sys.argv[1]; K = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); S = open(p, encoding='utf8').read(); J = open(K + '/templates/arprice.js', encoding='utf8').read().strip()
a, z = '/* ---- Insurance price review', '/* ---- end Insurance price review ---- */'
if a in S: i = S.index(a); S = S[:i] + J + S[S.index(z, i) + len(z):]
else:
    k = '/* ---- Cash & Bank Audit'; assert S.count(k) == 1, S.count(k); S = S.replace(k, J + '\n\n' + k)
if "id:'ar-price'" not in S:
    k = "  {id:'aud-nph', label:"; assert S.count(k) == 1
    S = S.replace(k, "  {id:'ar-price', label:'Insurance Price Review · مراجعة أسعار التأمين', icon:'⊜', group:'AR · Accounts Receivable'},\n" + k)
if '#sec-docrev,#sec-ar-price,' not in S:
    S = S.replace('#sec-docrev,#sec-cash-audit', '#sec-docrev,#sec-ar-price,#sec-cash-audit').replace('#sec-docrev table.dm-t,', '#sec-docrev table.dm-t,#sec-ar-price table.dm-t,')
CSS = '#sec-ar-price .dm-t th.dm-l,#sec-ar-price .dm-t td.dm-l{min-width:0!important;position:static!important}#sec-ar-price .dm-t thead th{position:sticky!important;top:0;z-index:2}'
if CSS not in S: S = S.replace('#sec-docrev table.dm-t,', CSS + '\n#sec-docrev table.dm-t,', 1)
if 'colL(sh.filter[1]-1)' not in S:
    k = '<sheetData>${rows}</sheetData>${mg}<pageMargins left="0.4"'; assert S.count(k) == 1, S.count(k)
    S = S.replace(k, '<sheetData>${rows}</sheetData>${sh.filter ? `<autoFilter ref="A${sh.filter[0]}:${colL(sh.filter[1]-1)}${sh.filter[2]}"/>` : \'\'}${mg}<pageMargins left="0.4"')
open(p, 'w', encoding='utf8').write(S); print('ui ok')
