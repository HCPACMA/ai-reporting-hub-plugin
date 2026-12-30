# Standard FULL refresh — every screen, no asking (Hany, 10 Dec 2026)

Run ALL steps below on every "تحديث شامل". Do not ask screen by screen. Builders live in kit/scripts (PC: CFO-Cure-Kit);
after each step keep the inputs in kit/sql and re-pack the kit (refresh.py pack). Gate before publishing:
`python3 kit/scripts/render_test.py <packed html>` -> NO PAGE ERRORS, empty [].

0. modcheck (vouchers modified since last refresh -> earliest month) ; `refresh.py plan/ingest/build` (statements, IFRS, BD, drivers,
   buckets, cash flow, VAT, zakat, expenses, norm, invoices/anomalies, audit controls, lease re-check, ccm, dxg, unalloc).
1. Fixed assets: scripts/fa/build_fa.py (sql/fa_pull.sql) after each depreciation voucher.
2. 13-week cash flow: scripts/cf13/build_cf13.py (sql/cf13_pull.sql: cash 121/122 ledger basis, weekly counter-accounts, loan 2113002).
   Lease rows: drop a row only after checking its PERIOD is the one posted.
3. AR delta: vouchers on 1240007 by CM_VOUCHER_MASTER.CREATION_DATE >= last asof (DBMS_XMLGEN, UPD'||'ATE_DATE) + cancelled
   vouchers (status C changes). Then:
   - scripts/arstm/roll_arstm.py + roll_arrstl.py (narration month; <= settlement date -> opening line)
   - cancelled credit notes -> undo their distribution (example fix_bupa_cn_cancel.py)
   - GATE scripts/arstm/tie_ar.py (ledger by sub-account, branch ALL) = 0 diff for every customer and branch row.
   - new claims / credit notes / settlements => full rebuild per claude/ar-statement-settlement-rules-nov2026.md
4. Settlement mails: Gmail after:<asof> (مخالصة OR مخالصات OR reconciliation OR settlement OR تسوية) -> scripts/arstm/merge_arrmail.py;
   settlement folders: files newer than asof in Y:\مخالصات الشركات من 2021 and R:\...\مخالصات شركات التامين بعدد التوقيع.
5. AR Audit: PC folder _arx_review: delta_<date>.py + merge -> scan_files.ps1 -> ocr.py 4 / ocr2.py -> match.py (Windows PowerShell);
   dump res_min.json, stage, scripts/arx/arx_live.py.
   THEN scripts/arx/build_at.py -> ar-attach-review.js (published file, not in the Desk html); publish with files; copy beside the Desk in Financial\. Gate: warn [] and no cancelled voucher.
6. Lease: findings re-check (refresh build) + scripts/lease_add_finding.py for new findings; lease folder files newer than asof.
7. NPHIES: Gmail 'NPHIES Fees Invoice' PDFs -> scripts/nphinv/add_pdfs.py; Sehati invoice register (accrual + payment per invoice, all branches)
   -> job nphreg (sql/nphinv_lines.sql, in full_pack.py) -> scripts/nphinv/roll_reg.py <Desk> res/nphreg_01.json <asof>; Rafha notices
   (HS_NPHIES_PAYMENT_RECONCLATION since range end) -> scripts/nph/roll_nph.py (new notices -> full build_nph.py).
8. Supplier dues: 2122001 monthly pull -> scripts/sup/roll_sup.py. THEN load the month's statements: Finance-Dept/runs/<month>/ap-supplier-accountant/statement_rec_<month>.csv -> scripts/sup/load_rec.py (due shown only for matched statements; unmatched = 'غير مطابق' + difference; no statement = no due; AME/More Care/Alborg never auto-ticked - prior approval). Never write 'No statement' without checking the Suppliers mail label / AP run. THEN pull the ledger LINES (kit/sql/supplier_ledger_lines.sql, branch ALL, {D0} = first day of the month 4 months before the due month) -> scripts/sup/load_lp.py <Desk> <lines.json> <D0> (Hany 16 Dec 2026: a payment that settles an invoice booked AFTER the cut-off - same amount, paid on/after it - does NOT reduce the due; the screen shows it as «فواتير لاحقة»). Purchase returns / credit notes are deducted in the month they are booked (default «Do not deduct» later returns); a matched supplier is NOT auto-ticked only when paying the due would turn his latest Cure balance into a debit (overpayment) - Hany 17 Dec 2026.
9. Tax vouchers / UJV: tax masters created/updated since asof -> scripts/ujv/roll_ujv.py (flag keys must exist in the screen).
10. Monthly-revenue screens: once the month's insurer revenue is posted in ALL 4 branches (42* credit >= 25% of previous month):
    `scripts/plan_monthly.py <out> <month before> <month after>` -> run_plan_win.py -> `scripts/build_monthly.py <Desk> <res> <drev res> <last YYYY-MM> <asof>`
    (docm act/exp/ph/emp/pay, dref, arhis, dxg). GATE: the month before must be reproduced ('equal N changed 0', 26 Dec 2026: 201/201 act, 185/185 dref).
    ccm/cc/dept come from `refresh.py build` (cc_mon; build_ccm.py reads cc_all.json since 26 Dec 2026 - before that it silently re-used the 10 Dec pull).
    fc (SARIMA), cost, pkg: re-run only if DATA.fc.act of the month differs from the drev totals. costinv (uninvoiced matrix): separate run. Otherwise report "waiting for <month> revenue".
