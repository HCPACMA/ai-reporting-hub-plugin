# -*- coding: utf-8 -*-
import json,re,glob,os,sys,collections,datetime,calendar
B=os.path.dirname(os.path.abspath(__file__))
cure=json.load(open(B+'/arx_cure.json',encoding='utf8'))
cn=json.load(open(B+'/arx_cn.json',encoding='utf8'))
GMR=json.load(open(B+'/gm_rebate_status.json',encoding='utf8'))
try: VIS=json.load(open(B+'/arx_visual_checks.json',encoding='utf8'))   # voucher -> 'YYYY-MM' PRD month verified visually on the attachment
except Exception: VIS={}
AR={ord(a):b for a,b in zip('٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹','01234567890123456789')}
def norm(s):
    s=s.translate(AR)
    s=re.sub('[ً-ٟـ‎‏‪-‮]','',s)
    s=s.replace('أ','ا').replace('إ','ا').replace('آ','ا').replace('ى','ي').replace('ة','ه')
    s=s.lower()
    for a,b in (('ديمسبر','ديسمبر'),('ديسمير','ديسمبر'),('ديسبمر','ديسمبر'),('اكتوير','اكتوبر'),('نوفمير','نوفمبر'),('نوفبمر','نوفمبر'),('سبتمير','سبتمبر'),('ابرايل','ابريل'),('فيراير','فبراير'),('يوينو','يونيو'),('يولبو','يوليو')): s=s.replace(a,b)
    return s
MON_AR={'يناير':1,'فبراير':2,'مارس':3,'ابريل':4,'مايو':5,'يونيو':6,'يوليو':7,'اغسطس':8,'سبتمبر':9,'اكتوبر':10,'نوفمبر':11,'ديسمبر':12}
MON_EN={'jan':1,'feb':2,'mar':3,'apr':4,'may':5,'jun':6,'jul':7,'aug':8,'sep':9,'oct':10,'nov':11,'dec':12}
def narr_months(d):
    d=norm(d); out=[]
    for m in re.finditer('('+'|'.join(MON_AR)+r')\D{0,8}?(20\d\d)',d):
        out.append((int(m.group(2)),MON_AR[m.group(1)]))
    return out
def att_months(t):
    t=norm(t); strong=set(); weak=set()
    for m in re.finditer('('+'|'.join(MON_AR)+r')\D{0,6}?(20\d\d)',t): strong.add((int(m.group(2)),MON_AR[m.group(1)]))
    for m in re.finditer(r'\b(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*[\s\-,\']{0,3}(20\d\d|\d\d)\b',t):
        y=int(m.group(2)); y=y+2000 if y<100 else y; strong.add((y,MON_EN[m.group(1)]))
    for m in re.finditer(r'(?<![\d/\-.])(0?[1-9]|1[0-2])\s*[/\-]\s*(20\d\d)\b',t): strong.add((int(m.group(2)),int(m.group(1))))   # mm/yyyy only - NOT the tail of a full date dd/mm/yyyy (transfer / settlement dates are not billing months)
    for m in re.finditer(r'\b(\d{1,2})\s*[/\-.]\s*(0?[1-9]|1[0-2])\s*[/\-.]\s*(20\d\d)\b',t):
        dd,mm,yy=int(m.group(1)),int(m.group(2)),int(m.group(3))
        if dd==1 or dd==calendar.monthrange(yy,mm)[1]: weak.add((yy,mm))
    for m in re.finditer(r'\b(20\d\d)\s*[/\-.]\s*(0?[1-9]|1[0-2])\s*[/\-.]\s*(\d{1,2})\b',t):
        yy,mm,dd=int(m.group(1)),int(m.group(2)),int(m.group(3))
        if dd==1 or dd==calendar.monthrange(yy,mm)[1]: weak.add((yy,mm))
    return strong,weak
