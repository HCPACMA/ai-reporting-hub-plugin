"""Update DATA.peers in the Desk source from a dated market snapshot.
Usage: python3 update_peers.py <desk.html>
UPD: per ticker -> fields from StockAnalysis (TTM). If 'ebitda'/'netdebt' missing, keep
previous values and set computed=True (EV = new mcap + previous net debt)."""
import re, json, sys, statistics as st
B=1e9; M=1e6
ASOF='2026-12-09'
UPD={
 # full stats page (EV, EBITDA, net debt from page) unless 'ev' absent -> EV = mcap + netdebt, computed
 '4013':dict(asof='2026-11-12',mcap=74.76*B,rev=15.245*B,ebitda=3.53*B,op=2.839*B,ni=2.499*B,netdebt=7.573*B,pe=29.92,
             note_add='TTM Sep 2026; EBITDA estimated = operating income + D&A from prior TTM; mcap = 213.60 x 350M shares'),
 '4002':dict(asof='2026-11-18',mcap=11.47*B,rev=3.45*B,ebitda=1.15*B,op=889.11*M,ni=838.77*M,netdebt=861.41*M,ev=12.48*B,ev_ebitda=11.00,pe=13.67,
             note_add='Q3 2026 net profit -6% to SAR 188M'),
 '4004':dict(asof='2026-11-24',mcap=7.02*B,rev=4.32*B,ebitda=1.07*B,op=878.47*M,ni=737.16*M,netdebt=3.88*B,ev=10.93*B,ev_ebitda=9.34,pe=9.65,
             note_add='Q3 2026 net profit +207% (one-off gains); 1.2:1 bonus split 31 Aug 2026'),
 '4005':dict(asof='2026-12-08',mcap=5.29*B,rev=1.72*B,ebitda=433.07*M,op=353.81*M,ni=304.42*M,netdebt=440.72*M,ev=5.73*B,ev_ebitda=11.83,pe=17.37),
 '4007':dict(asof='2026-12-07',mcap=3.41*B,rev=1.29*B,ebitda=294.88*M,op=224.07*M,ni=227.38*M,netdebt=248.14*M,ev=3.65*B,ev_ebitda=10.40,pe=14.98),
 '4009':dict(asof='2026-12-08',mcap=2.25*B,rev=3.30*B,ebitda=541.06*M,op=332.10*M,ni=179.97*M,netdebt=2.40*B,pe=12.49,
             note_add='Q3 2026 net profit SAR 37M; EV = 8 Dec mcap + net debt'),
 '4017':dict(asof='2026-10-02',mcap=7.91*B,rev=3.10*B,ebitda=390.63*M,op=263.72*M,ni=232.20*M,netdebt=1.01*B,ev=9.34*B,ev_ebitda=20.44,pe=34.07,
             note_add='Q3 2026 net profit -46%'),
 '4018':dict(asof='2026-12-02',mcap=4.71*B,rev=1.55*B,ebitda=305.43*M,op=211.41*M,ni=65.80*M,netdebt=1.68*B,ev=6.40*B,ev_ebitda=20.39,pe=71.64,
             note_add='TTM net income fell to SAR 65.8M'),
 '4019':dict(asof='2026-12-01',mcap=3.04*B,rev=1.59*B,ebitda=286.20*M,op=221.34*M,ni=253.61*M,netdebt=717.59*M,ev=3.76*B,ev_ebitda=11.78,pe=11.99),
 '9546':dict(asof='2026-12-09',mcap=476.70*M,rev=206.15*M,ebitda=43.38*M,op=33.40*M,ni=28.55*M,netdebt=129.03*M,pe=16.70,
             note_add='EV = 9 Dec mcap + net debt'),
 '9594':dict(asof='2026-09-24',mcap=339.86*M,rev=138.96*M,ebitda=25.98*M,op=21.43*M,ni=14.68*M,netdebt=16.63*M,ev=356.50*M,ev_ebitda=11.80,pe=23.16),
 '9626':dict(asof='2026-11-25',mcap=114.08*M,rev=54.93*M,ebitda=11.22*M,op=9.89*M,ni=9.53*M,netdebt=-18.65*M,pe=11.96,
             note_add='EV = 25 Nov mcap - net cash'),
 '9620':dict(asof='2026-11-19',mcap=53.05*M,rev=22.04*M,ebitda=2.75*M,op=1.72*M,ni=1.43*M,netdebt=-9.92*M,pe=37.14,
             note_add='EV = 19 Nov mcap - net cash'),
}
NEW=[dict(mkt='TASI',ticker='4019',name='Specialized Medical Company',
          note='Hospitals, clinics and medical centres in Riyadh; added Dec 2026; TTM net income above operating income (non-operating gains)')]
src=sys.argv[1]; s=open(src).read()
m=re.search(r'(DATA\.peers\s*=\s*)(\{.*?\});(\s*\n)',s); d=json.loads(m.group(2))
have={p['ticker'] for p in d['peers']}
for n in NEW:
    if n['ticker'] not in have:
        i=max(i for i,p in enumerate(d['peers']) if p['mkt']==n['mkt'])+1; d['peers'].insert(i,dict(n))
for p in d['peers']:
    u=dict(UPD[p['ticker']]); na=u.pop('note_add',None)
    full='ev' in u
    p.update(u)
    if not full:
        p['ev']=p['mcap']+p['netdebt']; p['ev_ebitda']=round(p['ev']/p['ebitda'],2); p['computed']=True; p.pop('ev_ebitda_src',None)
    else: p['computed']=False
    p['ev_rev']=round(p['ev']/p['rev'],3)
    p['ebitda_margin']=p['ebitda']/p['rev']; p['net_margin']=p['ni']/p['rev']
    if na and na not in (p.get('note') or ''): p['note']=((p.get('note') or '')+' · '+na).strip(' ·')
med={}
for mk in ('TASI','Nomu'):
    g=[p for p in d['peers'] if p['mkt']==mk]
    med[mk]=dict(ev_rev=st.median(p['ev_rev'] for p in g),ev_ebitda=st.median(p['ev_ebitda'] for p in g),
                 ebitda_margin=st.median(p['ebitda_margin'] for p in g),n=len(g))
d['med']=med; d['asof']=ASOF
d['source']=('StockAnalysis.com (market cap, EV, net debt, TTM revenue/EBITDA/operating income/net income, P/E; '
 'per-company as-of date shown; TTM to Sep 2026 where reported, Jun 2026 for semi-annual filers). Where the statistics page price is older than the latest quote, '
 'EV = latest market cap + page net debt (marked computed). Q3 2026 results: Argaam/Maaal/Ajel. '
 'Argaam and Saudi Exchange for listings and profiles')
s=s[:m.start()]+m.group(1)+json.dumps(d,ensure_ascii=False)+';'+m.group(3)+s[m.end():]
open(src,'w').write(s)
for p in d['peers']: print(p['ticker'],p['asof'],round(p['ev_rev'],2),p['ev_ebitda'],round(p['ebitda_margin']*100,1),p['computed'])
print(json.dumps(med,indent=0))