11. Cash & Bank Audit + Receptionist day review: sql/cash_pull.sql + sql/rec_pull.sql -> scripts/cash/build_cash.py <from_day> <asof> and build_rec.py <from_day> (re-pull from 2 days before the last day: vouchers/closings arrive late).
11b. HR Command Center: separate artifact, refreshed from the HR chat (hr-cure skill).
13. DEMO (every full refresh): copy scripts/demo to /home/claude/work/demo, `python3 run.py` (aborts if any DATA blob has no rules_<blob>.py -> write one: money x6.25, counts/ids kept, people -> A.person), leak scan (real names/amounts), pack_for_publish -> render_test -> publish to the Demo artifact https://claude.ai/artifact/2FBBQNi4KUYfnJn87EUbMW and save as Demo\\Demo_Modeling_Desk.html + Financial\\Demo\\Demo_Modeling_Desk.html (standalone: AI Finance tab inlined from demo/fin/).
12. Publish, copy Desk to Financial folder, kit tgz to CFO-Cure-Kit\cache and unpack over CFO-Cure-Kit, project doc of the run.

## Fast path (14 Dec 2026): run every pull on the PC, not through MCP calls
`kit/scripts/run_plan_win.py` runs a plan's SQL files on Windows with the Cure MCP server's own ODBC code (C:\Cure_MCP\.venv python),
4 at a time, writing `<job>_<br>.json` = {"result": <same text cure_run_query returns>} (plan item 'fmt': json for scripts that read JSON; branch 'ALL' supported).
Steps: tar runs/<id>/plan.json + sql -> commit to CFO-Cure-Kit\runs -> PowerShell Start-Process (venv python run_plan_win.py <plan dir> <out dir>) ->
tar res -> stage -> `refresh.py ingest <job> <br> --file`. 128 calls in ~70 s. Same for the own-step pulls (cash, rec, cf13, fa, sup, AR delta/tie, ujv, unalloc, nph).
Template of the own-step pack: CFO-Cure-Kit\runs\p2_20261214 (26 SQL). dmv delta: runs\dmv20261214 (6 SQL from kit/sql/cashflow_direct_voucher_level.sql with VM_DATE >= 1 Jan of the open year) + dmv/merge_dec14.py.
AR Audit chain on the PC: _arx_review\run_full_1214.ps1 (merge_<date>.py -> scan_files.ps1 -> ocr.py 4 -> ocr2.py -> match.py).
Note: gl_annual ingest drops years after the as-of year (open JV1-27/00001 dated 1 Jan 2027 broke build_cfd on 14 Dec).

