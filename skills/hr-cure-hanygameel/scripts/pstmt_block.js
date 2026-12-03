
/* ---------- payroll statement: by branch, employee and nationality, any period, reconciled to the GL salary expense ---------- */
var PYS=D.pstmt||null,pst={a:(D.pstmt&&D.pstmt.months?D.pstmt.months[D.pstmt.months.length-1]:''),b:(D.pstmt&&D.pstmt.months?D.pstmt.months[D.pstmt.months.length-1]:''),br:'all',nat:'all',q:'',st:'all',cc:''};
var PSALL={en:'All',ar:'الكل'};
function psN(v){return Math.round(v).toLocaleString('en-US')}
function psNet(r){return r[0]+r[1]+r[2]-r[3]-r[4]-r[5]}
function psGross(r){return r[0]+r[1]+r[2]}
function psDed(r){return r[3]+r[4]+r[5]}
function psNat(c){var n=PYS.nats[c];return n?n:{en:c,ar:c}}
function psIsS(c){return String(c)===String(PYS.saudi)}
function psBrO(){return Object.keys(PYS.branches).filter(function(k){return k!=='??'}).sort()}
function psMonthName(m){var mn=[['Jan','يناير'],['Feb','فبراير'],['Mar','مارس'],['Apr','أبريل'],['May','مايو'],['Jun','يونيو'],['Jul','يوليو'],['Aug','أغسطس'],['Sep','سبتمبر'],['Oct','أكتوبر'],['Nov','نوفمبر'],['Dec','ديسمبر']][+m.slice(5,7)-1];return (LANG==='en'?mn[0]:mn[1])+' '+m.slice(0,4)}
function psMonths(){return PYS.months.filter(function(m){return m>=pst.a&&m<=pst.b})}
function psPeriodLbl(){var M=psMonths();return M.length<=1?psMonthName(pst.a):psMonthName(M[0])+' → '+psMonthName(M[M.length-1])}
function psAllM(mo){var out=[];PYS.staff.forEach(function(s){var r=s.m[mo];if(r)out.push({s:s,r:r})});return out}
function psAgg(){var M=psMonths(),out=[];PYS.staff.forEach(function(s){var r=[0,0,0,0,0,0,0,'P'],k=0;M.forEach(function(m){var x=s.m[m];if(!x)return;k++;for(var i=0;i<7;i++)r[i]+=x[i];if(x[7]!=='P')r[7]='O'});if(k)out.push({s:s,r:r,k:k})});return out}
function psRows(){var q=(pst.q||'').trim().toLowerCase();return psAgg().filter(function(e){var s=e.s;
  if(pst.br!=='all'&&s.br!==pst.br)return false;
  if(pst.nat==='S'&&!psIsS(s.nat))return false;if(pst.nat==='N'&&psIsS(s.nat))return false;if(pst.nat!=='all'&&pst.nat!=='S'&&pst.nat!=='N'&&s.nat!==pst.nat)return false;
  if(pst.st==='P'&&e.r[7]!=='P')return false;if(pst.st==='O'&&e.r[7]==='P')return false;
  if(q&&s.c.toLowerCase().indexOf(q)<0&&s.n.toLowerCase().indexOf(q)<0)return false;return true}).sort(function(a,b){return a.s.br<b.s.br?-1:a.s.br>b.s.br?1:(a.s.c<b.s.c?-1:1)})}
function psTot(L){var t={n:0,b:0,p:0,o:0,g:0,a:0,m:0,gs:0,gc:0,d:0,net:0};L.forEach(function(e){var r=e.r;t.n++;t.b+=r[0];t.p+=r[1];t.o+=r[2];t.a+=r[3];t.m+=r[4];t.gs+=r[5];t.gc+=r[6];t.g+=psGross(r);t.d+=psDed(r);t.net+=psNet(r)});return t}
function psStat(r){return r[7]==='P'?{en:'Posted',ar:'مرحّل'}:{en:'Not posted',ar:'غير مرحّل'}}
function psRecon(){return psMonths().map(function(m){var L=psAllM(m),P=L.filter(function(e){return e.r[7]==='P'}),U=L.filter(function(e){return e.r[7]!=='P'}),g=PYS.gl[m]||{},tp=psTot(P),tu=psTot(U);
  return {m:m,n:L.length,np:P.length,net:tp.net,gl:g.gl_net,diff:g.gl_net==null?null:Math.round(tp.net-g.gl_net),gosi:tp.gc,glg:g.gl_gosi,diffg:g.gl_gosi==null?null:Math.round(tp.gc-g.gl_gosi),nu:U.length,netu:tu.net,gross:tp.g,abs:tp.a}})}
