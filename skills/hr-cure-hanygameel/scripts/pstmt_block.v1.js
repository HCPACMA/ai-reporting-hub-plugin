
/* ---------- payroll statement: by branch, employee and nationality, monthly, reconciled to the GL ---------- */
var PYS=D.pstmt||null,pst={mo:(D.pstmt&&D.pstmt.months?D.pstmt.months[D.pstmt.months.length-1]:''),br:'all',nat:'all',q:'',st:'all'};
var PSALL={en:'All',ar:'الكل'};
function psN(v){return Math.round(v).toLocaleString('en-US')}
function psNet(r){return r[0]+r[1]+r[2]-r[3]-r[4]-r[5]}
function psGross(r){return r[0]+r[1]+r[2]}
function psDed(r){return r[3]+r[4]+r[5]}
function psNat(c){var n=PYS.nats[c];return n?n:{en:c,ar:c}}
function psIsS(c){return String(c)===String(PYS.saudi)}
function psBrO(){return Object.keys(PYS.branches).sort()}
function psMonthName(m){var mn=[['Jan','يناير'],['Feb','فبراير'],['Mar','مارس'],['Apr','أبريل'],['May','مايو'],['Jun','يونيو'],['Jul','يوليو'],['Aug','أغسطس'],['Sep','سبتمبر'],['Oct','أكتوبر'],['Nov','نوفمبر'],['Dec','ديسمبر']][+m.slice(5,7)-1];return (LANG==='en'?mn[0]:mn[1])+' '+m.slice(0,4)}
function psAll(mo){var out=[];PYS.staff.forEach(function(s){var r=s.m[mo];if(r)out.push({s:s,r:r})});return out}
function psRows(){var q=(pst.q||'').trim().toLowerCase();return psAll(pst.mo).filter(function(e){var s=e.s;
  if(pst.br!=='all'&&s.br!==pst.br)return false;
  if(pst.nat==='S'&&!psIsS(s.nat))return false;if(pst.nat==='N'&&psIsS(s.nat))return false;if(pst.nat!=='all'&&pst.nat!=='S'&&pst.nat!=='N'&&s.nat!==pst.nat)return false;
  if(pst.st==='P'&&e.r[7]!=='P')return false;if(pst.st==='O'&&e.r[7]==='P')return false;
  if(q&&s.c.toLowerCase().indexOf(q)<0&&s.n.toLowerCase().indexOf(q)<0)return false;return true}).sort(function(a,b){return a.s.br<b.s.br?-1:a.s.br>b.s.br?1:(a.s.c<b.s.c?-1:1)})}
function psTot(L){var t={n:0,b:0,p:0,o:0,g:0,a:0,m:0,gs:0,gc:0,d:0,net:0};L.forEach(function(e){var r=e.r;t.n++;t.b+=r[0];t.p+=r[1];t.o+=r[2];t.a+=r[3];t.m+=r[4];t.gs+=r[5];t.gc+=r[6];t.g+=psGross(r);t.d+=psDed(r);t.net+=psNet(r)});return t}
function psStat(r){return r[7]==='P'?{en:'Posted',ar:'مرحّل'}:{en:'Not posted',ar:'غير مرحّل'}}
function psRecon(){return PYS.months.map(function(m){var L=psAll(m),P=L.filter(function(e){return e.r[7]==='P'}),U=L.filter(function(e){return e.r[7]!=='P'}),g=PYS.gl[m]||{},tp=psTot(P),tu=psTot(U),tl=psTot(L);
  return {m:m,n:L.length,np:P.length,net:tp.net,gl:g.gl_net,diff:g.gl_net==null?null:Math.round(tp.net-g.gl_net),gosi:tp.gc,glg:g.gl_gosi,diffg:g.gl_gosi==null?null:Math.round(tp.gc-g.gl_gosi),nu:U.length,netu:tu.net,netAll:tl.net,exp:g.gl_exp,gross:tl.g}})}
