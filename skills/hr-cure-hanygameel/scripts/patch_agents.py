#!/usr/bin/env python3
"""One-off patch of templates/hr_command_center.template.html:
 - overtime review + feasibility move out of «ملاحظات الرواتب» into their own group «الإضافي» (summary / review / feasibility), like the commission group
 - new group «فريق الوكلاء» (3D office, org chart + job descriptions, payroll-prep and month-close checklist)
Idempotent: refuses to run twice."""
import os, sys, shutil
KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(KIT, 'templates', 'hr_command_center.template.html')
s = open(P, encoding='utf8').read()
if 'p-agents-office' in s: print('already patched'); sys.exit(0)
shutil.copy(P, P + '.bak_agents')

def rep(old, new, cnt=1):
    global s
    assert s.count(old) == cnt, (s.count(old), old[:90])
    s = s.replace(old, new)

# ---------- CSS ----------
css = '''
/* agents team + overtime group */
.agt{display:grid;gap:10px;justify-items:center;margin:6px 0 4px}
.agt-l{display:flex;gap:12px;flex-wrap:wrap;justify-content:center;align-items:center}
.agt-v{width:2px;height:18px;background:var(--line)}
.agt-i{font-size:11px;color:var(--muted);border-top:2px dashed var(--line);padding-top:2px;min-width:70px;text-align:center}
.agn{background:var(--surface);border:1px solid var(--line);border-top:4px solid var(--c,var(--accent));border-radius:10px;padding:8px 14px;cursor:pointer;min-width:150px;text-align:center}
.agn:hover{background:var(--surface2)}.agn b{display:block;font-size:13.5px}.agn small{color:var(--muted);font-size:11px}
.agc{border-top:4px solid var(--c,var(--accent))}
.agc.flash{outline:2px solid var(--c,var(--accent))}
.agc ul{margin:6px 0 0;padding-inline-start:18px}.agc li{margin-bottom:3px}
.pill.nw{background:color-mix(in srgb,var(--accent3) 22%,transparent);color:var(--accent3);margin-inline-start:6px}
.pill.md{background:var(--surface2);color:var(--muted);font-family:var(--font-mono)}
.agchips{display:flex;gap:5px;flex-wrap:wrap;margin-top:8px}.agchips span{font-size:11.5px;background:var(--surface2);border-radius:99px;padding:2px 9px}
.cmp td.agk{width:34px;text-align:center}.cmp tr.agdone td:not(.agk){color:var(--muted)}.cmp tr.agdone .agt-t{text-decoration:line-through}
.cmp .lv-ok{color:var(--good)}.cmp .lv-warn{color:var(--warn)}.cmp .lv-bad{color:var(--bad)}.cmp .lv-none{color:var(--muted)}
#ago-frame{width:100%;height:min(78vh,820px);min-height:420px;border:0;display:block;background:#0b1220}
'''
rep('@media (prefers-reduced-motion:reduce){', css + '@media (prefers-reduced-motion:reduce){')

