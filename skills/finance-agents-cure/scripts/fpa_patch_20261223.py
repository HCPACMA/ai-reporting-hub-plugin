#!/usr/bin/env python3
"""23 Dec 2026 — add the FP&A department (4 agents) + job-description tab to Finance-Agents-Kit. Run from the kit root."""
import json, os, re
K = os.getcwd()
def rd(p): return open(os.path.join(K, p), encoding='utf-8').read()
def wr(p, s): open(os.path.join(K, p), 'w', encoding='utf-8').write(s)

# ---------- roles.json ----------
R = json.loads(rd('config/roles.json'))
DEPT = {'finance-manager': 'management', 'internal-auditor': 'audit', 'chief-accountant': 'accounting'}
for r in R['roles']:
    r.setdefault('dept', DEPT.get(r['id'], 'accounting'))
NEW = [
 {'id': 'fpa-manager', 'name_ar': 'مدير التخطيط والتحليل المالي', 'name_en': 'FP&A Manager', 'reports_to': 'finance-manager', 'kind': 'fpa-lead', 'dept': 'fpa', 'since': '2026-11', 'color': '#6366f1',
  'summary_ar': 'يقود قسم التخطيط والتحليل المالي: يحوّل أرقام الإقفال المعتمدة إلى قراءة للأداء وتوقعات وتوصيات للإدارة.',
  'responsibilities_ar': ['توزيع مهام القسم على المحللين ومراجعة مخرجاتهم قبل رفعها (مُعِد ومراجع داخل القسم)',
    'إعداد حزمة الأداء الشهرية للمدير المالي ومجلس الإدارة: الفعلي مقابل الموازنة ومقابل نفس الفترة من العام الماضي',
    'قيادة إعداد الموازنة السنوية وتحديث التوقعات (Rolling Forecast) كل شهر',
    'تحليل السيناريوهات وأثر القرارات (توسعات، تسعير، توظيف) قبل اعتمادها',
    'ربط مؤشرات الأداء (KPIs) بالفروع والأقسام والأطباء ومتابعتها شهرياً',
    'التأكد إن كل رقم في التحليل يطابق ميزان المراجعة المعتمد من رئيس الحسابات'],
  'uses': ['skill:cfo-cure-hanygameel (CFO Command Center, Deep Analysis, board report)'], 'outputs': ['runs/<period>/fpa-manager/fpa_pack.md', 'runs/<period>/fpa-manager/handoff.json'],
  'cadence': 'شهري بعد اعتماد الإقفال + عند الطلب'},
 {'id': 'budget-forecast-analyst', 'name_ar': 'محلل الموازنة والتوقعات', 'name_en': 'Budget & Forecast Analyst', 'reports_to': 'fpa-manager', 'kind': 'fpa', 'dept': 'fpa', 'since': '2026-11', 'color': '#0d9488',
  'summary_ar': 'يبني الموازنة ويحدّث التوقعات ويتابع الفعلي مقابل المخطط والسيولة في الأسابيع القادمة.',
  'responsibilities_ar': ['إعداد الموازنة السنوية التقديرية بالفرع والقسم ومركز التكلفة (إيرادات، رواتب، مصاريف، استثمارات)',
    'مقارنة الفعلي بالموازنة شهرياً وتحديد الانحرافات الجوهرية',
    'تحديث توقعات الإيراد (SARIMA) وتوقع نهاية السنة كل شهر، وقياس دقة توقع الشهر السابق',
    'تحديث التدفق النقدي المتوقع لـ 13 أسبوع ومتابعة الفرق بين المتوقع والفعلي',
    'اختبار حساسية الفرضيات الأساسية: عدد المراجعين، نسبة الرفض، تأخر تحصيل شركات التأمين'],
  'uses': ['skill:cfo-cure-hanygameel (Revenue Forecast SARIMA, Forecast vs Actual Audit, 13-Week Cash Flow)'], 'outputs': ['runs/<period>/budget-forecast-analyst/budget_vs_actual_<period>.xlsx', 'runs/<period>/budget-forecast-analyst/handoff.json'],
  'cadence': 'شهري'},
 {'id': 'performance-analyst', 'name_ar': 'محلل الأداء والانحرافات', 'name_en': 'Performance & Variance Analyst', 'reports_to': 'fpa-manager', 'kind': 'fpa', 'dept': 'fpa', 'since': '2026-11', 'color': '#ea580c',
  'summary_ar': 'يشرح ليه الأرقام اتغيرت: انحرافات الإيراد والتكلفة والربح بالفرع والقسم والطبيب.',
  'responsibilities_ar': ['التعليق على انحرافات قائمة الدخل والميزانية الشهرية فوق حد الأهمية: السبب والأثر والإجراء المقترح',
    'تحليل أداء الفروع والأقسام ومراكز التكلفة مقابل العام الماضي، مع التطبيع وبدونه',
    'تحليل أداء الأطباء: الإيراد وعدد المراجعين والتحويل للعيادات المساعدة مقابل تكلفة الطبيب',
    'متابعة مؤشرات التشغيل: إيراد المراجع، نسبة النقدي إلى التأمين، أيام التحصيل',
    'رصد الاتجاهات غير الطبيعية وإحالتها للمحاسب المختص'],
  'uses': ['skill:cfo-cure-hanygameel (Deep Analysis, Branches & Departments, Doctor Monthly Analysis, Doctor revenue from invoices, Normalization)'], 'outputs': ['runs/<period>/performance-analyst/variance_commentary_<period>.md', 'runs/<period>/performance-analyst/handoff.json'],
  'cadence': 'شهري'},
 {'id': 'profitability-pricing-analyst', 'name_ar': 'محلل الربحية والتسعير', 'name_en': 'Profitability & Pricing Analyst', 'reports_to': 'fpa-manager', 'kind': 'fpa', 'dept': 'fpa', 'since': '2026-11', 'color': '#a16207',
  'summary_ar': 'يقيس ربحية الخدمة وشركة التأمين والعقد، ويقترح تعديلات الأسعار والخصومات بالأرقام.',
  'responsibilities_ar': ['ربحية الخدمة: سعر البيع مقابل تكلفة الخدمة ومقابل تسعيرة شركات التأمين',
    'ربحية شركة التأمين: الإيراد بعد الرفض والخصومات وتعجيل الدفع ومدة التحصيل',
    'قياس أثر الخصومات وعمولات حجم العمل على الهامش',
    'دراسات جدوى وتسعير الخدمات والتوسعات الجديدة',
    'مقارنة هوامش ونمو المجموعة بشركات القطاع المدرجة'],
  'uses': ['skill:cfo-cure-hanygameel (Service Cost, Cost Center Assessment, AR Audit, Trading Comps, DCF)'], 'outputs': ['runs/<period>/profitability-pricing-analyst/profitability_<period>.xlsx', 'runs/<period>/profitability-pricing-analyst/handoff.json'],
  'cadence': 'شهري + دراسات عند الطلب'}]
