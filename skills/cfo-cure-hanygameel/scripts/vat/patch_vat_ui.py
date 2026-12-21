#!/usr/bin/env python3
"""One-time patch (21 Dec 2026): VAT Audit sub-tabs read their months from the data instead of hard-coded Sep/Oct/Nov 2026.
Data comes from build_vat_screens.py (inv/dif rows carry the supply month YYYYMM at index 13, dup months are YYYYMM, feed fmt 2).
Idempotent: skips when the marker is present. Usage: python3 patch_vat_ui.py <Desk.html>"""
import sys
p = sys.argv[1]; S = open(p, encoding='utf8').read()
if '/*vat-dyn-months*/' in S: print('already patched'); sys.exit(0)
YML = "ym => ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'][+String(ym).slice(4,6)-1] + ' ' + String(ym).slice(0,4)"
R = [
 # ---- Reconciliation: months to the last month of the return
 ("const MONTHS = []; for(const y of [2025,2026]) for(let m=1;m<=12;m++){ const ym = y*100+m; if(ym <= 202611) MONTHS.push(ym); }",
  "/*vat-dyn-months*/ const LASTYM = Math.max(...Object.values(V.ret).flatMap(o=>Object.keys(o).map(Number))); window.__vatLast = LASTYM; const MONTHS = []; for(let y=2025;y<=Math.floor(LASTYM/100);y++) for(let m=1;m<=12;m++){ const ym = y*100+m; if(ym <= LASTYM) MONTHS.push(ym); }"),
 ("if((yms.indexOf(202609) >= 0 && V.dif) || (yms.indexOf(202610) >= 0 && V.difo)){", "if(V.dif && V.dif.some(r => yms.indexOf(+r[13]) >= 0)){"),
 ("for(const r of (yms.indexOf(202609) >= 0 ? V.dif : []).concat(yms.indexOf(202610) >= 0 ? (V.difo || []) : [])){", "for(const r of V.dif.filter(r => yms.indexOf(+r[13]) >= 0)){"),
 ("if(!single ? Y.some(m=>m>=202611) : Y[0]>=202611) h += `<div class=\"vr-warn\" style=\"border-style:dashed\">Nov 2026 is still open (data to ${V.sumasof ? new Date(V.sumasof).toLocaleDateString('en-GB', {day:'numeric', month:'short', year:'numeric'}) : '19 Dec 2026'})",
  "if(!single ? Y.some(m=>m>=window.__vatLast) : Y[0]>=window.__vatLast) h += `<div class=\"vr-warn\" style=\"border-style:dashed\">${(" + YML + ")(window.__vatLast)} is still open (data to ${V.sumasof ? new Date(V.sumasof).toLocaleDateString('en-GB', {day:'numeric', month:'short', year:'numeric'}) : ''})"),
 # ---- Summary invoices
 ("const st = {cc: 'ALL', acc: 'ALL', cg: 'ALL', line: 'ALL', m: '09'};\n  const MOF = r => r[13] === '10' ? '10' : '09', MLAB = {'09':'Sep 2026 supply period', '10':'Oct 2026 supply period', ALL:'Sep + Oct 2026'};",
  "const SMS = V.summ || [...new Set(V.inv.map(r=>r[13]))].sort(), YML = " + YML + ";\n  const st = {cc: 'ALL', acc: 'ALL', cg: 'ALL', line: 'ALL', m: SMS[SMS.length-1]};\n  const MOF = r => r[13], MLAB = new Proxy({}, {get: (o, k) => k === 'ALL' ? 'All months · كل الشهور' : YML(k) + ' supply period'});"),
 ("const DIF = {}; (V.dif||[]).forEach(r => DIF[r[0]+'|'+r[1]+'|09'] = r); (V.difo||[]).forEach(r => DIF[r[0]+'|'+r[1]+'|10'] = r);", "const DIF = {}; (V.dif||[]).forEach(r => DIF[r[0]+'|'+r[1]+'|'+r[13]] = r);"),
 ("<select id=\"vi-m\">${['09','10','ALL'].map(", "<select id=\"vi-m\">${SMS.concat(['ALL']).map("),
 (" October lists the summaries issued up to the data date; its ledger columns are the invoice-level October sales of the same account.", " Each month lists the summaries issued up to the data date; the ledger columns are the invoice-level sales of the same account in that month."),
 # ---- Differences
 ("const D = mkD(V.dif, '09'), D10 = mkD(V.difo || [], '10');", "const D = V.dif.map(r => mkD([r], r[13])[0]), D10 = [], DMS = [...new Set(D.map(r => r.m))].sort(), YML2 = " + YML + ";"),
 ("const st = {view:'br', cc:'ALL', co:'ALL', cg:'ALL', m:'09', msg:''};", "const st = {view:'br', cc:'ALL', co:'ALL', cg:'ALL', m:DMS[DMS.length-1], msg:''};"),
 ("const rows = ccl.map(cc => { const res = cal([202609], [cc], cc).salesRes, ins = -sum(D.filter(r => r.br === cc), 'dNet'); return {cc, res, ins, oth: res - ins}; });",
  "const rows = ccl.map(cc => { const res = cal([+st.m], [cc], cc).salesRes, ins = -sum(D.filter(r => r.br === cc && r.m === st.m), 'dNet'); return {cc, res, ins, oth: res - ins}; });"),
 ("<th>Bridge to the Reconciliation tab (Sep 2026 sales residual) · الربط بشاشة التسوية</th>", "<th>Bridge to the Reconciliation tab (${YML2(st.m)} sales residual) · الربط بشاشة التسوية</th>"),
 ("const SRC = st.m === '10' ? D10 : st.m === 'ALL' ? D.concat(D10) : D;", "const SRC = st.m === 'ALL' ? D : D.filter(r => r.m === st.m);"),
 ("${st.m === '09' ? 'Sep 2026' : st.m === '10' ? 'Oct 2026' : 'Sep + Oct 2026'}</span></h3>", "${st.m === 'ALL' ? 'All months' : YML2(st.m)}</span></h3>"),
 ("<select id=\"vdf-m\"><option value=\"09\"${st.m==='09'?' selected':''}>Sep 2026</option><option value=\"10\"${st.m==='10'?' selected':''}>Oct 2026</option><option value=\"ALL\"${st.m==='ALL'?' selected':''}>Sep + Oct 2026</option></select>",
  "<select id=\"vdf-m\">${DMS.map(k => `<option value=\"${k}\"${st.m===k?' selected':''}>${YML2(k)}</option>`).join('')}<option value=\"ALL\"${st.m==='ALL'?' selected':''}>All months</option></select>"),
 # ---- ZATCA status
 ("const st = {ym:'202609', cc:'ALL', kind:'ALL', tc:'ALL', trx:'ALL', c:'ALL', page:0};\n  const MON = {'202609':'Sep 2026', '202610':'Oct 2026', '202611':'Nov 2026 (to ' + (DATA.vatr.sumasof||'').slice(8).replace(/^0/,'') + ' Nov)'};",
  "const ZMS = [...new Set(Z.agg.map(r => r[1]))].sort(), ZYML = " + YML + ", ZAS = Z.asof || DATA.vatr.sumasof || '';\n  const st = {ym:ZMS[ZMS.length-1], cc:'ALL', kind:'ALL', tc:'ALL', trx:'ALL', c:'ALL', page:0};\n  const MON = {}; ZMS.forEach(k => MON[k] = ZYML(k) + (k === ZAS.slice(0,7).replace('-','') ? ' (to ' + ZAS.slice(8).replace(/^0/,'') + ')' : ''));"),
 ("(data to ${(DATA.vatr.sumasof||'').slice(8).replace(/^0/,'')} Nov). The two 1-Oct Riyadh rows are import invoices (IM_SLS) that are not sent through ZATCA; the rest are invoices issued today.",
  "(data to ${ZAS}). Rows dated 1 Oct in Riyadh are import invoices (IM_SLS) that are not sent through ZATCA; the latest days are invoices still being sent."),
 ("All summary invoices and credit notes issued in October and November are CLEARED except Bupa's October summary in BUR2 (MVI03-00030, issued 8 Nov, no ZATCA answer yet). The attention list covers Sept and Oct in full, but for November only standard (B2B) and summary invoices: the November simplified invoices without a response yet are counted in the table above (invoices of the last days are normally still waiting for ZATCA's answer); accepted-after-retry is listed for standard invoices only.",
  "${(() => { const sx = Z.agg.filter(r => r[2] === 'S' && r[6] !== '1'), n = sx.reduce((s, r) => s + r[12], 0); return n ? `Summary invoices or their credit notes not accepted yet: ${n} (see the attention list).` : 'All summary invoices and their credit notes are accepted by ZATCA.'; })()} The attention list shows every invoice not accepted, accepted after a retry, with an error or still queued (data to ${ZAS}); invoices of the last days are normally still waiting for ZATCA's answer."),
 # ---- Double reporting
 ("const MON = {'09':'Sep 2026', '10':'Oct 2026', 'ALL':'Sep + Oct 2026'};",
  "const DYML = " + YML + ", DMS2 = [...new Set(Z.agg.map(r => r[1]).concat(Z.sum.map(r => r[1])))].sort(), LSM = Z.sum.length ? Z.sum.map(r => r[1]).sort().slice(-1)[0] : '000000', OPEN = m => m > LSM;\n  const MON = {ALL:'All months'}; DMS2.forEach(k => MON[k] = DYML(k) + (OPEN(k) ? ' (summary not issued yet)' : ''));"),
 ("const st = {m:'09', br:'ALL', v:'ALL', cg:'ALL', line:'ALL', doc:'ALL', c:'ALL', page:0, apage:0, msg:''};", "const st = {m:LSM, br:'ALL', v:'ALL', cg:'ALL', line:'ALL', doc:'ALL', c:'ALL', page:0, apage:0, msg:''};"),
 ("g.verdict = g.sums.length ? (acc ? 'DUP' : oth ? 'RISK' : qn ? 'HOLD' : 'OK') : g.m === '10' ? (acc ? 'PEND'", "g.verdict = g.sums.length ? (acc ? 'DUP' : oth ? 'RISK' : qn ? 'HOLD' : 'OK') : OPEN(g.m) ? (acc ? 'PEND'"),
 ("g.risk = (g.m === '10' || g.sums.length) ? g.oth : [0, 0, 0];", "g.risk = (OPEN(g.m) || g.sums.length) ? g.oth : [0, 0, 0];"),
 ("g.hold = (g.m === '10' || g.sums.length) ? g.q : [0, 0, 0];", "g.hold = (OPEN(g.m) || g.sums.length) ? g.q : [0, 0, 0];"),
 ("if(r.m === '10' && !sn) return r.c === 'Q' ? 'Hold: queued, the insurer is billed by the monthly summary' : r.sf === 'Y' ? 'Summary pending: will be double reported once the Oct summary is sent' : '';",
  "if(OPEN(r.m) && !sn) return r.c === 'Q' ? 'Hold: queued, the insurer is billed by the monthly summary' : r.sf === 'Y' ? 'Summary pending: will be double reported once the ' + DYML(r.m) + ' summary is sent' : '';"),
 ("const KIND = r => r.c === 'Q' ? (r.m === '10' || sumNo(r) ? 'hold' : 'det') : r.m === '10' && !sumNo(r) ? 'pend'", "const KIND = r => r.c === 'Q' ? (OPEN(r.m) || sumNo(r) ? 'hold' : 'det') : OPEN(r.m) && !sumNo(r) ? 'pend'"),
 ("<select id=\"vd-m\">${['09', '10', 'ALL'].map(k => opt(k, st.m, MON[k])).join('')}</select>", "<select id=\"vd-m\">${DMS2.concat(['ALL']).map(k => opt(k, st.m, MON[k])).join('')}</select>"),
 ("CN.forEach(r => { const g = gap(r), open = r[1] === '10',", "CN.forEach(r => { const g = gap(r), open = r[1] === LSM,"),
 ("<td>${r[1] === '09' ? 'Sep 2026' : 'Oct 2026'}</td>", "<td>${DYML(r[1])}</td>"),
 ("Data to ${Z.cn.asof}: October credit notes are still arriving as the insurers' returns are processed.", "Data to ${Z.cn.asof}: credit notes of the latest month are still arriving as the insurers' returns are processed."),
 ("const U = Z.cn.unc.filter(r => (st.br === 'ALL' || r[0] === st.br));", "const U = Z.cn.unc.filter(r => (st.br === 'ALL' || r[0] === st.br) && (st.m === 'ALL' || !r[7] || r[7] === st.m));"),
 ("<span>فواتير تفصيلية بلا مرتجع · سبتمبر</span>", "<span>فواتير تفصيلية بلا مرتجع · ${st.m === 'ALL' ? 'كل الشهور' : DYML(st.m)}</span>"),
 ("These are the September invoices still reported in detail although the same insurer is billed by the summary. Tawuniya (التعاونية) accounts for almost all of them: its September summary was cancelled and re-issued in Riyadh and BUR1, and the detailed invoices were not credited again.",
  "These are detailed invoices still reported although the same insurer is billed by the summary of the same month, with no credit note against them."),
 ("<td>${g.m === '09' ? 'Sep' : 'Oct'}</td>", "<td>${DYML(g.m)}</td>"),
 ("<td>${r.m === '09' ? 'Sep 2026' : 'Oct 2026'}</td>", "<td>${DYML(r.m)}</td>"),
 ("${st.m === '10' ? 'No summary invoice for these filters.' : 'Nothing to show for these filters.'}", "${OPEN(st.m) ? 'No summary invoice for these filters.' : 'Nothing to show for these filters.'}"),
 ("For an insurer whose October summary is issued", "For an insurer whose summary of the month is issued"),
 # feed format 2: YYYYMMDD
 ("out.push({br, v, sn:String(prev), m:p[1].slice(0, 2), d:'2026-' + p[1].slice(0, 2) + '-' + p[1].slice(2),",
  "out.push({br, v, sn:String(prev), m:p[1].length === 8 ? p[1].slice(0, 6) : '2026' + p[1].slice(0, 2), d:p[1].length === 8 ? p[1].slice(0, 4) + '-' + p[1].slice(4, 6) + '-' + p[1].slice(6) : '2026-' + p[1].slice(0, 2) + '-' + p[1].slice(2),"),
]
miss = []
for a, b in R:
    n = S.count(a)
    if n == 0: miss.append(a[:90]); continue
    S = S.replace(a, b)
if miss: print('NOT FOUND:\n' + '\n'.join(miss)); sys.exit(1)
open(p, 'w', encoding='utf8').write(S); print('patched', len(R))