## Run notes (19 Dec 2026)
- Own-step packs (p2_*, dmv*, nph*) sit beside the runs; cur_run() ignores them. Merge the dmv delta (dmv/merge_dec<dd>.py) BEFORE `refresh.py build` (build_cfd gate).
- AR receipts: scripts/arstm/receipts_from_pull.py <ar_cm> <ar_jv> '<created after>' receipts.json [skip vouchers] -> roll_arstm + roll_arrstl -> tie_ar.
- NPHIES with new notices: runs/nph<date> (sql/nph_runner_sql) -> scripts/nph/inputs_from_runner.py -> build_nph.py -> replace DATA.nph.
- Unpack the kit on the PC with `cp -rf kit/. ./` (tar cannot overwrite without delete permission).
- AR Audit «What the documents show» (Hany 20 Dec 2026): the card starts with the live open findings of ALL 2026 receipts (DATA.arx.live, rebuilt every refresh); the page-by-page read-out below is the Sep 2026 deep review. Resolved items are removed (NEXtCARE double payment: DATA.arx.dups = []). GlobeMed rebates (DATA.arx.rebates) are re-checked against every new GlobeMed settlement (Jul–Sep 2026: 10 missing credit notes 62,507.90).
- AR Audit statuses (Hany 21 Dec 2026): scripts/arx/make_delta.py writes UPD for every status change (O->P, ->C) of vouchers already in arx_cure, so posted receipts never stay 'still Open'; run make_delta from a FRESH ar_br/ar_cm pull on the day of the refresh. build_at.py takes the Desk html as 8th arg (GlobeMed block = current DATA.arx.rebates). Deep-review rows (DATA.arx.rows): statuses refreshed from ar_br/BP/JV pulls; 'late' (registered after the bank date) is never a finding; a finding whose evidence was later attached (e.g. BP3-26/00001 outgoing advice) is closed. match.py: no hard-coded NEXtCARE notes; refund note only while the refund voucher is unposted.

## AR statement — period settlements & closures (21 Dec 2026)
- New monthly claim JVs («مريض خارجى آجل ... @ period»): FIRST scripts/arstm/add_claims.py <Desk> <p2_ar_jv> '<created after>' <asof> (new customer -> add it to arstm.cust + arrstl rows first; 23 Dec 2026).
- Before receipts_from_pull run scripts/arstm/split_period.py <ar_cm> <ar_jv> '<created after>' period.json skip.txt [prev receipts.json].
  It catches «سداد تصفية/ضريبة ... عن الفترة من X الى Y» (spread pro-rata on remaining of those months, branch of the DB) and
  «اقفال مرفوضات» JVs (spread on all open lines of the customer across branches; arrstl on the DB branch, column rej).
- receipts_from_pull ... $(cat skip.txt) -> roll_arstm -> roll_arrstl -> scripts/arstm/apply_period.py <Desk> period.json <asof> -> tie_ar.py (0 diff).
- Do not move a customer's settlement date D for a period payment; only a signed settlement moves D.
- AR Audit — Bupa early-payment rule (21 Dec 2026): after deep rows are refreshed run scripts/arx/bupa_early_pay.py <Desk>.
  Bupa (100006 / 100007) expected = claim × (1−4%) × 75% (= 72%); immaterial difference (≤1% and ≤1,000 SAR) → note, not a finding. Bupa only.
