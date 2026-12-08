# BRD: SOX user access review automation (FIN-112)

| | |
|---|---|
| Requested by | Manager, SOX Compliance (Compliance) |
| Sponsor | Chief Accounting Officer |
| Submitted | 2026-11-12 |
| Type / governance track | Automation / change |
| Size | M (~400 team hours, ~8 weeks) |
| Priority score | 76.0 (rank 1) |

## 1. Business problem

Quarterly user access reviews for NetSuite, Zip and Brex are pulled by hand, sent by email and chased for weeks. Last audit noted late reviews. Automate the extracts, reviewer routing and evidence.

**What it costs today**

- ~45 hours of manual work per month across Compliance, IT, Finance Systems, Accounting
- Cost of that work plus stated hard savings: ~$40,500/yr. This is the upper bound of the benefit; the realistic target is set in Define.
- Control gap: Late access reviews noted by auditors
- Hard deadline: Apr 30, 2027 (Next quarterly access review must be on time)

## 2. Desired outcome and success metrics

- Manual effort: from ~45 h/month today to a target set in Define (baseline confirmed first)
- Straight-through rate and exception rate by reason, tracked monthly
- Zero control deficiencies on the process at the next audit
- Control gap closed: late access reviews noted by auditors

## 3. Scope

**In scope**

- Systems: Okta, NetSuite, Zip, Brex
- Data flow: NetSuite to Okta (user and role extracts)
- Teams: Compliance, IT, Finance Systems, Accounting

**Out of scope (confirm in Define)**

- Process changes in teams not listed above
- Changes to systems not listed above

## 4. Stakeholders and roles

- **Sponsor:** Chief Accounting Officer
- **Business lead:** Manager, SOX Compliance
- Program manager
- Business systems analyst
- Integration engineer
- Automation / analytics developer
- SOX compliance reviewer
- UAT testers from Compliance, IT, Finance Systems, Accounting

## 5. High-level requirements

1. Clean transactions handled with no manual touch
2. Exceptions routed to the right queue with a plain-language reason
3. Thresholds and rules configurable without code changes
4. Every automated decision logged for audit
5. Monthly metrics: straight-through rate, exceptions by reason, false positives
6. NetSuite to Okta: user and role extracts
7. Single sign-on and provisioning through Okta
8. Controls documented in the SOX narrative and tested before go-live

## 6. Impact estimate

| Factor | Score (1-5) | Why |
|---|---|---|
| Financial value | 2 | $40,500/yr: 45 h/month x 12 x $75 |
| Strategic alignment | 5 | Supports: Faster, audit-ready close; Scale Finance without linear headcount growth |
| Risk reduction | 5 | SOX-relevant; open audit finding; control gap: Late access reviews noted by auditors |
| Time criticality | 4 | 143 days to Apr 30, 2027 (Next quarterly access review must be on time) |
| Reach | 4 | 4 teams, ~60 users |

Cost of delay **3.8** x confidence (high) / size (M) = priority **76.0**.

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
  users(["Compliance, IT, Finance Systems"])
  Okta["Okta"]
  Netsuite["NetSuite"]
  Zip["Zip"]
  Brex["Brex"]
  engine{{"Rules + AI engine"}}
  review(["Reviewer queue"])
  audit[("Audit log")]
  users --> Okta
  Netsuite -- "user and role extracts" --> engine
  engine --> Okta
  engine -. "exceptions with reasons" .-> review
  Okta -.-> audit
```
