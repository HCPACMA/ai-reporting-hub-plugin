#!/usr/bin/env python3
"""Rebuild ar-attach-review.js (AR Audit > Attachment review table: Entered / Modified / Attachment / Findings) from the PC pipeline.
Usage: python3 build_at.py <old ar-attach-review.js> <arx_results.json> <cure_br_vouchers.json> <asof> <out.js> <arx_multiline.json> <arx_reversals.json>
 - arx_results.json: PC _arx_review\\arx_results.json after delta+merge+scan+ocr+match (cancelled vouchers are not in it).
 - cure_br_vouchers.json: [{v, st, a(total voucher amount), cr}] from CM_VOUCHER_MASTER (BR_-26/%), used for shared transfers.
Rows = vouchers with level != سليم. ev: pay (same branch+account+claim month, from results), shared (voucher total != 1240007 part),
rev/gm/cn carried from the previous file for vouchers that still exist. evs: [month, claim, paid, refunds, net, net/claim].
grp (customer group) carried per account; GM gaps (GlobeMed 28-Oct statement) carried. Renderer code is kept unchanged.
Added 12 Dec 2026: the file was built once (10/30 Nov) and was not part of the refresh -> it kept a voucher cancelled in Cure (BR2-26/00046)."""
import sys, json, collections
oldf, resf, curf, asof, outf = sys.argv[1:6]
S = open(oldf, encoding='utf8').read(); K = 'window.AT_DATA='; i = S.index(K) + len(K)
A, e = json.JSONDecoder().raw_decode(S[i:]); tail = S[i + e:]
R = json.load(open(resf, encoding='utf8'))
C = {x['v']: x for x in json.load(open(curf, encoding='utf8'))}
ML = json.load(open(sys.argv[6], encoding='utf8')); REV = json.load(open(sys.argv[7], encoding='utf8'))
grp = {r['acct']: r['grp'] for r in A['rows'] if r.get('grp')}
grp.update({'100003': 'شركة المتوسط والخليج للتأمين - ميدغلف', '100183': 'شركة ولاء للتأمين التعاوني', '100186': 'العنايه الشامله السعوديه',
            '100027': 'شركة مجموعة الخليج للتأمين', '100028': 'إتحاد الخليج للتأمين', '100151': 'العنايه الشامله السعوديه', '100189': 'جلوب ميد السعوديه', '100006': 'شركة بوبا العربية للتأمين التعاوني'})   # 19 Dec 2026, CUSTOMERS.CUSTOMER_GROUP_NO -> CUSTOMER_GROUPS   # Cure CUSTOMER_GROUPS.DESCRIPTION_S (group 21 / 7)
oldev = {r['v']: [x for x in r['ev'] if x[1] in ('gm', 'cn')] for r in A['rows']}
import re
# paid allocation exactly as match.py: posted+open, first narration month, multi-month vouchers split by their own lines; period settlements excluded
alloc = collections.defaultdict(list)          # (br, acct, 'YYYY-MM') -> [(voucher row, amount)]
for x in R:
    nm = x['narr_month']
    if not re.fullmatch(r'\d{4}-\d{2}', nm or ''): continue
    if x['v'] in ML:
        for a_, ym_, am_ in ML[x['v']]:
            if a_ == x['acct'] and ym_[:4] != 'None' and not ym_.endswith('00'): alloc[(x['br'], a_, ym_[:4] + '-' + ym_[4:])].append((x, am_))
    else: alloc[(x['br'], x['acct'], nm)].append((x, x['amt']))
