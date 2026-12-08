# PRD: SOX user access review automation (FIN-112)

**Track:** change · **Size:** M · **Sponsor:** Chief Accounting Officer · **Business lead:** Manager, SOX Compliance

## Problem

Quarterly user access reviews for NetSuite, Zip and Brex are pulled by hand, sent by email and chased for weeks. Last audit noted late reviews. Automate the extracts, reviewer routing and evidence.

## Goals and success metrics

- Manual effort: from ~45 h/month today to a target set in Define (baseline confirmed first)
- Straight-through rate and exception rate by reason, tracked monthly
- Zero control deficiencies on the process at the next audit
- Control gap closed: late access reviews noted by auditors

## Non-goals

- Redesigning processes outside the teams in scope
- Replacing systems not listed in the architecture

## Users

- Compliance
- IT
- Finance Systems
- Accounting

## Epics

1. **Intake and reading** (1 story)
2. **Rules and decisions** (2 stories)
3. **Exception routing** (1 story)
4. **Audit and controls** (1 story)
5. **Metrics and rollout** (1 story)
6. **Integrations** (1 story)

## Controls (SOX)

- Every approval, automated decision and configuration change is logged with user and timestamp
- Segregation of duties enforced by role
- Screenshots kept for every UAT case
- Production changes follow the change governance track

## Release plan

| Stage | Start | End | Exit gate |
|---|---|---|---|
| Intake | Mar 01 | Mar 01, 2027 | Project kickoff |
| Define | Mar 01 | Mar 09, 2027 | BRD sign-off |
| Design | Mar 09 | Mar 17, 2027 | Solution design sign-off |
| Build | Mar 17 | Apr 03, 2027 | Build complete |
| Test | Apr 03 | Apr 14, 2027 | UAT sign-off |
| Deploy | Apr 14 | Apr 17, 2027 | Production deployment approval |
| Hypercare | Apr 17 | Apr 25, 2027 | Hypercare exit |

## Future-state process

```mermaid
flowchart TD
  a(["User access record arrives in NetSuite"])
  b["AI reads it"]
  c{"Passes every rule?"}
  d["Handled automatically"]
  e["Exception queue: Compliance"]
  f{"Reviewer decision"}
  g["Returned with reason"]
  h[("Audit log")]
  a --> b
  b --> c
  c -- "yes" --> d
  c -- "no" --> e
  e --> f
  f -- "approve" --> d
  f -- "reject" --> g
  d --> h
  g --> h
  style d fill:#dbeafe,stroke:#257de0,stroke-width:2px
```