var psTH=[['Code','الكود'],['Employee','الموظف'],['Nationality','الجنسية'],['Basic','الأساسي',1],['Allowances','البدلات',1],['Overtime','الإضافي',1],['Gross','الإجمالي',1],['Absence','الغياب',1],['Other deductions','خصومات أخرى',1],['GOSI (employee)','التأمينات (موظف)',1],['Net pay','صافي الراتب',1],['Status','الحالة']];
function psThead(){return '<thead><tr>'+psTH.map(function(x){return '<th'+(x[2]?' class="num"':'')+'>'+TI({en:x[0],ar:x[1]})+'</th>'}).join('')+'</tr></thead>'}
function psTotRow(lbl,t){return '<tr style="font-weight:700;background:rgba(127,127,127,.12)"><td colspan="3">'+lbl+' <span class="hint">('+t.n+')</span></td><td class="num">'+psN(t.b)+'</td><td class="num">'+psN(t.p)+'</td><td class="num">'+psN(t.o)+'</td><td class="num">'+psN(t.g)+'</td><td class="num">'+psN(t.a)+'</td><td class="num">'+psN(t.m)+'</td><td class="num">'+psN(t.gs)+'</td><td class="num">'+psN(t.net)+'</td><td></td></tr>'}
function psBody(L){var h='',cur=null,grp=[];
  function flush(){if(cur!==null&&grp.length)h+=psTotRow(TI({en:'Total ',ar:'إجمالي '})+TI(PYS.branches[cur]),psTot(grp));grp=[]}
  L.forEach(function(e){var s=e.s,r=e.r;if(s.br!==cur){flush();cur=s.br;h+='<tr><td colspan="12" style="font-weight:700;background:rgba(80,130,220,.14)">'+TI(PYS.branches[cur])+'</td></tr>'}
    grp.push(e);h+='<tr><td class="mono">'+esc(s.c)+'</td><td>'+esc(s.n)+'</td><td>'+TI(psNat(s.nat))+'</td><td class="num">'+psN(r[0])+'</td><td class="num">'+psN(r[1])+'</td><td class="num">'+psN(r[2])+'</td><td class="num">'+psN(psGross(r))+'</td><td class="num">'+psN(r[3])+'</td><td class="num">'+psN(r[4])+'</td><td class="num">'+psN(r[5])+'</td><td class="num"><b>'+psN(psNet(r))+'</b></td><td>'+(r[7]==='P'?'<span class="pill ok2">':'<span class="pill warn2">')+TI(psStat(r))+'</span></td></tr>'});
  flush();return h}
function psReconHtml(){var R=psRecon(),h='<thead><tr>'+[['Month','الشهر'],['Posted staff','موظفون مرحّلون',1],['Statement net (posted)','صافي البيان (مرحّل)',1],['GL 2121001 staff accounts','الأستاذ 2121001 حسابات الموظفين',1],['Difference','الفرق',1],['Company GOSI (statement)','تأمينات الشركة (البيان)',1],['GL 3140002','الأستاذ 3140002',1],['Difference','الفرق',1],['Not posted rows','سطور غير مرحّلة',1],['Their net','صافيها',1]].map(function(x){return '<th'+(x[2]?' class="num"':'')+'>'+TI({en:x[0],ar:x[1]})+'</th>'}).join('')+'</tr></thead><tbody>';
  var ok=function(d){return d==null?'—':(d===0?'<span class="pill ok2">0</span>':'<span class="pill warn2">'+psN(d)+'</span>')};
  R.forEach(function(x){h+='<tr'+(x.m===pst.mo?' style="background:rgba(80,130,220,.14)"':'')+'><td class="mono">'+x.m+'</td><td class="num">'+x.np+'</td><td class="num">'+psN(x.net)+'</td><td class="num">'+(x.gl==null?'—':psN(x.gl))+'</td><td class="num">'+ok(x.diff)+'</td><td class="num">'+psN(x.gosi)+'</td><td class="num">'+(x.glg==null?'—':psN(x.glg))+'</td><td class="num">'+ok(x.diffg)+'</td><td class="num">'+x.nu+'</td><td class="num">'+psN(x.netu)+'</td></tr>'});
  return h+'</tbody>'}
