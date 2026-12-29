#!/usr/bin/env python3
"""DATA.docadj: report adjustments of Doctor Monthly Analysis (Hany 29 Dec 2026). The ledger data (DATA.docm / DATA.ccm) is NOT changed; the page applies the list in the doctor report only.
Usage: python3 build_docadj.py <Desk.html> <kit/config/docadj.json>      (every refresh, after build_monthly.py; review the list: an item whose voucher is posted moves nothing and shows no note)
move  = expenses of month m from one cost centre to another (wrong cost centre, correction voucher pending)
merge = a doctor who changed cost centre: the new one is added to the old one from month m on; act = exact distinct patients / visits of the change month (kit/sql/docm_act.sql on both centres)
shift = an expense booked in a later month"""
import sys, json, re
p, c = sys.argv[1:3]; S = open(p, encoding='utf8').read(); A = json.load(open(c, encoding='utf8'))
line = 'DATA.docadj = ' + json.dumps(A, ensure_ascii=False, separators=(',', ':')) + ';'
m = re.search(r'^DATA\.docadj = .*;\s*?$', S, re.M)
if m: S = S[:m.start()] + line + S[m.end():]
else: k = re.search(r'^DATA\.docm\s*=\s*.*;\s*?$', S, re.M).end(); S = S[:k] + '\n' + line + S[k:]
if '/* docadj overlay */' not in S:       # UI patch, once
    i = S.index("const sec = document.getElementById('sec-docmonthly'); if(!sec || !DATA.docm) return;"); H, T = S[:i], S[i:]
    def R(a, b):
        global T
        if T.count(a) < 1: sys.exit('not found: ' + a[:70])
        T = T.replace(a, b, 1)
    R("  const D = DATA.docm, CCD = DATA.cc, CCM = DATA.ccm, CM = CCM.months, N = CM.length, BRN = CCD.branches;", """  /* docadj overlay */
  const ADJN = {};   // cost centre -> [{i0, i1, note, ar}]
  const OV = (() => { const R = DATA.docm, M = DATA.ccm, ms = M.months, n = ms.length, L = DATA.docadj || [], c1 = o => JSON.parse(JSON.stringify(o));
    const D2 = Object.assign({}, R, {act:{...R.act}, exp:{...R.exp}, pay:{...R.pay}, emp:{...R.emp}}), rows = {...M.rows}, own = {};
    const touch = o => { if(own[o]) return; own[o] = 1; rows[o] = c1(rows[o] || [[],[],[]]); D2.exp[o] = c1(D2.exp[o] || {}); D2.act[o] = c1(D2.act[o] || {}); D2.pay[o] = c1(D2.pay[o] || []); D2.emp[o] = c1(D2.emp[o] || []); };
    const add = (a, i, v) => { a[i] = (+a[i] || 0) + v; }, note = (o, i0, i1, x) => (ADJN[o] = ADJN[o] || []).push({i0, i1, note:x.note, ar:x.ar});
    const moveExp = (f, t, i) => { let s = 0; Object.keys(D2.exp[f]).forEach(ac => { const v = +D2.exp[f][ac][i] || 0; if(!v) return; add(D2.exp[t][ac] = D2.exp[t][ac] || [], i, v); D2.exp[f][ac][i] = 0; s += Math.abs(v); });
      const w = +rows[f][2][i] || 0; add(rows[t][2], i, w); rows[f][2][i] = 0; return s; };
    L.forEach(x => { const i = ms.indexOf(x.m); if(i < 0) return;
      if(x.t === 'move'){ touch(x.from); touch(x.to); if(moveExp(x.from, x.to, i) < 1) return;
        const P = D2.pay[x.from][i], Q = D2.pay[x.to][i]; if(P){ D2.pay[x.to][i] = Q ? Q.map((v, k) => v + P[k]) : P; D2.pay[x.from][i] = 0; }
        (x.emp || []).forEach(s => { const e = D2.emp[x.from].find(z => z[0] === s); if(!e || !e[3][i]) return; let t = D2.emp[x.to].find(z => z[0] === s); if(!t) D2.emp[x.to].push(t = [e[0], e[1], e[2], e[3].map(() => 0)]); t[3][i] = e[3][i]; e[3][i] = 0; });
        note(x.to, i, i, x); }
      else if(x.t === 'merge'){ touch(x.from); touch(x.to);
        for(let k = i; k < n; k++){ moveExp(x.from, x.to, k); [0, 1].forEach(r => { add(rows[x.to][r], k, +rows[x.from][r][k] || 0); rows[x.from][r][k] = 0; });
          ['C','R','A'].forEach(g => { const f = (D2.act[x.from][g] || [])[k], z = x.act && x.act[ms[k]]; if(f || z){ const T = D2.act[x.to][g] = D2.act[x.to][g] || []; T[k] = z ? z[g] : T[k] ? T[k].map((v, j) => v + (f[j] || 0)) : f; } if(D2.act[x.from][g]) D2.act[x.from][g][k] = 0; });
          const P = x.pay && x.pay[ms[k]]; if(P) D2.pay[x.to][k] = P; }
        Object.entries(x.emp || {}).forEach(([s, v]) => { const e = D2.emp[x.to].find(z => z[0] === s); if(e) Object.entries(v).forEach(([m, a]) => { e[3][ms.indexOf(m)] = a; }); });
        note(x.to, i, n - 1, x); }
      else if(x.t === 'shift'){ touch(x.org); const j = ms.indexOf(x.from), E = D2.exp[x.org][x.ac] = D2.exp[x.org][x.ac] || []; add(E, i, x.amt); add(rows[x.org][2], i, x.amt); if(j >= 0){ if(E[j]) E[j] -= x.amt; add(rows[x.org][2], j, -x.amt); } note(x.org, i, i, x); } });
    return {D:D2, CCM:Object.assign({}, M, {rows})}; })();
  const D = OV.D, CCD = DATA.cc, CCM = OV.CCM, CM = CCM.months, N = CM.length, BRN = CCD.branches;""")
    R("  function calc(org, fi, ti, exDep){\n    const R = CCM.rows[org] || [[],[],[]],", "  const calcRaw = (org, fi, ti, exDep) => calc(org, fi, ti, exDep, DATA.docm, DATA.ccm);   // as posted, for the correction screen\n  function calc(org, fi, ti, exDep, D = OV.D, CCM = OV.CCM){\n    const R = CCM.rows[org] || [[],[],[]],")
    R("    const jb = jobInfo(doc.org);", "    (ADJN[doc.org] || []).filter(a => a.i0 <= ti && a.i1 >= fi).forEach(a => chk.push({k:'Adjusted for this report · تعديل للتقرير', ok:null, msg:`${a.note} The Cost Center Assessment screen still shows the ledger as posted. · ${a.ar}`}));\n    const jb = jobInfo(doc.org);")
    R("window.__docm = {ST, model, jobInfo, tot, calc, CATS", "window.__docm = {ST, model, jobInfo, tot, calc:calcRaw, CATS")
    R("filter(e=>e[2]!=='D').map(e=>{ const v = c.m.map", "filter(e=>e[2]!=='D' && !/^3\\d{3}$|^7080$/.test(e[0])).map(e=>{ const v = c.m.map")   # a doctor without a staff type is not listed with the nurses
    S = H + T
open(p, 'w', encoding='utf8').write(S); print('docadj', len(A), 'items')
