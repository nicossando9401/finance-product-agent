# PRD: AP invoice auto-approval (3-way match) (FIN-104)

**Track:** change · **Size:** S · **Sponsor:** Controller · **Business lead:** Manager, Accounts Payable

## Problem

AP touches every invoice even though most match the PO exactly. We spend about 220 hours a month matching invoices to POs and receipts. Auto-approve clean matches and route exceptions with a reason.

## Goals and success metrics

- Manual effort: from ~220 h/month today to a target set in Define (baseline confirmed first)
- Straight-through rate and exception rate by reason, tracked monthly
- Zero control deficiencies on the process at the next audit

## Non-goals

- Redesigning processes outside the teams in scope
- Replacing systems not listed in the architecture

## Users

- Accounts Payable
- Procurement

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
| Intake | Feb 22 | Feb 22, 2027 | Project kickoff |
| Define | Feb 22 | Feb 26, 2027 | BRD sign-off |
| Design | Feb 26 | Mar 02, 2027 | Solution design sign-off |
| Build | Mar 02 | Mar 10, 2027 | Build complete |
| Test | Mar 10 | Mar 16, 2027 | UAT sign-off |
| Deploy | Mar 16 | Mar 18, 2027 | Production deployment approval |
| Hypercare | Mar 18 | Mar 22, 2027 | Hypercare exit |

## Future-state process

```mermaid
flowchart TD
  a(["Invoice arrives in AP inbox"])
  b["AI reads it"]
  c{"Passes every rule?"}
  d["Handled automatically"]
  e["Exception queue: Accounts Payable"]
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
