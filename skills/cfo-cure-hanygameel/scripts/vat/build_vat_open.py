#!/usr/bin/env python3
"""VAT Audit > Opened Transactions (26 Dec 2026): DATA.vatr.open + the screen + the hint on the return.
Usage: python3 build_vat_open.py <Desk.html> <results dir with zopen_BB.json> <asof>      (UI install is idempotent; run on every refresh)"""
import sys, os, re, json
html, res, asof = sys.argv[1:4]; K = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
S = open(html, encoding='utf8').read(); F = lambda x: 0.0 if x in (None, '') else round(float(x), 2)
rows = []
for b in ('01', '02', '03', '04'):
    for r in json.loads(json.load(open(f'{res}/zopen_{b}.json', encoding='utf8'))['result']):
        rows.append([b, r['k'], int(float(r['t'])), str(r['no']), r['d'], r['v'] or '', None if r['amt'] in (None, '') else F(r['amt']), F(r['vi']), F(r['vo']), (r['ds'] or '').strip(), r['eu'] or '', r['cr'] or ''])
m = re.search(r'DATA\.vatr\s*=\s*', S); V, e = json.JSONDecoder().raw_decode(S[m.end():]); V['open'] = {'asof': asof, 'rows': rows}
S = S[:m.end()] + json.dumps(V, ensure_ascii=False, separators=(',', ':')) + S[m.end() + e:]
J = open(K + '/templates/vat_open.js', encoding='utf8').read().strip(); a, z = '/* ---- VAT sub tab: opened transactions', '/* ---- end VAT opened transactions ---- */'
if a in S: i = S.index(a); S = S[:i] + J + S[S.index(z, i) + len(z):]
else: i = S.index('VAT · SUB TAB 6'); i = S.index('\n})();', i) + 6; S = S[:i] + '\n\n' + J + S[i:]
HA, HZ = '/*vat-open-hint*/', '/*vat-open-hint:end*/'
HINT = HA + r"""{ const O = V.open; if(O){ const inS = O.rows.filter(r => scopeCC().includes(r[0])), R = inS.filter(r => Y.includes(+(r[4].slice(0,4) + r[4].slice(5,7)))), T = R.filter(r => r[2]), vi = T.reduce((s,r) => s + r[7], 0), vo = T.reduce((s,r) => s + r[8], 0), n = (k, w) => `<b>${k}</b> ${w}${k === 1 ? '' : 's'}`;
      if(R.length) h += `<div class="vr-warn" id="vr-open-hint"${T.length ? ' style="background:var(--critical-soft,#fdecea);color:var(--critical)"' : ''}><b>⚠ Open transactions · حركات مفتوحة:</b> ${n(R.length, 'transaction')} not posted in ${single ? plab : st.year}. ${T.length ? `${n(T.length, 'tax document')} missing from this return (input VAT ${f2(vi)}, output VAT ${f2(vo)}); posting changes the net VAT due by <b>${f2(vo - vi)}</b>.` : 'None is a tax document, so the boxes do not change, but the trial balance does.'} Post before filing. ${CNT(R)} <button type="button" class="vr-tab" id="vr-open-go" style="padding:3px 10px;margin-inline-start:6px;background:var(--surface);color:var(--ink)">Show them</button></div>`;
      else if(single) h += `<div class="vr-warn" id="vr-open-hint" style="background:var(--good-soft,#e8f6ee);color:var(--good)">✓ All ${plab} transactions are posted (read on ${O.asof}).</div>`; } }""".replace('${CNT(R)}', "${BR.map(c => [c, R.filter(r => r[0] === c).length]).filter(x => x[1]).map(x => CC_LBL(x[0]) + ' ' + x[1]).join(' · ')}.") + HZ
if HA in S: i = S.index(HA); S = S[:i] + HINT + S[S.index(HZ, i) + len(HZ):]
else:
    k = "    const unpM = single ? [] : Y.filter("; assert S.count(k) == 1; S = S.replace(k, '    ' + HINT + '\n' + k)
    k = "    box.querySelector('#vr-cc').onchange = e => { st.cc = e.target.value; render(); };"; assert S.count(k) == 1
    S = S.replace(k, k + "\n    { const g = box.querySelector('#vr-open-go'); if(g) g.onclick = () => window.__vatOpen && window.__vatOpen.go(single ? String(Y[0]) : 'ALL', st.cc); }")
open(html, 'w', encoding='utf8').write(S)
fm = (lambda y, mo: f'{y - 1}-12' if mo == 1 else f'{y}-{mo - 1:02d}')(int(asof[:4]), int(asof[5:7])); q = [r for r in rows if r[4][:7] == fm]; t = [r for r in q if r[2]]
print(f"open transactions {len(rows)}; filing month {fm}: {len(q)}, missing from the return {len(t)} (input VAT {sum(r[7] for r in t):.2f}, output VAT {sum(r[8] for r in t):.2f})", [r[3] for r in t])
