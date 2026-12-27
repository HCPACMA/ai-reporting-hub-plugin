#!/usr/bin/env python3
"""UI patch of the Differences tab (27 Dec 2026), applied once: compares the summary with the detailed invoices of the SAME month («System»), shows the return timing apart, rebuilds the lost Excel. Usage: patch_vat_dif.py <Desk.html>"""
import sys, re
p = sys.argv[1]; S = open(p, encoding='utf8').read(); i = S.index('VAT · SUB TAB 3'); j = S.index('VAT · SUB TAB 4', i); T = S[i:j]
def R(a, b, n=1):
    global T
    if T.count(a) != n: sys.exit(f'{T.count(a)} matches (want {n}): {a[:120]}')
    T = T.replace(a, b)
R("led = +(r[11]-r[12]).toFixed(2);", "book = +(r[11]-r[12]).toFixed(2), z = v => +v.toFixed(2), s0 = r[14] == null ? r[10] : r[14], s15 = r[15] == null ? r[8] : r[15], sv = r[16] == null ? r[9] : r[16], led = z(s0 + s15);")
R("led, l1:r[8], lv:r[9], l3:r[10],", "led, l1:s15, lv:sv, l3:s0, book, b15:r[8], bv:r[9], b0:r[10], t0:r[17]||0, t15:r[18]||0, tv:r[19]||0, e0:r[20]||0, e15:r[21]||0, ev:r[22]||0, dBook:z(net-book),")
R("dTax:+(tax-r[8]).toFixed(2), dZero:+(net-tax-r[10]).toFixed(2), dVat:+(r[7]-r[9]).toFixed(2)", "dTax:+(tax-s15).toFixed(2), dZero:+(net-tax-s0).toFixed(2), dVat:+(r[7]-sv).toFixed(2)")
R("ins = -sum(D.filter(r => r.br === cc && r.m === st.m), 'dNet')", "ins = -sum(D.filter(r => r.br === cc && r.m === st.m), 'dBook')")
R("'dNet','dTax','dZero','dVat']) o[k]", "'dNet','dTax','dZero','dVat','book','b15','bv','b0','t0','t15','tv','e0','e15','ev']) o[k]")
R("['Ledger ex-VAT',1]", "['Detailed invoices ex-VAT',1]"); R("['Ledger line 1 base',1],['Diff',1]", "['Detailed taxable base',1],['Diff',1]"); R("['Ledger line 3',1],['Diff',1]", "['Detailed zero-rated',1],['Diff',1]"); R("['Ledger VAT',1],['VAT diff',1]];", "['Detailed VAT',1],['VAT diff',1]];")
R("التفصيلية = صفوف المبيعات SI − SR لنفس حساب شركة التأمين", "التفصيلية = فواتير نفس الشهر بعد كل مرتجعاتها، وهي أرقام System في شاشة Customer Monthly Tax Invoice")
R("Download Excel (Sep) · تنزيل Excel", "Download Excel · تنزيل إكسيل")
k = T.index("      ${filtered || st.m !== '09'"); e = T.index('<div id="vd-msg"', k)
T = T[:k] + "      " + T[e:]
R("h += '<div class=\"vr-x\"><table class=\"aud-t vr-t\">';\n    if(st.view === 'br'){", "const tail = why(T) + (filtered || st.m === 'ALL' ? '' : bridge(st.cc === 'ALL' ? BR : [st.cc], T));\n    h += '<div class=\"vr-x\"><table class=\"aud-t vr-t\">';\n    if(st.view === 'br'){")
R("  function head(cols){", """  /* why the summary differs from the sales by return date (the basis of the ledger and of the Reconciliation tab) */
  function why(o){
    const L = [['Summary invoice', 'الفاتورة الملخصة', o.tax, o.zero, o.vat, 0], ['Detailed invoices of the month, after all their returns', 'الفواتير التفصيلية للشهر بعد كل مرتجعاتها', o.l1, o.l3, o.lv, 0], ['Real difference', 'الفرق الحقيقي', o.dTax, o.dZero, o.dVat, 1],
      ['Returns made after month end for these invoices', 'مرتجعات لفواتير الشهر اتعملت بعده', -o.t15, -o.t0, -o.tv, 0], ['Returns made this month for older invoices', 'مرتجعات اتعملت في الشهر لفواتير أقدم', o.e15, o.e0, o.ev, 0], ['Other', 'أخرى', o.b15 - (o.l1 - o.t15 + o.e15), o.b0 - (o.l3 - o.t0 + o.e0), o.bv - (o.lv - o.tv + o.ev), 0], ['Sales by return date (ledger basis)', 'المبيعات حسب تاريخ المرتجع (أساس القيود)', o.b15, o.b0, o.bv, 1]];
    return `<h4 class="vr-h">From the summary to the ledger <span>من الملخصة للقيود</span></h4><div class="vr-x"><table class="aud-t vr-t"><thead><tr><th>Step</th><th>البيان</th><th class="n">Taxable 15 %</th><th class="n">Zero-rated</th><th class="n">Total ex-VAT</th><th class="n">VAT</th></tr></thead><tbody>${L.map(r => `<tr${r[5] ? ' class="tot"' : ''}><td>${r[0]}</td><td class="ar">${r[1]}</td><td class="n">${f2(r[2])}</td><td class="n">${f2(r[3])}</td><td class="n">${f2(r[2] + r[3])}</td><td class="n">${f2(r[4])}</td></tr>`).join('')}</tbody></table></div><p class="card-sub">The summary takes the invoices of the month less every return made on them, even a later one. The ledger takes each return in the month it was made. That timing is not a difference between the summary and its invoices.</p>`;
  }
  function head(cols){""")