# ---------- panels ----------
rep('<section class="panel" id="p-notes-otf">', '<section class="panel" id="p-overtime-feas">')
rep('<section class="panel" id="p-notes-ot">', '<section class="panel" id="p-overtime-review">')
panels = '''<section class="panel" id="p-overtime-summary">
  <h2 id="ovs-h"></h2>
  <p class="lead" id="ovs-lead"></p>
  <div class="grid kpis" id="kpi-ovs"></div>
  <div class="card mt">
    <div class="nctl"><button class="btn sm" id="ovs-xl" type="button" data-ui="xl.btn"></button></div>
    <div class="scroll v"><table class="cmp" id="t-ovs"></table></div>
    <div class="note" id="ovs-note"></div>
  </div>
</section>
<section class="panel" id="p-agents-office">
  <h2 id="ago-h"></h2>
  <p class="lead" id="ago-lead"></p>
  <div class="card" style="padding:0;overflow:hidden"><iframe id="ago-frame" title="HR AI office" allow="fullscreen"></iframe></div>
  <div class="note" id="ago-note"></div>
</section>
<section class="panel" id="p-agents-org">
  <h2 id="ago2-h"></h2>
  <p class="lead" id="ago2-lead"></p>
  <div class="grid kpis" id="kpi-ago"></div>
  <div class="card"><div class="agt" id="ag-tree"></div></div>
  <div class="grid g2 mt" id="ag-cards"></div>
  <div class="note" id="ag-policy"></div>
</section>
<section class="panel" id="p-agents-tasks">
  <h2 id="agt-h"></h2>
  <p class="lead" id="agt-lead"></p>
  <div class="grid kpis" id="kpi-agt"></div>
  <div class="card mt">
    <div class="nctl">
      <label><span id="agt-fp"></span><select id="agt-per"></select></label>
      <label><span id="agt-fa"></span><select id="agt-ag"></select></label>
      <label><span id="agt-fv"></span><select id="agt-vw"></select></label>
      <button class="btn sm" id="agt-xl" type="button" data-ui="xl.btn"></button>
      <button class="btn sm" id="agt-rs" type="button"></button>
    </div>
    <div id="agt-tabs"></div>
  </div>
  <div class="note" id="agt-note"></div>
</section>

<section class="panel" id="p-notes-future">'''
rep('<section class="panel" id="p-notes-future">', panels)

# office source (kept out of the data blob)
rep('<script id="hr-data" type="application/json">/*DATA_JSON*/</script>',
    '<script id="hr-data" type="application/json">/*DATA_JSON*/</script>\n<script id="hr-office-src" type="text/plain">/*OFFICE_SRC*/</script>')

# ---------- i18n ----------
rep("d('nav.overview','Overview','نظرة عامة');", "d('nav.overview','Overview','نظرة عامة');d('nav.ag','AI agents team','فريق الوكلاء');d('nav.ag.office','3D office','المكتب 3D');d('nav.ag.org','Roles and job descriptions','الهيكل والوصف الوظيفي');d('nav.ag.tasks','Payroll prep and month close','تجهيز الرواتب والإقفال الشهري');d('nav.ovt','Overtime','الإضافي');d('nav.ovt.sum','Months summary','ملخص الأشهر');d('nav.ovt.rv','Overtime review','مراجعة الإضافي');d('nav.ovt.fe','Overtime feasibility','جدوى الإضافي');")

# ---------- nav ----------
rep("var IC={", "var IC={bot:'<rect x=\"5\" y=\"8\" width=\"14\" height=\"11\" rx=\"3\"/><path d=\"M12 8V4M9 13h.01M15 13h.01M9 16.5h6\"/>',clock:'<circle cx=\"12\" cy=\"12\" r=\"9\"/><path d=\"M12 7v5l3 2\"/>',")
rep(" {id:'overview',ic:'home',t:'nav.overview'},\n", " {id:'overview',ic:'home',t:'nav.overview'},\n {id:'agents',ic:'bot',t:'nav.ag',s:[['office','nav.ag.office'],['org','nav.ag.org'],['tasks','nav.ag.tasks']]},\n")
rep("['items','nav.nt.items'],['ot','nav.nt.ot'],['otf','nav.nt.otf'],", "['items','nav.nt.items'],")
rep(" {id:'leave',ic:'leave',t:'nav.leave'},\n", " {id:'overtime',ic:'clock',t:'nav.ovt',s:[['summary','nav.ovt.sum'],['review','nav.ovt.rv'],['feas','nav.ovt.fe']]},\n {id:'leave',ic:'leave',t:'nav.leave'},\n")
rep("if(!D.otf)NAV.forEach(function(g){if(g.id==='notes')g.s=g.s.filter(function(x){return x[0]!=='otf'})});",
    "if(!D.otf)NAV.forEach(function(g){if(g.id==='overtime')g.s=g.s.filter(function(x){return x[0]!=='feas'})});\nif(!(D.otrs&&D.otrs.length))NAV.forEach(function(g){if(g.id==='overtime')g.s=g.s.filter(function(x){return x[0]!=='review'})});\nif(!(D.otrs&&D.otrs.length)&&!D.otf)NAV=NAV.filter(function(g){return g.id!=='overtime'});\nif(!D.agents)NAV=NAV.filter(function(g){return g.id!=='agents'});")

