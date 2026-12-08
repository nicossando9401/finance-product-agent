# PRD: Chart of Accounts redesign for international expansion (FIN-103)

**Track:** change · **Size:** M · **Sponsor:** CFO · **Business lead:** Chief Accounting Officer

## Problem

Each entity maps accounts and departments differently, so consolidation needs manual reclasses every month. We are opening five more countries next year and the current structure will not scale. Redesign the COA and segments in NetSuite before the new entities open on May 1.

## Goals and success metrics

- Manual effort: from ~90 h/month today to a target set in Define (baseline confirmed first)
- Zero control deficiencies on the process at the next audit
- Control gap closed: inconsistent account and department mapping across entities

## Non-goals

- Redesigning processes outside the teams in scope
- Replacing systems not listed in the architecture

## Users

- Accounting
- FP&A
- Tax
- Finance Systems

## Epics

1. **Design** (1 story)
2. **Build in sandbox** (1 story)
3. **Impact on dependents** (1 story)
4. **Remap data** (1 story)

## Controls (SOX)

- Every approval, automated decision and configuration change is logged with user and timestamp
- Segregation of duties enforced by role
- Screenshots kept for every UAT case
- Production changes follow the change governance track

## Release plan

| Stage | Start | End | Exit gate |
|---|---|---|---|
| Intake | Feb 01 | Feb 01, 2027 | Project kickoff |
| Define | Feb 01 | Feb 09, 2027 | BRD sign-off |
| Design | Feb 09 | Feb 17, 2027 | Solution design sign-off |
| Build | Feb 17 | Mar 06, 2027 | Build complete |
| Test | Mar 06 | Mar 17, 2027 | UAT sign-off |
| Deploy | Mar 17 | Mar 20, 2027 | Production deployment approval |
| Hypercare | Mar 20 | Mar 28, 2027 | Hypercare exit |

## Future-state process

```mermaid
flowchart TD
  a(["Change designed and approved"])
  b["Built in sandbox"]
  c["Tested: unit, dependents, UAT"]
  d{"Change request approved?"}
  e["Deployed to production"]
  f["Post-deployment validation"]
  a --> b
  b --> c
  c --> d
  d -- "yes" --> e
  d -- "no" --> b
  e --> f
  style e fill:#dbeafe,stroke:#257de0,stroke-width:2px
```
