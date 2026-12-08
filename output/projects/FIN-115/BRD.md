# BRD: Intercompany billing automation (FIN-115)

| | |
|---|---|
| Requested by | Senior Manager, Accounting (Accounting) |
| Sponsor | Chief Accounting Officer |
| Submitted | 2026-10-25 |
| Type / governance track | Automation / change |
| Size | XS (~60 team hours, ~2 weeks) |
| Priority score | 55.2 (rank 9) |

## 1. Business problem

Intercompany charges between entities are calculated in spreadsheets and booked by hand. As we add entities, this grows every month.

**What it costs today**

- ~60 hours of manual work per month across Accounting, Tax
- Cost of that work plus stated hard savings: ~$54,000/yr. This is the upper bound of the benefit; the realistic target is set in Define.
- Control gap: Manual intercompany calculations

## 2. Desired outcome and success metrics

- Manual effort: from ~60 h/month today to a target set in Define (baseline confirmed first)
- Straight-through rate and exception rate by reason, tracked monthly
- Zero control deficiencies on the process at the next audit
- Control gap closed: manual intercompany calculations

## 3. Scope

**In scope**

- Systems: NetSuite
- Teams: Accounting, Tax

**Out of scope (confirm in Define)**

- Process changes in teams not listed above
- Changes to systems not listed above

## 4. Stakeholders and roles

- **Sponsor:** Chief Accounting Officer
- **Business lead:** Senior Manager, Accounting
- Program manager
- Business systems analyst
- Automation / analytics developer
- SOX compliance reviewer
- UAT testers from Accounting, Tax

## 5. High-level requirements

1. Clean transactions handled with no manual touch
2. Exceptions routed to the right queue with a plain-language reason
3. Thresholds and rules configurable without code changes
4. Every automated decision logged for audit
5. Monthly metrics: straight-through rate, exceptions by reason, false positives
6. Controls documented in the SOX narrative and tested before go-live

## 6. Impact estimate

| Factor | Score (1-5) | Why |
|---|---|---|
| Financial value | 2 | $54,000/yr: 60 h/month x 12 x $75 |
| Strategic alignment | 3 | Supports: Faster, audit-ready close; Support international expansion |
| Risk reduction | 4 | SOX-relevant; control gap: Manual intercompany calculations |
| Time criticality | 1 | no hard deadline |
| Reach | 3 | 2 teams, ~8 users |

Cost of delay **2.6** x confidence (medium) / size (XS) = priority **55.2**.

## 7. Dependencies, risks and assumptions

- Depends on: FIN-103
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
  users(["Accounting, Tax"])
  Netsuite["NetSuite"]
  audit[("Audit log")]
  users --> Netsuite
  Netsuite -.-> audit
```
