# BRD: Intake-to-procure platform (Zip) (FIN-101)

| | |
|---|---|
| Requested by | Director, Procurement (Procurement) |
| Sponsor | VP, Finance |
| Submitted | 2026-10-02 |
| Type / governance track | Implementation / go-live |
| Size | XL (~1400 team hours, ~24 weeks) |
| Priority score | 48.4 (rank 11) |

## 1. Business problem

Purchase requests come in through email, Slack and spreadsheets. Approvals happen in inboxes, so we can't prove who approved what, POs get created after the invoice shows up, and Legal and Security reviews are missed. We want one intake front door with approval workflows that create the vendor and PO in NetSuite.

**What it costs today**

- ~320 hours of manual work per month across Procurement, Accounts Payable, Legal, Security, IT, FP&A
- Cost of that work plus stated hard savings: ~$288,000/yr. This is the upper bound of the benefit; the realistic target is set in Define.
- Control gap: Purchase approvals by email; PO not enforced before invoice

## 2. Desired outcome and success metrics

- Manual effort: from ~320 h/month today to a target set in Define (baseline confirmed first)
- Adoption: share of requests going through the new system instead of email
- Cycle time from request to completion
- Zero control deficiencies on the process at the next audit
- Control gap closed: purchase approvals by email; po not enforced before invoice

## 3. Scope

**In scope**

- Systems: Zip, NetSuite, Okta, Slack
- Data flow: Zip to NetSuite (vendors, POs and approvals)
- Data flow: Zip to Okta (SSO and user provisioning)
- Data flow: Zip to Slack (approval notifications)
- Teams: Procurement, Accounts Payable, Legal, Security, IT, FP&A

**Out of scope (confirm in Define)**

- Process changes in teams not listed above
- Changes to systems not listed above

## 4. Stakeholders and roles

- **Sponsor:** VP, Finance
- **Business lead:** Director, Procurement
- Program manager
- Business systems analyst
- Integration engineer
- Zip implementation partner or admin
- Security reviewer
- Data migration owner
- SOX compliance reviewer
- UAT testers from Procurement, Accounts Payable, Legal, Security, IT, FP&A

## 5. High-level requirements

1. Single front door for the process, replacing email and spreadsheets
2. Role-based access with segregation of duties between requesters, approvers and admins
3. Configurable approval workflows by amount, department and category
4. Every approval and change recorded with user and timestamp
5. Reporting on volume, cycle time and exceptions
6. Zip to NetSuite: vendors, POs and approvals
7. Zip to Okta: SSO and user provisioning
8. Zip to Slack: approval notifications
9. Single sign-on and provisioning through Okta
10. Controls documented in the SOX narrative and tested before go-live

## 6. Impact estimate

| Factor | Score (1-5) | Why |
|---|---|---|
| Financial value | 4 | $288,000/yr: 320 h/month x 12 x $75 |
| Strategic alignment | 4 | Supports: Spend visibility and control; Scale Finance without linear headcount growth |
| Risk reduction | 4 | SOX-relevant; control gap: Purchase approvals by email; PO not enforced before invoice |
| Time criticality | 1 | no hard deadline |
| Reach | 5 | 6 teams, ~400 users |

Cost of delay **3.7** x confidence (medium) / size (XL) = priority **48.4**.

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
  users(["Procurement, Accounts Payable, Legal"])
  Zip["Zip"]
  Netsuite["NetSuite"]
  Okta["Okta"]
  Slack["Slack"]
  audit[("Audit log")]
  users --> Zip
  Zip -- "vendors, POs and approvals" --> Netsuite
  Zip -- "SSO and user provisioning" --> Okta
  Zip -- "approval notifications" --> Slack
  Zip -.-> audit
  style Zip fill:#dbeafe,stroke:#257de0,stroke-width:2px
```
