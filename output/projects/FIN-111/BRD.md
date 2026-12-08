# BRD: Close management tool implementation (FIN-111)

| | |
|---|---|
| Requested by | Controller (Accounting) |
| Sponsor | CFO |
| Submitted | 2026-09-28 |
| Type / governance track | Implementation / go-live |
| Size | XL (~1400 team hours, ~24 weeks) |
| Priority score | 37.9 (rank 12) |

## 1. Business problem

Our close checklist is a shared spreadsheet with 300 tasks. Reviews and sign-offs are tracked by hand and auditors ask for evidence every quarter. Implement a close management tool with task tracking, sign-offs and reconciliation evidence.

**What it costs today**

- ~100 hours of manual work per month across Accounting, FP&A, Tax
- Cost of that work plus stated hard savings: ~$90,000/yr. This is the upper bound of the benefit; the realistic target is set in Define.
- Control gap: Close sign-offs tracked in a spreadsheet

## 2. Desired outcome and success metrics

- Manual effort: from ~100 h/month today to a target set in Define (baseline confirmed first)
- Adoption: share of requests going through the new system instead of email
- Cycle time from request to completion
- Zero control deficiencies on the process at the next audit
- Control gap closed: close sign-offs tracked in a spreadsheet

## 3. Scope

**In scope**

- Systems: Close management tool, NetSuite, Okta
- Data flow: Close management tool to NetSuite (trial balance and reconciliations)
- Data flow: Close management tool to Okta (SSO)
- Teams: Accounting, FP&A, Tax

**Out of scope (confirm in Define)**

- Process changes in teams not listed above
- Changes to systems not listed above

## 4. Stakeholders and roles

- **Sponsor:** CFO
- **Business lead:** Controller
- Program manager
- Business systems analyst
- Integration engineer
- Close management tool implementation partner or admin
- Security reviewer
- Data migration owner
- SOX compliance reviewer
- UAT testers from Accounting, FP&A, Tax

## 5. High-level requirements

1. Single front door for the process, replacing email and spreadsheets
2. Role-based access with segregation of duties between requesters, approvers and admins
3. Configurable approval workflows by amount, department and category
4. Every approval and change recorded with user and timestamp
5. Reporting on volume, cycle time and exceptions
6. Close management tool to NetSuite: trial balance and reconciliations
7. Close management tool to Okta: SSO
8. Single sign-on and provisioning through Okta
9. Controls documented in the SOX narrative and tested before go-live

## 6. Impact estimate

| Factor | Score (1-5) | Why |
|---|---|---|
| Financial value | 3 | $90,000/yr: 100 h/month x 12 x $75 |
| Strategic alignment | 3 | Supports: Faster, audit-ready close |
| Risk reduction | 4 | SOX-relevant; control gap: Close sign-offs tracked in a spreadsheet |
| Time criticality | 1 | no hard deadline |
| Reach | 3 | 3 teams, ~45 users |

Cost of delay **2.9** x confidence (medium) / size (XL) = priority **37.9**.

## 7. Dependencies, risks and assumptions

- No dependencies on other projects
- Data migration: tie-out evidence required before go-live (row counts, field comparison, variances resolved)
- Confidence in the estimates: medium. Numbers come from the requester and are confirmed in Define.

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
  users(["Accounting, FP&A, Tax"])
  CloseManagementTool["Close management tool"]
  Netsuite["NetSuite"]
  Okta["Okta"]
  audit[("Audit log")]
  users --> CloseManagementTool
  CloseManagementTool -- "trial balance and reconciliations" --> Netsuite
  CloseManagementTool -- "SSO" --> Okta
  CloseManagementTool -.-> audit
  style CloseManagementTool fill:#dbeafe,stroke:#257de0,stroke-width:2px
```
