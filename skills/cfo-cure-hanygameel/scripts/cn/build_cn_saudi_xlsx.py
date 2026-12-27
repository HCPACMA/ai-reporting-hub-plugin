#!/usr/bin/env python3
"""Workbook: VAT to reclaim on SAUDI patients in credit notes without the TAX flag. Usage: build_cn_saudi_xlsx.py <results dir> <Desk.html> <zatca_ids.json> <out.xlsx> <asof>
Rule (Hany 27 Dec 2026; ZATCA healthcare guideline 5.2.2 / 5.2.3): price or discount difference = reclaim for any nationality; medical rejection = tax stays due and moves to the patient, but for a citizen the State bears it, so it is reclaimed."""
import sys, json, re, collections
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as L
R, desk, zf, out, asof = sys.argv[1:6]; F = lambda v: float(v or 0)
def ld(f): x = json.load(open(f))['result']; return json.loads(x) if isinstance(x, str) else x
BN = {'01': 'الرياض', '02': 'بريدة 1', '03': 'بريدة 2', '04': 'رفحاء'}; BR = {v: k for k, v in BN.items()}
S = open(desk, encoding='utf8').read(); m = re.search(r'^DATA\.arstm\s*=\s*', S, re.M); nm = {c[0]: c[1] for c in json.JSONDecoder().raw_decode(S[m.end():])[0]['cust']}
m = re.search(r'^DATA\.cn\s*=\s*', S, re.M); [nm.setdefault(c, n) for c, n in json.JSONDecoder().raw_decode(S[m.end():])[0]['nm'].items()]
Z = {(BR[r['_branch']], int(i)) for r in ld(zf) for i in r['ids'].split(',')}
def cat(t):
    t = t or ''
    return 'غرامات' if 'غرام' in t else 'عمولة سداد / حجم تعامل' if 'عمولة' in t or 'حجم' in t else 'مرفوضات وتصفيات' if 'مرفوض' in t or 'رفض' in t else 'خصومات أخرى' if 'خصم' in t else 'أخرى'
rows = []; tot = 0
for b in BN:
    H = {int(F(h['id'])): h for h in ld(f'{R}/cnhdr_{b}.json')}
    for q in ld(f'{R}/cnsa_{b}.json'):
        h = H[int(F(q['id']))]; assert h['f'] == 'N'; tot += F(q['vs']) + F(q['vg'])
        if abs(F(q['vg'])) > .004 or F(q['vq']): print('goods / unknown service', b, h['sq'], q['vg'], q['vq'])
        a, v = round(F(q['asv']), 2), round(F(q['vs']), 2)
        rows.append([BN[b], int(h['d'][:4]), h['d'], h['sq'], h['vo'] or 'بدون قيد', h['c'], nm.get(h['c'], h['c']), cat(h['r']), h['df'] + ' → ' + h['dt'], int(F(q['ni'])), int(F(q['np'])), a, v, F(h['v']), 'نعم' if (b, int(F(q['id']))) in Z else 'لا', 'بالتساوي على المطالبة' if F(q['mx']) - F(q['mn']) <= .0002 + F(q['mx']) * .005 else 'بنسب مختلفة', re.sub(r'\s+', ' ', h['r'] or '').strip()])
rows.sort(key=lambda r: (r[0], r[2], r[3])); n = len(rows); A, B = 5, 4 + n
fn = 'Arial'; hd = PatternFill('solid', fgColor='14324F'); tf = PatternFill('solid', fgColor='DCE9F7'); yl = PatternFill('solid', fgColor='FFF4CC'); s = Side(style='thin', color='C9D3DC'); bd = Border(s, s, s, s); NF = '#,##0.00;(#,##0.00);-'
wb = Workbook(); W = wb.active; W.title = 'الملخص'; D = wb.create_sheet('الإشعارات')
def put(w, r, c, v, nf=None, b=False, fill=None, col='000000', wrap=False, al=None):
    x = w.cell(r, c, v); x.font = Font(name=fn, size=10, bold=b, color=col); x.border = bd; x.alignment = Alignment(wrap_text=wrap, vertical='center', horizontal=al)
    if nf: x.number_format = nf
    if fill: x.fill = fill
def head(w, r, hs): [put(w, r, i, h, b=True, fill=hd, col='FFFFFF', wrap=True, al='center') for i, h in enumerate(hs, 1)]; w.row_dimensions[r].height = 34
def txt(w, r, t, sz=14, b=True, c='14324F'): x = w.cell(r, 1, t); x.font = Font(name=fn, size=sz, bold=b, color=c)
txt(D, 1, 'ضريبة المرضى السعوديين في الإشعارات الدائنة بدون TAX Flag'); txt(D, 2, f'المصدر: Cure، حتى {asof}، من غير الملغي. الخدمات الخاضعة 15% فقط؛ مفيش أدوية ضمنها.', 9, False, '4B5F6A')
head(D, 4, ['الفرع', 'السنة', 'التاريخ', 'رقم الإشعار', 'القيد', 'كود الشركة', 'الشركة', 'النوع', 'فترة المطالبة', 'فواتير سعوديين', 'مرضى سعوديين', 'قيمة الخدمات قبل الضريبة', 'الضريبة المطلوب استردادها', 'ضريبة الإشعار كله', 'مقبول في زاتكا', 'توزيع الإشعار', 'البيان'])
for i, r in enumerate(rows):
    for c, v in enumerate(r, 1): put(D, A + i, c, v, NF if c in (12, 13, 14) else '#,##0' if c in (10, 11) else None, b=c == 13, fill=yl if c == 13 else None)
