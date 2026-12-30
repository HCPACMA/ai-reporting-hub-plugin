#!/usr/bin/env python3
"""Install or refresh the Revenue Trail section in the Desk. usage: patch_revt.py <Desk.html>"""
import sys, re, os
p = sys.argv[1]; T = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'templates'); S = open(p, encoding='utf8').read()
css, js = (open(f'{T}/revt.{e}', encoding='utf8').read() for e in ('css', 'js'))
reg = "  {id:'aud-rev', label:'Revenue Trail · رحلة الإيراد', icon:'⇝', group:'Accounting Audit'},\n"
if "id:'aud-rev'" not in S:
    k = "  {id:'aud-cn', label:'Credit Notes"; assert k in S; i = S.index('\n', S.index(k)) + 1; S = S[:i] + reg + S[i:]
A, B = '/*REVT-CSS:start*/', '/*REVT-CSS:end*/'; S = re.sub(re.escape(A) + r'.*?' + re.escape(B) + r'\n', '', S, flags=re.S)
S = S.replace('/* ===== Accounting Audit section ===== */', A + '\n' + css + B + '\n/* ===== Accounting Audit section ===== */', 1)
A, B = '/*REVT-JS:start*/', '/*REVT-JS:end*/'; S = re.sub(re.escape(A) + r'.*?' + re.escape(B) + r'\n', '', S, flags=re.S)
k = "renderStrips();\nactivate('cfo-exec');"; assert S.count(k) == 1; S = S.replace(k, A + '\n' + js + B + '\n' + k)
open(p, 'w', encoding='utf8').write(S); print('revt installed')
