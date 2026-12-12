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
   THEN the Attachment review table (published file ar-attach-review.js, the 'Entered / Modified / Attachment / Findings' list) — it is NOT in the Desk html:
   stage arx_results.json + arx_multiline.json + arx_reversals.json, pull CM_VOUCHER_MASTER BR_-26/% (v, status, NET_AMOUNT, creation) ->
   scripts/arx/build_at.py <current ar-attach-review.js> <arx_results.json> <cure_br.json> <asof> <out.js> <arx_multiline.json> <arx_reversals.json>
   (gate: warn [] and no cancelled voucher in rows), publish with files {"ar-attach-review.js": out.js}, copy it beside the Desk in Financial\.
   (12 Dec 2026: it was built once on 30 Nov and still showed BR2-26/00046, cancelled in Cure.) The other ar-*.js files are settlement-letter reviews: rebuild only when a new letter arrives.
6. Lease: findings re-check (refresh build) + scripts/lease_add_finding.py for new findings; lease folder files newer than asof.
7. NPHIES: Gmail 'NPHIES Fees Invoice' PDFs -> scripts/nphinv/add_pdfs.py; booking check S0471; Rafha notices
   (HS_NPHIES_PAYMENT_RECONCLATION since range end) -> scripts/nph/roll_nph.py (new notices -> full build_nph.py).
8. Supplier dues: 2122001 monthly pull -> scripts/sup/roll_sup.py.
9. Tax vouchers / UJV: tax masters created/updated since asof -> scripts/ujv/roll_ujv.py (flag keys must exist in the screen).
10. Monthly-revenue screens (arhis, docm, dept, cc, dref, costinv/cost/pkg, fc, nphi activity): refresh once the month's insurer revenue
    is posted (42* credit >= 25% of previous month); otherwise report "waiting for <month> revenue".
11. Cash & Bank Audit + Receptionist day review: sql/cash_pull.sql + sql/rec_pull.sql -> scripts/cash/build_cash.py <from_day> <asof> and build_rec.py <from_day> (re-pull from 2 days before the last day: vouchers/closings arrive late).
11b. HR Command Center: separate artifact, refreshed from the HR chat (hr-cure skill).
13. DEMO (every full refresh): copy scripts/demo to /home/claude/work/demo, `python3 run.py` (aborts if any DATA blob has no rules_<blob>.py -> write one: money x6.25, counts/ids kept, people -> A.person), leak scan (real names/amounts), pack_for_publish -> render_test -> publish to the Demo artifact https://claude.ai/artifact/2FBBQNi4KUYfnJn87EUbMW and save as Demo\\Demo_Modeling_Desk.html + Financial\\Demo\\Demo_Modeling_Desk.html (standalone: AI Finance tab inlined from demo/fin/).
12. Publish, copy Desk to Financial folder, kit tgz to CFO-Cure-Kit\cache and unpack over CFO-Cure-Kit, project doc of the run.

- peers (Competitive Analysis): scripts/peers/update_peers.py — quarterly after Tadawul results (StockAnalysis TTM); computed=true where EBITDA/net debt not refreshed.