ids = {r['id'] for r in R['roles']}
for n in NEW:
    if n['id'] not in ids: R['roles'].append(n)
wr('config/roles.json', json.dumps(R, ensure_ascii=False, indent=2))

# ---------- model policy ----------
MP = json.loads(rd('config/model_policy.json'))
MP['roles'].setdefault('fpa-manager', {'default': 'sonnet', 'up_to_opus_when': ['board pack or scenario analysis for a decision', 'budget for the next year']})
for k in ('budget-forecast-analyst', 'performance-analyst', 'profitability-pricing-analyst'):
    MP['roles'].setdefault(k, {'default': 'sonnet', 'up_to_opus_when': ['a feasibility or pricing study', 'the handoff was returned twice']})
wr('config/model_policy.json', json.dumps(MP, ensure_ascii=False, indent=2))

# ---------- rules ----------
if not os.path.exists(os.path.join(K, 'rules/alfaihaa/fpa.md')):
    wr('rules/alfaihaa/fpa.md', """# FP&A rules (Al Faihaa)

- All figures from Cure (the four branch databases), never from Power BI; consolidated across all branches, branches as detail.
- Work only on a period the chief accountant has approved; a month whose insurer revenue is not posted in a branch is reported as «waiting for <month> revenue» for that branch, never estimated silently.
- Comparison = same period last year; show results with and without normalization (non-recurring vouchers of the site list), never silently.
- Cancelled vouchers do not exist; open (O) vouchers are «under audit», not findings.
- Every variance or recommendation carries its numbers (amount, %, branch/department/doctor) and the screen or query it came from.
""")