/* GL salary expense by cost centre (3190001) and the bridge from the statement gross to it */
function psCC(){var G=PYS.ccgl;if(!G)return null;var M=psMonths(),rows={},tot={};
  Object.keys(G.cc).forEach(function(c){rows[c]={c:c,n:G.cc[c],br:G.cc[c].br,v:{},t:0,gs:0}});
  M.forEach(function(m){var o=G.months[m];if(!o)return;Object.keys(o.exp).forEach(function(c){rows[c].v[m]=o.exp[c];rows[c].t+=o.exp[c]});Object.keys(o.gosi).forEach(function(c){rows[c].gs+=o.gosi[c]})});
  var L=Object.keys(rows).map(function(c){return rows[c]}).filter(function(r){return r.t||r.gs}),q=(pst.cc||'').trim().toLowerCase();if(q)L=L.filter(function(r){return r.c.toLowerCase().indexOf(q)>=0||(r.n.ar||'').toLowerCase().indexOf(q)>=0||(r.n.en||'').toLowerCase().indexOf(q)>=0});
  L.sort(function(a,b){return a.br<b.br?-1:a.br>b.br?1:(a.c<b.c?-1:1)});return L}
function psBridge(){var G=PYS.ccgl,R=psRecon();if(!G)return [];return R.map(function(x){var o=G.months[x.m]||{},b=o.bridge||{},ex=o.exp||{},cc=0;Object.keys(ex).forEach(function(c){cc+=ex[c]});
  var gp=(b.gosi_pay||0)-(b.gosi_exp||0),acc=(b.acc_ot||0)+(b.acc_comm||0)+(b.acc_misc||0),calc=x.net+(b.ded||0)+gp+(b.bank||0)-acc;
  return {m:x.m,net:x.net,gln:b.net,d1:Math.round(x.net-(b.net||0)),ded:b.ded||0,gp:gp,bank:b.bank||0,ot:b.acc_ot||0,cm:b.acc_comm||0,ms:b.acc_misc||0,calc:calc,cc:cc,d2:Math.round(calc-cc),sded:x.sded,sgs:x.sgs}})}
var psTH=[['Code','الكود'],['Employee','الموظف'],['Nationality','الجنسية'],['Months','الأشهر',1],['Basic','الأساسي',1],['Allowances','البدلات',1],['Overtime','الإضافي',1],['Gross','الإجمالي',1],['Absence','الغياب',1],['Other deductions','خصومات أخرى',1],['GOSI (employee)','التأمينات (موظف)',1],['Net pay','صافي الراتب',1],['Status','الحالة']];
function psThead(){return '<thead><tr>'+psTH.map(function(x){return '<th'+(x[2]?' class="num"':'')+'>'+TI({en:x[0],ar:x[1]})+'</th>'}).join('')+'</tr></thead>'}
function psTotRow(lbl,t){return '<tr style="font-weight:700;background:rgba(127,127,127,.12)"><td colspan="4">'+lbl+' <span class="hint">('+t.n+')</span></td><td class="num">'+psN(t.b)+'</td><td class="num">'+psN(t.p)+'</td><td class="num">'+psN(t.o)+'</td><td class="num">'+psN(t.g)+'</td><td class="num">'+psN(t.a)+'</td><td class="num">'+psN(t.m)+'</td><td class="num">'+psN(t.gs)+'</td><td class="num">'+psN(t.net)+'</td><td></td></tr>'}
function psBody(L){var h='',cur=null,grp=[];
  function flush(){if(cur!==null&&grp.length)h+=psTotRow(TI({en:'Total ',ar:'إجمالي '})+TI(PYS.branches[cur]),psTot(grp));grp=[]}
  L.forEach(function(e){var s=e.s,r=e.r;if(s.br!==cur){flush();cur=s.br;h+='<tr><td colspan="13" style="font-weight:700;background:rgba(80,130,220,.14)">'+TI(PYS.branches[cur])+'</td></tr>'}
    grp.push(e);h+='<tr><td class="mono">'+esc(s.c)+'</td><td>'+esc(s.n)+'</td><td>'+TI(psNat(s.nat))+'</td><td class="num">'+e.k+'</td><td class="num">'+psN(r[0])+'</td><td class="num">'+psN(r[1])+'</td><td class="num">'+psN(r[2])+'</td><td class="num">'+psN(psGross(r))+'</td><td class="num">'+psN(r[3])+'</td><td class="num">'+psN(r[4])+'</td><td class="num">'+psN(r[5])+'</td><td class="num"><b>'+psN(psNet(r))+'</b></td><td>'+(r[7]==='P'?'<span class="pill ok2">':'<span class="pill warn2">')+TI(psStat(r))+'</span></td></tr>'});
  flush();return h}