NUM=re.compile(r'(?<![\d.,])\d{1,3}(?:,\d{3})+(?:\.\d{1,2})?|(?<![\d.,])\d+(?:\.\d{1,2})?')
def nums(t):
    t=t.translate(AR); out=set()
    for m in NUM.finditer(t):
        try: out.add(round(float(m.group(0).replace(',','')),2))
        except: pass
    return out
EXP={'100001':['tawuniya','شركه التعاونيه','التعاونيه للتامين','cooperative insurance'],'100003':['medgulf','med gulf','ميدجلف','ميد جلف','mediterranean','ميدغلف','ميد غلف','المتوسط والخليج'],'100183':['walaa','ولاء'],'100004':['saico','سايكو'],
'100005':['malath','ملاذ'],'100006':['bupa','بوبا'],'100007':['aramco','ارامكو','الزيت','bupa','بوبا'],'100013':['arabian shield','الدرع'],'100184':['arabian shield','الدرع'],
'100014':['arabia insurance','arabia coop','التامين العربيه','العربيه التعاونيه'],'100016':['amana','امانه'],'100017':['salama','سلامه'],'100019':['walaa','ولاء'],
'100023':['mutakamila','allianz','اليانز','متكامله','nextcare','نكست'],'100026':['rajhi company','rajhi takaful','takaful rajhi','takaful al rajhi','rajhi insurance','تكافل الراجحي','الراجحي للتامين','الراجحي للتاميين'],'100027':['axa','gulf insurance group','مجموعه الخليج','gig'],
'100028':['gulf union','اتحاد الخليج'],'100130':['gulf general','الخليجيه'],'100132':['acig','united','المتحده','اسيج'],'100140':['inaya','عنايه السعوديه'],'100151':['saqr','sagr','falcon','الصقر'],
'100160':['mutakamila','allianz','اليانز','متكامله'],'100165':['cigna','سيجنا'],'100166':['jazira','azirat','jazeera','الجزيره'],'100186':['jazira','azirat','jazeera','الجزيره'],'100177':['orient','اورينت'],'100189':['ittihad','union','الاتحاد']}
TPA={'globemed':'جلوب ميد|globemed|glob med|جلوبميد','inaya':'العنايه الشامله|inaya|alinaya|total care|third party admin','nextcare':'nextcare|next care|نكست كير'}
GROUP={   # 12-12 Hany: 100183 = Walaa direct (customer group 21), NOT GlobeMed; GlobeMed-Walaa is 100019
'100014':'globemed','100016':'globemed','100017':'globemed','100019':'globemed','100140':'globemed','100160':'globemed','100177':'globemed','100189':'globemed',
'100013':'inaya','100184':'inaya','100130':'inaya','100132':'inaya','100151':'inaya','100165':'inaya','100166':'nextcare','100186':'inaya','100023':'nextcare'}
NAME={'100001':'التعاونية','100003':'ميدجلف','100004':'سايكو','100005':'ملاذ كير','100006':'بوبا','100007':'بوبا - أرامكو','100013':'العناية الشاملة - الدرع العربي','100184':'الدرع العربي','100014':'جلوب ميد - العربية','100016':'جلوب ميد - أمانة','100017':'جلوب ميد - سلامة','100019':'جلوب ميد - ولاء','100183':'ولاء للتأمين التعاوني (مباشر)','100023':'نكست كير - متكاملة','100026':'تكافل الراجحي','100027':'مجموعة الخليج (أكسا)','100028':'اتحاد الخليج','100130':'العناية - الخليجية العامة','100132':'العناية - المجموعة المتحدة','100140':'جلوب ميد - عناية السعودية','100151':'العناية - الصقر','100160':'جلوب ميد - متكاملة','100165':'العناية - سيجنا','100166':'نكست كير - الجزيرة تكافل','100186':'العناية - الجزيرة تكافل','100177':'جلوب ميد - أورينت','100189':'جلوب ميد - الاتحاد'}

