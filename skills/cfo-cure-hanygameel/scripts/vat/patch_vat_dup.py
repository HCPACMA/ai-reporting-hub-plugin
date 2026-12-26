#!/usr/bin/env python3
"""UI patch of the Double Reporting tab (26 Dec 2026), applied once. Double reported = detailed 388 accepted, inside a summary, with no credit note.
Settlement / discount credit notes (381, source CN) are listed apart; the Excel carries the invoices themselves. Usage: python3 patch_vat_dup.py <Desk.html>"""
import sys
p = sys.argv[1]; S = open(p, encoding='utf8').read()
i = S.index("VAT · SUB TAB 6 — Double-reporting check"); j = S.index("/* ---- VAT sub tab: opened transactions", i); T = S[i:j]
def R(a, b, n=1):
    global T
    c = T.count(a)
    if c < 1 or (n and c != n): sys.exit(f'{c} matches (want {n}): {a[:110]}')
    T = T.replace(a, b)
R("OK:['ok','Clean · سليم']};", "OK:['ok','Clean · سليم'], CRD:['ok','Cancelled by credit note · اتلغت بمرتجع']};")
R("  const SUMBY = {};", "  const UN = (Z.un || []).map(r => ({br:r[0], m:r[1], v:r[2], c:r[3], n:r[4], n15:r[5], n0:r[6], t15:r[7], t0:r[8], vt:r[9]}));   // detailed 388 still without a credit note\n  const CNL = (Z.cnl || []).map(r => ({br:r[0], m:r[1], v:r[2], sn:r[3], d:r[4], vn:r[5], f:r[6], t:r[7], t15:r[8], t0:r[9], vt:r[10], ss:r[11], ds:r[12]}));\n  const SUMBY = {};")
# groups: accepted = tax invoices only (credit notes when the document filter asks for them); double = the uncredited ones
R("      if(!inF(r.br, r.v, r.m) || (st.doc !== 'ALL' && r.it !== st.doc)) return;\n      const k = r.br", "      if(!inF(r.br, r.v, r.m) || r.it !== (st.doc === 'ALL' ? '388' : st.doc)) return;\n      const k = r.br")
R("    Object.values(G).forEach(g => {\n      g.sums", "    const UU = {}; if(st.doc !== '381') UN.forEach(r => { if(!inF(r.br, r.v, r.m) || (st.c !== 'ALL' && CL[r.c] !== st.c)) return; const k = r.br + '|' + r.m + '|' + r.v, a = amt(r, 1), q = UU[k] = UU[k] || [0, 0, 0]; q[0] += a[2]; q[1] += a[0]; q[2] += a[1]; });\n    Object.entries(G).forEach(([key, g]) => {\n      const un = UU[key] || [0, 0, 0];\n      g.sums")
R("g.verdict = g.sums.length ? (acc ? 'DUP' : oth", "g.verdict = g.sums.length ? (un[0] ? 'DUP' : acc && st.doc !== '381' ? 'CRD' : oth")
R("g.dup = g.verdict === 'DUP' ? g.acc : [0, 0, 0];", "g.dup = g.verdict === 'DUP' ? un : [0, 0, 0]; g.crd = g.sums.length && st.doc !== '381' ? g.acc.map((x, q) => x - un[q]) : [0, 0, 0];")
# generic feed reader
R("  let FEED = null;\n  function loadFeed(){\n    if(FEED) return Promise.resolve(FEED);", "  const FEEDS = {};\n  function loadFeed(key){\n    key = key || 'feed'; if(FEEDS[key]) return Promise.resolve(FEEDS[key]); if(!Z[key]) return Promise.resolve([]);")
R("const bin = atob(Z.feed)", "const bin = atob(Z[key])"); R("FEED = out; res(out);", "FEEDS[key] = out; res(out);")
# KPIs
R("H = tot('hold'), AC = tot('acc');", "H = tot('hold'), AC = tot('acc'), CR = tot('crd'), CS = CNL.filter(r => inF(r.br, r.v, r.m));")
R("<div><span>Detailed accepted by ZATCA</span>", "<div><span>Detailed invoices accepted by ZATCA</span>")
R("<div><span>Double reported · مرسلة مرتين</span><b class=\"num\" style=\"color:#c0392b\">", "<div><span>Still double reported · لسه مكررة بلا مرتجع</span><b class=\"num\" style=\"color:#c0392b\">")
R("      <div><span>Sent, not accepted · بلا قبول</span>", "      <div><span>Cancelled by credit note · اتلغت بمرتجع</span><b class=\"num\">${f0(CR[0])}</b><em>ex-VAT ${f2(CR[1])} · VAT ${f2(CR[2])}</em></div>\n      <div><span>Sent, not accepted · بلا قبول</span>")
# explanation + lists after the coverage block
R("    /* by branch */\n", """    if(!D[0] && SM.length && st.doc !== '381') h += `<p class="card-sub" style="color:var(--accent)"><b>No detailed insurer invoice is double reported for these filters.</b> <span dir="rtl">مفيش فواتير تفصيلية مكررة هنا.</span></p>`;
    if(D[0]) h += `<h4 class="vr-h">Invoices still double reported <span>الفواتير المكررة نفسها · ${f0(D[0])}</span></h4><div id="vd-un" class="vr-x"><p class="card-sub">Loading…</p></div>`;
    if(CS.length && st.doc !== '388'){ const sx = CS.reduce((q, r) => [q[0] + (st.line === 'tax' ? r.t15 : st.line === 'zero' ? r.t0 : r.t15 + r.t0), q[1] + (st.line === 'zero' ? 0 : r.vt)], [0, 0]);
      h += `<h4 class="vr-h">Settlement and discount credit notes <span>إشعارات تسوية وخصم · مش تكرار</span></h4><p class="card-sub">Rejections, volume and early-payment discounts from the insurer settlements, sent to ZATCA in these months: <b>${f0(CS.length)}</b> notes, ex-VAT ${f2(sx[0])}, VAT ${f2(sx[1])}. They refer to no detailed invoice, so they are not double reporting.</p><details><summary style="cursor:pointer;margin:6px 0">Show the notes · عرض الإشعارات</summary><div class="vr-x"><table class="aud-t vr-t"><thead><tr><th>Branch</th><th>Issued</th><th>ZATCA serial</th><th>Voucher</th><th>Insurer</th><th>Period</th><th>Description</th><th class="n">Ex-VAT</th><th class="n">VAT</th></tr></thead><tbody>${CS.map(r => `<tr><td>${CC_LBL(r.br)}</td><td>${r.d.slice(0, 4)}-${r.d.slice(4, 6)}-${r.d.slice(6)}</td><td>${r.sn}</td><td>${esc(r.vn || '-')}</td><td>${esc(insName(r.v))}</td><td>${r.f ? r.f + ' → ' + r.t : '-'}</td><td dir="rtl" style="white-space:normal;min-width:260px">${esc(r.ds)}</td><td class="n">${f2(st.line === 'tax' ? r.t15 : st.line === 'zero' ? r.t0 : r.t15 + r.t0)}</td><td class="n">${f2(st.line === 'zero' ? 0 : r.vt)}</td></tr>`).join('')}</tbody></table></div></details>`; }
    /* by branch */
""")
# by tax line
R("const o = {n:0, ex:0, vt:0}; A.forEach(r => { if(!inF(r.br, r.v, r.m) || (st.doc !== 'ALL' && r.it !== st.doc) ||", "const o = {n:0, ex:0, vt:0}; if(k === 'DUP'){ if(st.doc !== '381') UN.forEach(r => { if(!inF(r.br, r.v, r.m) || (st.c !== 'ALL' && CL[r.c] !== st.c)) return; o.n += F === 15 ? r.n15 : r.n0; o.ex += F === 15 ? r.t15 : r.t0; o.vt += F === 15 ? r.vt : 0; }); return o; }\n      A.forEach(r => { if(!inF(r.br, r.v, r.m) || r.it !== (st.doc === 'ALL' ? '388' : st.doc) ||")
R("Double reported invoices</th>", "Still double reported</th>")
# text
k = T.index("A detailed standard invoice (388 or its credit note 381) is <i>double reported</i>"); e = T.index("Branch 04 (Rafha)", k)
T = T[:k] + "A detailed standard invoice (388) is <i>still double reported</i> when ZATCA accepted it, the same branch also sent a summary invoice for that insurer and supply month, and no accepted credit note (381) refers to it. Once a credit note refers to it, it is <i>cancelled by credit note</i>. For an insurer whose summary is not issued yet the accepted invoices are <i>Summary pending</i> (queued ones <i>Hold</i>). Settlement and discount credit notes refer to no invoice and are listed apart: until 26 Dec 2026 this tab counted them, and every credit note of the month, as double reported. Summaries are taken net of their cancellation credit note. The Excel lists every invoice still double reported, the problem invoices and the settlement credit notes. " + T[e:]
# Excel button and on-screen list
R("const feed = await loadFeed(), blob = await buildXlsx(feed.filter(feedOk), G, SM);", "const feed = await loadFeed(), unl = await loadFeed('unf'), blob = await buildXlsx(feed.filter(feedOk), G, SM, unl.filter(feedOk), CS);")
R("    loadFeed().then(F => {\n", """    if(D[0]) loadFeed('unf').then(F => { const w = box.querySelector('#vd-un'); if(!w) return; const L = F.filter(feedOk), PZ = 25; st.upage = st.upage || 0; const np = Math.max(1, Math.ceil(L.length / PZ));
      const draw = () => { if(st.upage >= np) st.upage = 0;
        w.innerHTML = `<table class="aud-t vr-t"><thead><tr><th>Branch</th><th>Issued</th><th>Invoice no.</th><th>ZATCA serial</th><th>Insurer</th><th>Summary invoice</th><th class="n">Ex-VAT</th><th class="n">VAT</th></tr></thead><tbody>${L.slice(st.upage * PZ, st.upage * PZ + PZ).map(r => `<tr><td>${CC_LBL(r.br)}</td><td>${r.d}</td><td>${esc(r.doc)}</td><td>${r.sn}</td><td>${esc(insName(r.v))}</td><td>${esc(sumNo(r))}</td><td class="n">${f2(exOf(r))}</td><td class="n">${f2(vtOf(r))}</td></tr>`).join('')}</tbody></table><div class="vr-pg"><button type="button" class="vr-tab" data-u="-1">‹</button> <span>Page ${st.upage + 1} / ${np} · ${f0(L.length)} invoices</span> <button type="button" class="vr-tab" data-u="1">›</button></div>`;
        w.querySelectorAll('[data-u]').forEach(b => b.onclick = () => { st.upage = Math.min(np - 1, Math.max(0, st.upage + +b.dataset.u)); draw(); }); };
      draw(); }, () => {});
    loadFeed().then(F => {
""")
R("st.page = 0; st.apage = 0;", "st.page = 0; st.apage = 0; st.upage = 0;")
# workbook
R("async function buildXlsx(rows, G, SM){", "async function buildXlsx(rows, G, SM, unl, CS){")
R("(st.m === 'ALL' ? ['09', '10'] : [st.m])", "(st.m === 'ALL' ? DMS2 : [st.m])")
R("m === '09' ? 'Sep 2026' : 'Oct 2026', I(s.length)", "DYML(m), I(s.length)"); R("g.m === '09' ? 'Sep 2026' : 'Oct 2026'", "DYML(g.m)"); R("r.m === '09' ? 'Sep 2026' : 'Oct 2026'", "DYML(r.m)", 2)
R("g.verdict === 'DET' || g.verdict === 'OK' ? 'none'", "g.verdict === 'DET' || g.verdict === 'OK' || g.verdict === 'CRD' ? 'none'")
R("const sentRows = rows.filter(r => r.sf === 'Y' && KIND(r) !== 'det'),", "const sentRows = unl, probRows = rows.filter(r => r.c === 'X' || r.c === 'E' || r.c === 'R'),")
R("T('Detailed invoices that were sent and are also inside a summary invoice (or will be)')", "T('Detailed invoices still double reported: accepted by ZATCA, inside a summary invoice, no credit note')")
R("const sTot = sentRows.slice(0, cap); sent.push(", "const sTot = sentRows.slice(0, cap); if(!sTot.length) sent.push([X('No detailed invoice is double reported for these filters · مفيش فواتير تفصيلية مكررة')]); else sent.push(")
R("Array(9).fill({v:'', s:stl(2, FILL.grey, 0)}), ...[['K'", "Array(9).fill({v:'', s:stl(2, FILL.grey, 0)}), ...[['K'")
R("    /* sheet 5: summary invoices */", """    const prob = [[T('Detailed invoices with a problem: not accepted, or accepted after retry')], [X(note[0])], ih()]; prob[2].h = 34; probRows.slice(0, cap).forEach(r => prob.push(mk(r))); if(!probRows.length) prob.push([X('None · لا يوجد')]);
    if(!holdRows.length) hold.push([X('None · لا يوجد')]);
    const cs = [[T('Settlement and discount credit notes: not double reporting')], [X(note[0])], ['Branch', 'Month', 'Issued', 'ZATCA serial', 'Voucher', 'Insurer', 'Insurer VAT no.', 'Period from', 'Period to', 'Description', 'Ex-VAT 15 %', 'Ex-VAT 0 %', 'VAT'].map((t, i) => H(t, i > 9 ? 'teal' : 'navy'))]; cs[2].h = 34;
    CS.forEach(r => cs.push([CC_LBL(r.br), DYML(r.m), `${r.d.slice(0, 4)}-${r.d.slice(4, 6)}-${r.d.slice(6)}`, r.sn, r.vn, insName(r.v), r.v, r.f, r.t, X(r.ds, 'none'), N(r.t15), N(r.t0), N(r.vt)])); const csn = cs.length;
    if(CS.length) cs.push([{v:'Total', s:stl(2, FILL.grey, 0)}, ...Array(9).fill({v:'', s:stl(2, FILL.grey, 0)}), ...[['K', 't15'], ['L', 't0'], ['M', 'vt']].map(([L, k]) => ({f:`=SUBTOTAL(9,${L}4:${L}${csn})`, v:CS.reduce((s, r) => s + r[k], 0), s:stl(2, FILL.grey, 164)}))]); else cs.push([X('None · لا يوجد')]);
    /* sheet 5: summary invoices */""")
R("{name:'Detailed sent again', rows:sent,", "{name:'Double reported invoices', rows:sent,"); R("filter:`A3:Q${sent.length - 1}`", "filter:`A3:Q${Math.max(3, sTot.length + 3)}`")
R("      {name:'Hold - queued', rows:hold,", "      {name:'Problem invoices', rows:prob, w:[11, 10, 32, 17, 26, 14, 11, 12, 8, 14, 14, 14, 12, 22, 34, 20, 62], freeze:[6, 3], filter:`A3:Q${prob.length}`},\n      {name:'Settlement credit notes', rows:cs, w:[11, 10, 12, 14, 16, 34, 18, 12, 12, 70, 14, 14, 13], freeze:[5, 3], filter:`A3:M${csn}`},\n      {name:'Hold - queued', rows:hold,")
S = S[:i] + T + S[j:]; open(p, 'w', encoding='utf8').write(S); print('patched')