function psOk(d){return d==null?'—':(d===0?'<span class="pill ok2">0</span>':'<span class="pill warn2">'+psN(d)+'</span>')}
function psReconHtml(){var h='<thead><tr>'+[['Month','الشهر'],['Posted staff','موظفون مرحّلون',1],['Statement net (posted)','صافي البيان (مرحّل)',1],['GL 2121001 staff accounts','الأستاذ 2121001 حسابات الموظفين',1],['Difference','الفرق',1],['Company GOSI (statement)','تأمينات الشركة (البيان)',1],['GL 3140002','الأستاذ 3140002',1],['Difference','الفرق',1],['Not posted rows','سطور غير مرحّلة',1],['Their net','صافيها',1]].map(function(x){return '<th'+(x[2]?' class="num"':'')+'>'+TI({en:x[0],ar:x[1]})+'</th>'}).join('')+'</tr></thead><tbody>';
  psRecon().forEach(function(x){h+='<tr><td class="mono">'+x.m+'</td><td class="num">'+x.np+'</td><td class="num">'+psN(x.net)+'</td><td class="num">'+(x.gl==null?'—':psN(x.gl))+'</td><td class="num">'+psOk(x.diff)+'</td><td class="num">'+psN(x.gosi)+'</td><td class="num">'+(x.glg==null?'—':psN(x.glg))+'</td><td class="num">'+psOk(x.diffg)+'</td><td class="num">'+x.nu+'</td><td class="num">'+psN(x.netu)+'</td></tr>'});
  return h+'</tbody>'}
function psBridgeHtml(){var B=psBridge(),h='<thead><tr>'+[['Month','الشهر'],['Statement net (posted)','صافي البيان (مرحّل)',1],['GL staff accounts 2121001 (net)','الأستاذ 2121001 (صافي)',1],['Difference','الفرق',1],['Add: deductions settled against staff receivables 1265','زائد: خصومات على ذمم الموظفين 1265',1],['Add: GOSI withheld from employees (2123201 less 3140002)','زائد: تأمينات الموظف المحجوزة (2123201 ناقص 3140002)',1],['Add: bank commissions 3290002','زائد: عمولات بنكية 3290002',1],['Less: accrued overtime 2121003','ناقص: إضافي مستحق 2121003',1],['Less: accrued commissions 2121004','ناقص: نسب مستحقة 2121004',1],['Less: accrued misc 2121009','ناقص: مستحقات متنوعة 2121009',1],['= Salary expense (calculated)','= مصروف الرواتب (محسوب)',1],['GL 3190001 by cost centre','الأستاذ 3190001 حسب مركز التكلفة',1],['Difference','الفرق',1]].map(function(x){return '<th'+(x[2]?' class="num"':'')+'>'+TI({en:x[0],ar:x[1]})+'</th>'}).join('')+'</tr></thead><tbody>';
  var T={net:0,gln:0,ded:0,gp:0,bank:0,ot:0,cm:0,ms:0,calc:0,cc:0};
  B.forEach(function(x){Object.keys(T).forEach(function(k){T[k]+=x[k]||0});h+='<tr><td class="mono">'+x.m+'</td><td class="num">'+psN(x.net)+'</td><td class="num">'+psN(x.gln)+'</td><td class="num">'+psOk(x.d1)+'</td><td class="num">'+psN(x.ded)+'</td><td class="num">'+psN(x.gp)+'</td><td class="num">'+psN(x.bank)+'</td><td class="num">'+psN(x.ot)+'</td><td class="num">'+psN(x.cm)+'</td><td class="num">'+psN(x.ms)+'</td><td class="num">'+psN(x.calc)+'</td><td class="num"><b>'+psN(x.cc)+'</b></td><td class="num">'+psOk(x.d2)+'</td></tr>'});
  if(B.length>1)h+='<tr style="font-weight:700;background:rgba(127,127,127,.12)"><td>'+TI({en:'Total',ar:'الإجمالي'})+'</td><td class="num">'+psN(T.net)+'</td><td class="num">'+psN(T.gln)+'</td><td class="num">'+psOk(Math.round(T.net-T.gln))+'</td><td class="num">'+psN(T.ded)+'</td><td class="num">'+psN(T.gp)+'</td><td class="num">'+psN(T.bank)+'</td><td class="num">'+psN(T.ot)+'</td><td class="num">'+psN(T.cm)+'</td><td class="num">'+psN(T.ms)+'</td><td class="num">'+psN(T.calc)+'</td><td class="num">'+psN(T.cc)+'</td><td class="num">'+psOk(Math.round(T.calc-T.cc))+'</td></tr>';
  return h+'</tbody>'}
