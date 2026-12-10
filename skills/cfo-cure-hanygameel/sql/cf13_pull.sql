-- 1) cash balances (branch ALL, one row per DB/account) -> cf_cash_<date>.json rows [acct, branch(R|B1|B2|F), bal, last_date]
SELECT ACCOUNT_NO a, ROUND(SUM(DR_AMOUNT-CR_AMOUNT),2) b, TO_CHAR(MAX(VM_DATE),'YYYY-MM-DD') d FROM GL_TRANSACTIONS_DETAILS
 WHERE STATUS<>'C' AND VM_DATE<=DATE :asof AND (ACCOUNT_NO LIKE '121%' OR ACCOUNT_NO LIKE '122%') GROUP BY ACCOUNT_NO HAVING ABS(SUM(DR_AMOUNT-CR_AMOUNT))>0.005;
-- 2) weekly counter-account flows of cash vouchers (add RPAD('x',300,'x') pad to force file output) -> cf_wk_acct.json
SELECT TO_CHAR(TRUNC(g.VM_DATE,'IW'),'YYYY-MM-DD') wk, g.ACCOUNT_NO a, SUM(g.CR_AMOUNT-g.DR_AMOUNT) amt FROM GL_TRANSACTIONS_DETAILS g
 WHERE g.STATUS<>'C' AND g.VM_DATE>=DATE '2026-10-12' AND g.VM_DATE<=DATE :asof AND g.ACCOUNT_NO NOT LIKE '121%' AND g.ACCOUNT_NO NOT LIKE '122%'
   AND g.VOUCHER_NO IN (SELECT VOUCHER_NO FROM GL_TRANSACTIONS_DETAILS WHERE (ACCOUNT_NO LIKE '121%' OR ACCOUNT_NO LIKE '122%') AND STATUS<>'C' AND VM_DATE>=DATE '2026-10-12' AND VM_DATE<=DATE :asof)
 GROUP BY TRUNC(g.VM_DATE,'IW'), g.ACCOUNT_NO;
-- 3) loan: SELECT SUM(DR_AMOUNT-CR_AMOUNT), MAX(VM_DATE) FROM GL_TRANSACTIONS_DETAILS WHERE STATUS<>'C' AND ACCOUNT_NO='2113002'  (balance = -sum)
-- run: CF13_DROP_LEASE=D09 python3 build_cf13.py Desk.html cf_cash.json cf_wk_acct.json <asof> <loan_bal> <loan_last> <unalloc_open>
