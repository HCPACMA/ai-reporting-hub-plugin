import os
K=os.getcwd(); p=os.path.join(K,'templates/desk/fin-dept.src.js'); j=open(p,encoding='utf-8').read()
old="`<div class=\"fd-card\"><b>${RD.length} موظف</b> في ${DEPTS.filter(d=>RD.some(r=>(r.dept||'accounting')===d[0])).length} أقسام · كلهم قراءة فقط من Cure · مبدأ المُعِد والمراجع في كل قسم · كل ملاحظة معها دليل.</div>`"
new="`<div class=\"fd-card\"><span class=\"fd-pill\">عدد الموظفين: ${RD.length}</span><span class=\"fd-pill\">عدد الأقسام: ${DEPTS.filter(d=>RD.some(r=>(r.dept||'accounting')===d[0])).length}</span><span class=\"fd-pill\">قراءة فقط من Cure</span><span class=\"fd-pill\">مُعِد ومراجع في كل قسم</span><span class=\"fd-pill\">كل ملاحظة معها دليل</span></div>`"
assert old in j; j=j.replace(old,new)
old2="الدورية: ${esc(r.cadence||'—')}"
new2="الدورية: ${esc(({'monthly':'شهري','monthly + on request':'شهري + عند الطلب','monthly / quarterly':'شهري / ربع سنوي','after every maker handoff':'بعد كل ملف من المحاسبين','after the Chief Accountant approves':'بعد اعتماد رئيس الحسابات'})[r.cadence]||r.cadence||'—')}"
assert old2 in j; j=j.replace(old2,new2)
open(p,'w',encoding='utf-8').write(j); print('ok')