function psCCHtml(){var L=psCC();if(!L)return '';var M=psMonths(),br=pst.br;if(br!=='all')L=L.filter(function(r){return r.br===br});
  var h='<thead><tr><th>'+TI({en:'Cost centre',ar:'مركز التكلفة'})+'</th><th>'+TI({en:'Name',ar:'الاسم'})+'</th>'+(M.length>1?M.map(function(m){return '<th class="num">'+m.slice(5)+'</th>'}).join(''):'')+'<th class="num">'+TI({en:'Salary expense',ar:'مصروف الرواتب'})+'</th><th class="num">'+TI({en:'Company GOSI',ar:'تأمينات الشركة'})+'</th></tr></thead><tbody>';
  var cur=null,sub={v:{},t:0,gs:0},G={v:{},t:0,gs:0},ncol=M.length>1?M.length:0;
  function add(o,r){M.forEach(function(m){o.v[m]=(o.v[m]||0)+(r.v[m]||0)});o.t+=r.t;o.gs+=r.gs}
  function line(lbl,o,st){return '<tr style="'+st+'"><td colspan="2">'+lbl+'</td>'+(ncol?M.map(function(m){return '<td class="num">'+psN(o.v[m]||0)+'</td>'}).join(''):'')+'<td class="num">'+psN(o.t)+'</td><td class="num">'+psN(o.gs)+'</td></tr>'}
  function flush(){if(cur!==null)h+=line(TI({en:'Total ',ar:'إجمالي '})+TI(PYS.branches[cur]||{en:cur,ar:cur}),sub,'font-weight:700;background:rgba(127,127,127,.12)');sub={v:{},t:0,gs:0}}
  L.forEach(function(r){if(r.br!==cur){flush();cur=r.br;h+='<tr><td colspan="'+(4+ncol)+'" style="font-weight:700;background:rgba(80,130,220,.14)">'+TI(PYS.branches[cur]||{en:cur,ar:cur})+'</td></tr>'}
    add(sub,r);add(G,r);h+='<tr><td class="mono">'+esc(r.c)+'</td><td>'+esc(pickL(r.n))+'</td>'+(ncol?M.map(function(m){return '<td class="num">'+(r.v[m]?psN(r.v[m]):'')+'</td>'}).join(''):'')+'<td class="num"><b>'+psN(r.t)+'</b></td><td class="num">'+psN(r.gs)+'</td></tr>'});
  flush();h+=line(TI({en:'Total salary expense charged (GL 3190001)'+(pst.cc||pst.br!=='all'?' - filtered':''),ar:'إجمالي مصروف الرواتب المحمّل (الأستاذ 3190001)'+(pst.cc||pst.br!=='all'?' - حسب الفلتر':'')}),G,'font-weight:700;background:rgba(127,127,127,.2)');return h+'</tbody>'}
function buildPS(){if(!PYS)return;
  $('#ps-h').innerHTML=TI({en:'Payroll statement by branch',ar:'بيان الرواتب حسب الفرع'});
  $('#ps-lead').innerHTML=TI({en:'Employees grouped by branch, with nationality, earnings, deductions and net pay, for one month, a range of months or the whole year. Below it, the salary expense charged to each cost centre and a bridge that ties the statement to the general ledger (the GL is the basis).',ar:'الموظفون مجمّعين حسب الفرع مع الجنسية والاستحقاقات والخصومات وصافي الراتب، لشهر واحد أو لفترة أو لكل الأشهر. وتحته مصروف الرواتب المحمّل على كل مركز تكلفة وجسر يربط البيان بالأستاذ العام (الأستاذ العام هو الأساس).'});
  [['ps-fa',{en:'From month',ar:'من شهر'}],['ps-fb2',{en:'To month',ar:'إلى شهر'}],['ps-fb',{en:'Branch',ar:'الفرع'}],['ps-fn',{en:'Nationality',ar:'الجنسية'}],['ps-fs',{en:'Status',ar:'الحالة'}],['ps-fq',{en:'Employee code or name',ar:'كود أو اسم الموظف'}],['ps-fc',{en:'Cost centre code or name',ar:'مركز التكلفة: كود أو اسم'}],['ps-rh',{en:'Salary expense charged to cost centres (GL 3190001)',ar:'مصروف الرواتب المحمّل على مراكز التكلفة (الأستاذ 3190001)'}],['ps-bh',{en:'Bridge: statement to GL salary expense',ar:'الجسر: من البيان إلى مصروف الرواتب في الأستاذ'}],['ps-rh2',{en:'Net pay and company GOSI against the GL',ar:'صافي الرواتب وتأمينات الشركة مقابل الأستاذ'}]].forEach(function(x){$('#'+x[0]).innerHTML=TI(x[1])});
  var mo=PYS.months.map(function(m){return [m,{en:psMonthName(m),ar:psMonthName(m)}]});
  fillSelect('#ps-a',mo,pst.a);fillSelect('#ps-b',mo,pst.b);
  fillSelect('#ps-br',[['all',PSALL]].concat(psBrO().map(function(k){return [k,PYS.branches[k]]})),pst.br);
  var nl=Object.keys(PYS.nats).sort(function(a,b){return (psIsS(b)?1:0)-(psIsS(a)?1:0)||(a<b?-1:1)});
  fillSelect('#ps-nat',[['all',PSALL],['S',{en:'Saudi',ar:'سعودي'}],['N',{en:'Non-Saudi',ar:'غير سعودي'}]].concat(nl.map(function(k){return [k,psNat(k)]})),pst.nat);
  fillSelect('#ps-st',[['all',PSALL],['P',{en:'Posted',ar:'مرحّل'}],['O',{en:'Not posted',ar:'غير مرحّل'}]],pst.st);
  $('#ps-xl').innerHTML=TI({en:'Excel',ar:'Excel'});$('#ps-pdf').innerHTML='PDF';$('#ps-all').innerHTML=TI({en:'All months',ar:'كل الأشهر'});
  renderPS()}
