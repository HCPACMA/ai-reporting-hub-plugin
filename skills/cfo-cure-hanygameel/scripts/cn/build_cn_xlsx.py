#!/usr/bin/env python3
"""Workbook: VAT not reclaimed on credit notes without the TAX flag, by patient nationality. Usage: build_cn_xlsx.py <results dir> <Desk.html> <zatca_ids.json> <out.xlsx> <asof>
zatca_ids.json = saved cure_run_query result (branch ALL) of the note ids whose 381 ZATCA accepted."""
import sys, json, re, collections, glob
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as L
R, desk, zf, out, asof = sys.argv[1:6]; F = lambda v: float(v or 0)
def ld(f): x = json.load(open(f))['result']; return json.loads(x) if isinstance(x, str) else x
BN = {'01': 'الرياض', '02': 'بريدة 1', '03': 'بريدة 2', '04': 'رفحاء'}; BR = {v: k for k, v in BN.items()}
S = open(desk, encoding='utf8').read(); m = re.search(r'^DATA\.arstm\s*=\s*', S, re.M); nm = {c[0]: c[1] for c in json.JSONDecoder().raw_decode(S[m.end():])[0]['cust']}
m = re.search(r'^DATA\.cn\s*=\s*', S, re.M); d = json.JSONDecoder().raw_decode(S[m.end():])[0]['nm']
for c, n in d.items(): nm.setdefault(c, n)
Z = {(BR[r['_branch']], int(i)) for r in ld(zf) for i in r['ids'].split(',')}
def cat(t):
    t = t or ''
    return 'غرامات' if 'غرام' in t else 'عمولة سداد / حجم تعامل' if 'عمولة' in t or 'حجم' in t else 'مرفوضات وتصفيات' if 'مرفوض' in t or 'رفض' in t else 'خصومات أخرى' if 'خصم' in t else 'أخرى'
nat = collections.defaultdict(lambda: collections.defaultdict(float)); rows = []
for f in glob.glob(f'{R}/cnnat*_*.json'):
    b = f[-7:-5]
    for r in ld(f):
        q = nat[(b, int(F(r['id'])))]; q[r['k']] += F(r['v']); q['a15'] += F(r['a15']); q['a0'] += F(r['a0']); q['b' + r['k']] += F(r['a15'])
for b in BN:
    for h in ld(f'{R}/cnhdr_{b}.json'):
        if h['f'] != 'N': continue
        k = (b, int(F(h['id']))); q = nat[k]
        sa = round(q['K'], 2); x = round(F(h['v']) - sa, 2)              # rounding goes to the other-nationality side
        rows.append([BN[b], int(h['d'][:4]), h['d'], h['sq'], h['vo'] or 'بدون قيد', h['c'], nm.get(h['c'], h['c']), cat(h['r']), h['df'] + ' → ' + h['dt'], F(h['a']), round(q['a15'], 2), round(F(h['a']) - q['a15'], 2), sa, x, 'نعم' if k in Z else 'لا', re.sub(r'\s+', ' ', h['r'] or '').strip()])
rows.sort(key=lambda r: (r[0], r[2], r[3])); n = len(rows); A, B = 5, 4 + n
fn = 'Arial'; hd = PatternFill('solid', fgColor='14324F'); tot = PatternFill('solid', fgColor='DCE9F7'); yl = PatternFill('solid', fgColor='FFF4CC'); s = Side(style='thin', color='C9D3DC'); bd = Border(s, s, s, s); NF = '#,##0.00;(#,##0.00);-'
wb = Workbook(); W = wb.active; W.title = 'الملخص'; D = wb.create_sheet('تفاصيل الإشعارات')
def put(w, r, c, v, nf=None, b=False, fill=None, col='000000', wrap=False, al=None):
    x = w.cell(r, c, v); x.font = Font(name=fn, size=10, bold=b, color=col); x.border = bd; x.alignment = Alignment(wrap_text=wrap, vertical='center', horizontal=al)
    if nf: x.number_format = nf
    if fill: x.fill = fill
def head(w, r, hs):
    for i, h in enumerate(hs, 1): put(w, r, i, h, b=True, fill=hd, col='FFFFFF', wrap=True, al='center')
    w.row_dimensions[r].height = 34
def title(w, r, t, sz=14): c = w.cell(r, 1, t); c.font = Font(name=fn, size=sz, bold=True, color='14324F')
title(D, 1, 'الإشعارات الدائنة غير المعلَّم عليها TAX Flag — تفصيل حسب جنسية المريض'); D.cell(2, 1, f'المصدر: Cure، حتى {asof} (الملغي مستبعد). توزيع الجنسية من بنود الفواتير المرتبطة بكل إشعار.').font = Font(name=fn, size=9, italic=True, color='4B5F6A')
H = ['الفرع', 'السنة', 'التاريخ', 'رقم الإشعار', 'القيد', 'كود الشركة', 'الشركة', 'النوع', 'فترة المطالبة', 'المبلغ قبل الضريبة', 'منه خاضع 15%', 'منه بدون ضريبة (نسبة صفر)', 'ضريبة مرضى سعوديين', 'ضريبة غير سعوديين', 'إجمالي الضريبة غير المستردة', 'مقبول في زاتكا', 'البيان']
head(D, 4, H)
for i, r in enumerate(rows):
    y = A + i
    for c, v in enumerate(r[:14], 1): put(D, y, c, v, NF if c >= 10 else None)
    put(D, y, 15, f'=M{y}+N{y}', NF, b=True); put(D, y, 16, r[14], al='center'); put(D, y, 17, r[15])
