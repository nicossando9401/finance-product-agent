# BRD: Supplier onboarding with bank validation and sanctions screening (FIN-109)

| | |
|---|---|
| Requested by | Manager, Accounts Payable (Accounts Payable) |
| Sponsor | Controller |
| Submitted | 2026-10-21 |
| Type / governance track | Enhancement / change |
| Size | L (~800 team hours, ~14 weeks) |
| Priority score | 56.5 (rank 8) |

## 1. Business problem

Vendor bank details arrive by email and are typed into NetSuite. Last quarter audit flagged this as a payment fraud risk. We need a self-service onboarding form with bank validation by country, a callback step, and sanctions screening before a vendor is active.

**What it costs today**

- ~70 hours of manual work per month across Accounts Payable, Procurement, Treasury, Legal
- Cost of that work plus stated hard savings: ~$63,000/yr. This is the upper bound of the benefit; the realistic target is set in Define.
- Control gap: Bank details collected by email with no verification
- Hard deadline: Sep 30, 2027 (Audit remediation due date)

## 2. Desired outcome and success metrics

- Manual effort: from ~70 h/month today to a target set in Define (baseline confirmed first)
- Zero control deficiencies on the process at the next audit
- Control gap closed: bank details collected by email with no verification

## 3. Scope

**In scope**

- Systems: Vendor portal, NetSuite, Sanctions screening service
- Data flow: Vendor portal to NetSuite (vendor records and bank details)
- Data flow: Vendor portal to Sanctions screening service (screening results)
- Teams: Accounts Payable, Procurement, Treasury, Legal

**Out of scope (confirm in Define)**

- Process changes in teams not listed above
- Changes to systems not listed above

## 4. Stakeholders and roles

- **Sponsor:** Controller
- **Business lead:** Manager, Accounts Payable
- Program manager
- Business systems analyst
- Integration engineer
- Data migration owner
- SOX compliance reviewer
- UAT testers from Accounts Payable, Procurement, Treasury, Legal

## 5. High-level requirements

1. Changes made in a sandbox and tested before production
2. Existing reports, saved searches and integrations keep working
3. Mapping from old to new values documented and approved
4. Vendor portal to NetSuite: vendor records and bank details
5. Vendor portal to Sanctions screening service: screening results
6. Controls documented in the SOX narrative and tested before go-live

## 6. Impact estimate

| Factor | Score (1-5) | Why |
|---|---|---|
| Financial value | 2 | $63,000/yr: 70 h/month x 12 x $75 |
| Strategic alignment | 3 | Supports: Spend visibility and control; Support international expansion |
| Risk reduction | 5 | SOX-relevant; open audit finding; control gap: Bank details collected by email with no verification |
| Time criticality | 3 | 296 days to Sep 30, 2027 (Audit remediation due date) |
| Reach | 4 | 4 teams, ~30 users |

Cost of delay **3.25** x confidence (high) / size (L) = priority **56.5**.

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
  users(["Accounts Payable, Procurement, Treasury"])
  VendorPortal["Vendor portal"]
  Netsuite["NetSuite"]
  SanctionsScreeningService["Sanctions screening service"]
  audit[("Audit log")]
  users --> VendorPortal
  VendorPortal -- "vendor records and bank details" --> Netsuite
  VendorPortal -- "screening results" --> SanctionsScreeningService
  VendorPortal -.-> audit
```