function renderPS(){if(!PYS)return;var L=psRows(),t=psTot(L),B=psBridge(),ccT=0;B.forEach(function(x){ccT+=x.cc});
  kpi('#kpi-ps',[{l:{en:'Employees',ar:'الموظفون'},v:t.n,n:{en:psPeriodLbl(),ar:psPeriodLbl()}},{l:{en:'Gross pay',ar:'إجمالي الاستحقاق'},v:Math.round(t.g),n:{en:'basic + allowances + overtime',ar:'أساسي + بدلات + إضافي'}},{l:{en:'Deductions',ar:'الخصومات'},v:Math.round(t.d),n:{en:'absence, other, GOSI (employee)',ar:'غياب وأخرى وتأمينات (موظف)'}},{l:{en:'Net pay',ar:'صافي الرواتب'},v:Math.round(t.net),c:'good',n:{en:'equals GL staff accounts for posted rows',ar:'يساوي حسابات الموظفين بالأستاذ للمرحّل'}},{l:{en:'GL salary expense',ar:'مصروف الرواتب بالأستاذ'},v:Math.round(ccT),n:{en:'3190001 for the period, all branches',ar:'3190001 للفترة، كل الفروع'}}]);
  $('#t-ps').innerHTML=psThead()+'<tbody>'+(L.length?psBody(L)+psTotRow(TI({en:'Grand total',ar:'الإجمالي العام'}),t):'<tr><td colspan="13">—</td></tr>')+'</tbody>';
  $('#ps-count').textContent=L.length+' / '+psAgg().length;
  $('#t-psc').innerHTML=psCCHtml();$('#t-psb').innerHTML=psBridgeHtml();$('#t-psr').innerHTML=psReconHtml();
  $('#ps-note').innerHTML=esc(TI({en:PYS.note_en,ar:PYS.note_ar}))}