# ---------- show hook ----------
rep("  $$('.panel').forEach(function(x){x.classList.remove('active','in')});p.classList.add('active');",
    "  $$('.panel').forEach(function(x){x.classList.remove('active','in')});p.classList.add('active');\n  if(typeof loadOffice==='function'){if(g==='agents'&&s==='office')loadOffice();else unloadOffice()}")

# ---------- JS ----------
js = r'''
/* ---------- overtime group: months summary ---------- */
function ovsRows(){var L=D.otrs||[],mr={};if(OF)otfMonthRows().forEach(function(q){mr[q.m]=q});
  var ms=[];L.forEach(function(o){if(ms.indexOf(o.month)<0)ms.push(o.month)});if(OF)(OF.months||[]).forEach(function(m){if(ms.indexOf(m)<0)ms.push(m)});ms.sort();
  return ms.map(function(m){var o=L.filter(function(x){return x.month===m})[0]||null,q=mr[m]||null,bad=o?o.rows.filter(function(r){return otRow(r)==='err'}).length:null,nt=o?o.rows.filter(function(r){return otRow(r)==='note'}).length:null;return {m:m,o:o,q:q,bad:bad,nt:nt}})}
function buildOvs(){if(!$('#t-ovs'))return;var R=ovsRows();if(!R.length)return;var f0=function(v){return v==null?'—':Math.round(v).toLocaleString('en-US')};
  $('#ovs-h').innerHTML=TI({en:'Overtime · months summary',ar:'الإضافي · ملخص الأشهر'});
  $('#ovs-lead').innerHTML=TI({en:'One row per month: the review result (statement, Cure item -6, voucher) next to the feasibility (revenue in the overtime windows against doctor and nurse cost). Open a month from the buttons.',ar:'صف لكل شهر: نتيجة المراجعة (البيان وبند -6 في Cure والقيد) بجانب الجدوى (الإيراد داخل نوافذ الإضافي مقابل تكلفة الطبيب والتمريض). افتح الشهر من الأزرار.'});
  var rv=R.filter(function(x){return x.o}),last=rv[rv.length-1],net=0,rev=0,cost=0,lose=0;R.forEach(function(x){if(x.q){net+=x.q.net;rev+=x.q.rev;cost+=x.q.cost+x.q.nur;lose+=x.q.bad}});
  kpi('#kpi-ovs',[{l:{en:'Months reviewed',ar:'أشهر مراجَعة'},v:rv.length},{l:{en:'Latest voucher total (SAR)',ar:'إجمالي آخر قيد (ريال)'},v:last?Math.round(last.o.sums.voucher):0,f:'k',n:last?{en:last.m,ar:last.m}:''},{l:{en:'Need action',ar:'تحتاج إجراء'},v:rv.reduce(function(a,x){return a+(x.bad||0)},0),c:'bad'},{l:{en:'Feasibility net, all months (SAR)',ar:'صافي الجدوى لكل الأشهر (ريال)'},v:Math.round(net),f:'k',c:net<0?'bad':'good'},{l:{en:'Doctors losing money (doctor-months)',ar:'أطباء بخسارة (طبيب-شهر)'},v:lose,c:'warn'}]);
  var th=['Month|الشهر','Staff|موظفون','Stmt hrs|ساعات البيان','Voucher|القيد','Cure -6|بند Cure','Diff|الفرق','Need action|تحتاج إجراء','Notes|ملاحظات','Doctors|أطباء','OT hours|ساعات','Revenue|الإيراد','Cost|التكلفة','Net|الصافي','Verdict|التقييم','Open|فتح'].map(function(x,i){var p=x.split('|');return '<th'+(i>0&&i<14?' class="num"':'')+'>'+TI({en:p[0],ar:p[1]})+'</th>'}).join('');
  $('#t-ovs').innerHTML='<thead><tr>'+th+'</tr></thead><tbody>'+R.map(function(x){var o=x.o,q=x.q,df=o?o.sums.voucher-o.sums.cure:null,cst=q?q.cost+q.nur:null;
    return '<tr><td class="mono">'+esc(x.m)+'</td><td class="num">'+(o?o.rows.length:'—')+'</td><td class="num">'+(o?Math.round(o.sums.stmt):'—')+'</td><td class="num">'+(o?f0(o.sums.voucher):'—')+'</td><td class="num">'+(o?f0(o.sums.cure):'—')+'</td><td class="num '+(df!=null&&Math.abs(df)>1?'s-diff':'')+'">'+(df==null?'—':(Math.round(df*100)/100).toLocaleString('en-US'))+'</td><td class="num">'+(x.bad==null?'—':x.bad)+'</td><td class="num">'+(x.nt==null?'—':x.nt)+'</td><td class="num">'+(q?q.n:'—')+'</td><td class="num">'+(q?Math.round(q.hrs):'—')+'</td><td class="num">'+(q?f0(q.rev):'—')+'</td><td class="num">'+(q?f0(cst):'—')+'</td><td class="num">'+(q?otfNet(q.net):'—')+'</td><td class="num">'+(q?otfPill(q.net,q.rev):'—')+'</td><td>'+(o?'<button class="btn sm" data-ovs="review" data-m="'+esc(x.m)+'">'+TI({en:'Review',ar:'المراجعة'})+'</button> ':'')+(q?'<button class="btn sm" data-ovs="feas" data-m="'+esc(x.m)+'">'+TI({en:'Feasibility',ar:'الجدوى'})+'</button>':'')+'</td></tr>'}).join('')+'</tbody>';
  $('#ovs-note').textContent=TI({en:'Each month is saved as it is reviewed; a month without a review shows only its feasibility.',ar:'كل شهر يُحفظ بعد مراجعته؛ والشهر بلا مراجعة يظهر فيه الجدوى فقط.'})}
function exportOvs(){var R=ovsRows();if(!R.length)return;var r2=function(v){return v==null?'':Math.round(v*100)/100};
  var A=[[XL('Month','الشهر'),XL('Staff','موظفون'),XL('Statement hours','ساعات البيان'),XL('Voucher','القيد'),XL('Cure -6','بند Cure -6'),XL('Need action','تحتاج إجراء'),XL('Notes','ملاحظات'),XL('Doctors','أطباء'),XL('OT hours','ساعات الإضافي'),XL('Revenue','الإيراد'),XL('Doctor + nurse cost','تكلفة الأطباء والتمريض'),XL('Net','الصافي')]].concat(R.map(function(x){var o=x.o,q=x.q;return [x.m,o?o.rows.length:'',o?r2(o.sums.stmt):'',o?r2(o.sums.voucher):'',o?r2(o.sums.cure):'',x.bad==null?'':x.bad,x.nt==null?'':x.nt,q?q.n:'',q?r2(q.hrs):'',q?r2(q.rev):'',q?r2(q.cost+q.nur):'',q?r2(q.net):'']}));
  saveXlsx('Overtime_Months_Summary.xlsx',[{name:XL('Overtime months','أشهر الإضافي'),rows:A,w:[10,10,14,14,14,12,10,10,12,14,18,14]}])}
function wireOvs(){var x=$('#ovs-xl');if(x)x.addEventListener('click',exportOvs);var t=$('#t-ovs');if(t)t.addEventListener('click',function(e){var b=e.target.closest&&e.target.closest('button[data-ovs]');if(!b)return;var m=b.dataset.m;
  if(b.dataset.ovs==='review'){otS.m=m;renderOT();show('overtime','review')}else{otfS.mo=m;otfS.view='month';if($('#otf-m'))$('#otf-m').value=m;if($('#otf-v'))$('#otf-v').value='month';renderOTF();show('overtime','feas')}})}

/* ---------- AI agents team ---------- */
var AG=D.agents||null,agS={per:'',ag:'all',vw:'all'},officeLang=null,AGORD=['hrm','payroll','dec','ot','gosi','close','audit'];
function agL(){return LANG==='en'?'en':'ar'}
function loadOffice(){var f=$('#ago-frame');if(!f||!AG)return;var l=agL();if(officeLang===l&&f.getAttribute('data-ok')==='1')return;var el=document.getElementById('hr-office-src');if(!el||!el.textContent.length)return;
  var h=el.textContent.split('@@/script').join('</script');h=h.replace('window.HR_LANG=window.HR_LANG||"ar";','window.HR_LANG="'+l+'";');f.srcdoc=h;f.setAttribute('data-ok','1');officeLang=l}
function unloadOffice(){var f=$('#ago-frame');if(f&&f.getAttribute('data-ok')==='1'){f.srcdoc='<!doctype html><title></title>';f.setAttribute('data-ok','0');officeLang=null}}
function agPeriods(){var c=(PN&&PN.current)||'';if(!/^\d{4}-\d{2}$/.test(c))c=new Date().toISOString().slice(0,7);var y=+c.slice(0,4),m=+c.slice(5),o=[];for(var i=0;i<3;i++){o.push(y+'-'+(m<10?'0':'')+m);m--;if(m<1){m=12;y--}}return o}
function agKey(){return 'hrcc-ag-'+agS.per}
function agState(){var st={};try{st=JSON.parse(localStorage.getItem(agKey())||'{}')}catch(e){}return st}
function agSave(st){try{localStorage.setItem(agKey(),JSON.stringify(st))}catch(e){}}
function agLive(k){try{var lv=function(c,en,ar){return {c:c,t:{en:en,ar:ar}}};
  if(k==='ot'||k==='otv'){var L=D.otrs||[],O=L[L.length-1];if(!O)return null;var bad=O.rows.filter(function(r){return otRow(r)==='err'}).length;
    if(k==='ot')return lv(bad?'warn':'ok','Last review '+O.month+': '+O.rows.length+' staff, '+bad+' need action','آخر مراجعة '+O.month+': '+O.rows.length+' موظف، '+bad+' تحتاج إجراء');
    var df=Math.round((O.sums.voucher-O.sums.cure)*100)/100;return lv(Math.abs(df)>1?'warn':'ok','Voucher '+O.voucher+' = '+Math.round(O.sums.voucher).toLocaleString('en-US')+' vs Cure '+Math.round(O.sums.cure).toLocaleString('en-US')+' (check it is posted)','القيد '+O.voucher+' = '+Math.round(O.sums.voucher).toLocaleString('en-US')+' مقابل Cure '+Math.round(O.sums.cure).toLocaleString('en-US')+' (تأكد من الترحيل)')}
  if(k==='comm'){if(!CM)return null;return lv('ok','Last commission review: '+(CM.month||''),'آخر مراجعة نسب: '+(CM.month||''))}
  if(k==='notes'){var n=noteView(PN.current).filter(function(x){return x.state==='new'||x.state==='carried'}).length;return lv(n?'warn':'ok',n+' open notes in '+PN.current,n+' ملاحظة مفتوحة في '+PN.current)}
  if(k==='gosi'){var gm=D.gosiMonths||[];if(!gm.length)return null;return lv('ok','Latest GOSI month: '+gm[gm.length-1],'آخر شهر تأمينات: '+gm[gm.length-1])}
  if(k==='letters'||k==='leaves'){if(!D.review)return null;return lv('ok','Letters, leaves and items review is in Payroll notes','مراجعة الخطابات والإجازات والبنود في «ملاحظات الرواتب»')}
  if(k==='move'){return lv('ok','Active staff now: '+HC,'القوى العاملة الحالية: '+HC)}
  return null}catch(e){return null}}
function buildAgents(){if(!AG)return;var T2=function(o){return TI({en:o.en,ar:o.ar})};
  $('#ago-h').innerHTML=TI({en:'HR AI agents team · 3D office',ar:'فريق الموارد البشرية بالذكاء الاصطناعي · المكتب 3D'});
  $('#ago-lead').innerHTML=TI({en:'A department of AI agents, each with a job description, read-only access to Cure and a reviewer above it. The wall screen counts the files each agent has handed over. Click a person for the job description; the right panel replays the real November 2026 run for the December payroll.',ar:'قسم من وكلاء الذكاء الاصطناعي، لكل وكيل وصف وظيفي وصلاحية قراءة فقط على Cure ومراجع فوقه. شاشة الحائط تعدّ الملفات التي سلّمها كل وكيل. اضغط على أي شخص لعرض وصفه؛ واللوحة اليمنى تعيد تشغيل نوفمبر 2026 الفعلي لرواتب ديسمبر.'});
  $('#ago-note').textContent=TI({en:'Agents only read: they never post, approve or edit anything in Cure and never send a bank file.',ar:'الوكلاء يقرؤون فقط: لا ترحيل ولا اعتماد ولا تعديل في Cure ولا رفع لملف بنك.'});
  var nResp=0,nNew=0;AGORD.forEach(function(k){var r=AG.roles[k];nResp+=r.resp.length;r.resp.forEach(function(x){if(x.new)nNew++})});
  $('#ago2-h').innerHTML=TI({en:'Roles and job descriptions',ar:'الهيكل والوصف الوظيفي'});
  $('#ago2-lead').innerHTML=TI({en:'Seven roles. Existing HR Command Center work is split between them and the tasks marked NEW are the ones the team should own but did not exist before. Click a role to jump to its job description.',ar:'سبع وظائف. أعمال HR Command Center الموجودة موزعة عليهم، والمهام المعلّمة جديد هي ما ينبغي أن يمتلكه الفريق ولم تكن موجودة من قبل. اضغط على وظيفة للانتقال لوصفها.'});
  var nt=0;AG.phases.forEach(function(p){nt+=p.items.length});
  kpi('#kpi-ago',[{l:{en:'Agents',ar:'الوكلاء'},v:AGORD.length},{l:{en:'Responsibilities',ar:'المسؤوليات'},v:nResp},{l:{en:'New responsibilities',ar:'مسؤوليات جديدة'},v:nNew,c:'warn'},{l:{en:'Checklist tasks',ar:'مهام القوائم'},v:nt}]);
  var nd=function(k){var r=AG.roles[k];return '<button class="agn" type="button" data-ag="'+k+'" style="--c:'+r.color+'"><b>'+T2(r)+'</b><small>'+esc(r.model)+'</small></button>'};
  $('#ag-tree').innerHTML='<div class="agt-l">'+nd('hrm')+'<span class="agt-i">'+TI({en:'independent',ar:'مستقل'})+'</span>'+nd('audit')+'</div><div class="agt-v"></div><div class="agt-l">'+nd('payroll')+'</div><div class="agt-v"></div><div class="agt-l">'+AG.acct.map(nd).join('')+'</div>';
  $('#ag-cards').innerHTML=AGORD.map(function(k){var r=AG.roles[k];return '<div class="card agc" id="agc-'+k+'" style="--c:'+r.color+'"><h3>'+T2(r)+' <span class="pill md">'+esc(r.model)+'</span></h3><div class="sub">'+TI({en:'Reports to: ',ar:'يرفع إلى: '})+T2(r.reports)+'</div><p style="margin:8px 0 0">'+T2(r.sum)+'</p><h3 style="margin-top:12px">'+TI({en:'Responsibilities',ar:'المسؤوليات'})+'</h3><ul>'+r.resp.map(function(x){return '<li>'+T2(x)+(x.new?'<span class="pill nw">'+TI({en:'NEW',ar:'جديد'})+'</span>':'')+'</li>'}).join('')+'</ul><h3 style="margin-top:12px">'+TI({en:'Data sources',ar:'مصادر البيانات'})+'</h3><div class="agchips">'+r.data.map(function(x){return '<span>'+T2(x)+'</span>'}).join('')+'</div><h3 style="margin-top:12px">'+TI({en:'Output',ar:'المخرجات'})+'</h3><div>'+T2(r.out)+'</div></div>'}).join('');
  $('#ag-policy').textContent=TI(AG.policy);
  /* checklist */
  if(!agS.per)agS.per=agPeriods()[0];
  $('#agt-h').innerHTML=TI({en:'Payroll preparation and month-end close',ar:'تجهيز الرواتب والإقفال الشهري'});
  $('#agt-lead').innerHTML=TI({en:'Every task has an owner agent, its source in Cure and whether it blocks the close. Ticks are kept in this browser per period; «From the data» shows what the screens already tell about the task.',ar:'لكل مهمة وكيل مسؤول ومصدرها في Cure وهل تمنع الإقفال. علامات الإنجاز تُحفظ في هذا المتصفح لكل فترة؛ وعمود «من البيانات» يعرض ما تقوله الشاشات عن المهمة.'});
  $('#agt-fp').innerHTML=TI({en:'Period',ar:'الفترة'});$('#agt-fa').innerHTML=TI({en:'Agent',ar:'الوكيل'});$('#agt-fv').innerHTML=TI({en:'Show',ar:'عرض'});
  fillSelect('#agt-per',agPeriods().map(function(m){return [m,{en:m,ar:m}]}),agS.per);
  fillSelect('#agt-ag',[['all',{en:'All agents',ar:'كل الوكلاء'}]].concat(AGORD.map(function(k){return [k,AG.roles[k]]})),agS.ag);
  fillSelect('#agt-vw',[['all',{en:'All tasks',ar:'كل المهام'}],['open',{en:'Not done',ar:'غير منجزة'}],['blk',{en:'Close blockers not done',ar:'موانع إقفال غير منجزة'}],['new',{en:'New tasks only',ar:'المهام الجديدة فقط'}]],agS.vw);
  $('#agt-rs').textContent=TI({en:'Clear ticks',ar:'مسح العلامات'});
  renderAgTasks()}
function renderAgTasks(){if(!AG)return;var st=agState(),tot=0,dn=0,bl=0,nw=0;
  AG.phases.forEach(function(p){p.items.forEach(function(t){tot++;if(st[t.id])dn++;else if(t.blk)bl++;if(t.new)nw++})});
  kpi('#kpi-agt',[{l:{en:'Tasks',ar:'المهام'},v:tot},{l:{en:'Done',ar:'منجزة'},v:dn,c:'good'},{l:{en:'Close blockers not done',ar:'موانع إقفال غير منجزة'},v:bl,c:bl?'bad':'good'},{l:{en:'New tasks',ar:'مهام جديدة'},v:nw,c:'warn'}]);
  var vis=function(t){if(agS.ag!=='all'&&t.agent!==agS.ag)return false;if(agS.vw==='open'&&st[t.id])return false;if(agS.vw==='blk'&&(st[t.id]||!t.blk))return false;if(agS.vw==='new'&&!t.new)return false;return true};
  $('#agt-tabs').innerHTML=AG.phases.map(function(p){var items=p.items.filter(vis);return '<h3 style="margin:14px 0 6px">'+TI(p)+'</h3><div class="scroll"><table class="cmp"><thead><tr><th></th><th>#</th><th>'+TI({en:'Task',ar:'المهمة'})+'</th><th>'+TI({en:'Agent',ar:'الوكيل'})+'</th><th>'+TI({en:'Source',ar:'المصدر'})+'</th><th>'+TI({en:'Blocks close',ar:'يمنع الإقفال'})+'</th><th>'+TI({en:'From the data',ar:'من البيانات'})+'</th></tr></thead><tbody>'+
   (items.length?items.map(function(t){var lv=t.live?agLive(t.live):null;return '<tr class="'+(st[t.id]?'agdone':'')+'"><td class="agk"><input type="checkbox" data-t="'+t.id+'" '+(st[t.id]?'checked':'')+'></td><td class="mono">'+t.id+'</td><td><span class="agt-t">'+TI(t)+'</span>'+(t.new?'<span class="pill nw">'+TI({en:'NEW',ar:'جديد'})+'</span>':'')+'</td><td>'+TI(AG.roles[t.agent])+'</td><td class="sub">'+esc(t.src)+'</td><td>'+(t.blk?'<span class="pill H">'+TI({en:'Yes',ar:'نعم'})+'</span>':'—')+'</td><td class="'+(lv?'lv-'+lv.c:'lv-none')+'">'+(lv?TI(lv.t):'—')+'</td></tr>'}).join(''):'<tr><td colspan="7"><div class="empty">'+TI({en:'Nothing to show',ar:'لا شيء للعرض'})+'</div></td></tr>')+'</tbody></table></div>'}).join('');
  $('#agt-note').textContent=TI({en:'The first run of each period starts with all ticks clear. Tasks marked NEW are additions to what the screens already covered.',ar:'أول تشغيل لكل فترة يبدأ بلا أي علامة. والمهام المعلّمة جديد هي إضافات على ما كانت الشاشات تغطيه.'})}
function exportAgTasks(){if(!AG)return;var st=agState(),A=[[XL('Period','الفترة'),XL('Phase','المرحلة'),XL('#','#'),XL('Task','المهمة'),XL('Agent','الوكيل'),XL('Source','المصدر'),XL('Blocks close','يمنع الإقفال'),XL('New','جديدة'),XL('Done','منجزة')]];
  AG.phases.forEach(function(p){p.items.forEach(function(t){A.push([agS.per,XL(p.en,p.ar),t.id,XL(t.en,t.ar),XL(AG.roles[t.agent].en,AG.roles[t.agent].ar),t.src,t.blk?XL('Yes','نعم'):'',t.new?XL('Yes','نعم'):'',st[t.id]?XL('Yes','نعم'):''])})});
  saveXlsx('HR_Payroll_Close_Checklist_'+agS.per+'.xlsx',[{name:XL('Checklist','القائمة'),rows:A,w:[10,18,6,70,28,40,12,8,8]}])}
function wireAgents(){if(!AG)return;
  $('#agt-per').addEventListener('change',function(e){agS.per=e.target.value;renderAgTasks()});
  $('#agt-ag').addEventListener('change',function(e){agS.ag=e.target.value;renderAgTasks()});
  $('#agt-vw').addEventListener('change',function(e){agS.vw=e.target.value;renderAgTasks()});
  $('#agt-xl').addEventListener('click',exportAgTasks);
  $('#agt-rs').addEventListener('click',function(){agSave({});renderAgTasks()});
  $('#agt-tabs').addEventListener('change',function(e){var t=e.target;if(!t.dataset||!t.dataset.t)return;var st=agState();if(t.checked)st[t.dataset.t]=true;else delete st[t.dataset.t];agSave(st);renderAgTasks()});
  $('#ag-tree').addEventListener('click',function(e){var b=e.target.closest&&e.target.closest('button[data-ag]');if(!b)return;var c=document.getElementById('agc-'+b.dataset.ag);if(!c)return;c.scrollIntoView({behavior:'smooth',block:'center'});c.classList.add('flash');setTimeout(function(){c.classList.remove('flash')},1400)})}
'''
rep("/* ---------- navigation ---------- */", js + "/* ---------- navigation ---------- */")
rep("buildCmDoctors();buildLeaveDays();", "buildCmDoctors();buildLeaveDays();buildOvs();buildAgents();")
rep("wireSS();wireOTF();wirePS();", "wireSS();wireOTF();wirePS();wireOvs();wireAgents();")
open(P, 'w', encoding='utf8').write(s)
print('patched', len(s))
