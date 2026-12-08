# BRD: AP invoice auto-approval (3-way match) (FIN-104)

| | |
|---|---|
| Requested by | Manager, Accounts Payable (Accounts Payable) |
| Sponsor | Controller |
| Submitted | 2026-11-03 |
| Type / governance track | Automation / change |
| Size | S (~160 team hours, ~4 weeks) |
| Priority score | 75.6 (rank 2) |

## 1. Business problem

AP touches every invoice even though most match the PO exactly. We spend about 220 hours a month matching invoices to POs and receipts. Auto-approve clean matches and route exceptions with a reason.

**What it costs today**

- ~220 hours of manual work per month across Accounts Payable, Procurement
- Cost of that work plus stated hard savings: ~$198,000/yr. This is the upper bound of the benefit; the realistic target is set in Define.

## 2. Desired outcome and success metrics

- Manual effort: from ~220 h/month today to a target set in Define (baseline confirmed first)
- Straight-through rate and exception rate by reason, tracked monthly
- Zero control deficiencies on the process at the next audit

## 3. Scope

**In scope**

- Systems: NetSuite, AP inbox
- Data flow: AP inbox to NetSuite (invoice fields into vendor bills)
- Teams: Accounts Payable, Procurement

**Out of scope (confirm in Define)**

- Process changes in teams not listed above
- Changes to systems not listed above

## 4. Stakeholders and roles

- **Sponsor:** Controller
- **Business lead:** Manager, Accounts Payable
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
6. AP inbox to NetSuite: invoice fields into vendor bills
7. Controls documented in the SOX narrative and tested before go-live

## 6. Impact estimate

| Factor | Score (1-5) | Why |
|---|---|---|
| Financial value | 4 | $198,000/yr: 220 h/month x 12 x $75 |
| Strategic alignment | 5 | Supports: Scale Finance without linear headcount growth; AI-first finance operations; Faster, audit-ready close |
| Risk reduction | 3 | SOX-relevant |
| Time criticality | 1 | no hard deadline |
| Reach | 3 | 2 teams, ~25 users |

Cost of delay **3.4** x confidence (high) / size (S) = priority **75.6**.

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
  users(["Accounts Payable, Procurement"])
  Netsuite["NetSuite"]
  ApInbox["AP inbox"]
  engine{{"Rules + AI engine"}}
  review(["Reviewer queue"])
  audit[("Audit log")]
  users --> Netsuite
  ApInbox -- "invoice fields into vendor bills" --> engine
  engine --> Netsuite
  engine -. "exceptions with reasons" .-> review
  Netsuite -.-> audit
```
