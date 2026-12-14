import json, re, sys, shutil, collections, glob, os
sys.path.insert(0,'/home/claude/work/kit/refresh')
import importlib.util
spec=importlib.util.spec_from_file_location('rf','/home/claude/work/kit/refresh/refresh.py'); rf=importlib.util.module_from_spec(spec)
CUT_YM='202601'; CUT_DT='2026-01-01'
T='/root/.claude/projects/-home-claude/bee4938b-749b-5170-9e80-fa9fe506607a/tool-results/'
def jrows(path=None, marker=None):
    if path: s=json.load(open(path))['result']
    else:
        from_t=rf.transcript_find(marker); s=json.loads(from_t)['result']
    return json.loads(s)
spec.loader.exec_module(rf)
U='/mnt/user-data/uploads/AI Reporting HUB/CFO-Cure-Kit/runs/dmv20261214/res/'
q1=jrows(U+'dmv1_ALL.json')
q2=jrows(U+'dmv2_ALL.json')
q3=jrows(U+'dmv3_ALL.json')
q4=jrows(U+'dmv4_ALL.json')
q5=jrows(U+'dmv5_ALL.json')
q6=jrows(U+'dmv6_ALL.json')
print('rows',len(q1),len(q2),len(q3),len(q4),len(q5),len(q6))
for f in ['r_alloc2','r_cash','r_ins','vch','ncv','desc']:
    if not os.path.exists(f+'.pre14dec.json'): shutil.copy(f+'.json',f+'.pre14dec.json')
def cells(l): return [x.strip() for x in l.strip().strip('|').split('|')]
def oldrows(f):
    s=json.load(open(f))['result']; L=[]
    for l in s.split('\n'):
        if l.startswith('| '): L.append(l)
        elif l.strip() and L: L[-1]+=' '+l.strip()      # a name with a line break continues the row
    return [cells(l) for l in L][1:]
def emit(f,header,rows):
    t=['| '+' | '.join(header)+' |']+['| '+' | '.join(str(x) for x in r)+' |' for r in rows]
    json.dump({'result':'\n'.join(t)},open(f,'w'),ensure_ascii=False)
items=lambda r:[i for i in r.split(';') if i]
srt=lambda its:sorted(set(its),key=lambda x:x[:6])
D=collections.OrderedDict()
for a,n,r,br in oldrows('r_alloc2.pre14dec.json'): D[(a,br)]=[i for i in items(r) if i[:6]<CUT_YM]
for x in q1: D.setdefault((x['a'],x['_branch']),[]); D[(x['a'],x['_branch'])]+=items(x['r'])
emit('r_alloc2.json',['a','n','r','_branch'],[[a,len(set(i)),';'.join(srt(i)),br] for (a,br),i in D.items() if i]); print('alloc',len(D))
D=collections.OrderedDict()
for a,r,br in oldrows('r_cash.pre14dec.json'): D[(a,br)]=[i for i in items(r) if i[:6]<CUT_YM]
for x in q2: D.setdefault((x['a'],x['_branch']),[]); D[(x['a'],x['_branch'])]+=items(x['r'])
emit('r_cash.json',['a','r','_branch'],[[a,';'.join(srt(i)),br] for (a,br),i in D.items() if i]); print('cash',len(D))
D=collections.OrderedDict()
for a,sub,snm,r,br in oldrows('r_ins.pre14dec.json'): D[(a,sub,br)]=[snm,[i for i in items(r) if i[:6]<CUT_YM]]
for x in q3:
    k=(x['a'],x['sub'],x['_branch']); D.setdefault(k,['',[]]); D[k][1]+=items(x['r'])
    if x.get('snm'): D[k][0]=' '.join(x['snm'].split())
emit('r_ins.json',['a','sub','snm','r','_branch'],[[a,sub,snm,';'.join(srt(i)),br] for (a,sub,br),(snm,i) in D.items() if i]); print('ins',len(D))
vch=[v for v in json.load(open('vch.pre14dec.json')) if v[1]<CUT_DT]
for x in q5:
    for rec in x['r'].split('~'):
        v,dt,a,amt=rec.split('|'); vch.append([v,dt,a,float(amt)])
json.dump(vch,open('vch.json','w'),ensure_ascii=False); print('vch',len(vch))
ncv=[v for v in json.load(open('ncv.pre14dec.json')) if v[1]<CUT_DT]
for x in q4:
    for rec in x['r'].split('~'):
        v,dt,a,net=rec.split('|'); ncv.append([v,dt,a,float(net)])
json.dump(ncv,open('ncv.json','w'),ensure_ascii=False); print('ncv',len(ncv))
desc=json.load(open('desc.pre14dec.json'))
for x in q6:
    for rec in x['r'].split('~'):
        if '|' not in rec: continue
        v,ds=rec.split('|',1); desc[v.strip()]=ds.strip()
json.dump(desc,open('desc.json','w'),ensure_ascii=False); print('desc',len(desc))