function buildPS(){if(!PYS)return;
  $('#ps-h').innerHTML=TI({en:'Payroll statement by branch',ar:'بيان الرواتب حسب الفرع'});
  $('#ps-lead').innerHTML=TI({en:'Every employee paid in the month, grouped by branch, with nationality, earnings, deductions and net pay. The month is reconciled to the general ledger below (the GL is the basis).',ar:'كل موظف صُرف له راتب في الشهر، مجمّعين حسب الفرع، مع الجنسية والاستحقاقات والخصومات وصافي الراتب. يُطابق الشهر مع الأستاذ العام أدناه (الأستاذ العام هو الأساس).'});
  [['ps-fm',{en:'Month',ar:'الشهر'}],['ps-fb',{en:'Branch',ar:'الفرع'}],['ps-fn',{en:'Nationality',ar:'الجنسية'}],['ps-fs',{en:'Status',ar:'الحالة'}],['ps-fq',{en:'Code or name',ar:'كود أو اسم'}],['ps-rh',{en:'Reconciliation to the general ledger',ar:'المطابقة مع الأستاذ العام'}]].forEach(function(x){$('#'+x[0]).innerHTML=TI(x[1])});
  fillSelect('#ps-m',PYS.months.slice().reverse().map(function(m){return [m,{en:psMonthName(m),ar:psMonthName(m)}]}),pst.mo);
  fillSelect('#ps-br',[['all',PSALL]].concat(psBrO().map(function(k){return [k,PYS.branches[k]]})),pst.br);
  var nl=Object.keys(PYS.nats).sort(function(a,b){return (psIsS(b)?1:0)-(psIsS(a)?1:0)||(a<b?-1:1)});
  fillSelect('#ps-nat',[['all',PSALL],['S',{en:'Saudi',ar:'سعودي'}],['N',{en:'Non-Saudi',ar:'غير سعودي'}]].concat(nl.map(function(k){return [k,psNat(k)]})),pst.nat);
  fillSelect('#ps-st',[['all',PSALL],['P',{en:'Posted',ar:'مرحّل'}],['O',{en:'Not posted',ar:'غير مرحّل'}]],pst.st);
  $('#ps-xl').innerHTML=TI({en:'Excel',ar:'Excel'});$('#ps-pdf').innerHTML='PDF';
  renderPS()}
function renderPS(){if(!PYS)return;var L=psRows(),t=psTot(L);
  kpi('#kpi-ps',[{l:{en:'Employees',ar:'الموظفون'},v:t.n,n:{en:psMonthName(pst.mo),ar:psMonthName(pst.mo)}},{l:{en:'Gross pay',ar:'إجمالي الاستحقاق'},v:Math.round(t.g),n:{en:'basic + allowances + overtime',ar:'أساسي + بدلات + إضافي'}},{l:{en:'Deductions',ar:'الخصومات'},v:Math.round(t.d),n:{en:'absence, other, GOSI (employee)',ar:'غياب وأخرى وتأمينات (موظف)'}},{l:{en:'Net pay',ar:'صافي الرواتب'},v:Math.round(t.net),c:'good',n:{en:'equals GL staff accounts for posted rows',ar:'يساوي حسابات الموظفين بالأستاذ للمرحّل'}},{l:{en:'Company GOSI',ar:'تأمينات الشركة'},v:Math.round(t.gc),n:{en:'not part of net pay',ar:'ليست ضمن صافي الراتب'}}]);
  $('#t-ps').innerHTML=psThead()+'<tbody>'+(L.length?psBody(L)+psTotRow(TI({en:'Grand total',ar:'الإجمالي العام'}),t):'<tr><td colspan="12">—</td></tr>')+'</tbody>';
  $('#ps-count').textContent=L.length+' / '+psAll(pst.mo).length;
  $('#t-psr').innerHTML=psReconHtml();
  $('#ps-note').innerHTML=esc(TI({en:PYS.note_en,ar:PYS.note_ar}))}