import itertools
PRD=re.compile(r'(20\d\d)\s*/\s*(0[1-9]|1[0-2])\D{0,14}?(\d{1,3}(?:,\d{3})*\.\d\d)')
def prd_rows(t):
    t=t.translate(AR); rows=[]
    for m in PRD.finditer(t):
        try: rows.append(((int(m.group(1)),int(m.group(2))),round(float(m.group(3).replace(',','')),2)))
        except: pass
    return rows
def prd_subset(rows,target,maxk=5):
    """rows of the remittance advice (PRD month, amount) that add up to this voucher's amount (a shared remittance)"""
    rows=list({(p,a) for p,a in rows}) if len(rows)<=40 else rows[:40]
    for k in range(1,maxk+1):
        for c in itertools.combinations(rows,k):
            if abs(sum(a for _,a in c)-target)<0.006: return c
    return None

CHQ=re.compile(r'(?<!\d)([0-3]\d[01]\d2[56])(?!\d)\D{0,8}?(\d{1,3}(?:,\d{3})*\.\d\d)')
def chq_groups(t):
    """GlobeMed Provider Reconciliation Report: column 'Chq #' = date (ddmmyy) of the company's transfer; rows with the same Chq # arrived in ONE transfer."""
    g=collections.defaultdict(set)
    for m in CHQ.finditer(t.translate(AR)):
        d=m.group(1)
        try: dt=datetime.date(2000+int(d[4:]),int(d[2:4]),int(d[:2]))
        except Exception: continue
        g[dt].add(round(float(m.group(2).replace(',','')),2))
    return g
def chq_match(g,targets,maxk=7):
    for dt,am in g.items():
        am=sorted(am)[:14]
        for tg in targets:
            for k in range(1,min(maxk,len(am))+1):
                for c in itertools.combinations(am,k):
                    if abs(sum(c)-tg)<0.006: return dt,len(c),tg
    return None

_OCP={('6','8'),('8','6'),('3','8'),('8','3'),('5','6'),('6','5'),('5','8'),('8','5'),('0','8'),('8','0'),('1','7'),('7','1'),('0','6'),('6','0'),('9','8'),('8','9')}
def _oc(a,b):
    """PRD month (y,m) from OCR vs narration month: same year and the 2-digit month differs by ONE digit that OCR commonly confuses (6/8, 3/8, 5/6 ...)"""
    if a[0]!=b[0]: return False
    x,y='%02d'%a[1],'%02d'%b[1]
    d=[(i,j) for i,j in zip(x,y) if i!=j]
    return len(d)==1 and d[0] in _OCP
# accounts of one insurer that are billed under two sub-accounts (TPA + direct): payments for the family can be posted on either, so the over-payment test uses both
FAM={}   # none: 100013 and 100184 (Arabian Shield) are separate customer groups, each is tested on its own claims (user 12-11)
def load_text():
    T=collections.defaultdict(list)
    for f in glob.glob(B+'/text/*.json'):
        try: d=json.load(open(f,encoding='utf8'))
        except: continue
        T[d['voucher']].append(d)
    return T

# ---- FRESHNESS GATE: a review on stale data is wrong. Refuse to run unless Cure pull, folder scan and OCR are all recent.
def _gate(max_min=90):
    import datetime,csv,hashlib
    try: st=json.load(open(B+'/refresh_stamp.json',encoding='utf-8-sig'))
    except Exception: sys.exit('STOP: no refresh_stamp.json. Run refresh first: (1) Cure pull (2) scan_files.ps1 (3) ocr.py')
    now=datetime.datetime.utcnow(); bad=[]
    for k,lab in (('cure_at','Cure vouchers pull'),('files_at','attachment folder scan (scan_files.ps1)'),('ocr_at','OCR of new/changed files (ocr.py)')):
        t=st.get(k)
        if not t: bad.append(lab+' never done'); continue
        age=(now-datetime.datetime.fromisoformat(t)).total_seconds()/60
        if age>max_min: bad.append('%s is %d min old'%(lab,age))
    if st.get('unreachable'): bad.append('folders unreachable: '+st['unreachable'])
    # every scanned file must be in the OCR cache with the same size+mtime
    cache={}
    for f in glob.glob(B+'/text/*.json'):
        try: d=json.load(open(f,encoding='utf8')); cache[d['path']]=(d['len'],d['mtime'])
        except Exception: pass
    miss=0
    try:
        for r in csv.DictReader(open(B+'/files_index.csv',encoding='utf-8-sig')):
            c=cache.get(r['path'])
            if not c or str(c[0])!=str(r['len']) or c[1]!=r['mtime']: miss+=1
    except Exception: bad.append('files_index.csv missing')
    if miss: bad.append('%d scanned files not OCRed yet'%miss)
    if bad and '--force' not in sys.argv: sys.exit('STOP - refresh before reviewing: '+'; '.join(bad))
