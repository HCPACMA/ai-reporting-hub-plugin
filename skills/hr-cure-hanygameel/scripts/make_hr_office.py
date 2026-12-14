#!/usr/bin/env python3
"""Builds the 3D office of the HR AI agents team as ONE self-contained HTML (three.js inlined).

It is derived from Finance-Agents-Kit/templates/finance-office-3d.html (same office, desks, people, camera buttons),
with the roles, org chart, texts and the real replay replaced by the HR team from data/hr_agents.json.

    python3 scripts/make_hr_office.py            -> out/HR_AI_Office_3D.html  (standalone, Arabic)
    from make_hr_office import build_office      -> html string, used by build_hr.py to embed the office in the page
The page sets window.HR_LANG ('ar'|'en') before the script runs.
"""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.dirname(HERE)
FIN = os.path.join(os.path.dirname(os.path.dirname(KIT)), 'Finance-Agents-Kit', 'templates', 'finance-office-3d.html')
FIN_COPY = os.path.join(KIT, 'vendor', 'finance-office-3d.src.html')   # frozen copy so the kit builds without the finance kit
BUNDLE = os.path.join(KIT, 'vendor', 'three_r128_bundle.js')

S = {
 'ar': dict(dir='rtl', title='فريق الموارد البشرية بالذكاء الاصطناعي', sub='AI Reporting HUB · وكلاء بوصف وظيفي ومسؤوليات وصلاحية قراءة فقط',
   pause='⏸ إيقاف الحركة', play='▶ تشغيل الحركة', cam='⟲ الكاميرا', toSim='🎲 محاكاة', toReal='🎬 تشغيل نوفمبر 2026 الفعلي',
   hint='اسحب للتدوير · Ctrl + العجلة للتكبير · الأزرار للتحكم · اضغط على أي موظف لعرض وصفه',
   done='ملفات سُلّمت', ok='اعتُمدت', back='أُرجعت', org='الهيكل الوظيفي', orgsub='اضغط على أي وظيفة لعرض الوصف الوظيفي والمسؤوليات (★ = مهمة جديدة أُضيفت للفريق)',
   resp='المسؤوليات', dat='مصادر البيانات', out='المخرجات', now='🟢 يعمل الآن على: ', reports='يرفع إلى: ', indep='تقرير مستقل',
   ctl=['صلاحية قراءة فقط', 'المُعِد والمراجع', 'كل ملاحظة معها دليل', 'لا ترحيل ولا اعتماد في Cure'],
   wall='AI Reporting HUB · حالة الشهر', simTitle='محاسبة — نشاط تجريبي', sendTo='وأرسله لمحاسب الرواتب', approved='محاسب الرواتب اعتمد ملف {n} ورفعه لمدير HR',
   returned='محاسب الرواتب أرجع ملف {n} بملاحظة: ينقصه رقم الموظف أو القيد كدليل', opened='مدير HR وزّع مهام الشهر على الفريق', review='يراجع ملف ', reviewed='يراجع ملف {n} المعتمد',
   sample='يفحص عينة من ملف ', sampled='المراجع المستقل سحب عينة مستقلة من ملف {n}', close='إغلاق', label='تحكم الكاميرا'),
 'en': dict(dir='ltr', title='HR AI agents team', sub='AI Reporting HUB · agents with job descriptions, responsibilities and read-only access',
   pause='⏸ Pause motion', play='▶ Resume motion', cam='⟲ Camera', toSim='🎲 Simulation', toReal='🎬 November 2026 real run',
   hint='Drag to rotate · Ctrl + wheel to zoom · use the buttons · click a person for the job description',
   done='files handed over', ok='approved', back='returned', org='Organisation', orgsub='Click a role for the job description and responsibilities (★ = new task added to the team)',
   resp='Responsibilities', dat='Data sources', out='Outputs', now='🟢 Working on: ', reports='Reports to: ', indep='independent report',
   ctl=['Read-only access', 'Preparer and reviewer', 'Every finding has evidence', 'No posting or approval in Cure'],
   wall='AI Reporting HUB · month status', simTitle='Simulation — sample activity', sendTo='and sent it to the payroll accountant', approved='The payroll accountant approved the {n} file and sent it to the HR Manager',
   returned='The payroll accountant returned the {n} file: the staff number or voucher evidence is missing', opened='The HR Manager assigned the month to the team', review='Reviewing the ', reviewed='Reviewing the approved {n} file',
   sample='Sampling the ', sampled='The independent reviewer drew an independent sample of the {n} file', close='Close', label='Camera controls'),
}

