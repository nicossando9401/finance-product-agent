# BRD: Executive spend dashboard (FIN-113)

| | |
|---|---|
| Requested by | Director, FP&A (FP&A) |
| Sponsor | VP, Finance |
| Submitted | 2026-11-18 |
| Type / governance track | Reporting / change |
| Size | S (~160 team hours, ~4 weeks) |
| Priority score | 36.7 (rank 13) |

## 1. Business problem

Execs ask FP&A for spend by vendor and department every week and we build it by hand. A self-service dashboard would free up analyst time.

**What it costs today**

- ~30 hours of manual work per month across FP&A
- Cost of that work plus stated hard savings: ~$27,000/yr. This is the upper bound of the benefit; the realistic target is set in Define.

## 2. Desired outcome and success metrics

- Manual effort: from ~30 h/month today to a target set in Define (baseline confirmed first)

## 3. Scope

**In scope**

- Systems: Looker, NetSuite
- Data flow: NetSuite to Looker (spend by vendor, department and month)
- Teams: FP&A

**Out of scope (confirm in Define)**

- Process changes in teams not listed above
- Changes to systems not listed above

## 4. Stakeholders and roles

- **Sponsor:** VP, Finance
- **Business lead:** Director, FP&A
- Program manager
- Business systems analyst
- Integration engineer
- Automation / analytics developer
- UAT testers from FP&A

## 5. High-level requirements

1. Self-service view with filters by period, department and vendor
2. Numbers tie out to the general ledger
3. Access limited to approved roles
4. NetSuite to Looker: spend by vendor, department and month

## 6. Impact estimate

| Factor | Score (1-5) | Why |
|---|---|---|
| Financial value | 2 | $27,000/yr: 30 h/month x 12 x $75 |
| Strategic alignment | 2 | Supports: Spend visibility and control |
| Risk reduction | 1 | no control or compliance driver |
| Time criticality | 1 | no hard deadline |
| Reach | 2 | 1 teams, ~20 users |

Cost of delay **1.65** x confidence (high) / size (S) = priority **36.7**.

## 7. Dependencies, risks and assumptions

- No dependencies on other projects
- Confidence in the estimates: high. Numbers come from the requester and are confirmed in Define.

## 8. Open questions for Define

- Who are the primary users and how often do they look?
- Which numbers must tie out, and to what?

## 9. Sign-off to exit Define

| Role | Name | Decision | Date |
|---|---|---|---|
| Business lead | | | |
| Technical lead | | | |

## Architecture (first draft)

```mermaid
flowchart LR
  users(["FP&A"])
  Looker["Looker"]
  Netsuite["NetSuite"]
  engine{{"Rules + AI engine"}}
  review(["Reviewer queue"])
  users --> Looker
  Netsuite -- "spend by vendor, department and month" --> engine
  engine --> Looker
  engine -. "exceptions with reasons" .-> review
```
