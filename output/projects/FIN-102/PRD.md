# PRD: Corporate card and expense implementation (Brex) (FIN-102)

**Track:** go-live · **Size:** XL · **Sponsor:** CFO · **Business lead:** Controller

## Problem

Our legacy expense tool contract ends July 31. Employees wait 3-4 weeks for reimbursement, receipts are chased by hand at month end, and there is no real-time view of card spend. Replace it with a corporate card and expense platform that syncs to NetSuite.

## Goals and success metrics

- Manual effort: from ~160 h/month today to a target set in Define (baseline confirmed first)
- Adoption: share of requests going through the new system instead of email
- Cycle time from request to completion
- Zero control deficiencies on the process at the next audit
- Control gap closed: expense policy enforced manually after the fact

## Non-goals

- Redesigning processes outside the teams in scope
- Replacing systems not listed in the architecture

## Users

- Accounting
- Accounts Payable
- FP&A
- People
- All employees

## Epics

1. **Configure Brex** (2 stories)
2. **Access and security** (2 stories)
3. **Data migration** (2 stories)
4. **Training and change management** (1 story)
5. **Integrations** (4 stories)

## Controls (SOX)

- Every approval, automated decision and configuration change is logged with user and timestamp
- Segregation of duties enforced by role
- Screenshots kept for every UAT case
- Production changes follow the go-live governance track

## Release plan

| Stage | Start | End | Exit gate |
|---|---|---|---|
| Intake | Feb 01 | Feb 01, 2027 | Project kickoff |
| Define | Feb 01 | Feb 26, 2027 | BRD sign-off |
| Design | Feb 26 | Mar 23, 2027 | Solution design sign-off |
| Build | Mar 23 | May 12, 2027 | Build complete |
| Test | May 12 | Jun 15, 2027 | UAT sign-off |
| Deploy | Jun 15 | Jun 23, 2027 | Production deployment approval |
| Hypercare | Jun 23 | Jul 18, 2027 | Hypercare exit |

## Future-state process

```mermaid
flowchart TD
  a(["Employee submits in Brex"])
  b["Policy checks"]
  c["Approvals by amount, department, category"]
  d{"Approved?"}
  e["Back to requester with reason"]
  f["Record created in NetSuite"]
  g[("Audit log")]
  a --> b
  b --> c
  c --> d
  d -- "no" --> e
  d -- "yes" --> f
  f --> g
  style f fill:#dbeafe,stroke:#257de0,stroke-width:2px
```
