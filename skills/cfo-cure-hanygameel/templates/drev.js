/* ---- Doctor revenue from invoices · إيرادات الأطباء من الفواتير (sub-tab of Doctor Monthly Analysis) ----
   Data DATA.drev (kit/scripts/drev/build_drev.py): per clinic cost centre, per day: cash / insurance net invoice value with and without
   pharmacy-specialty services, visits cash / insurance (distinct episodes per day with a positive net value; x = without pharmacy-only visits),
   and the ancillary clinics' services billed on the doctor's invoices (ER-dressing, lab, x-ray, worker examination, vaccinations). No expenses. */
(function(){
  const sec = document.getElementById('sec-docrev'); const X = window.__docm, R0 = DATA.drev; if(!sec || !X || !R0) return;
  const {CC, BRN, nf0, xlsxBuild, saveBlob, escH, jobInfo, chartBars, chartLine, TH0} = Object.assign({TH0:null}, X), $ = id => document.getElementById(id);
  const D0 = new Date(R0.d0 + 'T00:00:00Z'), NDAY = R0.days, dayIso = i => new Date(D0.getTime() + i*864e5).toISOString().slice(0,10);
  const isoIdx = s => Math.round((new Date(s + 'T00:00:00Z') - D0)/864e5);
  const MON = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'], AMON = ['يناير','فبراير','مارس','أبريل','مايو','يونيو','يوليو','أغسطس','سبتمبر','أكتوبر','نوفمبر','ديسمبر'];
  const MS = []; { let y = +R0.d0.slice(0,4), m = +R0.d0.slice(5,7); const last = dayIso(NDAY-1).slice(0,7); while(true){ const k = `${y}-${String(m).padStart(2,'0')}`; MS.push(k); if(k >= last) break; if(++m > 12){ m = 1; y++; } } }
  const mLab = m => MON[+m.slice(5,7)-1] + ' ' + m.slice(0,4), arM = (m, y) => AMON[+m.slice(5,7)-1] + (y ? ' ' + m.slice(0,4) : '');
  const ANC = [['26','Emergency / dressing','الضماد / الطوارئ'],['28','Laboratory','المختبر'],['29','X-Ray','الأشعة'],['44','Worker examination','فحص العمالة'],['47','Vaccinations','التطعيمات']];
  const ABR = {'Riyadh':'الرياض','Buraydah 1':'بريدة 1','Buraydah 2':'بريدة 2','Rafha':'رفحاء'};
  const f0 = v => (v < 0 ? '-' : '') + nf0(Math.abs(v)), fd = v => Math.abs(v) < 0.5 ? '0' : (v > 0 ? '+' : '-') + nf0(Math.abs(v));
  const pcd = (a, b) => b ? (a-b)/Math.abs(b) : null, fp = v => v === null || v === undefined || !isFinite(v) ? '—' : (v >= 0 ? '+' : '-') + Math.abs(v*100).toFixed(1) + '%';
  const docs = CC.filter(r => R0.o[r.org]);
  const depts = [...new Set(docs.map(r=>r.dept))].sort();
  const lastFull = (() => { const d = dayIso(NDAY-1); return d; })();

  sec.appendChild(el('div','section-head', `
    <div class="eyebrow">Departments · Doctor Monthly Analysis</div>
    <h2>Doctor revenue from invoices <span dir="rtl" style="font-weight:500;margin-inline-start:8px">· إيرادات الأطباء من الفواتير</span></h2>
    <p>Each doctor's clinic revenue straight from the patient invoices (not the ledger): cash and insurance net value, visits cash / insurance / total, revenue per visit and the services transferred to the ancillary clinics (ER-dressing, laboratory, x-ray, worker examination, vaccinations) on the doctor's invoices. No expenses. By default services whose specialty is <b>Pharmacy</b> are left out; tick the box to include them. Any date range from ${R0.d0} to ${lastFull}.</p>`));
  const bar = el('div','filter-bar');
  const inp = 'padding:8px 10px;border:1px solid var(--border);border-radius:8px;background:var(--surface);color:var(--ink);font:inherit';
  bar.innerHTML = `<div class="filter-group">
    <div class="filter-field"><label for="dr-branch">Branch</label><select id="dr-branch"><option value="all">All branches</option>${Object.entries(BRN).map(([k,v])=>`<option value="${k}">${v}</option>`).join('')}</select></div>
    <div class="filter-field"><label for="dr-dept">Department</label><select id="dr-dept"><option value="all">All departments</option>${depts.map(d=>`<option value="${escH(d)}">${escH(d)}</option>`).join('')}</select></div>
    <div class="filter-field"><label for="dr-preset">Period</label><select id="dr-preset"><option value="ytd">FY${lastFull.slice(0,4)} YTD</option><option value="py">FY${+lastFull.slice(0,4)-1} (full year)</option><option value="mtd">This month</option><option value="l3">Last 3 months</option><option value="l12">Last 12 months</option><option value="custom">Custom range</option></select></div>
    <div class="filter-field"><label for="dr-from">From</label><select id="dr-from">${MS.map((m,i)=>`<option value="${i}">${mLab(m)}</option>`).join('')}</select></div>
    <div class="filter-field"><label for="dr-to">To</label><select id="dr-to">${MS.map((m,i)=>`<option value="${i}">${mLab(m)}</option>`).join('')}</select></div>
    <div class="filter-field"><label for="dr-d0">From date · من تاريخ</label><input id="dr-d0" type="date" min="${R0.d0}" max="${lastFull}" style="${inp}"></div>
    <div class="filter-field"><label for="dr-d1">To date · إلى تاريخ</label><input id="dr-d1" type="date" min="${R0.d0}" max="${lastFull}" style="${inp}"></div>
    <div class="filter-field"><label for="dr-q">Find doctor · بحث باسم الطبيب</label><input id="dr-q" type="search" placeholder="اكتب اسم الطبيب…" style="min-width:200px;${inp}"></div>
    <div class="filter-field"><label for="dr-doc">Doctor (cost centre) · الطبيب (مركز التكلفة)</label><select id="dr-doc" style="min-width:300px"></select></div>
  </div>
  <div class="filter-group" style="margin-top:8px;gap:18px;flex-wrap:wrap">
    <label class="dm-chk"><input type="checkbox" id="dr-ph"> Include pharmacy services · شامل خدمات الصيدلية <em>(off by default)</em></label>
    <label class="dm-chk"><input type="checkbox" id="dr-job"> Only doctors on the job · على رأس العمل فقط <em>(active HR contract, no separation, salary in the last closed month)</em></label>
    <span style="flex:1"></span>
    <button class="dm-btn" id="dr-spdf" type="button">⬇ Summary PDF · تقرير ملخص</button>
    <button class="dm-btn" id="dr-xlsx" type="button">⬇ Excel (coloured)</button>
  </div><div class="as-of" id="dr-asof"></div>`;
  sec.appendChild(bar);
  const body = el('div'); body.id = 'dr-body'; sec.appendChild(body);
  const ST = {doc:'__all', models:[], M:null};

  /* ---------- aggregation ---------- */
  const IDX = {};   // org -> {r: rows sorted by day, a: anc rows}
  docs.forEach(r => { const o = R0.o[r.org]; IDX[r.org] = {r:o.r || [], a:o.a || []}; });
  const mOf = di => { const s = dayIso(di); return MS.indexOf(s.slice(0,7)); };
  const MOFD = new Int16Array(NDAY); for(let i=0;i<NDAY;i++) MOFD[i] = mOf(i);
  function agg(org, a, b, ph){
    const O = IDX[org], t = {cash:0, cred:0, rev:0, phC:0, phR:0, vC:0, vR:0, vA:0, anc:{}, ancq:{}, days:0, m:{}};
    if(!O || a > b) return t; ANC.forEach(x => { t.anc[x[0]] = 0; t.ancq[x[0]] = 0; });
    const mm = k => t.m[k] || (t.m[k] = {cash:0, cred:0, rev:0, phC:0, phR:0, vC:0, vR:0, vA:0, anc:0, ancq:0, ancBy:{}});
    for(const r of O.r){ const d = r[0]; if(d < a || d > b) continue;
      const cash = r[1] + (ph ? r[2] : 0), cred = r[3] + (ph ? r[4] : 0), vC = ph ? r[5] : r[7], vR = ph ? r[6] : r[8], k = MOFD[d], x = mm(k);
      t.cash += cash; t.cred += cred; t.phC += r[2]; t.phR += r[4]; t.vC += vC; t.vR += vR; if(cash || cred || vC || vR) t.days++;
      x.cash += cash; x.cred += cred; x.phC += r[2]; x.phR += r[4]; x.vC += vC; x.vR += vR; }
    for(const r of O.a){ const d = r[0]; if(d < a || d > b) continue; t.anc[r[1]] += r[2]; t.ancq[r[1]] += r[3]; const x = mm(MOFD[d]); x.anc += r[2]; x.ancq += r[3]; x.ancBy[r[1]] = (x.ancBy[r[1]] || 0) + r[2]; }
    t.rev = t.cash + t.cred; t.vA = t.vC + t.vR; Object.values(t.m).forEach(x => { x.rev = x.cash + x.cred; x.vA = x.vC + x.vR; });
    t.ancT = ANC.reduce((s, x) => s + t.anc[x[0]], 0); t.ancQ = ANC.reduce((s, x) => s + t.ancq[x[0]], 0); t.ph = t.phC + t.phR;
    return t;
  }
  const lyIdx = (iso) => { const y = +iso.slice(0,4) - 1, s = y + iso.slice(4); const d = isoIdx(s.endsWith('02-29') ? y + '-02-28' : s); return d; };
  function model(doc, a, b, ph){
    const t = agg(doc.org, a, b, ph), la = lyIdx(dayIso(a)), lb = lyIdx(dayIso(b)), tL = la >= 0 ? agg(doc.org, la, lb, ph) : null;
    const months = []; for(let k = MOFD[a]; k <= MOFD[b]; k++) months.push(k);
    return {doc, a, b, ph, t, tL, la, lb, months, job: jobInfo ? jobInfo(doc.org) : {state:'unknown'}};
  }

  /* ---------- filters ---------- */
  const setDates = () => { let fi = +$('dr-from').value, ti = +$('dr-to').value; if(fi > ti) [fi, ti] = [ti, fi]; const s = MS[fi] + '-01', e = MS[ti]; let ed = new Date(Date.UTC(+e.slice(0,4), +e.slice(5,7), 0)).toISOString().slice(0,10); if(ed > lastFull) ed = lastFull; $('dr-d0').value = s < R0.d0 ? R0.d0 : s; $('dr-d1').value = ed; };
  function applyPreset(){ const p = $('dr-preset').value, n = MS.length - 1, y = lastFull.slice(0,4); let fi = n, ti = n;
    if(p === 'ytd'){ fi = MS.indexOf(y + '-01'); } else if(p === 'py'){ fi = MS.indexOf((+y-1) + '-01'); ti = MS.indexOf((+y-1) + '-12'); } else if(p === 'l3'){ fi = n-2; } else if(p === 'l12'){ fi = n-11; } else if(p === 'custom') return;
    $('dr-from').value = Math.max(fi, 0); $('dr-to').value = Math.max(ti, 0); setDates(); }
  const range = () => { let a = isoIdx($('dr-d0').value || R0.d0), b = isoIdx($('dr-d1').value || lastFull); a = Math.max(0, Math.min(a, NDAY-1)); b = Math.max(0, Math.min(b, NDAY-1)); if(a > b) [a, b] = [b, a]; return [a, b]; };
  function docList(){ const br = $('dr-branch').value, dp = $('dr-dept').value, q = $('dr-q').value.trim(), job = $('dr-job').checked;
    return docs.filter(r => (br==='all'||r.br===br) && (dp==='all'||r.dept===dp) && (!q || String(r.name).includes(q)) && (!job || (jobInfo && jobInfo(r.org).state === 'working'))); }
  function fillDocs(list){ const sel = $('dr-doc'), cur = ST.doc;
    sel.innerHTML = `<option value="__all">All doctors · كل الأطباء (${list.length})</option>` + list.map(r=>`<option value="${r.org}">${escH(r.name)} | ${BRN[r.br]}</option>`).join('');
    sel.value = list.some(r=>r.org===cur) ? cur : '__all'; ST.doc = sel.value; }

  /* ---------- render ---------- */
  const kpi = (lab, val, sub, cls) => `<div class="card kpi dm-k"><div class="label">${lab}</div><div class="value num ${cls||''}">${val}</div><div class="delta flat">${sub||''}</div></div>`;
  const vs = (a, b) => b === null || b === undefined ? '' : `<span style="color:${a>=b?'var(--good)':'var(--critical)'}">${fd(a-b)} (${fp(pcd(a,b))})</span> vs last year`;
  const perTxt = (a, b) => `${dayIso(a)} → ${dayIso(b)}`;
  function render(){
    const [a, b] = range(), ph = $('dr-ph').checked, list = docList(); fillDocs(list);
    $('dr-asof').textContent = `Invoices to ${R0.asof} · ${perTxt(a,b)} · ${ph ? 'including' : 'excluding'} pharmacy services · last year = same dates one year earlier${lyIdx(dayIso(a)) < 0 ? ' (not available before ' + R0.d0 + ')' : ''}`;
    const models = list.map(r => model(r, a, b, ph)).filter(m => Math.abs(m.t.rev) > 0.5 || m.t.vA || m.t.ancT).sort((x, y) => y.t.rev - x.t.rev);
    ST.models = models; ST.M = ST.doc === '__all' ? null : (models.find(m => m.doc.org === ST.doc) || model(list.find(r=>r.org===ST.doc), a, b, ph));
    body.innerHTML = ''; if(ST.M) renderOne(ST.M); else renderAll(models, a, b);
  }
  function renderAll(ms, a, b){
    const s = k => ms.reduce((x, m) => x + m.t[k], 0), sL = k => ms.reduce((x, m) => x + (m.tL ? m.tL[k] : 0), 0), hasL = ms.some(m => m.tL);
    const k = el('div','dm-kpis'); k.innerHTML = kpi('Revenue · الإيراد', 'SAR ' + f0(s('rev')), hasL ? vs(s('rev'), sL('rev')) : '') + kpi('Cash · نقدي', 'SAR ' + f0(s('cash')), `${(s('rev') ? s('cash')/s('rev')*100 : 0).toFixed(1)}% of revenue`) + kpi('Insurance · تأمين', 'SAR ' + f0(s('cred')), `${(s('rev') ? s('cred')/s('rev')*100 : 0).toFixed(1)}% of revenue`)
      + kpi('Visits · المراجعين', nf0(s('vA')), `cash ${nf0(s('vC'))} · insurance ${nf0(s('vR'))}` + (hasL ? '<br>' + vs(s('vA'), sL('vA')) : '')) + kpi('Revenue per visit', 'SAR ' + nf0(s('vA') ? s('rev')/s('vA') : 0), hasL && sL('vA') ? `last year SAR ${nf0(sL('rev')/sL('vA'))}` : '') + kpi('Ancillary transfers · تحويلات', 'SAR ' + f0(s('ancT')), `${(s('rev') ? s('ancT')/s('rev')*100 : 0).toFixed(1)}% of revenue · ${nf0(s('ancQ'))} services`);
    body.appendChild(k);
    const c = el('div','card dm-card'); c.innerHTML = `<h3>All doctors · كل الأطباء</h3><p class="card-sub">One line per clinic, ${perTxt(a,b)}${hasL ? ', against the same dates last year' : ''}. Click a doctor to open the detail.</p>
      <div class="dm-scroll"><table class="dm-t"><thead><tr><th class="dm-l">#</th><th class="dm-l">Doctor · الطبيب</th><th class="dm-l">Branch</th><th class="dm-l">HR status</th><th>Cash</th><th>Insurance</th><th>Revenue</th>${hasL?'<th>Last year</th><th>Change</th>':''}<th>Visits cash</th><th>Visits ins.</th><th>Visits total</th>${hasL?'<th>Visits LY</th>':''}<th>Rev / visit</th><th>Ancillary transfers</th><th>% of rev.</th>${$('dr-ph').checked?'':'<th>Pharmacy (memo)</th>'}</tr></thead><tbody>
      ${ms.map((m,i) => { const t = m.t, L = m.tL, j = m.job; return `<tr data-org="${m.doc.org}" style="cursor:pointer"><td class="dm-l">${i+1}</td><td class="dm-l"><b>${escH(m.doc.name)}</b></td><td class="dm-l">${BRN[m.doc.br]}</td><td class="dm-l"><span class="dm-pill ${j.state==='working'?'ok':j.state==='left'?'bad':'warn'}">${j.state==='working'?'On the job':j.state==='left'?'Left':'Not linked'}</span></td><td>${f0(t.cash)}</td><td>${f0(t.cred)}</td><td><b>${f0(t.rev)}</b></td>${hasL?`<td>${L?f0(L.rev):'—'}</td><td style="color:${L&&t.rev<L.rev?'var(--critical)':'var(--good)'}">${L?fd(t.rev-L.rev):'—'}</td>`:''}<td>${nf0(t.vC)}</td><td>${nf0(t.vR)}</td><td><b>${nf0(t.vA)}</b></td>${hasL?`<td>${L?nf0(L.vA):'—'}</td>`:''}<td>${t.vA?nf0(t.rev/t.vA):'—'}</td><td>${f0(t.ancT)}</td><td>${t.rev?(t.ancT/t.rev*100).toFixed(1)+'%':'—'}</td>${$('dr-ph').checked?'':`<td style="color:var(--ink-muted)">${f0(t.ph)}</td>`}</tr>`; }).join('')}
      <tr class="dm-tot"><td class="dm-l"></td><td class="dm-l">Total · الإجمالي</td><td></td><td></td><td>${f0(s('cash'))}</td><td>${f0(s('cred'))}</td><td>${f0(s('rev'))}</td>${hasL?`<td>${f0(sL('rev'))}</td><td>${fd(s('rev')-sL('rev'))}</td>`:''}<td>${nf0(s('vC'))}</td><td>${nf0(s('vR'))}</td><td>${nf0(s('vA'))}</td>${hasL?`<td>${nf0(sL('vA'))}</td>`:''}<td>${s('vA')?nf0(s('rev')/s('vA')):'—'}</td><td>${f0(s('ancT'))}</td><td>${s('rev')?(s('ancT')/s('rev')*100).toFixed(1)+'%':'—'}</td>${$('dr-ph').checked?'':`<td>${f0(s('ph'))}</td>`}</tr></tbody></table></div>`;
    c.querySelectorAll('tr[data-org]').forEach(tr => tr.addEventListener('click', () => { ST.doc = tr.dataset.org; $('dr-doc').value = ST.doc; render(); }));
    body.appendChild(c); body.appendChild(notes());
  }
  function monthRows(M){ return M.months.map(k => { const x = M.t.m[k] || {cash:0,cred:0,rev:0,vC:0,vR:0,vA:0,anc:0,ancq:0,phC:0,phR:0,ancBy:{}}, ly = M.tL ? (M.tL.m[k-12] || {rev:0,vA:0,cash:0,cred:0,vC:0,vR:0}) : null;
      const part = (MS[k] === dayIso(M.a).slice(0,7) && dayIso(M.a).slice(8) !== '01') || (MS[k] === dayIso(M.b).slice(0,7) && dayIso(M.b) !== new Date(Date.UTC(+MS[k].slice(0,4), +MS[k].slice(5,7), 0)).toISOString().slice(0,10));
      return {k, lab:MS[k], part, x, ly}; }); }
  function renderOne(M){
    const t = M.t, L = M.tL, ph = M.ph;
    const k = el('div','dm-kpis'); k.innerHTML = kpi('Revenue · الإيراد', 'SAR ' + f0(t.rev), L ? vs(t.rev, L.rev) : '') + kpi('Cash · نقدي', 'SAR ' + f0(t.cash), L ? vs(t.cash, L.cash) : '') + kpi('Insurance · تأمين', 'SAR ' + f0(t.cred), L ? vs(t.cred, L.cred) : '')
      + kpi('Visits · المراجعين', nf0(t.vA), `cash ${nf0(t.vC)} · insurance ${nf0(t.vR)}` + (L ? '<br>' + vs(t.vA, L.vA) : '')) + kpi('Revenue per visit', 'SAR ' + nf0(t.vA ? t.rev/t.vA : 0), L && L.vA ? `last year SAR ${nf0(L.rev/L.vA)}` : '') + kpi('Ancillary transfers · تحويلات', 'SAR ' + f0(t.ancT), `${(t.rev ? t.ancT/t.rev*100 : 0).toFixed(1)}% of revenue` + (L ? '<br>' + vs(t.ancT, L.ancT) : ''));
    body.appendChild(k);
    const j = M.job, jb = el('div'); jb.innerHTML = `<p class="card-sub" style="margin:10px 0 0"><span class="dm-pill ${j.state==='working'?'ok':j.state==='left'?'bad':'warn'}">${j.state==='working'?'On the job':j.state==='left'?'Not on the job':'Not linked to HR'}</span> ${escH(j.txt||'')} · Cost centre ${M.doc.org} · ${BRN[M.doc.br]} · ${escH(M.doc.dept)}</p>`; body.appendChild(jb);
    const rows = monthRows(M), hasL = !!L, cell = v => `<td>${Math.abs(v)<0.5?'–':f0(v)}</td>`;
    const line = (lab, f, cls, tot, lyTot, isN) => `<tr class="${cls||''}"><td class="dm-l">${lab}</td>${rows.map(r=>cell(f(r))).join('')}<td><b>${isN?nf0(tot):f0(tot)}</b></td>${hasL?`<td>${lyTot===null?'':isN?nf0(lyTot):f0(lyTot)}</td><td>${lyTot===null?'':fd(tot-lyTot)}</td>`:''}</tr>`;
    const c = el('div','card dm-card'); c.innerHTML = `<h3>Monthly summary · الملخص الشهري</h3><p class="card-sub">${perTxt(M.a, M.b)}${rows.some(r=>r.part)?' · * = part of the month':''} · net invoice value (after discount, patient share and VAT, refunds deducted)${ph?' · pharmacy services included':' · pharmacy services excluded'}.</p>
      <div class="dm-scroll"><table class="dm-t"><thead><tr><th class="dm-l">Line</th>${rows.map(r=>`<th>${mLab(r.lab)}${r.part?'*':''}</th>`).join('')}<th>Total</th>${hasL?'<th>Last year</th><th>Change</th>':''}</tr></thead><tbody>
      ${line('Cash revenue · نقدي', r=>r.x.cash, 'g-cash', t.cash, L?L.cash:null)}${line('Insurance revenue · تأمين', r=>r.x.cred, 'g-cred', t.cred, L?L.cred:null)}${line('Total revenue · الإجمالي', r=>r.x.rev, 'g-tot dm-grp', t.rev, L?L.rev:null)}
      ${hasL?`<tr><td class="dm-l" style="color:var(--ink-muted)">Revenue · last year</td>${rows.map(r=>`<td style="color:var(--ink-muted)">${f0(r.ly.rev)}</td>`).join('')}<td style="color:var(--ink-muted)">${f0(L.rev)}</td><td></td><td></td></tr><tr><td class="dm-l" style="color:var(--ink-muted)">Change vs last year</td>${rows.map(r=>`<td style="color:${r.x.rev>=r.ly.rev?'var(--good)':'var(--critical)'}">${fd(r.x.rev-r.ly.rev)}</td>`).join('')}<td><b>${fd(t.rev-L.rev)}</b></td><td></td><td></td></tr>`:''}
      ${line('Visits cash · مراجعين نقدي', r=>r.x.vC, '', t.vC, L?L.vC:null, 1)}${line('Visits insurance · مراجعين تأمين', r=>r.x.vR, '', t.vR, L?L.vR:null, 1)}${line('Visits total · إجمالي المراجعين', r=>r.x.vA, 'dm-grp', t.vA, L?L.vA:null, 1)}
      <tr><td class="dm-l">Revenue per visit</td>${rows.map(r=>`<td>${r.x.vA?nf0(r.x.rev/r.x.vA):'–'}</td>`).join('')}<td><b>${t.vA?nf0(t.rev/t.vA):'–'}</b></td>${hasL?`<td>${L.vA?nf0(L.rev/L.vA):'–'}</td><td></td>`:''}</tr>
      ${line('Ancillary transfers · تحويلات للعيادات المساعدة', r=>r.x.anc, '', t.ancT, L?L.ancT:null)}
      ${ph?'':`<tr><td class="dm-l" style="color:var(--ink-muted)">Pharmacy services (memo, not included)</td>${rows.map(r=>`<td style="color:var(--ink-muted)">${f0(r.x.phC+r.x.phR)}</td>`).join('')}<td style="color:var(--ink-muted)">${f0(t.ph)}</td>${hasL?`<td style="color:var(--ink-muted)">${f0(L.ph)}</td><td></td>`:''}</tr>`}
      </tbody></table></div>`;
    body.appendChild(c);
    // referrals
    const r2 = el('div','card dm-card'); r2.innerHTML = `<h3>Transfers to ancillary clinics · التحويلات على العيادات المساعدة</h3><p class="card-sub">Services of these clinics billed on the doctor's invoices (service specialty), net value and quantity. They are part of the doctor's revenue above.</p>
      <div class="dm-scroll"><table class="dm-t"><thead><tr><th class="dm-l">Ancillary clinic</th><th>Revenue</th>${hasL?'<th>Last year</th><th>Change</th><th>%</th>':''}<th>Services</th>${hasL?'<th>Last year</th>':''}<th>% of doctor revenue</th>${rows.map(r=>`<th>${mLab(r.lab)}${r.part?'*':''}</th>`).join('')}</tr></thead><tbody>
      ${ANC.map(x => `<tr><td class="dm-l">${x[1]} · ${x[2]}</td><td><b>${f0(t.anc[x[0]])}</b></td>${hasL?`<td>${f0(L.anc[x[0]])}</td><td>${fd(t.anc[x[0]]-L.anc[x[0]])}</td><td>${fp(pcd(t.anc[x[0]],L.anc[x[0]]))}</td>`:''}<td>${nf0(t.ancq[x[0]])}</td>${hasL?`<td>${nf0(L.ancq[x[0]])}</td>`:''}<td>${t.rev?(t.anc[x[0]]/t.rev*100).toFixed(1)+'%':'—'}</td>${rows.map(r=>cell(r.x.ancBy[x[0]]||0)).join('')}</tr>`).join('')}
      <tr class="dm-tot"><td class="dm-l">Total</td><td>${f0(t.ancT)}</td>${hasL?`<td>${f0(L.ancT)}</td><td>${fd(t.ancT-L.ancT)}</td><td>${fp(pcd(t.ancT,L.ancT))}</td>`:''}<td>${nf0(t.ancQ)}</td>${hasL?`<td>${nf0(L.ancQ)}</td>`:''}<td>${t.rev?(t.ancT/t.rev*100).toFixed(1)+'%':'—'}</td>${rows.map(r=>cell(r.x.anc)).join('')}</tr></tbody></table></div>`;
    body.appendChild(r2);
    // charts
    if(chartBars && rows.length > 1){ const T = {ink:cssv('--ink'), mute:cssv('--ink-muted'), faint:cssv('--ink-faint'), grid:cssv('--border'), good:cssv('--good'), bad:cssv('--critical'), acc:cssv('--accent'), bg:cssv('--surface')}, labs = rows.map(r=>MON[+r.lab.slice(5,7)-1]+" '"+r.lab.slice(2,4));
      const ch = el('div'); ch.innerHTML = `<div class="grid grid-2"><div class="card dm-card"><h3>Revenue cash / insurance</h3>${chartBars(T,{labels:labs, stacks:[{c:'#2E9E74',name:'Cash',v:rows.map(r=>r.x.cash)},{c:'#C99A2E',name:'Insurance',v:rows.map(r=>r.x.cred)}], lines:[]})}</div><div class="card dm-card"><h3>Visits${hasL?' vs last year':''}</h3>${chartLine(T, labs, [{c:T.acc,name:'Visits',v:rows.map(r=>r.x.vA)}].concat(hasL?[{c:'#C99A2E',name:'Last year',v:rows.map(r=>r.ly.vA)}]:[]), {})}</div></div>`; body.appendChild(ch); }
    body.appendChild(notes());
  }
  const notes = () => el('div','card dm-card', `<h3>How the figures are built</h3><ul class="dm-ul">
    <li>Source: patient invoices and refund invoices in Cure (status posted), per clinic cost centre of the invoice's clinic (RC_CLINICAL_ENTITIES.ORGANIZATION_NO). Not the ledger, so it can differ from Doctor Monthly Analysis (credit notes, timing).</li>
    <li>Net value = billed amount − discount − patient share (unless billed to the patient) − VAT; refunds are deducted from revenue on the refund date. Cash = cash contract or non-credit invoice; insurance = credit invoice.</li>
    <li>Visits (المراجعين) = distinct patient episodes per invoice day whose net value is still positive after ALL their refunds (whenever the refund was made) — an invoice fully refunded later is not a visit; ${$('dr-ph').checked ? 'all visits' : 'visits with only pharmacy services are not counted'}.</li>
    <li>Pharmacy = services whose specialty is Pharmacy (30), left out by default. Ancillary transfers = services of specialty 26 ER/dressing, 28 laboratory, 29 x-ray, 44 worker examination, 47 vaccinations on the doctor's invoices.</li></ul>`);

  /* ---------- Excel ---------- */
  const XS = {h:{b:1,c:'FFFFFF',fill:'14324F',bd:1}, n:{nf:'#,##0;[Red]-#,##0;"–"',bd:1}, nb:{nf:'#,##0;[Red]-#,##0;"–"',bd:1,b:1}, l:{bd:1}, lb:{bd:1,b:1}, cash:{nf:'#,##0;[Red]-#,##0;"–"',bd:1,fill:'DDF1E6'}, cred:{nf:'#,##0;[Red]-#,##0;"–"',bd:1,fill:'FCEFD0'}, tot:{nf:'#,##0;[Red]-#,##0;"–"',bd:1,fill:'DCE9F7',b:1}, t:{b:1,sz:14,c:'14324F'}, s:{i:1,c:'4B5F6A'}};
  const cv = (v, s) => ({v: Math.round(v*100)/100, s});
  function sheetOne(M){
    const rows = monthRows(M), t = M.t, L = M.tL, R = [], hasL = !!L;
    R.push([{v:`${M.doc.name} · ${BRN[M.doc.br]} · cost centre ${M.doc.org}`, s:XS.t}]); R.push([{v:`Doctor revenue from invoices · ${perTxt(M.a, M.b)} · ${M.ph?'including':'excluding'} pharmacy services`, s:XS.s}]); R.push([]);
    R.push([{v:'Line',s:XS.h}, ...rows.map(r=>({v:mLab(r.lab)+(r.part?'*':''),s:XS.h})), {v:'Total',s:XS.h}, ...(hasL?[{v:'Last year',s:XS.h},{v:'Change',s:XS.h}]:[])]);
    const ln = (lab, f, s, tot, ly) => [{v:lab, s:s===XS.n?XS.l:{...s, nf:undefined}}, ...rows.map(r=>cv(f(r), s)), cv(tot, XS.nb), ...(hasL?[cv(ly, XS.n), cv(tot-ly, XS.nb)]:[])];
    R.push(ln('Cash revenue · نقدي', r=>r.x.cash, XS.cash, t.cash, L?L.cash:0)); R.push(ln('Insurance revenue · تأمين', r=>r.x.cred, XS.cred, t.cred, L?L.cred:0)); R.push(ln('Total revenue · الإجمالي', r=>r.x.rev, XS.tot, t.rev, L?L.rev:0));
    if(hasL) R.push(ln('Revenue · last year', r=>r.ly.rev, XS.n, L.rev, L.rev));
    R.push(ln('Visits cash · مراجعين نقدي', r=>r.x.vC, XS.n, t.vC, L?L.vC:0)); R.push(ln('Visits insurance · مراجعين تأمين', r=>r.x.vR, XS.n, t.vR, L?L.vR:0)); R.push(ln('Visits total · إجمالي المراجعين', r=>r.x.vA, XS.tot, t.vA, L?L.vA:0));
    if(hasL) R.push(ln('Visits · last year', r=>r.ly.vA, XS.n, L.vA, L.vA));
    R.push(ln('Revenue per visit', r=>r.x.vA?r.x.rev/r.x.vA:0, XS.n, t.vA?t.rev/t.vA:0, L&&L.vA?L.rev/L.vA:0));
    R.push(ln('Ancillary transfers · تحويلات', r=>r.x.anc, XS.n, t.ancT, L?L.ancT:0));
    if(!M.ph) R.push(ln('Pharmacy services (memo, not included)', r=>r.x.phC+r.x.phR, XS.n, t.ph, L?L.ph:0));
    R.push([]); R.push([{v:'Ancillary clinic',s:XS.h},{v:'Revenue',s:XS.h},{v:'Services',s:XS.h},...(hasL?[{v:'Last year',s:XS.h},{v:'Change',s:XS.h},{v:'Services LY',s:XS.h}]:[]),{v:'% of doctor revenue',s:XS.h}]);
    ANC.forEach(x => R.push([{v:x[1]+' · '+x[2],s:XS.l}, cv(t.anc[x[0]],XS.n), cv(t.ancq[x[0]],XS.n), ...(hasL?[cv(L.anc[x[0]],XS.n), cv(t.anc[x[0]]-L.anc[x[0]],XS.nb), cv(L.ancq[x[0]],XS.n)]:[]), {v:t.rev?t.anc[x[0]]/t.rev:0, s:{nf:'0.0%;[Red]-0.0%',bd:1}}]));
    R.push([{v:'Total',s:XS.lb}, cv(t.ancT,XS.tot), cv(t.ancQ,XS.tot), ...(hasL?[cv(L.ancT,XS.tot), cv(t.ancT-L.ancT,XS.tot), cv(L.ancQ,XS.tot)]:[]), {v:t.rev?t.ancT/t.rev:0, s:{nf:'0.0%;[Red]-0.0%',bd:1,b:1}}]);
    return {name:String(M.doc.name).replace(/[\\\/\?\*\[\]:]/g,' ').slice(0,28), rows:R, widths:[40, ...rows.map(()=>13), 14, 14, 14], freeze:[1,4]};
  }
  function sheetDaily(Ms){
    const R = [[{v:'Date',s:XS.h},{v:'Doctor',s:XS.h},{v:'Branch',s:XS.h},{v:'Cost centre',s:XS.h},{v:'Cash',s:XS.h},{v:'Insurance',s:XS.h},{v:'Total',s:XS.h},{v:'Visits cash',s:XS.h},{v:'Visits ins.',s:XS.h},{v:'Visits total',s:XS.h},{v:'Pharmacy (memo)',s:XS.h}]];
    Ms.forEach(M => { (IDX[M.doc.org].r||[]).forEach(r => { if(r[0] < M.a || r[0] > M.b) return; const c = r[1]+(M.ph?r[2]:0), i = r[3]+(M.ph?r[4]:0), vc = M.ph?r[5]:r[7], vr = M.ph?r[6]:r[8];
      R.push([{v:dayIso(r[0]),s:XS.l},{v:M.doc.name,s:XS.l},{v:BRN[M.doc.br],s:XS.l},{v:M.doc.org,s:{bd:1,nf:'@'}},cv(c,XS.n),cv(i,XS.n),cv(c+i,XS.nb),cv(vc,XS.n),cv(vr,XS.n),cv(vc+vr,XS.nb),cv(r[2]+r[4],XS.n)]); }); });
    return {name:'Daily', rows:R, widths:[12,40,12,13,13,13,13,11,11,11,14], freeze:[0,1], tab:'2E9E74'};
  }
  function sheetAll(ms){
    const hasL = ms.some(m=>m.tL), H = ['#','Doctor','Branch','HR status','Cash','Insurance','Revenue',...(hasL?['Last year','Change']:[]),'Visits cash','Visits ins.','Visits total',...(hasL?['Visits LY']:[]),'Rev / visit','Ancillary transfers','% of revenue','Pharmacy (memo)'];
    const R = [[{v:'All doctors · كل الأطباء — revenue from invoices', s:XS.t}], [{v:`${perTxt(ms[0].a, ms[0].b)} · ${ms[0].ph?'including':'excluding'} pharmacy services`, s:XS.s}], [], H.map(h=>({v:h,s:XS.h}))];
    ms.forEach((m,i) => { const t = m.t, L = m.tL; R.push([{v:i+1,s:XS.l},{v:m.doc.name,s:XS.lb},{v:BRN[m.doc.br],s:XS.l},{v:m.job.state==='working'?'On the job':m.job.state==='left'?'Left':'Not linked',s:XS.l},cv(t.cash,XS.cash),cv(t.cred,XS.cred),cv(t.rev,XS.tot),...(hasL?[cv(L?L.rev:0,XS.n),cv(L?t.rev-L.rev:0,XS.nb)]:[]),cv(t.vC,XS.n),cv(t.vR,XS.n),cv(t.vA,XS.nb),...(hasL?[cv(L?L.vA:0,XS.n)]:[]),cv(t.vA?t.rev/t.vA:0,XS.n),cv(t.ancT,XS.n),{v:t.rev?t.ancT/t.rev:0,s:{nf:'0.0%;[Red]-0.0%',bd:1}},cv(t.ph,XS.n)]); });
    const S = k => ms.reduce((a,m)=>a+m.t[k],0), SL = k => ms.reduce((a,m)=>a+(m.tL?m.tL[k]:0),0);
    R.push([{v:'',s:XS.lb},{v:'Total',s:XS.lb},{v:'',s:XS.lb},{v:'',s:XS.lb},cv(S('cash'),XS.tot),cv(S('cred'),XS.tot),cv(S('rev'),XS.tot),...(hasL?[cv(SL('rev'),XS.tot),cv(S('rev')-SL('rev'),XS.tot)]:[]),cv(S('vC'),XS.tot),cv(S('vR'),XS.tot),cv(S('vA'),XS.tot),...(hasL?[cv(SL('vA'),XS.tot)]:[]),cv(S('vA')?S('rev')/S('vA'):0,XS.tot),cv(S('ancT'),XS.tot),{v:S('rev')?S('ancT')/S('rev'):0,s:{nf:'0.0%;[Red]-0.0%',bd:1,b:1}},cv(S('ph'),XS.tot)]);
    return {name:'All doctors', rows:R, widths:[5,42,12,13,...H.slice(4).map(()=>13)], freeze:[2,4]};
  }
  $('dr-xlsx').addEventListener('click', async () => { const b = $('dr-xlsx'); if(b.disabled) return; const old = b.textContent; b.disabled = true; b.textContent = 'Preparing…';
    try{ const [a, bb] = range(), sheets = ST.M ? [sheetOne(ST.M), sheetDaily([ST.M])] : [sheetAll(ST.models), ...ST.models.slice(0, 120).map(sheetOne).map((s, i) => ({...s, name: (i+1) + ' ' + s.name.slice(0, 24)})), sheetDaily(ST.models)];
      const nm = ST.M ? `Doctor_revenue_${ST.M.doc.name.replace(/[^\w؀-ۿ]+/g,'_')}_${dayIso(a)}_${dayIso(bb)}.xlsx` : `Doctors_revenue_ALL_${dayIso(a)}_${dayIso(bb)}.xlsx`;
      await saveBlob(new Blob([xlsxBuild(sheets)], {type:'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'}), nm); }
    catch(e){ if(!(e && e.code==='declined')) console.error(e); } b.textContent = old; b.disabled = false; });

  /* ---------- Summary PDF (Arabic, same layout as the Doctor Monthly Analysis summary) ---------- */
  async function summaryPdf(models){
    const PW = 1684, PH = 1190, MX = 48, NAVY = '#14324F', INK = '#14232B', MUTE = '#4B5F6A', BAD = '#C0392B', GOOD = '#1E7A4F', AMB = '#8A5A00', AR = /[؀-ۿ]/, out = [], R = PW - MX;
    const F = (sz,b) => `${b?'700 ':'500 '}${sz}px "IBM Plex Sans Arabic","IBM Plex Sans","Segoe UI",Tahoma,Arial,sans-serif`;
    let cv2 = null, g, y, pg = 0;
    const closePage = async () => { if(!cv2) return; const bl = await new Promise(r => cv2.toBlob(r, 'image/jpeg', 0.92)); out.push({width:PW, height:PH, toBlob: cb => cb(bl)}); cv2.width = 1; cv2.height = 1; cv2 = null; };
    const txt = (s, x, yy, o={}) => { s = String(s == null ? '' : s); g.font = F(o.sz||22, o.b); g.fillStyle = o.c||INK; g.textBaseline = 'middle'; g.direction = AR.test(s) ? 'rtl' : 'ltr'; g.textAlign = o.al||'right'; g.fillText(s, x, yy); g.direction = 'ltr'; };
    const wrap = (s, x, w, o={}) => { const words = String(s).split(/\s+/), lh = (o.sz||22)*1.5; let line = ''; g.font = F(o.sz||22, o.b); words.forEach(wd => { const tr = line ? line+' '+wd : wd; g.direction = 'rtl'; const wi = g.measureText(tr).width; g.direction = 'ltr'; if(wi > w && line){ txt(line, x, y, o); y += lh; line = wd; } else line = tr; }); if(line){ txt(line, x, y, o); y += lh; } };
    const newPage = async (title, sub, left1, left2) => { await closePage(); cv2 = document.createElement('canvas'); cv2.width = PW; cv2.height = PH; g = cv2.getContext('2d'); g.fillStyle = '#fff'; g.fillRect(0,0,PW,PH); pg++;
      g.fillStyle = NAVY; g.fillRect(0,0,PW,104); txt(title, R, 38, {sz:36, b:1, c:'#fff'}); txt(sub, R, 80, {sz:23, c:'#C9D8E8'}); txt(left1 || '', MX, 38, {sz:22, c:'#C9D8E8', al:'left'}); txt(left2 || '', MX, 76, {sz:20, c:'#C9D8E8', al:'left'});
      txt('تقرير مولَّد من AI Reporting HUB · مجمع الفيحاء الطبي · ' + new Date().toISOString().slice(0,10), R, PH-24, {sz:16, c:'#7A8A94'}); txt('صفحة ' + pg, MX, PH-24, {sz:16, c:'#7A8A94', al:'left'}); y = 128; };
    const table = async (cols, rows, o={}) => { const rh = o.rh||34, xr = [R]; cols.forEach(cc => xr.push(xr[xr.length-1]-cc.w));
      const draw = (r, hd) => { if(hd){ g.fillStyle = NAVY; g.fillRect(xr[cols.length], y, R-xr[cols.length], rh+6); } else if(r.f){ g.fillStyle = r.f; g.fillRect(xr[cols.length], y, R-xr[cols.length], rh); }
        const cells = hd ? cols.map(cc=>({v:cc.h})) : r.c; cells.forEach((cell, i) => { const c2 = (cell && typeof cell==='object') ? cell : {v:cell}; if(c2.v===undefined || c2.v===null || c2.v==='') return; const al = i===0 ? 'right' : (hd ? 'center' : 'right'); const x = al==='center' ? xr[i]-cols[i].w/2 : xr[i]-10; txt(c2.v, x, y+(rh+(hd?6:0))/2, {sz:o.sz||21, b:hd||c2.b||r.b, c:hd?'#fff':(c2.c||INK), al}); });
        if(!hd){ g.fillStyle = '#E4EAEF'; g.fillRect(xr[cols.length], y+rh-1, R-xr[cols.length], 1); } y += rh + (hd?6:0); };
      draw(null, true); for(const r of rows){ if(y > PH-70-rh && o.paged){ await o.paged(); draw(null, true); } draw(r, false); } y += 14; };
    const tile = (x, w, lab, val, l1, l2, col, c2) => { g.fillStyle = '#F3F6F9'; g.fillRect(x, y, w, 176); g.fillStyle = col||NAVY; g.fillRect(x+w-6, y, 6, 176); txt(lab, x+w-20, y+26, {sz:22, c:MUTE}); txt(val, x+w-20, y+72, {sz:38, b:1, c:col||INK}); txt(l1, x+w-20, y+118, {sz:19, c:MUTE}); txt(l2, x+w-20, y+150, {sz:21, b:1, c:c2||MUTE}); };
    const colr = (v, bad) => Math.abs(v) < 0.5 ? INK : (v > 0) !== !!bad ? GOOD : BAD;
    const jobAr = j => j.state==='working' ? 'على رأس العمل' : j.state==='left' ? 'ليس على رأس العمل' : 'غير مربوط بسجل HR';
    const M0 = models[0], per = `${dayIso(M0.a)} – ${dayIso(M0.b)}`, perL = M0.tL ? `${dayIso(M0.la)} – ${dayIso(M0.lb)}` : '', phTxt = M0.ph ? 'شامل خدمات الصيدلية' : 'بدون خدمات الصيدلية';
    const page = async M => {
      const t = M.t, L = M.tL, rowsA = monthRows(M), rs = rowsA.length > 12 ? rowsA.slice(-12) : rowsA, multiY = rs[0].lab.slice(0,4) !== rs[rs.length-1].lab.slice(0,4);
      await newPage('تقرير إيرادات الطبيب من الفواتير', `${M.doc.name} · ${ABR[BRN[M.doc.br]]||BRN[M.doc.br]} · مركز التكلفة ${M.doc.org}`, per + ' · ' + phTxt, L ? 'مقارنة بـ ' + perL : 'بدون فترة مقارنة');
      const tw = (PW-2*MX-5*14)/6, tx = i => R - (i+1)*tw - i*14;
      const tl = (i, lab, a, b, fmt) => tile(tx(i), tw, lab, fmt(a), L ? 'العام الماضي: ' + fmt(b) : '', L ? `الفرق: ${fd(a-b)}${b ? ' (' + fp(pcd(a,b)) + ')' : ''}` : '', null, L ? colr(a-b) : MUTE);
      tl(0, 'إجمالي الإيراد (ريال)', t.rev, L&&L.rev, f0); tl(1, 'الإيراد النقدي', t.cash, L&&L.cash, f0); tl(2, 'إيراد التأمين', t.cred, L&&L.cred, f0);
      tl(3, 'إجمالي المراجعين', t.vA, L&&L.vA, nf0); tile(tx(4), tw, 'المراجعين نقدي · تأمين', `${nf0(t.vC)} · ${nf0(t.vR)}`, L ? `العام الماضي: ${nf0(L.vC)} · ${nf0(L.vR)}` : '', `متوسط الإيراد للمراجع ${t.vA ? nf0(t.rev/t.vA) : '—'}`, null, MUTE);
      tl(5, 'التحويلات للعيادات المساعدة', t.ancT, L&&L.ancT, f0); y += 176 + 16;
      const jb = M.job, jc = jb.state==='working' ? ['#D6F0E0', GOOD] : jb.state==='left' ? ['#F8D0CB', BAD] : ['#FCEFD0', AMB];
      g.fillStyle = jc[0]; g.fillRect(MX, y, PW-2*MX, 46); txt(`الحالة الوظيفية (HR): ${jobAr(jb)}` + (jb.lp ? ` · آخر راتب ${jb.lp}` : ''), R-16, y+23, {sz:21, b:1, c:jc[1]}); y += 60;
      const lw = 290, ew = L ? 108 : 0, tw2 = 118, mw = Math.floor((PW-2*MX-lw-tw2-2*ew)/rs.length);
      const cols = [{h:'البند',w:lw}, ...rs.map(r=>({h:arM(r.lab, multiY)+(r.part?'*':''), w:mw})), {h:'الإجمالي',w:tw2}, ...(L ? [{h:'العام الماضي',w:ew},{h:'الفرق',w:ew}] : [])];
      const mk = (lab, f, tot, ly, o={}) => { const cells = [{v:lab, b:o.b}, ...rs.map(r=>{ const v = f(r); return {v: Math.abs(v)<0.5?'–':(o.n?nf0(v):f0(v))}; }), {v:o.n?nf0(tot):f0(tot), b:1}]; if(L) cells.push({v: ly===null?'':(o.n?nf0(ly):f0(ly))}, {v: ly===null?'':fd(tot-ly), c: ly===null?null:colr(tot-ly), b:1}); return {c:cells, f:o.f}; };
      const rows = [mk('الإيراد النقدي', r=>r.x.cash, t.cash, L?L.cash:null, {f:'#DDF1E6'}), mk('إيراد التأمين', r=>r.x.cred, t.cred, L?L.cred:null, {f:'#FCEFD0'}), mk('إجمالي الإيراد', r=>r.x.rev, t.rev, L?L.rev:null, {f:'#DCE9F7', b:1})];
      if(L) rows.push({c:[{v:'إجمالي الإيراد · العام الماضي', c:MUTE}, ...rs.map(r=>({v:f0(r.ly.rev), c:MUTE})), {v:f0(L.rev), c:MUTE}, {v:''}, {v:''}], f:'#F6F8FA'}, {c:[{v:'الفرق عن العام الماضي', c:MUTE}, ...rs.map(r=>({v:fd(r.x.rev-r.ly.rev), c:colr(r.x.rev-r.ly.rev)})), {v:fd(t.rev-L.rev), c:colr(t.rev-L.rev), b:1}, {v:''}, {v:''}], f:'#F6F8FA'});
      rows.push(mk('المراجعين نقدي', r=>r.x.vC, t.vC, L?L.vC:null, {n:1}), mk('المراجعين تأمين', r=>r.x.vR, t.vR, L?L.vR:null, {n:1}), mk('إجمالي المراجعين', r=>r.x.vA, t.vA, L?L.vA:null, {n:1, b:1, f:'#EEF3F8'}));
      rows.push(mk('متوسط الإيراد للمراجع', r=>r.x.vA?r.x.rev/r.x.vA:0, t.vA?t.rev/t.vA:0, L?(L.vA?L.rev/L.vA:0):null, {n:1}), mk('التحويلات للعيادات المساعدة', r=>r.x.anc, t.ancT, L?L.ancT:null, {}));
      if(!M.ph) rows.push({c:[{v:'خدمات الصيدلية (للعلم، غير مشمولة)', c:MUTE}, ...rs.map(r=>({v:f0(r.x.phC+r.x.phR), c:MUTE})), {v:f0(t.ph), c:MUTE}, ...(L?[{v:f0(L.ph), c:MUTE},{v:''}]:[])], f:'#F6F8FA'});
      txt('الملخص الشهري · الإيراد والمراجعين' + (rs.length < rowsA.length ? ` (آخر ${rs.length} شهرًا؛ الإجمالي لكل الفترة)` : ''), R, y+14, {sz:25, b:1, c:NAVY}); y += 40;
      await table(cols, rows, {rh: L ? 34 : 38, sz: 19});
      // ancillary transfers
      txt('التحويلات على العيادات المساعدة · القيمة والعدد', R, y+14, {sz:25, b:1, c:NAVY}); y += 40;
      const ac = [{h:'العيادة المساعدة',w:280},{h:'الإيراد',w:160},...(L?[{h:'العام الماضي',w:160},{h:'الفرق',w:150},{h:'نسبة التغير',w:140}]:[]),{h:'عدد الخدمات',w:150},...(L?[{h:'العام الماضي',w:150}]:[]),{h:'% من إيراد الطبيب',w:180}];
      const arow = (lab, a, b, qa, qb, f, bold) => ({f, c:[{v:lab, b:bold}, {v:f0(a), b:1}, ...(L ? [{v:f0(b)}, {v:fd(a-b), c:colr(a-b), b:1}, {v:b ? fp(pcd(a,b)) : '—', c:colr(a-b)}] : []), {v:nf0(qa)}, ...(L ? [{v:nf0(qb)}] : []), {v:t.rev ? (a/t.rev*100).toFixed(1)+'%' : '—'}]});
      const arows = ANC.map(x => arow(x[2], t.anc[x[0]], L?L.anc[x[0]]:0, t.ancq[x[0]], L?L.ancq[x[0]]:0)); arows.push(arow('الإجمالي', t.ancT, L?L.ancT:0, t.ancQ, L?L.ancQ:0, '#DCE9F7', 1));
      await table(ac, arows, {rh:32, sz:19, paged: async () => { await newPage('تقرير إيرادات الطبيب من الفواتير (تابع)', M.doc.name, per, ''); }});
      if(y < PH-110) wrap(`ملاحظة: المصدر فواتير المرضى وفواتير المرتجع في Cure على مركز تكلفة عيادة الطبيب. الصافي بعد الخصم وحصة المريض والضريبة والمرتجعات. المراجعين = حلقات علاج مختلفة في يوم الفاتورة قيمتها موجبة بعد خصم كل مرتجعاتها (الفاتورة المرتجعة بالكامل لا تُحسب زيارة). ${M.ph ? '' : 'خدمات تخصص الصيدلية غير مشمولة. '}التحويلات = خدمات الطوارئ/الضماد والمختبر والأشعة وفحص العمالة والتطعيمات على فواتير الطبيب، وهي ضمن إيراده. ${rowsA.some(r=>r.part)?'* جزء من الشهر.':''}`, R-4, PW-2*MX-20, {sz:17, c:MUTE});
    };
    if(models.length > 1){
      const hasL = models.some(m=>m.tL), sub = `${models.length} طبيبًا · ${phTxt}`, kv = k => models.reduce((a,m)=>a+m.t[k],0), kl = k => models.reduce((a,m)=>a+(m.tL?m.tL[k]:0),0), tw = (PW-2*MX-4*14)/5;
      await newPage('ملخص إيرادات كل الأطباء من الفواتير', sub, per, hasL ? 'مقارنة بـ ' + perL : '');
      [['الإيراد (ريال)','rev',f0],['الإيراد النقدي','cash',f0],['إيراد التأمين','cred',f0],['إجمالي المراجعين','vA',nf0],['التحويلات للعيادات المساعدة','ancT',f0]].forEach((k,i) => { const x = R-(i+1)*tw-i*14; tile(x, tw, k[0], k[2](kv(k[1])), hasL ? 'العام الماضي: ' + k[2](kl(k[1])) : '', hasL ? `الفرق: ${fd(kv(k[1])-kl(k[1]))} (${fp(pcd(kv(k[1]),kl(k[1])))})` : '', null, hasL ? colr(kv(k[1])-kl(k[1])) : MUTE); }); y += 176 + 22;
      const cols = [{h:'#',w:50},{h:'الطبيب',w:360},{h:'الفرع',w:104},{h:'الحالة الوظيفية',w:160},{h:'نقدي',w:118},{h:'تأمين',w:118},{h:'الإجمالي',w:124},{h:'العام الماضي',w:118},{h:'الفرق',w:110},{h:'مراجعين نقدي',w:96},{h:'مراجعين تأمين',w:96},{h:'الإجمالي',w:88},{h:'التحويلات',w:106}];
      const rows = models.map((m,i) => ({c:[{v:String(i+1)}, {v:m.doc.name, b:1}, {v:ABR[BRN[m.doc.br]]||BRN[m.doc.br]}, {v:jobAr(m.job), c: m.job.state==='working'?GOOD:m.job.state==='left'?BAD:AMB}, {v:f0(m.t.cash)}, {v:f0(m.t.cred)}, {v:f0(m.t.rev), b:1}, {v:m.tL?f0(m.tL.rev):'—'}, {v:m.tL?fd(m.t.rev-m.tL.rev):'—', c:m.tL&&m.t.rev<m.tL.rev?BAD:GOOD}, {v:nf0(m.t.vC)}, {v:nf0(m.t.vR)}, {v:nf0(m.t.vA), b:1}, {v:f0(m.t.ancT)}], f: i%2 ? '#F7F9FB' : null}));
      rows.push({c:[{v:''}, {v:'الإجمالي', b:1}, {v:''}, {v:''}, {v:f0(kv('cash')), b:1}, {v:f0(kv('cred')), b:1}, {v:f0(kv('rev')), b:1}, {v:hasL?f0(kl('rev')):'—', b:1}, {v:hasL?fd(kv('rev')-kl('rev')):'—', b:1}, {v:nf0(kv('vC')), b:1}, {v:nf0(kv('vR')), b:1}, {v:nf0(kv('vA')), b:1}, {v:f0(kv('ancT')), b:1}], f:'#DCE9F7'});
      await table(cols, rows, {rh:30, sz:18, paged: async () => { await newPage('ملخص إيرادات كل الأطباء (تابع)', sub, per, ''); }});
    }
    for(const M of models) await page(M);
    await closePage(); return window.__xl.pdfFromCvs(out);
  }
  $('dr-spdf').addEventListener('click', async () => { const b = $('dr-spdf'); if(b.disabled) return; const ms = ST.M ? [ST.M] : ST.models; if(!ms.length) return; const old = b.textContent; b.disabled = true; b.textContent = 'جارٍ التحضير… ' + ms.length;
    try{ await saveBlob(await summaryPdf(ms), ms.length > 1 ? `Doctors_revenue_summary_ALL_${dayIso(ms[0].a)}_${dayIso(ms[0].b)}.pdf` : `Doctor_revenue_summary_${ms[0].doc.name.replace(/[^\w؀-ۿ]+/g,'_')}_${dayIso(ms[0].a)}_${dayIso(ms[0].b)}.pdf`); }
    catch(e){ if(!(e && e.code==='declined')){ console.error(e); b.textContent = 'Failed – see console'; setTimeout(()=>{ b.textContent = old; b.disabled = false; }, 2500); return; } } b.textContent = old; b.disabled = false; });

  /* ---------- events ---------- */
  $('dr-preset').addEventListener('change', () => { applyPreset(); render(); });
  ['dr-from','dr-to'].forEach(id => $(id).addEventListener('change', () => { $('dr-preset').value = 'custom'; setDates(); render(); }));
  ['dr-d0','dr-d1'].forEach(id => $(id).addEventListener('change', () => { $('dr-preset').value = 'custom'; render(); }));
  ['dr-branch','dr-dept','dr-ph','dr-job'].forEach(id => $(id).addEventListener('change', render));
  $('dr-q').addEventListener('input', render);
  $('dr-doc').addEventListener('change', () => { ST.doc = $('dr-doc').value; render(); });
  applyPreset(); render();
  window.__drev = {ST, agg, model, render, summaryPdf};
})();
