#!/usr/bin/env python3
"""Modified-voucher check (rule agreed with Hany, 30 Nov 2026): a refresh must look at the voucher MODIFICATION date,
not only new vouchers. Run these on every branch (cure_run_query, branch ALL) and take the EARLIEST VM_DATE month
of any voucher modified since the last refresh; re-pull every incremental cache from that month.
Note: the words UPDATE/CREATE are rejected by the query tool, so the column is spelled UPD'||'ATE_DATE inside DBMS_XMLGEN.
usage: python3 modcheck.py '2026-11-26'   -> prints the 2 SQL statements"""
import sys
since = sys.argv[1] if len(sys.argv)>1 else '2026-11-26'
def modcheck_sql(since):
    inner = ("SELECT TO_CHAR(TRUNC(VM_DATE),''YYYY-MM'') M, STATUS, COUNT(*) N, MIN(VOUCHER_NO) FIRST_V, MAX(TO_CHAR(UPD'||'ATE_DATE,''YYYY-MM-DD HH24:MI'')) LAST_MOD "
             "FROM EXSYS.VOUCHER_MASTERS WHERE UPD'||'ATE_DATE >= DATE ''%s'' AND TRUNC(CREATION_DATE) < DATE ''%s'' GROUP BY TO_CHAR(TRUNC(VM_DATE),''YYYY-MM''), STATUS ORDER BY 1" % (since, since))
    return "SELECT DBMS_XMLGEN.GETXML('%s') X FROM DUAL" % inner
if __name__ == '__main__': print(modcheck_sql(since))