def between(s, a, b, incl_b=False):
    i = s.index(a); j = s.index(b, i)
    return i, (j + len(b) if incl_b else j)

def build_office(kit=KIT, lang_default='ar'):
    src_path = FIN if os.path.exists(FIN) else FIN_COPY
    s = open(src_path, encoding='utf8').read()
    if src_path == FIN:
        try: open(FIN_COPY, 'w', encoding='utf8').write(s)
        except Exception: pass
    hrd = json.load(open(os.path.join(kit, 'data', 'hr_agents.json'), encoding='utf8'))
    bundle = open(os.path.join(kit, 'vendor', 'three_r128_bundle.js'), encoding='utf8').read()
    css_end = s.index('</style>')
    css = s[s.index('<style>') + 7:css_end].replace('.team{display:grid;grid-template-columns:repeat(6,1fr)', '.team{display:grid;grid-template-columns:repeat(4,1fr)')
    css = css.replace('.team{grid-template-columns:repeat(3,1fr)}', '.team{grid-template-columns:repeat(2,1fr)}')
    css += '\nbody{overflow-x:hidden}header{padding-top:12px}\n'
    css += 'html.emb header,html.emb h2,html.emb .wrap>.sub,html.emb #org{display:none}html.emb .wrap{padding:0;max-width:none}html.emb .office{gap:0}html.emb #stage,html.emb .log{height:100vh;min-height:0;border-radius:0}html.emb .log{border-width:0 0 0 1px}\n'
    body = '''<body>
<header><h1 data-k="title"></h1><p class="sub" data-k="sub"></p></header>
<div class="wrap">
 <div class="office">
  <div id="stage">
   <div class="tools">
    <button class="btn" id="pauseBtn" type="button"></button>
    <button class="btn" id="resetBtn" type="button" data-k="cam"></button>
    <button class="btn" id="modeBtn" type="button"></button>
   </div>
   <div class="nav3d" data-lbl="label">
    <button type="button" data-a="tiltUp">▲</button><button type="button" data-a="in">＋</button><button type="button" data-a="fit">⤢</button>
    <button type="button" data-a="rotL">⟲</button><button type="button" data-a="out">－</button><button type="button" data-a="rotR">⟳</button>
    <button type="button" data-a="tiltDn">▼</button><button type="button" data-a="full">⛶</button><button type="button" class="sp"></button>
    <button type="button" data-a="panL">◀</button><button type="button" data-a="panF">⬆</button><button type="button" data-a="panR">▶</button>
    <button type="button" class="sp"></button><button type="button" data-a="panB">⬇</button><button type="button" class="sp"></button>
   </div>
   <div class="hint" data-k="hint"></div>
  </div>
  <aside class="log">
   <h3><span class="live"></span><span id="logTitle"></span></h3>
   <ul id="logList"></ul>
   <div class="stats">
    <div class="stat"><b id="sDone">0</b><span data-k="done"></span></div>
    <div class="stat"><b id="sOk">0</b><span data-k="ok"></span></div>
    <div class="stat"><b id="sBack">0</b><span data-k="back"></span></div>
   </div>
  </aside>
 </div>
 <h2 data-k="org"></h2>
 <p class="sub" style="margin-bottom:12px" data-k="orgsub"></p>
 <div class="org" id="org"></div>
</div>
<div id="sheet" role="dialog" aria-modal="false">
 <button class="btn close" id="closeSheet" type="button" data-k="close"></button>
 <div class="bar" id="shBar"></div>
 <h3 id="shTitle"></h3>
 <div class="rep" id="shRep"></div>
 <p id="shSum"></p>
 <h4 data-k="resp"></h4><ul id="shResp"></ul>
 <h4 data-k="dat"></h4><div class="chips" id="shData"></div>
 <h4 data-k="out"></h4><div id="shOut" style="font-size:14px"></div>
 <div class="now" id="shNow"></div>
</div>
'''
    # script: head (data + roles), then the original 3D engine pieces
    js_start = s.index('<script>\nconst ROLES')
    js = s[js_start + len('<script>\n'):s.rindex('</script>')]
    # 1) roles/positions block
    i, j = between(js, 'const ROLES = {', "Object.keys(ROLES).forEach(k=>nowTask[k]=ROLES[k].tasks[0]);", True)
    roles_js = '''const HRD=%s;
const L=(window.HR_LANG==='en')?'en':'ar';
const S=%s[L];const tt=o=>o[L]||o.ar;
if(window.HR_EMBED)document.documentElement.classList.add('emb');
document.documentElement.lang=L;document.documentElement.dir=S.dir;
document.title=S.title;
document.querySelectorAll('[data-k]').forEach(e=>e.textContent=S[e.dataset.k]);
document.querySelectorAll('[data-lbl]').forEach(e=>e.setAttribute('aria-label',S[e.dataset.lbl]));
const MAPID={hrm:'cfo',payroll:'chief'},ID=k=>MAPID[k]||k;
const ROLES={};Object.keys(HRD.roles).forEach(k=>{const r=HRD.roles[k];ROLES[ID(k)]={name:r[L],short:tt(r.short),color:r.color,reports:tt(r.reports),summary:tt(r.sum),
 resp:r.resp.map(x=>(x.new?'\\u2605 ':'')+x[L]),data:r.data.map(tt),output:tt(r.out),tasks:r.tasks.map(tt),model:r.model}});
const ACCT=HRD.acct;
const POS={cfo:[0,-8.6],chief:[0,-2.4],dec:[-1,2.35],ot:[1,2.35],gosi:[-1,3.45],close:[1,3.45],audit:[9,-3.4]};
const FACING_UP={dec:1,ot:1};
const nowTask={};Object.keys(ROLES).forEach(k=>nowTask[k]=ROLES[k].tasks[0]);''' % (json.dumps(hrd, ensure_ascii=False).replace('</', '<\\/'), json.dumps(S, ensure_ascii=False))
    js = js[:i] + roles_js + js[j:]
    # 2) org chart
    i, j = between(js, '/* ---------- Org chart ---------- */', "document.querySelectorAll('.node').forEach")
    org_js = '''/* ---------- Org chart ---------- */
function nodeHTML(id,big){const r=ROLES[id];return `<div class="node${big?' big':''}" style="--c:${r.color}" data-id="${id}"><b>${r.name}</b><small>${S.reports}${r.reports}</small></div>`}
document.getElementById('org').innerHTML =
 `<div class="lvl">${nodeHTML('cfo',true)}<div class="dash"><span>${S.indep}</span></div>${nodeHTML('audit')}</div>
  <div class="v"></div><div class="lvl">${nodeHTML('chief',true)}</div><div class="v"></div><div class="h"></div>
  <div class="team">${ACCT.map(id=>`<div class="col"><div class="v"></div>${nodeHTML(id)}</div>`).join('')}</div>
  <div class="controls">${S.ctl.map(x=>`<span>${x}</span>`).join('')}</div>`;
'''
    js = js[:i] + org_js + js[j:]
    # 3) sheet functions
    i, j = between(js, 'function openSheet(id){', 'closeSheet.onclick')
    sheet_js = '''function openSheet(id){const r=ROLES[id];sheetRole=id;
 shBar.style.background=r.color;shTitle.textContent=r.name;shRep.textContent=S.reports+r.reports+'  \\u00b7  '+r.model;shSum.textContent=r.summary;
 shResp.innerHTML='';r.resp.forEach(x=>{const li=document.createElement('li');li.textContent=x;shResp.appendChild(li)});
 shData.innerHTML='';r.data.forEach(x=>{const s=document.createElement('span');s.className='chip';s.textContent=x;shData.appendChild(s)});
 shOut.textContent=r.output;updateNow();sheet.classList.add('open');selectRole(id)}
function updateNow(){if(sheetRole)shNow.textContent=S.now+nowTask[sheetRole]}
'''
    js = js[:i] + sheet_js + js[j:]
    # 4) wall dashboard
    i, j = between(js, 'function drawWall(){', 'function build(){')
    wall_js = '''function drawWall(){const{ctx}=wall;ctx.fillStyle='#0f172a';ctx.fillRect(0,0,640,300);const rtl=L==='ar';ctx.direction=rtl?'rtl':'ltr';ctx.textAlign=rtl?'right':'left';
 const X=rtl?616:24;
 ctx.fillStyle='#fff';ctx.font="700 30px 'IBM Plex Sans Arabic', sans-serif";ctx.fillText(S.wall,X,44);
 const max=Math.max(4,...Object.values(counts));
 ACCT.forEach((k,i)=>{const y=84+i*52,r=ROLES[k];ctx.fillStyle='#cbd5e1';ctx.font="22px 'IBM Plex Sans Arabic', sans-serif";ctx.fillText(r.short,X,y+16);
  ctx.fillStyle='#1e293b';ctx.fillRect(40,y+22,400,16);ctx.fillStyle=r.color;const w=400*counts[k]/max;ctx.fillRect(rtl?440-w:40,y+22,w,16);
  ctx.fillStyle='#fff';ctx.textAlign=rtl?'left':'right';ctx.fillText(counts[k],rtl?10:630,y+36);ctx.textAlign=rtl?'right':'left'});
 wall.tex.needsUpdate=true}

'''
    js = js[:i] + wall_js + js[j:]
    # 5) sim cycles
    i, j = between(js, 'function workCycle(){', '/* ---------- interaction ---------- */')
    sim_js = '''function workCycle(){if(paused||mode!=='sim')return;const id=pick(ACCT),r=ROLES[id],task=pick(r.tasks);
 nowTask[id]=task;nowTask.chief=S.review+task;updateNow();
 stats.done++;counts[id]++;drawWall();setStats();flash(id,'\\u2713');
 log(id,`${r.short}: ${task}, ${S.sendTo}`);
 fly(id,'chief',r.color,()=>{flash('chief','\\u2026');
  setTimeout(()=>{if(Math.random()<.8){stats.ok++;flash('chief','\\u2713');log('chief',S.approved.replace('{n}',r.short));
    fly('chief','cfo',ROLES.chief.color,()=>{flash('cfo','\\u2713');nowTask.cfo=S.reviewed.replace('{n}',r.short)});}
   else{stats.back++;flash('chief','!');log('chief',S.returned.replace('{n}',r.short));fly('chief',id,'#ef4444',()=>flash(id,'!'))}
   setStats()},900)})}
function auditCycle(){if(paused||mode!=='sim')return;const id=pick(ACCT);nowTask.audit=S.sample+ROLES[id].short;updateNow();
 log('audit',S.sampled.replace('{n}',ROLES[id].short))}

'''
    js = js[:i] + sim_js + js[j:]
    # 6) pause button text + font + log time locale
    js = js.replace("pauseBtn.textContent=paused?'▶ تشغيل الحركة':'⏸ إيقاف الحركة'", "pauseBtn.textContent=paused?S.play:S.pause")
    js = js.replace("toLocaleTimeString('ar-SA'", "toLocaleTimeString(L==='ar'?'ar-SA':'en-GB'")
    # 7) replay + start (tail)
    i = js.index('/* ---------- real run replay')
    tail = '''/* ---------- real run replay: November 2026 for the December payroll (data/hr_agents.json -> run) ---------- */
const RUN=HRD.run.steps.map(x=>[ID(x[0]),x[1],L==='en'?x[3]:x[2]]);
let mode='real',step=0,runTimer=null,simTimers=[];
const RTITLE=tt(HRD.run.title);
function replayStep(){if(paused||mode!=='real')return;
 if(step>=RUN.length){setTimeout(()=>{if(mode!=='real')return;step=0;stats.done=stats.ok=stats.back=0;ACCT.forEach(k=>counts[k]=0);setStats();drawWall();logList.innerHTML='';},5000);step=RUN.length+1;return}
 if(step>RUN.length)return;
 const [id,kind,text]=RUN[step++];
 if(kind==='open'){log('cfo',text);flash('cfo','\\u25b6');return}
 if(kind==='handoff'){stats.done++;counts[id]++;drawWall();flash(id,'\\u2713');nowTask[id]=text;nowTask.chief=S.review+ROLES[id].short;log(id,text);fly(id,'chief',ROLES[id].color,()=>flash('chief','\\u2026'))}
 else if(kind==='return'){stats.back++;flash('chief','!');log('chief',text);fly('chief',id,'#ef4444',()=>flash(id,'!'))}
 else if(kind==='approve'){stats.ok++;flash('chief','\\u2713');log('chief',text);fly('chief','cfo',ROLES.chief.color,()=>flash('cfo','\\u2713'))}
 else if(kind==='audit'){nowTask.audit=text;log('audit',text);fly('audit','cfo',ROLES.audit.color,()=>flash('cfo','\\u2713'))}
 else if(kind==='summary'){nowTask.cfo=text;log('cfo',text);flash('cfo','!')}
 setStats();updateNow()}
function startReal(){mode='real';step=0;stats.done=stats.ok=stats.back=0;ACCT.forEach(k=>counts[k]=0);setStats();drawWall();logList.innerHTML='';
 simTimers.forEach(clearInterval);simTimers=[];logTitle.textContent=RTITLE;modeBtn.textContent=S.toSim;
 clearInterval(runTimer);replayStep();runTimer=setInterval(replayStep,3400)}
function startSim(){mode='sim';clearInterval(runTimer);logTitle.textContent=S.simTitle;modeBtn.textContent=S.toReal;logList.innerHTML='';
 log('cfo',S.opened);simTimers=[setInterval(workCycle,3800),setInterval(auditCycle,9000)]}
modeBtn.onclick=()=>{mode==='real'?startSim():startReal()};
pauseBtn.textContent=S.pause;
(document.fonts?document.fonts.load("700 46px 'IBM Plex Sans Arabic'").catch(()=>{}):Promise.resolve()).then(()=>{
 build();animate();
 startReal();
});
'''
    js = js[:i] + tail
    html = ('<!DOCTYPE html>\n<html lang="ar" dir="rtl">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width,initial-scale=1">\n<title>HR AI agents</title>\n'
            '<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Arabic:wght@400;600;700&display=swap" rel="stylesheet">\n<style>' + css + '</style>\n</head>\n' + body +
            '<script>' + bundle.replace('</script', '<\\/script') + '</script>\n<script>window.HR_LANG=window.HR_LANG||"' + lang_default + '";</script>\n<script>\n' + js.replace('</script', '<\\/script') + '\n</script>\n</body>\n</html>\n')
    return html

if __name__ == '__main__':
    out = os.path.join(KIT, 'out', 'HR_AI_Office_3D.html')
    open(out, 'w', encoding='utf8').write(build_office())
    print('wrote', out, os.path.getsize(out))
