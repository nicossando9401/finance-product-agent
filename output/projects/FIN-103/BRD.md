# BRD: Chart of Accounts redesign for international expansion (FIN-103)

| | |
|---|---|
| Requested by | Chief Accounting Officer (Accounting) |
| Sponsor | CFO |
| Submitted | 2026-09-05 |
| Type / governance track | Enhancement / change |
| Size | M (~400 team hours, ~8 weeks) |
| Priority score | 70.0 (rank 3) |

## 1. Business problem

Each entity maps accounts and departments differently, so consolidation needs manual reclasses every month. We are opening five more countries next year and the current structure will not scale. Redesign the COA and segments in NetSuite before the new entities open on May 1.

**What it costs today**

- ~90 hours of manual work per month across Accounting, FP&A, Tax, Finance Systems
- Cost of that work plus stated hard savings: ~$81,000/yr. This is the upper bound of the benefit; the realistic target is set in Define.
- Control gap: Inconsistent account and department mapping across entities
- Hard deadline: Apr 30, 2027 (New entities open May 1)

## 2. Desired outcome and success metrics

- Manual effort: from ~90 h/month today to a target set in Define (baseline confirmed first)
- Zero control deficiencies on the process at the next audit
- Control gap closed: inconsistent account and department mapping across entities

## 3. Scope

**In scope**

- Systems: NetSuite
- Teams: Accounting, FP&A, Tax, Finance Systems

**Out of scope (confirm in Define)**

- Process changes in teams not listed above
- Changes to systems not listed above

## 4. Stakeholders and roles

- **Sponsor:** CFO
- **Business lead:** Chief Accounting Officer
- Program manager
- Business systems analyst
- Data migration owner
- SOX compliance reviewer
- UAT testers from Accounting, FP&A, Tax, Finance Systems

## 5. High-level requirements

1. Changes made in a sandbox and tested before production
2. Existing reports, saved searches and integrations keep working
3. Mapping from old to new values documented and approved
4. Controls documented in the SOX narrative and tested before go-live

## 6. Impact estimate

| Factor | Score (1-5) | Why |
|---|---|---|
| Financial value | 3 | $81,000/yr: 90 h/month x 12 x $75 |
| Strategic alignment | 3 | Supports: Support international expansion; Faster, audit-ready close |
| Risk reduction | 4 | SOX-relevant; control gap: Inconsistent account and department mapping across entities |
| Time criticality | 4 | 143 days to Apr 30, 2027 (New entities open May 1) |
| Reach | 4 | 4 teams, ~80 users |

Cost of delay **3.5** x confidence (high) / size (M) = priority **70.0**.

## 7. Dependencies, risks and assumptions

- No dependencies on other projects
- Data migration: tie-out evidence required before go-live (row counts, field comparison, variances resolved)
- Confidence in the estimates: high. Numbers come from the requester and are confirmed in Define.

## 8. Open questions for Define

- Which reports and integrations depend on the current setup?
- Is there a cutover date tied to period close?

## 9. Sign-off to exit Define

| Role | Name | Decision | Date |
|---|---|---|---|
| Business lead | | | |
| Technical lead | | | |

## Architecture (first draft)

```mermaid
flowchart LR
  users(["Accounting, FP&A, Tax"])
  Netsuite["NetSuite"]
  audit[("Audit log")]
  users --> Netsuite
  Netsuite -.-> audit
```