t = B + 1; put(D, t, 1, 'الإجمالي', b=True, fill=tot)
for c in range(2, 18): put(D, t, c, f'=SUBTOTAL(9,{L(c)}{A}:{L(c)}{B})' if 10 <= c <= 15 else None, NF, b=True, fill=tot)
for c, w in zip(range(1, 18), [10, 8, 12, 17, 15, 11, 36, 22, 25, 16, 16, 16, 15, 15, 17, 10, 70]): D.column_dimensions[L(c)].width = w
D.freeze_panes = 'E5'; D.auto_filter.ref = f'A4:Q{B}'
rg = lambda c: f"'تفاصيل الإشعارات'!${c}${A}:${c}${B}"
title(W, 1, 'الضريبة غير المستردة على الإشعارات الدائنة بدون TAX Flag'); W.cell(2, 1, f'الأربع فروع، من 2022 حتى {asof}. كل الأرقام معادلات على ورقة التفاصيل.').font = Font(name=fn, size=9, italic=True, color='4B5F6A')
r = 4; HS = ['عدد الإشعارات', 'المبلغ قبل الضريبة', 'منه خاضع 15%', 'ضريبة مرضى سعوديين', 'ضريبة غير سعوديين', 'إجمالي الضريبة غير المستردة', 'منها مقبول في زاتكا']
def block(t0, lab, col, keys, num=False):
    global r
    title(W, r, t0, 12); r += 1; head(W, r, [lab] + HS); r += 1; a = r
    for k in keys:
        put(W, r, 1, k); q = f'{rg(col)},$A{r}'
        put(W, r, 2, f'=COUNTIFS({q})', '#,##0')
        for c, x in ((3, 'J'), (4, 'K'), (5, 'M'), (6, 'N')): put(W, r, c, f'=SUMIFS({rg(x)},{q})', NF)
        put(W, r, 7, f'=E{r}+F{r}', NF, b=True, fill=yl); put(W, r, 8, f'=SUMIFS({rg("O")},{q},{rg("P")},"نعم")', NF); r += 1
    put(W, r, 1, 'الإجمالي', b=True, fill=tot)
    for c in range(2, 9): put(W, r, c, f'=SUM({L(c)}{a}:{L(c)}{r-1})', '#,##0' if c == 2 else NF, b=True, fill=tot)
    r += 2
block('حسب السنة', 'السنة', 'B', sorted({x[1] for x in rows})); block('حسب الفرع', 'الفرع', 'A', list(BN.values()))
cs = collections.Counter(); [cs.update({x[7]: x[12] + x[13]}) for x in rows]; block('حسب نوع الإشعار', 'النوع', 'H', [k for k, _ in cs.most_common()])
cc = collections.Counter(); [cc.update({x[6]: x[12] + x[13]}) for x in rows]; block('حسب الشركة', 'الشركة', 'G', [k for k, _ in cc.most_common()])
title(W, r, 'ملاحظات', 12); r += 1
for x in ['القيد المحاسبي: الإشعار بدون TAX Flag بيحمّل الإيراد بالمبلغ + الضريبة، وحساب ضريبة المخرجات 21230071 ما بيتأثرش.', '5 إشعارات في الرياض مكتوبة مرحّلة ومن غير رقم قيد (ضريبتها 3,911.70)، فمفيش قيد محمّل بيها.', 'الجنسية من فاتورة المريض. كل البنود الخاضعة نسبتها 15% للسعودي وغير السعودي.', 'الغرامات محتاجة رأي ضريبي قبل الاسترداد لأنها ممكن ما تعتبرش تخفيض لقيمة الخدمة، وكذلك العمولة لو كانت مقابل خدمة.', '«مقبول في زاتكا»: صدر له إشعار دائن إلكتروني 381 وتم قبوله. «لا»: قبل ربط الفرع أو لم يصدر له.']:
    c = W.cell(r, 1, '• ' + x); c.font = Font(name=fn, size=10); r += 1
for c, w in zip('ABCDEFGH', [44, 12, 18, 18, 18, 18, 20, 18]): W.column_dimensions[c].width = w
for w in (W, D): w.sheet_view.rightToLeft = True; w.sheet_view.showGridLines = False; w.page_setup.orientation = 'landscape'; w.page_setup.fitToWidth = 1; w.page_setup.fitToHeight = 0; w.sheet_properties.pageSetUpPr.fitToPage = True
wb.save(out); print(n, round(sum(x[12] for x in rows), 2), round(sum(x[13] for x in rows), 2), cs)
