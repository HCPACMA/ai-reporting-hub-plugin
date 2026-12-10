# Feature spec: Refresh Guardian agent

**Product:** CFO Modeling Desk + AI Finance Department · **Owner:** Hany Gameel · **Status:** Draft for review · **Kit:** Finance-Agents-Kit and CFO-Cure-Kit

## Problem

A "full refresh" of the Desk does not yet guarantee that every screen is current, and nobody can tell which screens are stale without asking screen by screen. In the first 10 Dec pass, 20+ screen groups were left behind: 13-week cash flow, fixed assets, AR statements, AR Audit, NPHIES, suppliers, cash and reception, HR, the Demo and others. Some builders had been lost because they lived only in a session container. On top of that, the v297 publish crashed the whole Desk while the render test reported no problem.

Hany has asked for this more than once (5 Dec and 10 Dec): every refresh must bring *all* screens to the latest entry in Cure, re-check earlier findings, and never ask him screen by screen. He also asked for a dedicated AI agent that audits that every screen and report has been refreshed.

## Goal

After every refresh, show one honest answer: which screens are current to the latest Cure entry, which are not, and why. Block a publish that would ship a broken or silently stale Desk.

## Non-goals

- Rebuilding screen builders. The Guardian detects a missing builder; rebuilding it stays a separate task.
- Judging accounting correctness. The chief accountant and the internal auditor already do that.
- Writing anything to Cure. The Guardian is read-only, like every HUB data pull.

## Users

- **Hany (Desk owner).** He needs to know whether a refresh is complete before he publishes or shares the Desk.
- **Finance manager agent.** It needs refresh status as an input to the monthly close summary ("close blockers").
- **Management readers of the Desk.** They need to know how current each number is.

## User stories

1. As Hany, after a refresh I see one coverage table: each screen, its as-of date, the latest matching entry in Cure, and a status. I don't have to ask which screens were missed.
2. As Hany, when a voucher from an earlier month was modified after the last refresh, the Guardian tells me which months must be re-pulled and confirms they were.
3. As Hany, if a screen is stale because the source data isn't posted yet (for example November insurer revenue), it shows as *waiting on posting* rather than as a failure, with the posting it is waiting for.
4. As Hany, every open audit finding (lease, AR, UJV and others) is re-checked on every refresh and shown as fixed, partly fixed, still open, or under audit (voucher status O).
5. As Hany, I cannot publish a Desk that has page errors or a missing required builder unless I explicitly accept it.
6. As the finance manager agent, I receive the coverage result in the handoff format, so stale screens appear among close blockers.

## Requirements

### P0 — must have for phase 1

| ID | Requirement | Acceptance check |
| --- | --- | --- |
| R1 | Read the ordered screen list from kit/refresh/SCREENS.md and check every entry | The coverage table has exactly as many rows as SCREENS.md entries |
| R2 | For each screen, record its as-of date and the latest relevant Cure entry, found by creation date (CM\_VOUCHER\_MASTER.CREATION\_DATE) and not by voucher date | Catches receipts created on 3–5 Dec but dated 30 Nov, the case missed on 3 Dec |
| R3 | Modification check: list vouchers modified since the last refresh and the earliest month they touch; confirm each screen re-pulled from that month | The 10 Dec case (Riyadh modifications back to Jan 2026) would be flagged and verified |
| R4 | Status per screen: Current / Waiting on posting / Stale — builder missing / Stale — not run / Failed | Every row has exactly one status and a one-line reason |
| R5 | Run `refresh.py check` (33 builders) and the render test; any page error or missing builder fails the gate | A v297-style crash or a lost builder blocks the publish |
| R6 | Re-check every open finding and give each a state: fixed / partly fixed / still open / under audit | F15, F02 and F37 would show as fixed; F36 as still open |
| R7 | Write the report to `Finance-Dept/runs/<YYYY-MM>/refresh-guardian/` and to the run log | The file exists after every refresh |

### P1 — phase 2

- R8: a "Refresh coverage" panel in the Desk under AI Finance Department, in both English and Arabic (RTL), with an Excel export (xlsx, not CSV).
- R9: the same checks for the HR Command Center and the Inventory dashboard, from their own runbooks.
- R10: the Demo build step is included, and the leak scan result is shown (no company name, real totals or staff names).

### P2 — later

- R11: a trend of refresh lag per screen over time.
- R12: notify Hany through n8n when a screen has been stale for more than N days.

## Design

- **Role.** A new 10th agent, `refresh-guardian`, independent like the internal auditor. It reports to the finance manager and has no maker duties.
- **Model policy.** Haiku for the mechanical checks (counts, dates, file presence). Sonnet to explain a stale or failed status. Escalation to a stronger model is requested through the existing `model_escalation` field, and the model used is logged on every call.
- **Inputs.** SCREENS.md, the per-screen DATA as-of keys in the packed Desk, the `refresh.py check` and render-test output, modcheck queries over the 4 branch DBs, and the findings registers (lease, AR, UJV, HR notes).
- **Output.** handoff.schema.json with `blocks_close` set when a P0 screen is stale for any reason other than *waiting on posting*. The `referrals` field names the agent or person who can fix it.
- **Gate.** The publish step runs the Guardian last. A failed gate stops the publish unless Hany records an override with a reason, and the override appears in the report.
- **Do-not-break.** Additive only: new files, plus one line in the refresh README. No existing builder or screen changes.

## Success metrics

| Metric | Today | Target |
| --- | --- | --- |
| Screens checked per full refresh | Not measured | 100% of SCREENS.md |
| Screens stale without a stated reason after a refresh | 20+ (10 Dec, first pass) | 0 |
| Publishes with page errors | 1 (v297) | 0 |
| Required builders missing at refresh time | Several lost (cf13, cash, rec, arx patch) | 0 |
| Times Hany asks "was X refreshed?" | Every refresh | None |

## Rollout

1. **Phase 1 (by 31 Dec):** a script-level check (R1–R7) run at the end of `refresh.py`, with the report in the run folder.
2. **Phase 2 (Jan 2027):** the agent wrapper, the Desk panel, and HR and Inventory coverage (R8–R10).
3. **Phase 3:** trends and notifications (R11–R12).

## Open questions

- Should *waiting on posting* screens block the monthly close summary, or only appear as information?
- How many days stale should count as a breach for each screen? For example, cash daily but peers quarterly.
- Should the Guardian run on a schedule (nightly) as well as after each manual refresh?
- Should a gate override need a second person (for example the chief accountant), or is Hany's own reason enough?
