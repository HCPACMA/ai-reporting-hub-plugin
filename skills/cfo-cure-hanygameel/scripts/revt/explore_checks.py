exec(open('an.py').read().split('# voucher sums')[0])
F=lambda x:float(x or 0)
# unlinked invoices before Dec
orig={}; ref=C.defaultdict(list)
for r in rows:
  if r[2]=='R': ref[(r[0],r[21])].append(r)
  else: orig[(r[0],r[3])]=r
res=C.defaultdict(lambda:[0,0.0]); ex=[]
for r in rows:
  if r[17] or r[1]=='2612': continue
  amt=(1 if r[2]=='I' else -1)*(F(r[10])+F(r[12]))
  if r[2]=='I':
    rr=ref.get((r[0],r[3]))
    ra=sum(F(x[10])+F(x[12]) for x in rr) if rr else 0
    c='zero' if abs(amt)<.005 else 'refunded all unposted' if rr and all(not x[17] for x in rr) and abs(ra-amt)<.01 else 'refunded posted' if rr and abs(ra-amt)<.01 else 'partial' if rr else 'NO REFUND'
  else:
    o=orig.get((r[0],r[21])); c='ref of unposted' if o and not o[17] else 'ref of posted' if o else 'ref of prior yr'
    if abs(amt)<.005: c='refzero'
  res[(r[2],c)][0]+=1; res[(r[2],c)][1]+=amt
  if c in('NO REFUND','partial','ref of posted','refunded posted','ref of prior yr'): ex.append((c,)+r[:4]+(r[4],r[5],round(amt,2),r[10],r[12],[(x[3],x[1],x[17]) for x in ref.get((r[0],r[3]),[])]))
print(dict(res)); [print(e) for e in ex[:40]]
# control accts
for b in BR:
  d=C.defaultdict(lambda:[0,0,0])
  for x in J('ctl',b):
    v=F(x['dr'])-F(x['cr']); 
    if x['m']=='0': d[x['a']][0]+=v
    else: d[x['a']][1]+=v
  print(b,{k:[round(z,2) for z in v[:2]]+[round(v[0]+v[1],2)] for k,v in d.items()})
c=C.defaultdict(float)
for x in J('ctl','01'): c[(x['a'],x['m'],x['ss'])]+=F(x['dr'])-F(x['cr'])
print({k:round(v,2) for k,v in sorted(c.items()) if k[0] in('1310000','1320000') and k[1]>'2609'})
# receipts per shift
AC={'C':'1310000','A':'1320000','V':'1330000','X':'1350000','Z':'1350000','I':'1350000','Y':'1350000','T':'1400000','U':'1380000'}
S=C.defaultdict(float)
for r in rows:
  g=1 if r[2]=='I' else -1
  for p in filter(None,r[15].split(',')):
    if p[0]!='P': S[(r[0],r[16],AC[p[0]])]+=g*float(p[1:])
RC=C.defaultdict(float); acc=C.Counter()
for b in BR:
  for x in J('rcl',b): RC[(b,x['s'],x['a'])]+=-F(x['x']); acc[x['a']]+=F(x['x'])
print({k:round(v) for k,v in acc.items()})
sh={}
for b in BR:
  for x in J('shf',b):
    l=x['l'].split('|'); sh[(b,l[0])]=l[1:]
for a in ('1310000','1320000','1350000','1400000','1380000'):
  ks={k[:2] for k in S if k[2]==a}|{k[:2] for k in RC if k[2]==a}
  D=[(k,round(S.get(k+(a,),0),2),round(RC.get(k+(a,),0),2)) for k in ks]
  bad=[d for d in D if abs(d[1]-d[2])>.05]
  print(a,len(D),'sum inv',round(sum(d[1] for d in D),2),'sum rc',round(sum(d[2] for d in D),2),'bad',len(bad),[ (d,sh.get(d[0])) for d in sorted(bad,key=lambda d:-abs(d[1]-d[2]))[:6]])
# sequence
for b in BR:
  ns=sorted(int(r[3][3:]) for r in rows if r[0]==b and r[2]=='I' and r[3].startswith('26-')); o=[r[3] for r in rows if r[0]==b and r[2]=='I' and not r[3].startswith('26-')]
  gap=[(a,c) for a,c in zip(ns,ns[1:]) if c-a>1]
  print(b,len(ns),ns[0],ns[-1],'gaps',len(gap),sum(c-a-1 for a,c in gap),'dup',len(ns)-len(set(ns)),'other fmt',len(o),o[:3],gap[:5])
print('zx',[(b,m,J(f'zx26{m:02d}',b)[:3]) for b in BR for m in range(1,13) if J(f'zx26{m:02d}',b)])
nt=C.Counter((r[2],bool(r[18]),abs(F(r[10])+F(r[12]))<.005,r[1]=='2612') for r in rows); print(nt)
ot=C.defaultdict(lambda:[set(),0.0])
for b in BR:
  for x in J('oth',b):
    k=(x['ss'],x['v'][:2],x['a'][:2] if x['a']!='4200027' else '27'); ot[k][0].add(x['v']); ot[k][1]+=F(x['cr'])-F(x['dr'])
print({k:(len(v[0]),round(v[1],2)) for k,v in ot.items()})
for b in BR:
  for x in J('oth',b):
    if x['ss'] not in('AR',) and x['a']!='4200027': print(b,x['v'],x['d'],x['ss'],x['st'],x['a'],x['ds'][:80],x['dr'],x['cr'])