- Doctor revenue from invoices (sub-tab docrev, 21 Dec 2026): plan = one item per branch x month of kit/sql/doc_rev_daily.sql ({D0},{D1}, from 2025-01-01),
  run with run_plan_win.py (≈2 min), then scripts/drev/build_drev.py <Desk> <results dir> <asof>. Template kit/templates/drev.js; demo rule scripts/demo/rules_drev.py.
  On a refresh re-run only the last 2 months and rebuild (the builder reads every dr_*.json in the folder — keep the older months' files).
- VAT Audit sub-tabs (21 Dec 2026 — were frozen at Sep/Oct): every refresh, AFTER the vat_ret/vat_tb merge of refresh.py:
  python3 kit/scripts/vat/plan_vat.py <plan dir> <asof>  -> run_plan_win.py (36 items, ~2 min) -> python3 kit/scripts/vat/build_vat_screens.py <Desk> <results> <asof>.
  It rebuilds DATA.vatr.inv/.dif/.cm (summary invoices by supply month), .zat (ZATCA status), .dup (double reporting, credit-note coverage, attention feed)
  and composes the return sales boxes 1-5 of every month from Sep 2026 with the issued insurer summaries (validated on Sep 2026 to the cent).
  Months in the screens come from the data (patch_vat_ui.py, already applied). SQL in kit/sql/vat/.

- Insurance price review (section ar-price, 24 Dec 2026), every refresh: python3 kit/scripts/arprice/plan_arprice.py <plan dir> <previous month YYYY-MM> <asof> -> run_plan_win.py (~1 min) ->
  copy the results over the kept folder (older apl_YYMM_BB.json files stay; first build = 2026-01) -> python3 kit/scripts/arprice/build_arprice.py <Desk> <results> <asof>.
  Contract price = RC_TARIFF_DETAILS.PRICE - PRICE_DISCOUNT of the contract's tariff. Missing customer code -> refresh kit/cache/customers.json. UI only: scripts/arprice/patch_ui.py. full_pack.py already includes the plan (jobs apl_*, apt, apk, apn).

- VAT Audit > Opened Transactions + hint on the return (26 Dec 2026), every refresh after build_vat_screens.py: job zopen (sql/vat/zopen.sql, already in plan_vat.py) ->
  python3 kit/scripts/vat/build_vat_open.py <Desk> <results> <asof>. The VAT form (GL_VAT_AMT_BY_PERIOD_ITEMS_MV) reads STATUS='P' only, so every open tax document is missing from the return. Report the filing-month count to Hany.

## Run notes (26 Dec 2026)
- AR: add_claims.py also reads claim transfers between customer codes («... @ 30-11-2026 / تحويل المطالبات بين ...») and opens a zero settlement row for the first claim of a known customer in a branch. split_period.py takes credit notes «VAT_CREDIT_NOTE_FROM d الي d» as column rej over their months and drops note+reversal pairs.
- AR Audit: after a new month is billed run scripts/arx/claims_from_arstm.py and load claims_add_<date>.json in merge_<date>.py BEFORE match.py (else 'claim month' has no base).
- VAT reconciliation: rent invoiced with VAT = credits LESS cancelled invoices (Nov 2026: 932,065.22 cancelled and re-issued).
- Transfer details from the claims department are in Y:\SUMMARY DETAILS\<date> on this PC.
- VAT Double Reporting: after build_vat_screens.py run scripts/vat/build_vat_dup.py <Desk> <vat results> (jobs zuncNN, zcnl; gate = coverage table). Double reported = detailed 388 accepted, in a summary, WITHOUT a credit note; settlement notes (381, source CN) are never double reporting. patch_vat_dup.py was applied once to the UI.
- VAT Differences (Hany 27 Dec 2026): after build_vat_screens.py run scripts/vat/build_vat_dif.py <Desk> <vat results> (jobs zsys, zrft). The summary is compared with the detailed invoices of the SAME month («System» on the Customer Monthly Tax Invoice screen); returns made in another month are timing, shown apart. The Reconciliation tab keeps the return-date basis (ledger). patch_vat_dif.py was applied once.
- Unallocated transfers (Hany 28 Dec 2026): after apply_unalloc.py run scripts/unalloc/payer.py <Desk>. The payer is the name AFTER the bank code (SARJHI / SABSFR / RJHISARI), not the bank: «THE COMPANY FOR COOPERATIVE IN» = Tawuniya 100001. Gate must print [].
- AR statement «Check» box (27 Dec 2026): tie_ar.py now also writes DATA.arstm.chk (ledger balance today per customer). Run it LAST in the AR steps, before the demo; it must print 0 off and update the box.
- Doctor Monthly adjustments (Hany 29 Dec 2026), every refresh after build_monthly.py: review kit/config/docadj.json, then scripts/docadj/build_docadj.py <Desk> kit/config/docadj.json. Only the doctor report uses it; DATA.docm / DATA.ccm stay as posted.
  Check before the monthly report goes to the doctors: expense on a centre without revenue while the doctor earns elsewhere (move), doctor who changed cost centre (merge), commission booked in the next month (shift). Merge: re-pull the exact patients of a change month; from the 2nd month the new centre's figures are added as they are (add its pay / emp lines for each month).

## Revenue Trail · رحلة الإيراد (aud-rev, DATA.revt + rev/<br>-<yymm>.js) — added 30 Dec 2026
1. `python3 kit/scripts/revt/plan_revt.py <out> <year> <asof>` → run on the PC with run_plan_win.py (≈1.5 min for the whole year, 184 calls; each query is under the 20,000-row cap: watch `rcl` ≈17.7k per branch-year, split by half-year if it reaches the cap).
2. `python3 kit/scripts/revt/build_revt.py <Desk> <results> <asof> rev` — asserts printed: records, "max diff" per revenue JV must stay ≤ 0.05, unlinked N = invoices never posted.
3. `python3 kit/scripts/revt/patch_revt.py <Desk>` only when templates/revt.{js,css} changed.
4. Publish index.html TOGETHER with every file of rev/ (served as rev/01-2601.js …). Demo: rules_revt.py writes demo/rev (last posted month only); publish those 4 files with the demo and remove older demo rev files.
5. Local copies: Financial\rev\ next to AlFaihaa_Modeling_Desk.html, Financial\Demo\rev\ and Demo\rev\.