function psSummary(L){var by={};L.forEach(function(e){var b=by[e.s.br]=by[e.s.br]||{S:[],N:[]};(psIsS(e.s.nat)?b.S:b.N).push(e)});return by}
function exportPS(){var L=psRows(),M=psMonths(),a=function(v){return {v:v,s:'amt'}};
  var rows=[[XL('Branch','الفرع'),XL('Code','الكود'),XL('Employee','الموظف'),XL('Nationality','الجنسية'),XL('Months','الأشهر'),XL('Basic','الأساسي'),XL('Allowances','البدلات'),XL('Overtime','الإضافي'),XL('Gross','الإجمالي'),XL('Absence','الغياب'),XL('Other deductions','خصومات أخرى'),XL('GOSI (employee)','التأمينات (موظف)'),XL('Net pay','صافي الراتب'),XL('GOSI (company)','تأمينات الشركة'),XL('Status','الحالة')]];
  var cur=null,grp=[];
  function flush(){if(cur!==null&&grp.length){var t=psTot(grp);rows.push([pickL(PYS.branches[cur])+' — '+XL('Total','الإجمالي'),'','','','',a(t.b),a(t.p),a(t.o),a(t.g),a(t.a),a(t.m),a(t.gs),a(t.net),a(t.gc),''])}grp=[]}
  L.forEach(function(e){var s=e.s,r=e.r;if(s.br!==cur){flush();cur=s.br}grp.push(e);rows.push([pickL(PYS.branches[s.br]),s.c,s.n,pickL(psNat(s.nat)),e.k,a(r[0]),a(r[1]),a(r[2]),a(psGross(r)),a(r[3]),a(r[4]),a(r[5]),a(psNet(r)),a(r[6]),pickL(psStat(r))])});
  flush();var t=psTot(L);rows.push([XL('Grand total','الإجمالي العام'),'','','','',a(t.b),a(t.p),a(t.o),a(t.g),a(t.a),a(t.m),a(t.gs),a(t.net),a(t.gc),'']);
  var D2=[[XL('Month','الشهر'),XL('Branch','الفرع'),XL('Code','الكود'),XL('Employee','الموظف'),XL('Nationality','الجنسية'),XL('Basic','الأساسي'),XL('Allowances','البدلات'),XL('Overtime','الإضافي'),XL('Gross','الإجمالي'),XL('Absence','الغياب'),XL('Other deductions','خصومات أخرى'),XL('GOSI (employee)','التأمينات (موظف)'),XL('Net pay','صافي الراتب'),XL('Status','الحالة')]];
  var ok={};L.forEach(function(e){ok[e.s.c]=1});
  M.forEach(function(m){psAllM(m).forEach(function(e){if(!ok[e.s.c])return;var s=e.s,r=e.r;D2.push([m,pickL(PYS.branches[s.br]),s.c,s.n,pickL(psNat(s.nat)),a(r[0]),a(r[1]),a(r[2]),a(psGross(r)),a(r[3]),a(r[4]),a(r[5]),a(psNet(r)),pickL(psStat(r))])})});
  var by=psSummary(L),S=[[XL('Branch','الفرع'),XL('Saudi staff','سعوديون'),XL('Saudi net pay','صافي السعوديين'),XL('Non-Saudi staff','غير سعوديين'),XL('Non-Saudi net pay','صافي غير السعوديين'),XL('Staff','الموظفون'),XL('Gross','الإجمالي'),XL('Deductions','الخصومات'),XL('Net pay','صافي الراتب')]],G={n:0,s:0,sn:0,nn:0,nm:0,g:0,d:0,net:0};
  psBrO().forEach(function(k){var b=by[k];if(!b)return;var ts=psTot(b.S),tn=psTot(b.N),ta=psTot(b.S.concat(b.N));S.push([pickL(PYS.branches[k]),ts.n,a(ts.net),tn.n,a(tn.net),ta.n,a(ta.g),a(ta.d),a(ta.net)]);G.n+=ta.n;G.s+=ts.n;G.sn+=ts.net;G.nn+=tn.net;G.nm+=tn.n;G.g+=ta.g;G.d+=ta.d;G.net+=ta.net});
  S.push([XL('Total','الإجمالي'),G.s,a(G.sn),G.nm,a(G.nn),G.n,a(G.g),a(G.d),a(G.net)]);
  var N=[[XL('Nationality','الجنسية'),XL('Staff','الموظفون'),XL('Gross','الإجمالي'),XL('Net pay','صافي الراتب')]],bn={};L.forEach(function(e){(bn[e.s.nat]=bn[e.s.nat]||[]).push(e)});
  Object.keys(bn).sort(function(x,y){return bn[y].length-bn[x].length}).forEach(function(k){var tt=psTot(bn[k]);N.push([pickL(psNat(k)),tt.n,a(tt.g),a(tt.net)])});
  var C=[[XL('Branch','الفرع'),XL('Cost centre','مركز التكلفة'),XL('Name','الاسم')].concat(M.map(function(m){return m})).concat([XL('Salary expense','مصروف الرواتب'),XL('Company GOSI','تأمينات الشركة')])],CL=psCC()||[],CT={v:{},t:0,gs:0};
  if(pst.br!=='all')CL=CL.filter(function(r){return r.br===pst.br});
  CL.forEach(function(r){C.push([pickL(PYS.branches[r.br]||{en:r.br,ar:r.br}),r.c,pickL(r.n)].concat(M.map(function(m){CT.v[m]=(CT.v[m]||0)+(r.v[m]||0);return r.v[m]?a(r.v[m]):''})).concat([a(r.t),a(r.gs)]));CT.t+=r.t;CT.gs+=r.gs});
  C.push([XL('Total salary expense (GL 3190001)','إجمالي مصروف الرواتب (الأستاذ 3190001)'),'',''].concat(M.map(function(m){return a(CT.v[m]||0)})).concat([a(CT.t),a(CT.gs)]));
  var Br=[[XL('Month','الشهر'),XL('Statement net (posted)','صافي البيان (مرحّل)'),XL('GL 2121001 net','الأستاذ 2121001 صافي'),XL('Difference','الفرق'),XL('Add: deductions against staff receivables 1265','زائد: خصومات ذمم الموظفين 1265'),XL('Add: GOSI withheld from employees','زائد: تأمينات الموظف المحجوزة'),XL('Add: bank commissions 3290002','زائد: عمولات بنكية 3290002'),XL('Less: accrued overtime 2121003','ناقص: إضافي مستحق 2121003'),XL('Less: accrued commissions 2121004','ناقص: نسب مستحقة 2121004'),XL('Less: accrued misc 2121009','ناقص: متنوع 2121009'),XL('Salary expense (calculated)','مصروف الرواتب (محسوب)'),XL('GL 3190001 by cost centre','الأستاذ 3190001 مراكز التكلفة'),XL('Difference','الفرق')]];
  psBridge().forEach(function(x){Br.push([x.m,a(x.net),a(x.gln),x.d1,a(x.ded),a(x.gp),a(x.bank),a(x.ot),a(x.cm),a(x.ms),a(x.calc),a(x.cc),x.d2])});
  var Rc=[[XL('Month','الشهر'),XL('Posted staff','موظفون مرحّلون'),XL('Statement net (posted)','صافي البيان (مرحّل)'),XL('GL 2121001 staff accounts','الأستاذ 2121001'),XL('Difference','الفرق'),XL('Company GOSI (statement)','تأمينات الشركة (البيان)'),XL('GL 3140002','الأستاذ 3140002'),XL('Difference','الفرق'),XL('Not posted rows','سطور غير مرحّلة'),XL('Net of not posted rows','صافي غير المرحّل')]];
  psRecon().forEach(function(x){Rc.push([x.m,x.np,a(x.net),x.gl==null?'':a(x.gl),x.diff==null?'':x.diff,a(x.gosi),x.glg==null?'':a(x.glg),x.diffg==null?'':x.diffg,x.nu,a(x.netu)])});
  var nm='Payroll_Statement_'+(M.length>1?M[0]+'_to_'+M[M.length-1]:pst.a)+'.xlsx';
  saveXlsx(nm,[{name:XL('Statement','البيان'),rows:rows,w:[16,8,26,12,8,11,11,11,12,10,12,12,12,12,12]},{name:XL('Monthly detail','التفصيل الشهري'),rows:D2,w:[10,16,8,26,12,11,11,11,12,10,12,12,12,12]},{name:XL('By branch','حسب الفرع'),rows:S,w:[18,10,14,12,16,10,14,14,14]},{name:XL('By nationality','حسب الجنسية'),rows:N,w:[20,10,14,14]},{name:XL('Cost centres (GL)','مراكز التكلفة'),rows:C,w:[16,12,28].concat(M.map(function(){return 11})).concat([14,12])},{name:XL('GL bridge','جسر الأستاذ'),rows:Br,w:[10,14,14,10,16,14,12,14,14,12,16,16,10]},{name:XL('Net and GOSI vs GL','الصافي والتأمينات'),rows:Rc,w:[10,10,16,16,10,16,14,10,12,14]}])}