function psSummary(mo){var by={};psAll(mo).forEach(function(e){var b=by[e.s.br]=by[e.s.br]||{S:[],N:[]};(psIsS(e.s.nat)?b.S:b.N).push(e)});return by}
function exportPS(){var L=psRows(),mo=pst.mo,a=function(v){return {v:v,s:'amt'}},rows=[[XL('Branch','الفرع'),XL('Code','الكود'),XL('Employee','الموظف'),XL('Nationality','الجنسية'),XL('Basic','الأساسي'),XL('Allowances','البدلات'),XL('Overtime','الإضافي'),XL('Gross','الإجمالي'),XL('Absence','الغياب'),XL('Other deductions','خصومات أخرى'),XL('GOSI (employee)','التأمينات (موظف)'),XL('Net pay','صافي الراتب'),XL('GOSI (company)','تأمينات الشركة'),XL('Status','الحالة')]];
  var cur=null,grp=[];
  function flush(){if(cur!==null&&grp.length){var t=psTot(grp);rows.push([pickL(PYS.branches[cur])+' — '+XL('Total','الإجمالي'),'','','',a(t.b),a(t.p),a(t.o),a(t.g),a(t.a),a(t.m),a(t.gs),a(t.net),a(t.gc),''])}grp=[]}
  L.forEach(function(e){var s=e.s,r=e.r;if(s.br!==cur){flush();cur=s.br}grp.push(e);rows.push([pickL(PYS.branches[s.br]),s.c,s.n,pickL(psNat(s.nat)),a(r[0]),a(r[1]),a(r[2]),a(psGross(r)),a(r[3]),a(r[4]),a(r[5]),a(psNet(r)),a(r[6]),pickL(psStat(r))])});
  flush();var t=psTot(L);rows.push([XL('Grand total','الإجمالي العام'),'','','',a(t.b),a(t.p),a(t.o),a(t.g),a(t.a),a(t.m),a(t.gs),a(t.net),a(t.gc),'']);
  var by=psSummary(mo),S=[[XL('Branch','الفرع'),XL('Saudi staff','سعوديون'),XL('Saudi net pay','صافي السعوديين'),XL('Non-Saudi staff','غير سعوديين'),XL('Non-Saudi net pay','صافي غير السعوديين'),XL('Staff','الموظفون'),XL('Gross','الإجمالي'),XL('Deductions','الخصومات'),XL('Net pay','صافي الراتب')]],G={n:0,s:0,sn:0,nn:0,nm:0,g:0,d:0,net:0};
  psBrO().forEach(function(k){var b=by[k];if(!b)return;var ts=psTot(b.S),tn=psTot(b.N),ta=psTot(b.S.concat(b.N));S.push([pickL(PYS.branches[k]),ts.n,a(ts.net),tn.n,a(tn.net),ta.n,a(ta.g),a(ta.d),a(ta.net)]);G.n+=ta.n;G.s+=ts.n;G.sn+=ts.net;G.nn+=tn.net;G.nm+=tn.n;G.g+=ta.g;G.d+=ta.d;G.net+=ta.net});
  S.push([XL('Total','الإجمالي'),G.s,a(G.sn),G.nm,a(G.nn),G.n,a(G.g),a(G.d),a(G.net)]);
  var N=[[XL('Nationality','الجنسية'),XL('Staff','الموظفون'),XL('Gross','الإجمالي'),XL('Net pay','صافي الراتب')]],bn={};psAll(mo).forEach(function(e){(bn[e.s.nat]=bn[e.s.nat]||[]).push(e)});
  Object.keys(bn).sort(function(x,y){return bn[y].length-bn[x].length}).forEach(function(k){var tt=psTot(bn[k]);N.push([pickL(psNat(k)),tt.n,a(tt.g),a(tt.net)])});
  var Rc=[[XL('Month','الشهر'),XL('Posted staff','موظفون مرحّلون'),XL('Statement net (posted)','صافي البيان (مرحّل)'),XL('GL 2121001 staff accounts','الأستاذ 2121001'),XL('Difference','الفرق'),XL('Company GOSI (statement)','تأمينات الشركة (البيان)'),XL('GL 3140002','الأستاذ 3140002'),XL('Difference','الفرق'),XL('Not posted rows','سطور غير مرحّلة'),XL('Net of not posted rows','صافي غير المرحّل')]];
  psRecon().forEach(function(x){Rc.push([x.m,x.np,a(x.net),x.gl==null?'':a(x.gl),x.diff==null?'':x.diff,a(x.gosi),x.glg==null?'':a(x.glg),x.diffg==null?'':x.diffg,x.nu,a(x.netu)])});
  saveXlsx('Payroll_Statement_'+mo+'.xlsx',[{name:XL('Statement','البيان'),rows:rows,w:[16,8,26,12,11,11,11,12,10,12,12,12,12,12]},{name:XL('By branch','حسب الفرع'),rows:S,w:[18,10,14,12,16,10,14,14,14]},{name:XL('By nationality','حسب الجنسية'),rows:N,w:[20,10,14,14]},{name:XL('GL reconciliation','مطابقة الأستاذ'),rows:Rc,w:[10,10,16,16,10,16,14,10,12,14]}])}