R("['Ledger SI',1],['Ledger SR',1],['Ledger net',1],['Ledger line 1 base',1],['Ledger VAT',1],['Ledger line 3',1],", "['Detailed ex-VAT',1],['Detailed taxable',1],['Detailed VAT',1],['Detailed zero-rated',1],['Later returns',1],['Returns of older invoices',1],['Sales by return date',1],")
R('<td class="n">${f2(r.si)}</td><td class="n">${f2(r.sr)}</td><td class="n">${f2(r.led)}</td><td class="n">${f2(r.l1)}</td><td class="n">${f2(r.lv)}</td><td class="n">${f2(r.l3)}</td>', '<td class="n">${f2(r.led)}</td><td class="n">${f2(r.l1)}</td><td class="n">${f2(r.lv)}</td><td class="n">${f2(r.l3)}</td><td class="n">${f2(r.t0+r.t15)}</td><td class="n">${f2(r.e0+r.e15)}</td><td class="n">${f2(r.book)}</td>')
R("<td class=\"n\">${f2(sum(rows,'si'))}</td><td class=\"n\">${f2(sum(rows,'sr'))}</td><td class=\"n\">${f2(T.led)}</td><td class=\"n\">${f2(T.l1)}</td><td class=\"n\">${f2(T.lv)}</td><td class=\"n\">${f2(T.l3)}</td>", '<td class="n">${f2(T.led)}</td><td class="n">${f2(T.l1)}</td><td class="n">${f2(T.lv)}</td><td class="n">${f2(T.l3)}</td><td class="n">${f2(T.t0+T.t15)}</td><td class="n">${f2(T.e0+T.e15)}</td><td class="n">${f2(T.book)}</td>')
k = T.index("the ledger side is the sales line 1"); e = T.index("</p>`;", k)
T = T[:k] + "the detailed side is the System amount Cure keeps on the same statement. Settlement credit notes are not in the summary invoice; they stay in the return as credit notes." + T[e:]
R("    box.innerHTML = h;\n    box.querySelector('#vdf-m')", "    h += tail;\n    box.innerHTML = h;\n    box.querySelector('#vdf-m')")
R("await dl.save({filename: 'VAT_Sep2026_summary_vs_invoice_differences.xlsx', data: xlsx()});", "await dl.save({filename: 'VAT_summary_vs_detailed_' + (st.m === 'ALL' ? 'all_months' : st.m) + '.xlsx', data: xlsx(rows)});")
k = T.index('  /* ---------- workbook ---------- */')
NEW = """  /* ---------- workbook: same filters as the screen ---------- */
  function xlsx(rows){
    const H = {b:1,c:'FFFFFF',fill:'14324F',bd:1,wrap:1,al:'center'}, M = {bd:1,nf:'#,##0.00'}, L = {bd:1}, TX = {b:1,bd:1,fill:'DCE9F7'}, TM = {b:1,bd:1,fill:'DCE9F7',nf:'#,##0.00'}, w = (v, s) => ({v, s}), r2 = v => Math.round(v*100)/100;
    const dc = v => w(r2(v), {bd:1,nf:'#,##0.00',fill:Math.abs(v) > 500 ? 'F8D0CB' : Math.abs(v) > 50 ? 'FCEFD0' : 'EAF5EE'}), mon = st.m === 'ALL' ? 'All months' : YML2(st.m);
    const flt = mon + ' | branch ' + (st.cc === 'ALL' ? 'all' : CC_LBL(st.cc)) + ' | company ' + (st.co === 'ALL' ? 'all' : st.co) + ' | group ' + (st.cg === 'ALL' ? 'all' : (CGN[st.cg] || st.cg));
    const A = {name:'Differences', tab:'1F5FA8', freeze:[5,4], widths:[11,11,14,12,42,24,15,15,13,15,15,13,15,15,13,14,14,12], rows:[[w('Summary invoice vs detailed invoices of the same month · الملخصة مقابل التفصيلية', {b:1,sz:14,c:'14324F'})], [w(flt, {i:1,c:'4B5F6A'})], [], ['Branch','Month','Summary no.','Code','Insurer','Customer group','Summary ex-VAT','Detailed ex-VAT','Diff','Summary taxable','Detailed taxable','Diff','Summary zero-rated','Detailed zero-rated','Diff','Summary VAT','Detailed VAT','VAT diff'].map(t => w(t, H))]};
    const B = {name:'Return timing', tab:'C99A2E', freeze:[5,4], widths:[11,11,14,12,42,16,18,20,14,16,14,14,14], rows:[[w('Why the ledger differs: returns by date · توقيت المرتجعات', {b:1,sz:14,c:'14324F'})], [w('Sales by return date = detailed − later returns + returns of older invoices. Returns are negative.', {i:1,c:'4B5F6A'})], [], ['Branch','Month','Summary no.','Code','Insurer','Detailed ex-VAT','Returns after month end','Returns of older invoices','Other','Sales by return date','VAT: later returns','VAT: older invoices','Ledger VAT'].map(t => w(t, H))]};
    rows.slice().sort((a,b) => a.m < b.m ? -1 : a.m > b.m ? 1 : a.br < b.br ? -1 : a.br > b.br ? 1 : Math.abs(b.dNet) - Math.abs(a.dNet)).forEach(r => { const id = [w(CC_LBL(r.br), L), w(YML2(r.m), L), w(r.inv, L), w(r.acc, {bd:1,nf:'@'}), w(r.nm, L)], n = v => w(r2(v), M);
      A.rows.push([...id, w(CGN[r.cg] || r.cg, L), n(r.net), n(r.led), dc(r.dNet), n(r.tax), n(r.l1), dc(r.dTax), n(r.zero), n(r.l3), dc(r.dZero), n(r.vat), n(r.lv), dc(r.dVat)]);
      B.rows.push([...id, n(r.led), n(r.t0 + r.t15), n(r.e0 + r.e15), n(r.book - (r.led - r.t0 - r.t15 + r.e0 + r.e15)), n(r.book), n(r.tv), n(r.ev), n(r.bv)]); });
    [[A, 6], [B, 5]].forEach(([s, c0]) => { const last = s.rows.length, nc = s.rows[3].length, t = [w('Total', TX)]; for(let c = 1; c < nc; c++) t.push(c < c0 ? w('', TX) : w(r2(s.rows.slice(4).reduce((q, x) => q + (x[c].v || 0), 0)), TM)); s.filter = [4, nc, Math.max(4, last)]; s.rows.push(t); });
    const grp = (name, key, lab, heads, wd, tab) => { const s = {name, tab, freeze:[heads.length,4], widths:[...wd,15,15,13,15,15,13,15,15,13,14,14,12], rows:[[w(name + ' · ' + mon, {b:1,sz:14,c:'14324F'})], [w(flt, {i:1,c:'4B5F6A'})], [], [...heads,'Summary ex-VAT','Detailed ex-VAT','Diff','Summary taxable','Detailed taxable','Diff','Summary zero-rated','Detailed zero-rated','Diff','Summary VAT','Detailed VAT','VAT diff'].map(t => w(t, H))]};
      const line = o => [w(r2(o.net), M), w(r2(o.led), M), dc(o.dNet), w(r2(o.tax), M), w(r2(o.l1), M), dc(o.dTax), w(r2(o.zero), M), w(r2(o.l3), M), dc(o.dZero), w(r2(o.vat), M), w(r2(o.lv), M), dc(o.dVat)];
      aggRows(key, key, rows).map(g => [g, sumRow(g.rows)]).sort((a, b) => Math.abs(b[1].dNet) - Math.abs(a[1].dNet)).forEach(([g, o]) => s.rows.push([...lab(g.rows[0]).map(v => w(v, L)), ...line(o)])); s.rows.push([w('Total', TX), ...heads.slice(1).map(() => w('', TX)), ...line(sumRow(rows)).map(x => w(x.v, TM))]); return s; };
    return window.__docm.xlsxBuild([grp('By branch', r => r.br, r => [CC_LBL(r.br)], ['Branch'], [14], '14324F'), grp('By company', r => r.acc, r => [r.nm, r.acc], ['Insurer','Code'], [42,12], '2E9E74'), A, B]);
  }
"""
T = T[:k] + NEW + T[k:]           # the old workbook helpers stay in this closure (other sub-tabs were inserted in the middle of it)
S = S[:i] + T + S[j:]
o = S.index('  function xlsx(){', i + len(T)); e = S.index('\n  }\n', o) + 5
if 'Tax line detail · Sept 2026' not in S[o:e]: sys.exit('old workbook not found')
S = S[:o] + S[e:]; open(p, 'w', encoding='utf8').write(S); print('patched')