revs = collections.defaultdict(list)
for r_ in REV: revs[(r_['br'], r_['acct'], r_['ym'][:4] + '-' + r_['ym'][4:])].append(r_)
rows = []; warn = []
for x in R:
    if x['level'] == 'سليم': continue
    months = sorted({k[2] for k, L in alloc.items() if k[0] == x['br'] and k[1] == x['acct'] and any(y['v'] == x['v'] for y, _ in L)}) or [x['narr_month']]
    def summ(m):
        paid = round(sum(am for _, am in alloc.get((x['br'], x['acct'], m), [])), 2); rf = round(sum(r_['amt'] for r_ in revs.get((x['br'], x['acct'], m), [])), 2)
        return paid, rf, round(paid - rf, 2)
    evm = months[0]
    if isinstance(x['claim'], (int, float)) and x['claim'] and x.get('ratio') is not None and len(months) > 1:
        evm = min(months, key=lambda m: abs(summ(m)[2] / x['claim'] - x['ratio']))
    ev = []
    for m in months:
        for y, am in sorted(alloc.get((x['br'], x['acct'], m), []), key=lambda t: (t[0]['date'], t[0]['v'])):
            ev.append([m, 'pay', y['v'], y['date'], am, y['status'], y['desc'], 'حساب ' + y['acct'] + (' · جزء الشهر من قيد متعدد الأشهر' if y['v'] in ML else ''), 1 if y['v'] == x['v'] else 0])
        for r_ in revs.get((x['br'], x['acct'], m), []):
            ev.append([m, 'rev', r_['v'], r_['date'], -r_['amt'], r_['status'], 'رد مبلغ تم تحويله بالخطأ (يخصم من سداد الشهر)', '', 0])
    c = C.get(x['v'])
    if c and abs(float(c['a']) - x['amt']) > 0.01:
        ev.append(['', 'shared', x['v'], x['date'], float(c['a']), '', 'حوالة مشتركة: إجمالي التحويل المصرفي، والجزء المقيد على هذا الحساب %s' % format(x['amt'], ',.2f'), '', 0])
    ev += oldev.get(x['v'], [])
    evs = []
    if isinstance(x['claim'], (int, float)) and x['claim']:
        paid, rf, net = summ(evm); ratio = round(net / x['claim'], 3)
        if x.get('ratio') is not None and abs(ratio - x['ratio']) > 0.002: warn.append((x['v'], evm, ratio, x['ratio']))
        evs.append([evm, x['claim'], paid, rf, net, x['ratio'] if x.get('ratio') is not None else ratio])
    if x['acct'] not in grp: warn.append((x['v'], 'no grp', x['acct']))
    rows.append({k: x[k] for k in ('br', 'v', 'date', 'status', 'payer', 'amt', 'entry_user', 'created', 'updated', 'updated_by', 'att_amount',
                 'att_payer', 'narr_month', 'att_month', 'claim', 'ratio', 'level', 'issues', 'notes', 'acct')} | {'grp': grp.get(x['acct'], '-'), 'ev': ev, 'evs': evs})
types = collections.Counter()
for r in rows:
    for t in [s.strip() for s in ((r['issues'] or '') + ' | ' + (r['notes'] or '')).split(' | ') if s.strip()]:
        types[t.split(':')[0].split('(')[0].strip()] += 1
oldlab = [t for t, _ in A['types']]
lab = lambda k: next((o for o in oldlab if o.startswith(k)), k)
lv = collections.Counter(x['level'] for x in R)
D = {'asof': asof, 'n': len(R), 'amt': round(sum(x['amt'] for x in R), 2), 'clean': lv['سليم'], 'note': lv['ملاحظة'], 'review': lv['راجع يدويًا'],
     'files': sum(x['nfiles'] for x in R), 'types': [[lab(k), n] for k, n in types.most_common()], 'rows': rows,
     'openv': sum(1 for x in R if x['status'] == 'O'), 'noatt': sum(1 for x in R if x['nfiles'] == 0), 'gm': A['gm']}
# optional 8th arg = Desk html: the GlobeMed block follows the CURRENT rebates (DATA.arx.rebates) instead of the 28 Oct / 5 Nov snapshot,
# and the 5 Nov follow-up table is dropped (Hany 21 Dec 2026: nothing on the AR Audit page may stay stale)
if len(sys.argv) > 8:
    import re as _re
    H = open(sys.argv[8], encoding='utf8').read(); _m = _re.search(r'DATA\.arx\s*=\s*', H); X, _ = json.JSONDecoder().raw_decode(H[_m.end():])
    BRA = {'RUH': 'الرياض', 'BUR1': 'بريدة 1', 'BUR2': 'بريدة 2', 'RAF': 'رفحاء'}
    g = dict(D['gm']); g['fu'] = []
    g['gaps'] = [[BRA.get(r['br'], r['br']), r['ins'], r['m'][5:7] + '/' + r['m'][:4], r['amt'], 0.0, 0.0, 'غير مسجل — ' + (r.get('rep') or '')] for r in X['rebates']['rows']]
    g['asof'] = X['rebates'].get('asOf'); D['gm'] = g
head = S[:S.index(K)].replace('added 10 Nov 2026', 'added 10 Nov 2026; rebuilt %s by build_at.py' % asof) if 'rebuilt' not in S[:200] else S[:S.index(K)]
open(outf, 'w', encoding='utf8').write(head + K + json.dumps(D, ensure_ascii=False) + tail)
gone = [r['v'] for r in A['rows'] if r['v'] not in {x['v'] for x in rows}]
print('AT', {k: D[k] for k in ('asof', 'n', 'amt', 'clean', 'note', 'review', 'files', 'openv', 'noatt')}, 'rows', len(rows), '| dropped', gone, '| warn', warn)