function printPS(){var L=psRows(),t=psTot(L),rtl=LANG!=='en';
  var tt='<table style="border-collapse:collapse;width:100%;font-size:10px" border="1" cellpadding="2">',strip=function(h){return h.replace(/<span class="pill [a-z0-9]+">/g,'<span>')};
  var h='<div dir="'+(rtl?'rtl':'ltr')+'" style="font-family:Arial,Tahoma,sans-serif;color:#111;padding:8px"><h1 style="font-size:20px;margin:0 0 4px">'+TI({en:'Payroll statement by branch',ar:'بيان الرواتب حسب الفرع'})+' — '+psPeriodLbl()+'</h1><div style="font-size:12px;margin-bottom:8px">'+TI({en:'Employees: ',ar:'عدد الموظفين: '})+t.n+' · '+TI({en:'Gross',ar:'الإجمالي'})+' <b>'+psN(t.g)+'</b> · '+TI({en:'Deductions',ar:'الخصومات'})+' <b>'+psN(t.d)+'</b> · '+TI({en:'Net pay',ar:'الصافي'})+' <b>'+psN(t.net)+'</b></div>';
  h+=tt+'<tr style="background:#eee">'+psTH.map(function(x){return '<th>'+TI({en:x[0],ar:x[1]})+'</th>'}).join('')+'</tr>';
  var cur=null,grp=[];
  function rowT(lbl,q,bg){return '<tr style="font-weight:700;background:'+bg+'"><td colspan="4">'+lbl+' ('+q.n+')</td><td>'+psN(q.b)+'</td><td>'+psN(q.p)+'</td><td>'+psN(q.o)+'</td><td>'+psN(q.g)+'</td><td>'+psN(q.a)+'</td><td>'+psN(q.m)+'</td><td>'+psN(q.gs)+'</td><td>'+psN(q.net)+'</td><td></td></tr>'}
  function fl(){if(cur!==null&&grp.length)h+=rowT(TI({en:'Total ',ar:'إجمالي '})+TI(PYS.branches[cur]),psTot(grp),'#f3f3f3');grp=[]}
  L.forEach(function(e){var s=e.s,r=e.r;if(s.br!==cur){fl();cur=s.br;h+='<tr><td colspan="13" style="font-weight:700;background:#dde7f5">'+TI(PYS.branches[cur])+'</td></tr>'}grp.push(e);h+='<tr><td>'+esc(s.c)+'</td><td>'+esc(s.n)+'</td><td>'+TI(psNat(s.nat))+'</td><td>'+e.k+'</td><td>'+psN(r[0])+'</td><td>'+psN(r[1])+'</td><td>'+psN(r[2])+'</td><td>'+psN(psGross(r))+'</td><td>'+psN(r[3])+'</td><td>'+psN(r[4])+'</td><td>'+psN(r[5])+'</td><td><b>'+psN(psNet(r))+'</b></td><td>'+TI(psStat(r))+'</td></tr>'});
  fl();h+=rowT(TI({en:'Grand total',ar:'الإجمالي العام'}),t,'#e6e6e6')+'</table>';
  h+='<div style="page-break-before:always"></div><h2 style="font-size:14px;margin:6px 0 4px">'+TI({en:'Salary expense charged to cost centres (GL 3190001)',ar:'مصروف الرواتب المحمّل على مراكز التكلفة (الأستاذ 3190001)'})+'</h2>'+tt+strip(psCCHtml())+'</table>';
  h+='<h2 style="font-size:14px;margin:14px 0 4px">'+TI({en:'Bridge: statement to GL salary expense',ar:'الجسر: من البيان إلى مصروف الرواتب في الأستاذ'})+'</h2>'+tt+strip(psBridgeHtml())+'</table>';
  h+='<h2 style="font-size:14px;margin:14px 0 4px">'+TI({en:'Net pay and company GOSI against the GL',ar:'صافي الرواتب وتأمينات الشركة مقابل الأستاذ'})+'</h2>'+tt+strip(psReconHtml())+'</table>';
  h+='<div style="font-size:10px;margin-top:8px;color:#555">'+esc(TI({en:PYS.note_en,ar:PYS.note_ar}))+'</div></div>';
  var old=document.getElementById('ps-print');if(old)old.remove();var el=document.createElement('div');el.id='ps-print';el.innerHTML=h;document.body.appendChild(el);
  if(!document.getElementById('ps-print-css')){var st=document.createElement('style');st.id='ps-print-css';st.textContent='#ps-print{display:none}@media print{body.ps-printing>*:not(#ps-print){display:none!important}body.ps-printing #ps-print{display:block!important}@page{size:A4 landscape;margin:8mm}}';document.head.appendChild(st)}
  document.body.classList.add('ps-printing');
  var done=function(){document.body.classList.remove('ps-printing')};window.addEventListener('afterprint',function f(){done();window.removeEventListener('afterprint',f)});
  try{window.print()}catch(e){done();fallbackDl('Payroll_Statement_'+pst.a+'.html',new Blob(['<!doctype html><meta charset="utf-8"><body>'+h+'</body>'],{type:'text/html'}))}
  setTimeout(done,1500)}
