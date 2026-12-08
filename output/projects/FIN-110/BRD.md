# BRD: Bank reconciliation automation (FIN-110)

| | |
|---|---|
| Requested by | Senior Manager, Accounting (Accounting) |
| Sponsor | Controller |
| Submitted | 2026-10-30 |
| Type / governance track | Automation / change |
| Size | S (~160 team hours, ~4 weeks) |
| Priority score | 68.9 (rank 4) |

## 1. Business problem

We reconcile 40 bank accounts in spreadsheets every month. Auto-match bank feed lines to NetSuite and only work the exceptions.

**What it costs today**

- ~150 hours of manual work per month across Accounting, Treasury
- Cost of that work plus stated hard savings: ~$135,000/yr. This is the upper bound of the benefit; the realistic target is set in Define.

## 2. Desired outcome and success metrics

- Manual effort: from ~150 h/month today to a target set in Define (baseline confirmed first)
- Straight-through rate and exception rate by reason, tracked monthly
- Zero control deficiencies on the process at the next audit

## 3. Scope

**In scope**

- Systems: NetSuite, Bank feeds
- Data flow: Bank feeds to NetSuite (daily statement lines)
- Teams: Accounting, Treasury

**Out of scope (confirm in Define)**

- Process changes in teams not listed above
- Changes to systems not listed above

## 4. Stakeholders and roles

- **Sponsor:** Controller
- **Business lead:** Senior Manager, Accounting
- Program manager
- Business systems analyst
- Integration engineer
- Automation / analytics developer
- SOX compliance reviewer
- UAT testers from Accounting, Treasury

## 5. High-level requirements

1. Clean transactions handled with no manual touch
2. Exceptions routed to the right queue with a plain-language reason
3. Thresholds and rules configurable without code changes
4. Every automated decision logged for audit
5. Monthly metrics: straight-through rate, exceptions by reason, false positives
6. Bank feeds to NetSuite: daily statement lines
7. Controls documented in the SOX narrative and tested before go-live

## 6. Impact estimate

| Factor | Score (1-5) | Why |
|---|---|---|
| Financial value | 3 | $135,000/yr: 150 h/month x 12 x $75 |
| Strategic alignment | 5 | Supports: Faster, audit-ready close; Scale Finance without linear headcount growth |
| Risk reduction | 3 | SOX-relevant |
| Time criticality | 1 | no hard deadline |
| Reach | 3 | 2 teams, ~10 users |

Cost of delay **3.1** x confidence (high) / size (S) = priority **68.9**.

## 7. Dependencies, risks and assumptions

- No dependencies on other projects
- Confidence in the estimates: high. Numbers come from the requester and are confirmed in Define.

## 8. Open questions for Define

- What tolerance or threshold is acceptable to auto-process?
- Who reviews each exception type?
- What does success look like after 90 days?

## 9. Sign-off to exit Define

| Role | Name | Decision | Date |
|---|---|---|---|
| Business lead | | | |
| Technical lead | | | |

## Architecture (first draft)

```mermaid
flowchart LR
  users(["Accounting, Treasury"])
  Netsuite["NetSuite"]
  BankFeeds["Bank feeds"]
  engine{{"Rules + AI engine"}}
  review(["Reviewer queue"])
  audit[("Audit log")]
  users --> Netsuite
  BankFeeds -- "daily statement lines" --> engine
  engine --> Netsuite
  engine -. "exceptions with reasons" .-> review
  Netsuite -.-> audit
```