function printPS(){var L=psRows(),t=psTot(L),rtl=LANG!=='en';
  var tt='<table style="border-collapse:collapse;width:100%;font-size:10px" border="1" cellpadding="2">';
  var h='<div dir="'+(rtl?'rtl':'ltr')+'" style="font-family:Arial,Tahoma,sans-serif;color:#111;padding:8px"><h1 style="font-size:20px;margin:0 0 4px">'+TI({en:'Payroll statement by branch',ar:'بيان الرواتب حسب الفرع'})+' — '+psMonthName(pst.mo)+'</h1><div style="font-size:12px;margin-bottom:8px">'+TI({en:'Employees: ',ar:'عدد الموظفين: '})+t.n+' · '+TI({en:'Gross',ar:'الإجمالي'})+' <b>'+psN(t.g)+'</b> · '+TI({en:'Deductions',ar:'الخصومات'})+' <b>'+psN(t.d)+'</b> · '+TI({en:'Net pay',ar:'الصافي'})+' <b>'+psN(t.net)+'</b></div>';
  h+=tt+'<tr style="background:#eee">'+psTH.map(function(x){return '<th>'+TI({en:x[0],ar:x[1]})+'</th>'}).join('')+'</tr>';
  var cur=null,grp=[];
  function rowT(lbl,q,bg){return '<tr style="font-weight:700;background:'+bg+'"><td colspan="3">'+lbl+' ('+q.n+')</td><td>'+psN(q.b)+'</td><td>'+psN(q.p)+'</td><td>'+psN(q.o)+'</td><td>'+psN(q.g)+'</td><td>'+psN(q.a)+'</td><td>'+psN(q.m)+'</td><td>'+psN(q.gs)+'</td><td>'+psN(q.net)+'</td><td></td></tr>'}
  function fl(){if(cur!==null&&grp.length)h+=rowT(TI({en:'Total ',ar:'إجمالي '})+TI(PYS.branches[cur]),psTot(grp),'#f3f3f3');grp=[]}
  L.forEach(function(e){var s=e.s,r=e.r;if(s.br!==cur){fl();cur=s.br;h+='<tr><td colspan="12" style="font-weight:700;background:#dde7f5">'+TI(PYS.branches[cur])+'</td></tr>'}grp.push(e);h+='<tr><td>'+esc(s.c)+'</td><td>'+esc(s.n)+'</td><td>'+TI(psNat(s.nat))+'</td><td>'+psN(r[0])+'</td><td>'+psN(r[1])+'</td><td>'+psN(r[2])+'</td><td>'+psN(psGross(r))+'</td><td>'+psN(r[3])+'</td><td>'+psN(r[4])+'</td><td>'+psN(r[5])+'</td><td><b>'+psN(psNet(r))+'</b></td><td>'+TI(psStat(r))+'</td></tr>'});
  fl();h+=rowT(TI({en:'Grand total',ar:'الإجمالي العام'}),t,'#e6e6e6')+'</table>';
  h+='<h2 style="font-size:14px;margin:14px 0 4px">'+TI({en:'Reconciliation to the general ledger',ar:'المطابقة مع الأستاذ العام'})+'</h2>'+tt+psReconHtml().replace(/<span class="pill [a-z0-9]+">/g,'<span>')+'</table>';
  h+='<div style="font-size:10px;margin-top:8px;color:#555">'+esc(TI({en:PYS.note_en,ar:PYS.note_ar}))+'</div></div>';
  var old=document.getElementById('ps-print');if(old)old.remove();var el=document.createElement('div');el.id='ps-print';el.innerHTML=h;document.body.appendChild(el);
  if(!document.getElementById('ps-print-css')){var st=document.createElement('style');st.id='ps-print-css';st.textContent='#ps-print{display:none}@media print{body.ps-printing>*:not(#ps-print){display:none!important}body.ps-printing #ps-print{display:block!important}@page{size:A4 landscape;margin:8mm}}';document.head.appendChild(st)}
  document.body.classList.add('ps-printing');
  var done=function(){document.body.classList.remove('ps-printing')};window.addEventListener('afterprint',function f(){done();window.removeEventListener('afterprint',f)});
  try{window.print()}catch(e){done();fallbackDl('Payroll_Statement_'+pst.mo+'.html',new Blob(['<!doctype html><meta charset="utf-8"><body>'+h+'</body>'],{type:'text/html'}))}
  setTimeout(done,1500)}
function wirePS(){if(!PYS)return;
  $('#ps-m').addEventListener('change',function(e){pst.mo=e.target.value;renderPS()});
  $('#ps-br').addEventListener('change',function(e){pst.br=e.target.value;renderPS()});
  $('#ps-nat').addEventListener('change',function(e){pst.nat=e.target.value;renderPS()});
  $('#ps-st').addEventListener('change',function(e){pst.st=e.target.value;renderPS()});
  $('#ps-q').addEventListener('input',function(e){pst.q=e.target.value;renderPS()});
  $('#ps-xl').addEventListener('click',exportPS);$('#ps-pdf').addEventListener('click',printPS)}