def main(incr=False):
    _gate()
    T=load_text(); V=cure['vouchers']; C=cure['claims']
    global VT; VT=json.load(open(B+'/arx_vtotal.json',encoding='utf8'))
    global ML; ML=json.load(open(B+'/arx_multiline.json',encoding='utf8'))
    base=json.load(open(B+'/arx_baseline.json',encoding='utf8')) if incr and os.path.exists(B+'/arx_baseline.json') else {}
    prev={r['v']:r for r in json.load(open(B+'/arx_results.json',encoding='utf8'))} if incr and os.path.exists(B+'/arx_results.json') else {}
    paid=collections.defaultdict(float)
    for v in V:
        if v['status'] not in ('P','O'): continue   # posted + open (non-cancelled) count as paid, each once (11-11 rule after NextCare duplicates); was: only POSTED vouchers count as paid (open vouchers are not in the ledger/statement; 10-11 rule after BR1-26/00221)
        nm=narr_months(v['desc'])
        if nm and not re.search('تصفي|الفتر',norm(v['desc'])):
            if v['v'] in ML:   # multi-month voucher: allocate each line to ITS OWN month (not all to the first)
                for a_,ym_,am_ in ML[v['v']]:
                    if a_==v['acct'] and ym_[:4]!='None' and not ym_.endswith('00'): paid[(v['br'],a_,(int(ym_[:4]),int(ym_[4:])))]+=am_
            else:
                paid[(v['br'],v['acct'],nm[0])]+=v['amt']
    # reversals of mistaken transfers (debit CM vouchers "رد مبلغ تم تحويل بالخطأ") reduce what the month was really paid — any non-cancelled status
    REV=json.load(open(B+'/arx_reversals.json',encoding='utf8')) if os.path.exists(B+'/arx_reversals.json') else []
    revmap=collections.defaultdict(list)
    for r_ in REV:
        paid[(r_['br'],r_['acct'],(int(r_['ym'][:4]),int(r_['ym'][4:])))]-=r_['amt']
        revmap[(r_['br'],r_['acct'],r_['ym'])].append(r_)
    res=[]; basenew={}
    V=[x for x in V if x['status']!='C']   # cancelled vouchers are NOT part of the review (user rule)
    for v in V:
        key=v['v']; files=T.get(key,[])
        sig=sorted([f['len'],f['mtime']] for f in files)
        b=base.get(key)
        cur_sig=dict(created=v['created'],updated=v['updated'],amt=v['amt'],status=v['status'],files=sig)
        if incr and b and all(b.get(k)==cur_sig[k] for k in ('created','updated','amt','status','files')) and key in prev:
            res.append(prev[key]); basenew[key]=b; continue
        d=norm(v['desc']); acct=v['acct']; br=v['br']; flags=[]; hard=[]
        text=' '.join(p['text']+' '+p.get('text2','') for f in files for p in f['pages']); tn=norm(text)
        nfiles=len(files); nl=sum(len(p['text']) for f in files for p in f['pages'])
        amt=v['amt']; aa=abs(amt)
        amt_res='لا يوجد مرفق'; prd_hit=set(); chq_dt=None
        if nfiles:
            if nl<30: amt_res='مرفق غير مقروء'
            else:
                S=nums(text)
                if any(abs(x-aa)<0.006 for x in S): amt_res='مطابق'
                elif key in VT and any(abs(x-VT[key])<0.006 for x in S): amt_res='مطابق (إجمالي حوالة مشتركة %s)'%'{:,.2f}'.format(VT[key])
                elif any(abs(x*0.75-aa)<0.01 for x in S): amt_res='75% من إجمالي بالمرفق'
                else: amt_res='غير موجود بالمرفق'
                if amt_res=='غير موجود بالمرفق' and aa>0:   # transfer made of several advice rows sharing one Chq # (transfer date)
                    cm=chq_match(chq_groups(text),[aa]+([VT[key]] if key in VT else []))
                    if cm:
                        amt_res='مطابق (حوالة موحدة Chq# %s: %d صف)'%(cm[0].strftime('%d%m%y'),cm[1]); chq_dt=cm[0]
                if amt_res=='غير موجود بالمرفق' and key in ML:   # multi-month voucher: the advice may list each month's amount separately
                    ls=[am for a_,ym_,am in ML[key] if a_==acct]
                    if ls and all(any(abs(x-abs(am))<0.006 for x in S) for am in ls): amt_res='مطابق (كل شهر على حدة)'
                if aa>0 and (key in VT or amt_res=='غير موجود بالمرفق'):   # shared remittance: find the advice rows (PRD month, amount) that make up THIS voucher's share
                    sub=prd_subset(prd_rows(text),aa)
                    if sub:
                        prd_hit=set(p for p,_ in sub)
                        if amt_res=='غير موجود بالمرفق': amt_res='مطابق (مجموع صفوف الحوالة %d صف)'%len(sub)
        pay_res='-'
        if nfiles and nl>=30:
            ex=[t for t in EXP.get(acct,[]) if norm(t) in tn]
            if ex: pay_res='مطابق'
            else:
                g=GROUP.get(acct)
                if g and re.search(norm(TPA[g]),tn): pay_res='مطابق (عبر الـ TPA)'
                else:
                    other=[a for a,toks in EXP.items() if a!=acct and set(toks)!=set(EXP.get(acct,[])) and any(len(norm(t))>4 and norm(t) in tn for t in toks)]
                    pay_res=('شركة مختلفة: '+','.join(NAME[o] for o in other[:2])) if other else 'غير ظاهر بالمرفق'
        faiha=('الفيحاء' in tn) or ('faiha' in tn)
        narr_ok=any(norm(t) in d for t in EXP.get(acct,[])) or any(re.search(norm(TPA[g]),d) for g in [GROUP.get(acct)] if g)
        nm=narr_months(v['desc']); period=bool(re.search('تصفي|الفتر',d)); ym_s='-'
        mon_res='لا يوجد شهر بالبيان'
        if nm:
            ym_s=('%d-%02d'%nm[0]) if not period else ('%d-%02d → %d-%02d'%(nm[0]+nm[-1]))
            if nfiles and nl>=30:
                st,wk=att_months(text); allm=st|wk
                if set(nm)&allm: mon_res='مطابق'
                else:
                    bank=bool(re.search('حواله|sarie|iban|swift|transfer|incoming',tn))
                    stm=[x for x in st if 2023<=x[0]<=2026]
                    mon_res='غير مذكور بالمرفق' if (bank or not stm) else 'شهر مختلف بالمرفق: '+','.join('%d-%02d'%x for x in sorted(stm)[:3])
            else: mon_res='لا يوجد مرفق'
            if prd_hit and not period:
                if set(nm)&prd_hit: mon_res='مطابق'
                elif key in VIS and VIS[key] in ['%d-%02d'%n_ for n_ in nm]: mon_res='مطابق'   # PRD month confirmed by eye (OCR misread) - no flag
                elif prd_hit and all(any(_oc(p_,n_) for n_ in nm) for p_ in prd_hit): mon_res='مطابق'; flags.append('شهر PRD بالمرفق (%s) قد يكون خطأ قراءة OCR (6/8) — شهر البيان %s'%(','.join('%d-%02d'%x for x in sorted(prd_hit)),ym_s))
                else: mon_res='شهر مختلف بالمرفق: '+','.join('%d-%02d'%x for x in sorted(prd_hit))+' (فترة الحوالة PRD)'
        claim='-'; ratio=None; ymx=None
        isvat=('ضريبه' in d) and ('تصفي' not in d)
        if amt<0: claim='عكس سداد'
        elif isvat: claim='سداد ضريبة فقط'
        elif nm:
            cl=C.get(br,{}).get(acct,{})
            if period:
                a,b2=nm[0],nm[-1]; net=0
                for yy in range(a[0],b2[0]+1):
                    for mm in range(1,13):
                        if (yy,mm)<a or (yy,mm)>b2: continue
                        net+=cl.get('%d%02d'%(yy,mm),[0,0])[0]
                claim=round(net,2); ratio=round(aa/net,3) if net>0 else None
            else:
                fam=FAM.get(acct,(acct,)); net=sum(C.get(br,{}).get(a__,{}).get('%d%02d'%nm[0],[0,0])[0] for a__ in fam)
                tot=sum(paid.get((br,a__,nm[0]),0) for a__ in fam)
                if len(fam)>1 and cl.get('%d%02d'%nm[0],[0,0])[0]<tot: flags.append('السداد قيد على الحساب %s بينما المطالبة موزعة على حسابي الشركة %s — النسبة محسوبة على الحسابين معاً (المطالبة %s)'%(acct,'/'.join(fam),'{:,.2f}'.format(net)))
                claim=round(net,2); ratio=round(tot/net,3) if net>0 else None
                if key in ML:   # check every month this voucher pays; keep the worst
                    worst=None
                    for a_,ym_,am_ in ML[key]:
                        if a_!=acct or ym_.endswith('00'): continue
                        y_,m_=int(ym_[:4]),int(ym_[4:]); fam_=FAM.get(acct,(acct,)); n_=sum(C.get(br,{}).get(a__,{}).get(ym_,[0,0])[0] for a__ in fam_); t_=sum(paid.get((br,a__,(y_,m_)),0) for a__ in fam_)
                        if n_>0:
                            r_=t_/n_
                            if worst is None or r_>worst[0]: worst=(r_,n_,ym_)
                        elif am_>0 and (y_*12+m_)>=(2025*12+1): flags.append('لا توجد مطالبة لشهر %s على الحساب'%ym_)
                    if worst: ratio=round(worst[0],3); claim=round(worst[1],2); ymx=worst[2]
        if chq_dt:
            dd=(datetime.date.fromisoformat(v['date'])-chq_dt).days
            if not (0<=dd<=7): flags.append('تاريخ التحويل Chq# بالمرفق (%s) يبعد %d يوم عن تاريخ القيد'%(chq_dt.strftime('%d-%m-%Y'),dd))
        if key in VT and abs(VT[key]-aa)>0.005 and not prd_hit: flags.append('الحوالة مشتركة: إجمالي %s، الجزء المقيد على هذا الحساب %s (الباقي على فرع/حساب آخر) — راجع المرفقات'%('{:,.2f}'.format(VT[key]),'{:,.2f}'.format(aa)))
        for ym_r in {ym_ for (b_,a_,ym_) in revmap if b_==br and a_==acct}:
            if any(ym_r==('%d%02d'%n_) for n_ in (nm or [])):
                for r_ in revmap[(br,acct,ym_r)]:
                    flags.append('تم رد حوالة بالخطأ لنفس الشهر: %s بمبلغ %s (%s%s) — نسبة السداد محسوبة بعد الرد'%(r_['v'],'{:,.2f}'.format(r_['amt']),r_['date'],'' if r_['status']=='P' else '، القيد غير مرحل'))
        if v['status']!='P': flags.append('القيد غير مرحل (%s)'%v['status'])
        if amt_res=='لا يوجد مرفق': hard.append('لا يوجد مرفق')
        if amt_res=='مرفق غير مقروء': hard.append('المرفق غير مقروء - مراجعة يدوية')
        if amt_res=='غير موجود بالمرفق': hard.append('المبلغ غير موجود بالمرفق')
        if pay_res.startswith('شركة مختلفة'): hard.append('الشركة بالمرفق: '+pay_res[12:])
        if nfiles and nl>=30 and pay_res=='غير ظاهر بالمرفق': flags.append('اسم الشركة غير ظاهر بالمرفق')
        if not narr_ok: hard.append('اسم الشركة بالبيان لا يطابق الحساب المقيد')
        if mon_res.startswith('شهر مختلف'): hard.append(mon_res)
        if ratio is not None and ratio>1.001 and not period: hard.append('إجمالي السداد للشهر%s يتجاوز المطالبة (%.1f%%)'%((' '+ymx[:4]+'-'+ymx[4:]) if (key in ML and ymx) else '',ratio*100))
        if ratio is not None and period and ratio>1.001: hard.append('تصفية أكبر من مطالبات الفترة (%.1f%%)'%(ratio*100))
        if nm and claim==0 and not isvat and amt>0 and not period: hard.append('لا توجد مطالبة لهذا الشهر على الحساب')
        if nm and not period and (nm[0][0]*12+nm[0][1])<(2025*12+1): flags.append('شهر مطالبة قديم (%s)'%ym_s)
        vd=v['date'][:7]
        if nm and not period and (nm[0][0]*12+nm[0][1])>(int(vd[:4])*12+int(vd[5:7])): flags.append('شهر المطالبة بعد تاريخ القيد')
        if GROUP.get(acct)=='globemed' and amt>0 and nm and not period and not isvat:
            ymk='%02d/%d'%(nm[0][1],nm[0][0]); rs=GMR.get('%s|%s|%s'%(br,acct,ymk))
            if rs:
                if rs[0]=='غير مسجل': flags.append('خصم حجم العمل بالبيان (%s) بلا إشعار دائن'%('{:,.2f}'.format(-rs[1])))
                elif rs[0].startswith('مسجل غير مرحل'): flags.append('إشعار حجم العمل مسجل لكنه غير مرحل (Open)')
        if key in ('BR2-26/00182','BR2-26/00184'): flags.append('NEXtCARE: مفتوح بينما BP2-26/00001 مرحل')
        if key in ('BR3-26/00169','BR3-26/00171'): flags.append('NEXtCARE: مرحل بينما BP3-26/00001 مفتوح')
        lvl='راجع يدويًا' if hard else ('ملاحظة' if flags else 'سليم')
        r=dict(br=br,v=key,date=v['date'],status=v['status'],acct=acct,payer=NAME.get(acct,acct),amt=amt,entry_user=v['entry_user'],created=v['created'],updated=v['updated'],updated_by=v['updated_by'],
               nfiles=nfiles,files=';'.join(os.path.basename(f['path']) for f in files),att_amount=amt_res,att_payer=pay_res,att_month=mon_res,narr_month=ym_s,faiha=('نعم' if faiha else ('لا' if nfiles else '-')),
               claim=claim,ratio=ratio,level=lvl,issues=' | '.join(hard),notes=' | '.join(flags),desc=v['desc'])
        res.append(r); basenew[key]=dict(cur_sig,reviewed_at=datetime.datetime.now().strftime('%Y-%m-%d %H:%M'))
    json.dump(res,open(B+'/arx_results.json','w',encoding='utf8'),ensure_ascii=False)
    json.dump(basenew,open(B+'/arx_baseline.json','w',encoding='utf8'),ensure_ascii=False)
    print(len(res),collections.Counter(r['level'] for r in res))
    print(collections.Counter(r['att_amount'] for r in res))
    print(collections.Counter(r['att_payer'].split(':')[0] for r in res))
    print(collections.Counter(r['att_month'].split(':')[0] for r in res))
if __name__=='__main__': main('--incremental' in sys.argv)
