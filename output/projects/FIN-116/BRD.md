# BRD: Contract repository (CLM) implementation (FIN-116)

| | |
|---|---|
| Requested by | Associate General Counsel (Legal) |
| Sponsor | General Counsel |
| Submitted | 2026-11-02 |
| Type / governance track | Implementation / go-live |
| Size | XL (~1400 team hours, ~24 weeks) |
| Priority score | 19.4 (rank 16) |

## 1. Business problem

Contracts live in shared drives and email. We miss renewal dates and can't find signed terms quickly. Implement a contract repository connected to procurement.

**What it costs today**

- ~40 hours of manual work per month across Legal, Procurement, Finance Systems
- Cost of that work plus stated hard savings: ~$56,000/yr. This is the upper bound of the benefit; the realistic target is set in Define.

## 2. Desired outcome and success metrics

- Manual effort: from ~40 h/month today to a target set in Define (baseline confirmed first)
- Adoption: share of requests going through the new system instead of email
- Cycle time from request to completion

## 3. Scope

**In scope**

- Systems: CLM tool, Zip, Okta
- Data flow: CLM tool to Zip (contracts linked to purchases)
- Data flow: CLM tool to Okta (SSO)
- Teams: Legal, Procurement, Finance Systems

**Out of scope (confirm in Define)**

- Process changes in teams not listed above
- Changes to systems not listed above

## 4. Stakeholders and roles

- **Sponsor:** General Counsel
- **Business lead:** Associate General Counsel
- Program manager
- Business systems analyst
- Integration engineer
- CLM tool implementation partner or admin
- Security reviewer
- Data migration owner
- UAT testers from Legal, Procurement, Finance Systems

## 5. High-level requirements

1. Single front door for the process, replacing email and spreadsheets
2. Role-based access with segregation of duties between requesters, approvers and admins
3. Configurable approval workflows by amount, department and category
4. Every approval and change recorded with user and timestamp
5. Reporting on volume, cycle time and exceptions
6. CLM tool to Zip: contracts linked to purchases
7. CLM tool to Okta: SSO
8. Single sign-on and provisioning through Okta

## 6. Impact estimate

| Factor | Score (1-5) | Why |
|---|---|---|
| Financial value | 2 | $56,000/yr: 40 h/month x 12 x $75 + $20,000 hard savings |
| Strategic alignment | 2 | Supports: Spend visibility and control |
| Risk reduction | 1 | no control or compliance driver |
| Time criticality | 1 | no hard deadline |
| Reach | 3 | 3 teams, ~60 users |

Cost of delay **1.8** x confidence (low) / size (XL) = priority **19.4**.

## 7. Dependencies, risks and assumptions

- Depends on: FIN-101
- Data migration: tie-out evidence required before go-live (row counts, field comparison, variances resolved)
- Confidence in the estimates: low. Numbers come from the requester and are confirmed in Define.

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
  users(["Legal, Procurement, Finance Systems"])
  ClmTool["CLM tool"]
  Zip["Zip"]
  Okta["Okta"]
  users --> ClmTool
  ClmTool -- "contracts linked to purchases" --> Zip
  ClmTool -- "SSO" --> Okta
  style ClmTool fill:#dbeafe,stroke:#257de0,stroke-width:2px
```