# ---------- agent definitions ----------
TPL = rd('agents/gl-accountant.md')
how = {
 'fpa-manager': "1. Wait for the chief accountant's approval of the period (finance-manager summary or chief-accountant reviews).\n2. Dispatch notes for the three analysts come from the dispatcher; review their handoffs (max two rounds) before yours.\n3. Build the monthly performance pack: actual vs budget vs last year, top variances, forecast update, KPIs, risks and 3–5 recommendations with numbers.\n4. Reuse the CFO-Cure Desk screens; never re-key numbers that a screen already computes.",
 'budget-forecast-analyst': "1. Actual by month, branch, department and cost centre from the approved trial balance.\n2. Budget vs actual and the variances over the materiality threshold.\n3. Update the revenue forecast (SARIMA) and the year-end estimate; record the accuracy of last month's forecast.\n4. Refresh the 13-week cash outlook and its assumptions.",
 'performance-analyst': "1. Income statement and balance sheet month vs last year (with and without normalization).\n2. Branch, department, cost-centre and doctor performance: revenue, visits, revenue per visit, ancillary transfers, cost.\n3. Variance commentary: cause, effect, proposed action — over the materiality threshold only.\n4. Refer anomalies to the accountant who owns the area.",
 'profitability-pricing-analyst': "1. Service margin from the service-cost map vs selling price and insurer tariffs.\n2. Insurer profitability after rejections, discounts, early-payment and collection days.\n3. Discount and volume-rebate impact on margin.\n4. Pricing or feasibility studies on request, with the assumptions listed.",
}
for n in NEW:
    p = f"agents/{n['id']}.md"
    if os.path.exists(os.path.join(K, p)): continue
    s = TPL
    s = re.sub(r'^name: .*$', f"name: {n['id']}", s, 1, re.M)
    s = re.sub(r'^description: .*$', f"description: {n['name_en']} of the AI finance department's FP&A unit (EXSYS/Cure). {n['summary_ar']} Read-only; hands off to {'finance-manager' if n['id']=='fpa-manager' else 'fpa-manager'}.", s, 1, re.M)
    s = re.sub(r'^# .*$', f"# {n['name_ar']} — {n['name_en']}", s, 1, re.M)
    s = s.replace('**يرفع إلى:** رئيس الحسابات', '**يرفع إلى:** ' + ('المدير المالي' if n['id'] == 'fpa-manager' else 'مدير التخطيط والتحليل المالي'))
    s = s.replace('**الدورية:** monthly', '**الدورية:** ' + n['cadence'])
    s = s.replace('يجهّز القيود والتسويات وميزان المراجعة للإقفال.', n['summary_ar'])
    s = re.sub(r'## المسؤوليات \(الوصف الوظيفي\)\n(?:- .*\n)+', '## المسؤوليات (الوصف الوظيفي)\n' + ''.join(f'- {x}\n' for x in n['responsibilities_ar']), s)
    s = re.sub(r'## How you work\n(?:\d\..*\n)+', '## How you work\n' + how[n['id']] + '\n', s)
    s = s.replace('gl-accountant', n['id']).replace('Your area rules file: `gl.md`.', 'Your area rules file: `fpa.md`.')
    s = s.replace('hands off to chief-accountant', 'hands off to ' + ('finance-manager' if n['id'] == 'fpa-manager' else 'fpa-manager'))
    wr(p, s)

# ---------- build_desk_fin.py: full role definitions + period note ----------
b = rd('scripts/build_desk_fin.py')
b = b.replace("'roles_def': [{k: r[k] for k in ('id', 'name_ar', 'reports_to', 'kind', 'color')} | {'model': policy.get(r['id'], {}).get('default')} for r in roles],",
 "'roles_def': [{k: r.get(k) for k in ('id', 'name_ar', 'name_en', 'reports_to', 'kind', 'dept', 'since', 'color', 'summary_ar', 'responsibilities_ar', 'outputs', 'cadence')} | {'model': policy.get(r['id'], {}).get('default')} for r in roles],")
b = b.replace("'headline': '', 'roles': []}", "'headline': '', 'roles': [], 'note_html': md(read(os.path.join(base, 'finance-manager', 'status_note.md')))}")
wr('scripts/build_desk_fin.py', b)

