# BRD: Deal desk approval automation (FIN-114)

| | |
|---|---|
| Requested by | Manager, Deal Desk (Sales Operations) |
| Sponsor | VP, Finance |
| Submitted | 2026-10-08 |
| Type / governance track | Automation / change |
| Size | M (~400 team hours, ~8 weeks) |
| Priority score | 35.7 (rank 14) |

## 1. Business problem

Non-standard deal approvals bounce between Salesforce, email and the finance team. We spend 20+ hours a month chasing approvals for discounts and payment terms.

**What it costs today**

- ~25 hours of manual work per month across Deal Desk, Sales Operations, Revenue Accounting
- Cost of that work plus stated hard savings: ~$22,500/yr. This is the upper bound of the benefit; the realistic target is set in Define.

## 2. Desired outcome and success metrics

- Manual effort: from ~25 h/month today to a target set in Define (baseline confirmed first)
- Straight-through rate and exception rate by reason, tracked monthly
- Zero control deficiencies on the process at the next audit

## 3. Scope

**In scope**

- Systems: Salesforce, NetSuite, Slack
- Data flow: Salesforce to Slack (approval requests)
- Data flow: Salesforce to NetSuite (approved terms)
- Teams: Deal Desk, Sales Operations, Revenue Accounting

**Out of scope (confirm in Define)**

- Process changes in teams not listed above
- Changes to systems not listed above

## 4. Stakeholders and roles

- **Sponsor:** VP, Finance
- **Business lead:** Manager, Deal Desk
- Program manager
- Business systems analyst
- Integration engineer
- Automation / analytics developer
- SOX compliance reviewer
- UAT testers from Deal Desk, Sales Operations, Revenue Accounting

## 5. High-level requirements

1. Clean transactions handled with no manual touch
2. Exceptions routed to the right queue with a plain-language reason
3. Thresholds and rules configurable without code changes
4. Every automated decision logged for audit
5. Monthly metrics: straight-through rate, exceptions by reason, false positives
6. Salesforce to Slack: approval requests
7. Salesforce to NetSuite: approved terms
8. Controls documented in the SOX narrative and tested before go-live

## 6. Impact estimate

| Factor | Score (1-5) | Why |
|---|---|---|
| Financial value | 1 | $22,500/yr: 25 h/month x 12 x $75 |
| Strategic alignment | 3 | Supports: Scale Finance without linear headcount growth |
| Risk reduction | 3 | SOX-relevant |
| Time criticality | 1 | no hard deadline |
| Reach | 3 | 3 teams, ~120 users |

Cost of delay **2.1** x confidence (medium) / size (M) = priority **35.7**.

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
  users(["Deal Desk, Sales Operations, Revenue Accounting"])
  Salesforce["Salesforce"]
  Netsuite["NetSuite"]
  Slack["Slack"]
  engine{{"Rules + AI engine"}}
  review(["Reviewer queue"])
  audit[("Audit log")]
  users --> Salesforce
  Salesforce -- "approval requests" --> engine
  engine --> Slack
  engine -. "exceptions with reasons" .-> review
  Salesforce -- "approved terms" --> Netsuite
  Salesforce -.-> audit
```
