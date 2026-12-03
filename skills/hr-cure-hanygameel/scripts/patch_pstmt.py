import os,sys
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p=os.path.join(root,'scripts','build_hr.py'); s=open(p,encoding='utf-8').read()
if "D['pstmt']" not in s:
    a="    except Exception as _e: print('overtime feasibility not attached:', _e)\n"
    assert a in s
    s=s.replace(a,a+"""    try:
        _ps = os.path.join(KIT, 'data', 'payroll_stmt.json')
        if os.path.exists(_ps): D['pstmt'] = json.load(open(_ps, encoding='utf8'))
    except Exception as _e: print('payroll statement not attached:', _e)
""",1)
    open(p,'w',encoding='utf-8').write(s)
p=os.path.join(root,'templates','hr_command_center.template.html'); t=open(p,encoding='utf-8').read()
if 'id="p-payroll-stmt"' in t: print('already patched'); sys.exit(0)
panel='''<section class="panel" id="p-payroll-stmt">
  <h2 id="ps-h"></h2>
  <p class="lead" id="ps-lead"></p>
  <div class="grid kpis" id="kpi-ps"></div>
  <div class="card mt">
    <div class="nctl">
      <label><span id="ps-fa"></span><select id="ps-a"></select></label>
      <label><span id="ps-fb2"></span><select id="ps-b"></select></label>
      <button class="btn sm" id="ps-all" type="button"></button>
      <label><span id="ps-fb"></span><select id="ps-br"></select></label>
      <label><span id="ps-fn"></span><select id="ps-nat"></select></label>
      <label><span id="ps-fs"></span><select id="ps-st"></select></label>
      <label><span id="ps-fq"></span><input type="search" id="ps-q"></label>
      <label><span id="ps-fc"></span><input type="search" id="ps-cc"></label>
      <button class="btn sm" id="ps-xl" type="button"></button>
      <button class="btn sm" id="ps-pdf" type="button">PDF</button>
      <span class="hint" id="ps-count"></span>
    </div>
    <div class="scroll v"><table class="cmp" id="t-ps"></table></div>
  </div>
  <div class="card mt">
    <h3 id="ps-rh"></h3>
    <div class="scroll v"><table class="cmp" id="t-psc"></table></div>
  </div>
  <div class="card mt">
    <h3 id="ps-bh"></h3>
    <div class="scroll"><table class="cmp" id="t-psb"></table></div>
  </div>
  <div class="card mt">
    <h3 id="ps-rh2"></h3>
    <div class="scroll"><table class="cmp" id="t-psr"></table></div>
  </div>
  <div class="note" id="ps-note"></div>
</section>

'''
def rep(a,b):
    global t
    assert a in t, a[:60]
    t=t.replace(a,b,1)
rep('<section class="panel" id="p-payroll-cost">',panel+'<section class="panel" id="p-payroll-cost">')
rep("['setup','nav.pay.setup']]","['setup','nav.pay.setup'],['stmt','nav.pay.stmt']]")
rep("d('nav.pay.cost',","d('nav.pay.stmt','Payroll statement by employee','بيان الرواتب بالموظف');d('nav.pay.cost',")
rep("if(!D.sset)NAV.forEach(","if(!D.pstmt)NAV.forEach(function(g){if(g.id==='payroll')g.s=g.s.filter(function(x){return x[0]!=='stmt'})});\nif(!D.sset)NAV.forEach(")
js=open(os.path.join(root,'scripts','pstmt_block.js'),encoding='utf-8').read()
i=t.index("function buildAll(){"); t=t[:i]+js+t[i:]
rep("buildOTF();","buildOTF();buildPS();")
rep("wireOTF();\n","wireOTF();wirePS();\n")
open(p,'w',encoding='utf-8').write(t); print('patched')