# ---------- Desk tab: «الهيكل والمهام الوظيفية» ----------
j = rd('templates/desk/fin-dept.src.js')
if "['org'," not in j:
    j = j.replace("#sec-${ID} blockquote{", """#sec-${ID} .fd-dept{margin-bottom:18px}#sec-${ID} .fd-dept>h3{font-size:16px;margin:0 0 4px}
#sec-${ID} .fd-roles{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:12px;margin-top:8px}
#sec-${ID} .fd-role{background:var(--cu-surf,#fff);border:1px solid var(--cu-line,#d6dde6);border-top:4px solid var(--c);border-radius:12px;padding:12px 14px;line-height:1.7}
#sec-${ID} .fd-role h4{margin:0;font-size:15px}#sec-${ID} .fd-role ul{margin:6px 0;padding-inline-start:18px;font-size:13px}
#sec-${ID} .fd-pill{display:inline-block;font-size:11px;padding:1px 8px;border-radius:999px;border:1px solid var(--cu-line,#d6dde6);margin-inline-start:6px;white-space:nowrap}
#sec-${ID} .fd-pill.new{background:#eef2ff;color:#4338ca;border-color:#c7d2fe}#sec-${ID} .fd-pill.run{background:#ecfdf5;color:#047857;border-color:#a7f3d0}
#sec-${ID} blockquote{""", 1)
    j = j.replace("['lg','سجل التشغيل'],['of','المكتب 3D']]", "['lg','سجل التشغيل'],['org','الهيكل والمهام الوظيفية'],['of','المكتب 3D']]")
    j = j.replace("      ${p.headline?`<div class=\"fd-card\"><b>الخلاصة: </b>${p.headline}</div>`:''}",
                  "      ${p.note_html?`<div class=\"fd-card\" style=\"border-inline-start:4px solid var(--cu-orange,#f5a623)\">${p.note_html}</div>`:''}\n      ${p.headline?`<div class=\"fd-card\"><b>الخلاصة: </b>${p.headline}</div>`:''}")
    ORG = r"""    else if(tab==='org'){
      const RD = D.roles_def, nm = id => id==='board' ? 'مجلس الإدارة' : ((RD.find(x=>x.id===id)||{}).name_ar||id);
      const DEPTS = [['management','الإدارة العليا','يقود الإدارة المالية ويعتمد المخرجات النهائية'],['accounting','قسم الحسابات','إقفال الشهر: المحاسبون يُعِدّون ورئيس الحسابات يراجع'],
        ['fpa','قسم التخطيط والتحليل المالي · FP&A','قراءة الأداء والموازنة والتوقعات والربحية بعد اعتماد الإقفال'],['audit','المراجعة الداخلية (مستقلة)','يفحص المخرجات بدون ما يشوف طريقة إعدادها']];
      const ran = new Set(p.roles.map(r=>r.id));
      const card = r => `<div class="fd-role" style="--c:${r.color}"><h4>${esc(r.name_ar)}${r.since&&!D.periods.some(q=>q.roles.some(x=>x.id===r.id))?'<span class="fd-pill new">جديد · أول تشغيل مع إقفال '+esc(r.since)+'</span>':ran.has(r.id)?'<span class="fd-pill run">اشتغل في '+esc(per)+'</span>':''}</h4>
        <div class="fd-mute">${esc(r.name_en||'')} · يرفع إلى: ${esc(nm(r.reports_to))} · الموديل: ${esc(r.model||'—')} · الدورية: ${esc(r.cadence||'—')}</div>
        <p style="margin:6px 0">${esc(r.summary_ar||'')}</p><b style="font-size:13px">المهام الوظيفية</b>
        <ul>${(r.responsibilities_ar||[]).map(x=>`<li>${esc(x)}</li>`).join('')}</ul>
        ${(r.outputs||[]).length?`<div class="fd-mute">المخرجات: ${(r.outputs||[]).map(x=>`<code>${esc(String(x).replace('runs/<period>/',''))}</code>`).join(' ')}</div>`:''}</div>`;
      body.innerHTML = `<div class="fd-card"><b>${RD.length} موظف</b> في ${DEPTS.filter(d=>RD.some(r=>(r.dept||'accounting')===d[0])).length} أقسام · كلهم قراءة فقط من Cure · مبدأ المُعِد والمراجع في كل قسم · كل ملاحظة معها دليل.</div>` +
        DEPTS.map(([k,t,s])=>{const rs = RD.filter(r=>(r.dept||'accounting')===k); return rs.length?`<div class="fd-dept"><h3>${t} <span class="fd-mute">(${rs.length})</span></h3><div class="fd-mute">${s}</div><div class="fd-roles">${rs.map(card).join('')}</div></div>`:''}).join('');
    }
"""
    j = j.replace("    else if(tab==='of') body.innerHTML", ORG + "    else if(tab==='of') body.innerHTML", 1)
    wr('templates/desk/fin-dept.src.js', j)

