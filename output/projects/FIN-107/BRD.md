# BRD: Procurement help assistant in Slack (MCP) (FIN-107)

| | |
|---|---|
| Requested by | Director, Procurement (Procurement) |
| Sponsor | VP, Finance |
| Submitted | 2026-11-25 |
| Type / governance track | Automation / change |
| Size | M (~400 team hours, ~8 weeks) |
| Priority score | 28.0 (rank 15) |

## 1. Business problem

Procurement answers the same "how do I buy X" questions all day and half of requests arrive incomplete. An assistant in Slack that knows the policy and supplier status and pre-fills the request would save us a lot of back and forth.

**What it costs today**

- ~60 hours of manual work per month across Procurement, All employees
- Cost of that work plus stated hard savings: ~$54,000/yr. This is the upper bound of the benefit; the realistic target is set in Define.

## 2. Desired outcome and success metrics

- Manual effort: from ~60 h/month today to a target set in Define (baseline confirmed first)
- Straight-through rate and exception rate by reason, tracked monthly

## 3. Scope

**In scope**

- Systems: Zip, Slack, Claude
- Data flow: Claude to Zip (supplier status and draft requests (MCP))
- Data flow: Claude to Slack (employee questions)
- Teams: Procurement, All employees

**Out of scope (confirm in Define)**

- Process changes in teams not listed above
- Changes to systems not listed above

## 4. Stakeholders and roles

- **Sponsor:** VP, Finance
- **Business lead:** Director, Procurement
- Program manager
- Business systems analyst
- Integration engineer
- Automation / analytics developer
- UAT testers from Procurement

## 5. High-level requirements

1. Clean transactions handled with no manual touch
2. Exceptions routed to the right queue with a plain-language reason
3. Thresholds and rules configurable without code changes
4. Every automated decision logged for audit
5. Monthly metrics: straight-through rate, exceptions by reason, false positives
6. Claude to Zip: supplier status and draft requests (MCP)
7. Claude to Slack: employee questions

## 6. Impact estimate

| Factor | Score (1-5) | Why |
|---|---|---|
| Financial value | 2 | $54,000/yr: 60 h/month x 12 x $75 |
| Strategic alignment | 3 | Supports: AI-first finance operations; Spend visibility and control |
| Risk reduction | 1 | no control or compliance driver |
| Time criticality | 1 | no hard deadline |
| Reach | 3 | 2 teams, ~400 users |

Cost of delay **2.0** x confidence (low) / size (M) = priority **28.0**.

## 7. Dependencies, risks and assumptions

- Depends on: FIN-101
- Confidence in the estimates: low. Numbers come from the requester and are confirmed in Define.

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
  users(["Procurement, All employees"])
  Zip["Zip"]
  Slack["Slack"]
  Claude["Claude"]
  engine{{"Rules + AI engine"}}
  review(["Reviewer queue"])
  users --> Zip
  Claude -- "supplier status and draft requests (MCP)" --> engine
  engine --> Zip
  engine -. "exceptions with reasons" .-> review
  Claude -- "employee questions" --> Slack
```