t = B + 1; put(D, t, 1, 'الإجمالي', b=True, fill=tf)
for c in range(2, 18): put(D, t, c, f'=SUBTOTAL(9,{L(c)}{A}:{L(c)}{B})' if c in (12, 13, 14) else None, NF, b=True, fill=tf)
for c, w in zip(range(1, 18), [10, 8, 12, 17, 15, 11, 36, 22, 25, 11, 11, 17, 17, 15, 10, 20, 70]): D.column_dimensions[L(c)].width = w
D.freeze_panes = 'E5'; D.auto_filter.ref = f'A4:Q{B}'; g = lambda c: f"'الإشعارات'!${c}${A}:${c}${B}"
txt(W, 1, 'الضريبة المطلوب استردادها عن المرضى السعوديين'); txt(W, 2, f'إشعارات دائنة بدون TAX Flag، الأربع فروع، من 2022 حتى {asof}. كل الأرقام معادلات على ورقة الإشعارات.', 9, False, '4B5F6A')
ty = ['مرفوضات وتصفيات', 'عمولة سداد / حجم تعامل', 'غرامات', 'خصومات أخرى', 'أخرى']; r = 4
def block(t0, lab, col, keys):
    global r
    txt(W, r, t0, 12); r += 1; head(W, r, [lab] + ty + ['إجمالي الضريبة', 'منها مقبول في زاتكا']); hr = r; r += 1; a = r
    for k in keys:
        put(W, r, 1, k)
        for c in range(2, 7): put(W, r, c, f'=SUMIFS({g("M")},{g(col)},$A{r},{g("H")},{L(c)}${hr})', NF)
        put(W, r, 7, f'=SUM(B{r}:F{r})', NF, b=True, fill=yl); put(W, r, 8, f'=SUMIFS({g("M")},{g(col)},$A{r},{g("O")},"نعم")', NF); r += 1
    put(W, r, 1, 'الإجمالي', b=True, fill=tf); [put(W, r, c, f'=SUM({L(c)}{a}:{L(c)}{r-1})', NF, b=True, fill=tf) for c in range(2, 9)]; r += 2
block('حسب السنة', 'السنة', 'B', sorted({x[1] for x in rows})); block('حسب الفرع', 'الفرع', 'A', list(BN.values()))
cc = collections.Counter(); [cc.update({x[6]: x[12]}) for x in rows]; block('حسب الشركة', 'الشركة', 'G', [k for k, _ in cc.most_common()])
txt(W, r, 'توزيع الإشعار على الفواتير', 12); r += 1; head(W, r, ['طريقة التوزيع', 'عدد الإشعارات', 'ضريبة السعوديين']); r += 1
for k in ('بالتساوي على المطالبة', 'بنسب مختلفة'): put(W, r, 1, k); put(W, r, 2, f'=COUNTIFS({g("P")},A{r})', '#,##0'); put(W, r, 3, f'=SUMIFS({g("M")},{g("P")},A{r})', NF); r += 1
r += 1; txt(W, r, 'ملاحظات', 12); r += 1
for x in ['القاعدة: فرق السعر أو الخصم يسترد لأي جنسية. الرفض الطبي ضريبته تفضل مستحقة وتنتقل للمريض، ولو مواطن تتحملها الدولة فتسترد (دليل زاتكا للرعاية الصحية، 5.2.2 و5.2.3).', 'الرقم نصيب السعوديين من كل إشعار حسب توزيع البرنامج، ومش قائمة بالفواتير المرفوضة نفسها. قبل المطالبة لازم كشف الرفض من شركة التأمين بأسماء المرضى.', 'المواطن فقط: لا يشمل مواطني الخليج ولا غير السعودي من أسرة سعودي. ومطلوب رقم الهوية الوطنية لكل مريض.', 'العمولات والغرامات مش رفض خدمة، فمحتاجة رأي المستشار الضريبي. رقمها معروض لوحده.']: txt(W, r, '• ' + x, 10, False, '000000'); r += 1
for c, w in zip('ABCDEFGH', [44, 19, 19, 15, 15, 13, 18, 18]): W.column_dimensions[c].width = w
for w in (W, D): w.sheet_view.rightToLeft = True; w.sheet_view.showGridLines = False; w.page_setup.orientation = 'landscape'; w.page_setup.fitToWidth = 1; w.page_setup.fitToHeight = 0; w.sheet_properties.pageSetUpPr.fitToPage = True
wb.save(out); print(n, round(tot, 2), round(sum(x[12] for x in rows), 2)); q = collections.defaultdict(float)
for x in rows: q[(x[7], x[15])] += x[12]
print({k: round(v, 2) for k, v in q.items()})
