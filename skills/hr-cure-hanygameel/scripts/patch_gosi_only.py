# Adds employee code / Cure status / on-duty columns + filters to the "GOSI only" table. Idempotent. Run after patch_otf.py.
import os,sys,re,json
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p=os.path.join(root,'templates','hr_command_center.template.html'); t=open(p,encoding='utf-8').read()
if 'id="go-duty"' in t: print('already patched'); sys.exit(0)
def rep(a,b):
    global t
    assert t.count(a)==1,(t.count(a),a[:70]); t=t.replace(a,b,1)
rep('<div class="card mt"><h3 data-u="gs.only"></h3><div class="scroll v"><table class="cmp" id="t-gonly"></table></div></div>',
 '''<div class="card mt"><h3 data-u="gs.only"></h3>
    <div class="nctl">
      <label><span data-ui="go.f.duty"></span><select id="go-duty"></select></label>
      <label><span data-ui="go.f.act"></span><select id="go-act"></select></label>
      <label><span data-ui="go.f.q"></span><input type="search" id="go-q" data-ph="go.f.q.ph"></label>
      <button class="btn sm" id="go-xl" type="button" data-ui="xl.btn"></button>
    </div>
    <div class="scroll v"><table class="cmp" id="t-gonly"></table></div><div class="note" id="go-count"></div><div class="note" data-u="go.note"></div></div>''')
rep("gsel={chk:'bad',br:'all',cc:'all',nat:'all',q:''};","gsel={chk:'bad',br:'all',cc:'all',nat:'all',q:''},gosel={duty:'all',act:'all',q:''};")
# dictionary
rep("d('st.held','Held','معلّق');",
 """d('go.f.duty','On duty','على رأس العمل');d('go.f.act','Cure status','حالة الموظف');d('go.f.q','Employee code / name / ID','كود الموظف أو الاسم أو الهوية');d('go.f.q.ph','Employee code','كود الموظف');
d('go.th.code','Employee code','كود الموظف');d('go.th.act','Employee status (Cure)','حالة الموظف (Cure)');d('go.th.duty','On duty','على رأس العمل');d('go.th.lp','Last paid month','آخر راتب');
d('go.all','All','الكل');d('go.duty.y','On duty','على رأس العمل');d('go.duty.n','Not on duty (left)','ليس على رأس العمل (انتهى عمله)');d('go.duty.l','On leave','في إجازة');
d('go.act.a','Active','نشط');d('go.act.i','Inactive','غير نشط');d('go.act.x','Not in Cure','غير موجود');
d('go.cnt','Showing {a} of {b}','المعروض {a} من {b}');
d('go.note','Removal from GOSI is based on the end of employment, not on the Cure status alone: a locum doctor covering for colleagues on leave may be inactive in Cure while still working. Active contract = on duty; inactive = candidate for cancellation unless confirmed otherwise.','الحذف من التأمينات يكون بناءً على انتهاء عمل الموظف وليس على حالته في Cure وحدها: الطبيب اللوكم الذي يغطي مكان الأطباء في الإجازات قد يكون غير نشط وهو يعمل. العقد النشط = على رأس العمل؛ وغير النشط = مرشح للإلغاء ما لم يثبت عكس ذلك.');
d('st.held','Held','معلّق');""")
# table render
i=t.index("  $('#t-gonly').innerHTML='<thead>"); j=t.index("\n",i)
t=t[:i]+"  fillSelect('#go-duty',[['all',uo('go.all')],['y',uo('go.duty.y')],['n',uo('go.duty.n')],['l',uo('go.duty.l')]],gosel.duty);fillSelect('#go-act',[['all',uo('go.all')],['a',uo('go.act.a')],['i',uo('go.act.i')]],gosel.act);renderGonly();"+t[j:]
rep("function renderGosi(){","""function gonlyRows(){var q=(gosel.q||'').trim().toLowerCase();return G.only.filter(function(g){
    if(gosel.duty!=='all'&&({1:'y',2:'l',0:'n'})[g.od]!==gosel.duty)return false;
    if(gosel.act!=='all'&&(g.a==='A'?'a':'i')!==gosel.act)return false;
    if(q&&String(g.c||'').toLowerCase().indexOf(q)<0&&String(g.n).toLowerCase().indexOf(q)<0&&String(g.i).indexOf(q)<0)return false;return true})}
function gonlyDuty(g){return g.od===1?u('go.duty.y'):g.od===2?u('go.duty.l'):u('go.duty.n')}
function renderGonly(){var R=gonlyRows();
  $('#t-gonly').innerHTML='<thead><tr><th>'+ui('go.th.code')+'</th><th>'+ui('gs.th.name')+'</th><th>'+ui('gs.th.id')+'</th><th>'+ui('gs.th.file')+'</th><th class="num">'+ui('gs.th.wage')+'</th><th>'+ui('go.th.act')+'</th><th>'+ui('go.th.duty')+'</th><th>'+ui('go.th.lp')+'</th><th>'+ui('gs.th.stat')+'</th><th>'+ui('gs.th.fix')+'</th></tr></thead><tbody>'+R.map(function(g){return '<tr><td class="mono">'+esc(g.c||'—')+'</td><td>'+esc(g.n)+'</td><td class="mono">'+esc(g.i)+'</td><td>'+esc(g.b)+'</td><td class="num">'+fmt(g.w)+'</td><td>'+(g.a==='A'?u('go.act.a'):g.a==='I'?u('go.act.i'):u('go.act.x'))+'</td><td class="'+(g.od===0?'bad':g.od===2?'warn':'good')+'">'+gonlyDuty(g)+'</td><td class="mono">'+esc(g.lp||'—')+'</td><td>'+(g.s==='O'?u('st.held'):g.s==='P'?u('st.posted'):u('st.inactive'))+'</td><td class="fx">'+T(g.fx)+'</td></tr>'}).join('')+'</tbody>';
  $('#go-count').textContent=uo2('go.cnt',{a:R.length,b:G.only.length})}
function uo2(k,v){var s=ui(k);Object.keys(v).forEach(function(x){s=s.split('{'+x+'}').join(v[x])});return s}
function renderGosi(){""")
# excel
rep("XL('Code','الكود'),XL('Status','الحالة'),XL('What to correct','المطلوب تعديله')]].concat(G.only.map(function(g){return [g.i,g.n,g.b,g.w,g.c||'',g.s==='O'?",
    "XL('Employee code','كود الموظف'),XL('Employee status (Cure)','حالة الموظف (Cure)'),XL('On duty','على رأس العمل'),XL('Last paid month','آخر راتب'),XL('Salary status','حالة الراتب'),XL('What to correct','المطلوب تعديله')]].concat(gonlyRows().map(function(g){return [g.i,g.n,g.b,g.w,g.c||'',g.a==='A'?XL('Active','نشط'):XL('Inactive','غير نشط'),g.od===1?XL('On duty','على رأس العمل'):g.od===2?XL('On leave','في إجازة'):XL('Not on duty','ليس على رأس العمل'),g.lp||'',g.s==='O'?")
# listeners
rep("$('#g-xl').addEventListener('click',exportGosi)}","$('#g-xl').addEventListener('click',exportGosi);$('#go-duty').addEventListener('change',function(e){gosel.duty=e.target.value;renderGonly()});$('#go-act').addEventListener('change',function(e){gosel.act=e.target.value;renderGonly()});$('#go-q').addEventListener('input',function(e){gosel.q=e.target.value;renderGonly()});$('#go-xl').addEventListener('click',exportGosi)}")
open(p,'w',encoding='utf-8').write(t); print('patched')
