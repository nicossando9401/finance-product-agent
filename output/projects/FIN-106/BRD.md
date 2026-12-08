# BRD: AI expense audit and policy checks (FIN-106)

| | |
|---|---|
| Requested by | Manager, Internal Audit (Internal Audit) |
| Sponsor | Controller |
| Submitted | 2026-11-10 |
| Type / governance track | Automation / change |
| Size | S (~160 team hours, ~4 weeks) |
| Priority score | 64.2 (rank 6) |

## 1. Business problem

We spot-check about 5% of expense reports by hand and find duplicates, split purchases and personal spend late. Check every expense line against policy and only send risky ones to reviewers.

**What it costs today**

- ~140 hours of manual work per month across Accounting, Internal Audit
- Cost of that work plus stated hard savings: ~$156,000/yr. This is the upper bound of the benefit; the realistic target is set in Define.
- Control gap: Only 5% of expense reports are reviewed

## 2. Desired outcome and success metrics

- Manual effort: from ~140 h/month today to a target set in Define (baseline confirmed first)
- Straight-through rate and exception rate by reason, tracked monthly
- Zero control deficiencies on the process at the next audit
- Control gap closed: only 5% of expense reports are reviewed

## 3. Scope

**In scope**

- Systems: Brex, NetSuite
- Data flow: Brex to NetSuite (flagged expenses and audit results)
- Teams: Accounting, Internal Audit

**Out of scope (confirm in Define)**

- Process changes in teams not listed above
- Changes to systems not listed above

## 4. Stakeholders and roles

- **Sponsor:** Controller
- **Business lead:** Manager, Internal Audit
- Program manager
- Business systems analyst
- Integration engineer
- Automation / analytics developer
- SOX compliance reviewer
- UAT testers from Accounting, Internal Audit

## 5. High-level requirements

1. Clean transactions handled with no manual touch
2. Exceptions routed to the right queue with a plain-language reason
3. Thresholds and rules configurable without code changes
4. Every automated decision logged for audit
5. Monthly metrics: straight-through rate, exceptions by reason, false positives
6. Brex to NetSuite: flagged expenses and audit results
7. Controls documented in the SOX narrative and tested before go-live

## 6. Impact estimate

| Factor | Score (1-5) | Why |
|---|---|---|
| Financial value | 4 | $156,000/yr: 140 h/month x 12 x $75 + $30,000 hard savings |
| Strategic alignment | 3 | Supports: Spend visibility and control; AI-first finance operations |
| Risk reduction | 5 | SOX-relevant; open audit finding; control gap: Only 5% of expense reports are reviewed |
| Time criticality | 1 | no hard deadline |
| Reach | 3 | 2 teams, ~900 users |

Cost of delay **3.4** x confidence (medium) / size (S) = priority **64.2**.

## 7. Dependencies, risks and assumptions

- Depends on: FIN-102
- Confidence in the estimates: medium. Numbers come from the requester and are confirmed in Define.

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
  users(["Accounting, Internal Audit"])
  Brex["Brex"]
  Netsuite["NetSuite"]
  engine{{"Rules + AI engine"}}
  review(["Reviewer queue"])
  audit[("Audit log")]
  users --> Brex
  Brex -- "flagged expenses and audit results" --> engine
  engine --> Netsuite
  engine -. "exceptions with reasons" .-> review
  Brex -.-> audit
```
