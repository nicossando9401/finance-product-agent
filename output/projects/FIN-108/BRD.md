# BRD: Global payroll to NetSuite integration (new entities) (FIN-108)

| | |
|---|---|
| Requested by | Manager, Payroll Accounting (Accounting) |
| Sponsor | Controller |
| Submitted | 2026-10-14 |
| Type / governance track | Integration / change |
| Size | M (~400 team hours, ~8 weeks) |
| Priority score | 66.0 (rank 5) |

## 1. Business problem

Payroll journals for our international entities are built by hand from provider reports, about 90 hours a month, and they break whenever department names differ. With five new countries coming, automate the payroll journal into NetSuite.

**What it costs today**

- ~90 hours of manual work per month across Accounting, People, Finance Systems
- Cost of that work plus stated hard savings: ~$81,000/yr. This is the upper bound of the benefit; the realistic target is set in Define.
- Control gap: Manual journal entries from provider reports

## 2. Desired outcome and success metrics

- Manual effort: from ~90 h/month today to a target set in Define (baseline confirmed first)
- Zero control deficiencies on the process at the next audit
- Control gap closed: manual journal entries from provider reports

## 3. Scope

**In scope**

- Systems: Global payroll provider, NetSuite
- Data flow: Global payroll provider to NetSuite (payroll journals by entity and department)
- Teams: Accounting, People, Finance Systems

**Out of scope (confirm in Define)**

- Process changes in teams not listed above
- Changes to systems not listed above

## 4. Stakeholders and roles

- **Sponsor:** Controller
- **Business lead:** Manager, Payroll Accounting
- Program manager
- Business systems analyst
- Integration engineer
- SOX compliance reviewer
- UAT testers from Accounting, People, Finance Systems

## 5. High-level requirements

1. Automated, scheduled data flow with no manual re-keying
2. Field mapping signed off by the business and system owners
3. Failed records alert the owner and can be re-processed
4. Daily reconciliation report between source and target
5. Global payroll provider to NetSuite: payroll journals by entity and department
6. Controls documented in the SOX narrative and tested before go-live

## 6. Impact estimate

| Factor | Score (1-5) | Why |
|---|---|---|
| Financial value | 3 | $81,000/yr: 90 h/month x 12 x $75 |
| Strategic alignment | 5 | Supports: Support international expansion; Faster, audit-ready close; Scale Finance without linear headcount growth |
| Risk reduction | 4 | SOX-relevant; control gap: Manual journal entries from provider reports |
| Time criticality | 1 | no hard deadline |
| Reach | 3 | 3 teams, ~15 users |

Cost of delay **3.3** x confidence (high) / size (M) = priority **66.0**.

## 7. Dependencies, risks and assumptions

- Depends on: FIN-103
- Confidence in the estimates: high. Numbers come from the requester and are confirmed in Define.

## 8. Open questions for Define

- What is the system of record for each field?
- How often must data sync (real time, daily)?
- Who is alerted when a record fails?

## 9. Sign-off to exit Define

| Role | Name | Decision | Date |
|---|---|---|---|
| Business lead | | | |
| Technical lead | | | |

## Architecture (first draft)

```mermaid
flowchart LR
  users(["Accounting, People, Finance Systems"])
  GlobalPayrollProvider["Global payroll provider"]
  Netsuite["NetSuite"]
  audit[("Audit log")]
  users --> GlobalPayrollProvider
  GlobalPayrollProvider -- "payroll journals by entity and department" --> Netsuite
  GlobalPayrollProvider -.-> audit
```
