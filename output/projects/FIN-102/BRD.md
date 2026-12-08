# BRD: Corporate card and expense implementation (Brex) (FIN-102)

| | |
|---|---|
| Requested by | Controller (Accounting) |
| Sponsor | CFO |
| Submitted | 2026-09-18 |
| Type / governance track | Implementation / go-live |
| Size | XL (~1400 team hours, ~24 weeks) |
| Priority score | 59.2 (rank 7) |

## 1. Business problem

Our legacy expense tool contract ends July 31. Employees wait 3-4 weeks for reimbursement, receipts are chased by hand at month end, and there is no real-time view of card spend. Replace it with a corporate card and expense platform that syncs to NetSuite.

**What it costs today**

- ~160 hours of manual work per month across Accounting, Accounts Payable, FP&A, People, All employees
- Cost of that work plus stated hard savings: ~$189,000/yr. This is the upper bound of the benefit; the realistic target is set in Define.
- Control gap: Expense policy enforced manually after the fact
- Hard deadline: Jul 31, 2027 (Legacy expense tool contract ends)

## 2. Desired outcome and success metrics

- Manual effort: from ~160 h/month today to a target set in Define (baseline confirmed first)
- Adoption: share of requests going through the new system instead of email
- Cycle time from request to completion
- Zero control deficiencies on the process at the next audit
- Control gap closed: expense policy enforced manually after the fact

## 3. Scope

**In scope**

- Systems: Brex, NetSuite, Workday, Okta
- Data flow: Brex to NetSuite (card transactions, expense reports, GL coding)
- Data flow: Brex to Workday (employees, managers, departments)
- Data flow: Brex to Okta (SSO)
- Teams: Accounting, Accounts Payable, FP&A, People, All employees

**Out of scope (confirm in Define)**

- Process changes in teams not listed above
- Changes to systems not listed above

## 4. Stakeholders and roles

- **Sponsor:** CFO
- **Business lead:** Controller
- Program manager
- Business systems analyst
- Integration engineer
- Brex implementation partner or admin
- Security reviewer
- Data migration owner
- SOX compliance reviewer
- UAT testers from Accounting, Accounts Payable, FP&A, People

## 5. High-level requirements

1. Single front door for the process, replacing email and spreadsheets
2. Role-based access with segregation of duties between requesters, approvers and admins
3. Configurable approval workflows by amount, department and category
4. Every approval and change recorded with user and timestamp
5. Reporting on volume, cycle time and exceptions
6. Brex to NetSuite: card transactions, expense reports, GL coding
7. Brex to Workday: employees, managers, departments
8. Brex to Okta: SSO
9. Single sign-on and provisioning through Okta
10. Controls documented in the SOX narrative and tested before go-live

## 6. Impact estimate

| Factor | Score (1-5) | Why |
|---|---|---|
| Financial value | 4 | $189,000/yr: 160 h/month x 12 x $75 + $45,000 hard savings |
| Strategic alignment | 4 | Supports: Spend visibility and control; Scale Finance without linear headcount growth |
| Risk reduction | 4 | SOX-relevant; control gap: Expense policy enforced manually after the fact |
| Time criticality | 3 | 235 days to Jul 31, 2027 (Legacy expense tool contract ends) |
| Reach | 4 | 5 teams, ~900 users |

Cost of delay **3.85** x confidence (high) / size (XL) = priority **59.2**.

## 7. Dependencies, risks and assumptions

- No dependencies on other projects
- Data migration: tie-out evidence required before go-live (row counts, field comparison, variances resolved)
- Confidence in the estimates: high. Numbers come from the requester and are confirmed in Define.

## 8. Open questions for Define

- Which legacy data must migrate, and how much history?
- Who owns admin and configuration after go-live?
- Which approval rules change, and who signs off on the new matrix?

## 9. Sign-off to exit Define

| Role | Name | Decision | Date |
|---|---|---|---|
| Business lead | | | |
| Technical lead | | | |

## Architecture (first draft)

```mermaid
flowchart LR
  users(["Accounting, Accounts Payable, FP&A"])
  Brex["Brex"]
  Netsuite["NetSuite"]
  Workday["Workday"]
  Okta["Okta"]
  audit[("Audit log")]
  users --> Brex
  Brex -- "card transactions, expense reports, GL coding" --> Netsuite
  Brex -- "employees, managers, departments" --> Workday
  Brex -- "SSO" --> Okta
  Brex -.-> audit
  style Brex fill:#dbeafe,stroke:#257de0,stroke-width:2px
```
