-- ccm_pull: clinic cost centres, monthly (branch ALL, unprefixed tables). Window = from the earliest modified month (modcheck) to 2027-01-01.
-- 9-digit cost centres (clinics) + the 13 seven-digit ones (0102301..0402901): list them in IN (...) for the second query. Rows -> drv/ccm_pull_<date>.json as {cc, ym YYYYMM, cash, cred, exp}.
SELECT COST_CENTER_NO cc, TO_CHAR(VM_DATE,'YYYYMM') ym,
 ROUND(SUM(CASE WHEN ACCOUNT_NO LIKE '41%' AND ACCOUNT_NO<>'4100027' THEN CR_AMOUNT-DR_AMOUNT ELSE 0 END),2) cash,
 ROUND(SUM(CASE WHEN ACCOUNT_NO LIKE '42%' AND ACCOUNT_NO<>'4200027' THEN CR_AMOUNT-DR_AMOUNT ELSE 0 END),2) cred,
 ROUND(SUM(CASE WHEN ACCOUNT_NO LIKE '3%' THEN DR_AMOUNT-CR_AMOUNT ELSE 0 END),2) exp
FROM GL_TRANSACTIONS_DETAILS WHERE LENGTH(COST_CENTER_NO)=9 AND STATUS<>'C' AND VM_DATE>=DATE '2026-01-01' AND VM_DATE<DATE '2027-01-01'
 AND (ACCOUNT_NO LIKE '3%' OR ACCOUNT_NO LIKE '41%' OR ACCOUNT_NO LIKE '42%') GROUP BY COST_CENTER_NO, TO_CHAR(VM_DATE,'YYYYMM') ORDER BY 1,2;
-- tip: cc keys repeat across branches for the 7-digit ones (the Desk sums them); pad with RPAD('x',400,'x') so the result is saved to a file instead of flooding the chat.
