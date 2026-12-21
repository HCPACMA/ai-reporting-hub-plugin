-- VAT return MV by month x customer account x line x transaction type from {D0} (to compose the sales boxes with the insurer summary invoices).
SELECT TO_CHAR(TRX_DATE,'YYYYMM') ym, NVL(ACCOUNT_NO,'-') acc, MAX(ACCOUNT_NAME) nm, LINE_NO ln, TRX_TYPE tt, ROUND(SUM(AMT),2) amt, ROUND(SUM(NVL(VAT_AMT,0)),2) vat, COUNT(*) n
FROM EXSYS.GL_VAT_AMT_BY_PERIOD_ITEMS_MV WHERE TRX_DATE>=DATE '{D0}' AND LINE_NO IS NOT NULL AND LINE_NO<=5 GROUP BY TO_CHAR(TRX_DATE,'YYYYMM'), NVL(ACCOUNT_NO,'-'), LINE_NO, TRX_TYPE