function psFix(){if(pst.a>pst.b){var x=pst.a;pst.a=pst.b;pst.b=x;$('#ps-a').value=pst.a;$('#ps-b').value=pst.b}}
function wirePS(){if(!PYS)return;
  $('#ps-a').addEventListener('change',function(e){pst.a=e.target.value;psFix();renderPS()});
  $('#ps-b').addEventListener('change',function(e){pst.b=e.target.value;psFix();renderPS()});
  $('#ps-all').addEventListener('click',function(){pst.a=PYS.months[0];pst.b=PYS.months[PYS.months.length-1];$('#ps-a').value=pst.a;$('#ps-b').value=pst.b;renderPS()});
  $('#ps-br').addEventListener('change',function(e){pst.br=e.target.value;renderPS()});
  $('#ps-nat').addEventListener('change',function(e){pst.nat=e.target.value;renderPS()});
  $('#ps-st').addEventListener('change',function(e){pst.st=e.target.value;renderPS()});
  $('#ps-cc').addEventListener('input',function(e){pst.cc=e.target.value;renderPS()});
  $('#ps-q').addEventListener('input',function(e){pst.q=e.target.value;renderPS()});
  $('#ps-xl').addEventListener('click',exportPS);$('#ps-pdf').addEventListener('click',printPS)}
