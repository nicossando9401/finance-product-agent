# BRD: Invoice capture (OCR) for the AP inbox (FIN-105)

| | |
|---|---|
| Requested by | Senior Analyst, Procurement Operations (Procurement) |
| Sponsor | Director, Procurement |
| Submitted | 2026-11-20 |
| Type / governance track | Automation / change |
| Size | S (~160 team hours, ~4 weeks) |
| Priority score | 54.8 (rank 10) |

## 1. Business problem

Vendors email PDF invoices to the AP inbox and someone keys them into NetSuite. Can we add OCR so invoices are read automatically and matched to the PO?

**What it costs today**

- ~120 hours of manual work per month across Accounts Payable, Procurement
- Cost of that work plus stated hard savings: ~$108,000/yr. This is the upper bound of the benefit; the realistic target is set in Define.

## 2. Desired outcome and success metrics

- Manual effort: from ~120 h/month today to a target set in Define (baseline confirmed first)
- Straight-through rate and exception rate by reason, tracked monthly
- Zero control deficiencies on the process at the next audit

## 3. Scope

**In scope**

- Systems: NetSuite, AP inbox
- Data flow: AP inbox to NetSuite (invoice data entry)
- Teams: Accounts Payable, Procurement

**Out of scope (confirm in Define)**

- Process changes in teams not listed above
- Changes to systems not listed above

## 4. Stakeholders and roles

- **Sponsor:** Director, Procurement
- **Business lead:** Senior Analyst, Procurement Operations
- Program manager
- Business systems analyst
- Integration engineer
- Automation / analytics developer
- SOX compliance reviewer
- UAT testers from Accounts Payable, Procurement

## 5. High-level requirements

1. Clean transactions handled with no manual touch
2. Exceptions routed to the right queue with a plain-language reason
3. Thresholds and rules configurable without code changes
4. Every automated decision logged for audit
5. Monthly metrics: straight-through rate, exceptions by reason, false positives
6. AP inbox to NetSuite: invoice data entry
7. Controls documented in the SOX narrative and tested before go-live

## 6. Impact estimate

| Factor | Score (1-5) | Why |
|---|---|---|
| Financial value | 3 | $108,000/yr: 120 h/month x 12 x $75 |
| Strategic alignment | 4 | Supports: Scale Finance without linear headcount growth; AI-first finance operations |
| Risk reduction | 3 | SOX-relevant |
| Time criticality | 1 | no hard deadline |
| Reach | 3 | 2 teams, ~25 users |

Cost of delay **2.9** x confidence (medium) / size (S) = priority **54.8**.

## 7. Dependencies, risks and assumptions

- No dependencies on other projects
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
  users(["Accounts Payable, Procurement"])
  Netsuite["NetSuite"]
  ApInbox["AP inbox"]
  engine{{"Rules + AI engine"}}
  review(["Reviewer queue"])
  audit[("Audit log")]
  users --> Netsuite
  ApInbox -- "invoice data entry" --> engine
  engine --> Netsuite
  engine -. "exceptions with reasons" .-> review
  Netsuite -.-> audit
```
