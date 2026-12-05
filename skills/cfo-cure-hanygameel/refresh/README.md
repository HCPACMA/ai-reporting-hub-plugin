# Fast refresh — runbook

Folder layout expected under `CFO_ROOT` (default `/home/claude/work`): the page `AlFaihaa_Modeling_Desk.html`,
`gl/` (ledger caches + builders), `anomdb/` (invoice caches, `gen.py`, `gen2.py`, `build_anom_db.py`),
`expdb/` (expense caches, `build_exp_db.py`, `flags_R.sql`), `aud/` (audit SQL + `data_aud_db.json`),
and this kit. `scripts/sql_invoice_aggregates.py` = `anomdb/gen.py`, `scripts/sql_invoice_exceptions.py` = `anomdb/gen2.py`.

0. `python3 modcheck.py <last refresh date>` -> run its SQL on branch ALL; the earliest VM_DATE month of any modified voucher is where every incremental cache (and the dmv delta) is re-pulled from.
1. `python3 refresh.py plan` (add `--weekly` once a week for the heavy line tests).
2. Batch A: for each job, send the four branch SQL files to `cure_run_query` at the same time.
3. After each result: `python3 refresh.py ingest <job> <01|02|03|04> --file <result file>` (big results) or
   `--marker "<a unique piece of the result>"` (small results, read from the session transcript).
4. `python3 refresh.py status` until nothing is missing, then `python3 refresh.py build`.
5. Read `runs/<id>/build.md` (gates + reminders), render-test, republish the same artifact URL.

Batch B (weekly) jobs run one at a time. If a call times out, wait 3 minutes and run it again for a
shorter date range — never retry immediately, the device stays blocked.

Windows: ledger jobs from 1 Jan of the open year (prior year too until 31 March); invoice jobs from the
1st of the previous month. Closed periods are never re-read.

Deep Analysis drivers and the monthly series (added 25 Sep 2026): batch A now also carries
`gl_mon` (account × cc prefix × function × month, posted + open — the source of both `DATA.m` and
`DATA.drv`), `cc_mon` (department revenue and cost) and `inv_vis` (visits and invoice revenue by
doctor/specialty). `build` rebuilds `DATA.drv` (`drv/build_drv.py`, open month = the day before the run)
and `DATA.m` (`scripts/build_monthly_buckets.py --closed=<window start>`), and fails the gate if any month
before the window moved.

Cure skin (7 Nov 2026): `build` re-applies templates/cure_skin.html (from _theme/cure) to the Desk on every run.

## Standing steps added 5 Dec 2026 (agreed with Hany)

- **Lease Audit re-check is part of every refresh.** Job `lease_chk` (sql/lease_recheck.sql + sql/lease_vlist.json) re-tests F02, F12, F15, F22, F24, F29, F33 and
  feeds `lease_roll.py` (roll-forward of J01-J12 to the last closed month-end). It must return LEGOP, LEG, CC, D09, D11, S0290, DOC **and** L1252, L4300003, L3230000, O2123, JVST;
  build.md must contain a `lease roll-forward to <month-end>` line - if it does not, the job output is incomplete (the 5 Dec run found the roll silently skipped for this reason).
- **Cash-flow delta (dmv).** The direct-method feeds (`dmv/r_alloc2 r_cash r_ins vch ncv desc`) are not part of the 32 jobs: re-pull them with `dmv/d0x/*.sql` (branch ALL, pad column) from the earliest modified month,
  build `dmv/delta/*.txt`, merge with `merge_delta_c.py` (bases `*.pre<date>.json`, CUT_YM/CUT_DT = first month pulled). If build_cfd's gate fails, compare the monthly 121%/122% ledger with the r_cash feed
  per month - the month that differs is where a back-dated or modified voucher sits; re-pull from that month.
- **Screens coverage report.** build.md ends with `## Screens coverage`, generated from `coverage.json`: which screens this run refreshed (INCLUDED) and which still need their own step (NOT INCLUDED, e.g. the Lease contract x month grid, AR statements, HR). Report it to Hany at the end of every refresh.