# ---------- 3D office: FP&A pod ----------
h = rd('templates/finance-office-3d.html')
if 'fpa:{' not in h:
    def oroles(n, key, rep, tasks, data):
        return f"""
 {key}:{{name:'{n['name_ar']}',short:'{n['name_ar'].replace('محلل ','').replace('مدير التخطيط والتحليل المالي','مدير FP&A')}',color:'{n['color']}',reports:'{rep}',
  summary:'{n['summary_ar']}',
  resp:{json.dumps(n['responsibilities_ar'], ensure_ascii=False)},
  data:{json.dumps(data, ensure_ascii=False)},output:'{' + '.join(o.split('/')[-1] for o in n['outputs'])}',
  tasks:{json.dumps(tasks, ensure_ascii=False)}}},"""
    add = oroles(NEW[0], 'fpa', 'المدير المالي', ['يجهّز حزمة الأداء الشهرية','يراجع ملفات المحللين'], ['الإقفال المعتمد','CFO Modeling Desk']) + \
          oroles(NEW[1], 'bud', 'مدير التخطيط والتحليل المالي', ['يقارن الفعلي بالموازنة','يحدّث توقع الإيراد','يحدّث التدفق النقدي 13 أسبوع'], ['ميزان المراجعة المعتمد','Revenue Forecast','13-Week Cash Flow']) + \
          oroles(NEW[2], 'perf', 'مدير التخطيط والتحليل المالي', ['يكتب تعليق الانحرافات','يحلل أداء الفروع والأقسام','يحلل أداء الأطباء'], ['Deep Analysis','Doctor Monthly Analysis','Normalization']) + \
          oroles(NEW[3], 'prof', 'مدير التخطيط والتحليل المالي', ['يحسب ربحية الخدمة','يحلل ربحية شركات التأمين','يقيس أثر الخصومات'], ['Service Cost','AR Audit','Trading Comps'])
    h = h.replace("\n audit:{name:'المراجع الداخلي'", add + "\n audit:{name:'المراجع الداخلي'", 1)
    h = h.replace("const ACCT = ['ar','ap','vat','payroll','cost','gl'];", "const ACCT = ['ar','ap','vat','payroll','cost','gl'];\nconst FPA = ['bud','perf','prof'];")
    h = h.replace("audit:[9,-3.4]};", "audit:[9,-3.4],fpa:[-9,-2.6],bud:[-10.8,1.6],perf:[-9,1.6],prof:[-7.2,1.6]};")
    h = h.replace(".team .node{min-width:0}", ".team .node{min-width:0}\n.branches{display:flex;gap:26px;justify-content:center;align-items:flex-start;flex-wrap:wrap}.branches>.br{flex:1 1 380px;min-width:0}\n.team.t3{grid-template-columns:repeat(3,1fr)}.brt{text-align:center;font-size:11px;color:var(--muted);margin:6px 0 2px}", 1)
    h = h.replace("""  <div class="v"></div><div class="lvl">${nodeHTML('chief',true)}</div><div class="v"></div><div class="h"></div>
  <div class="team">${ACCT.map(id=>`<div class="col"><div class="v"></div>${nodeHTML(id)}</div>`).join('')}</div>""",
"""  <div class="v"></div><div class="branches">
  <div class="br" style="flex:2 1 560px"><div class="brt">قسم الحسابات</div><div class="lvl">${nodeHTML('chief',true)}</div><div class="v"></div><div class="h"></div>
  <div class="team">${ACCT.map(id=>`<div class="col"><div class="v"></div>${nodeHTML(id)}</div>`).join('')}</div></div>
  <div class="br"><div class="brt">قسم التخطيط والتحليل المالي · FP&A</div><div class="lvl">${nodeHTML('fpa',true)}</div><div class="v"></div><div class="h"></div>
  <div class="team t3">${FPA.map(id=>`<div class="col"><div class="v"></div>${nodeHTML(id)}</div>`).join('')}</div></div></div>""")
    # simulation: analysts hand files to the FP&A manager, who sends the pack to the CFO
    h = h.replace("function auditCycle(){", """function fpaCycle(){if(paused||mode!=='sim')return;const id=pick(FPA),r=ROLES[id],task=pick(r.tasks);nowTask[id]=task;updateNow();
 log(id,r.name+': '+task);flash(id,'…');setTimeout(()=>{fly(id,'fpa',r.color,()=>{flash('fpa','✓');nowTask.fpa='يراجع ملف '+r.short;
  setTimeout(()=>fly('fpa','cfo',ROLES.fpa.color,()=>{flash('cfo','✓');nowTask.cfo='يقرأ حزمة الأداء من قسم FP&A'}),900)})},1400)}
setInterval(fpaCycle,5200);
function auditCycle(){""", 1)
    wr('templates/finance-office-3d.html', h)
print('ok')
