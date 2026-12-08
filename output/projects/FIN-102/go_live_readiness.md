# Go-live readiness: Corporate card and expense implementation (Brex) (FIN-102)

New system: **Brex**. Target go-live: **Jun 23, 2027**.

A new system needs more than a change request: it has to be secured, loaded, tied out and brought under IT general controls before anyone uses it.

## Go/no-go checklist

| Item | Owner | Status | Evidence link |
|---|---|---|---|
| Cutover plan | | Not started | |
| User access review and SoD check | | Not started | |
| ITGC onboarding (access, change management, backups) | | Not started | |
| Training complete | | Not started | |
| Hypercare plan | | Not started | |
| Data migration tie-out signed (row counts, field comparison, variances resolved) | | Not started | |

## Cutover plan (outline)

1. Freeze changes in the legacy process (date set in the cutover plan)
2. Final data extract, load and tie-out
3. Enable SSO and provision users from the approved role matrix
4. Smoke test in production with read-only checks
5. Go/no-go meeting and sign-off
6. Announce launch and open hypercare

## Rollback

Keep the legacy process available until hypercare exit. If go/no-go criteria fail after launch, route new requests back to the legacy process and reverse open transactions with documented approval.

## Sign-off

| Role | Name | Decision | Date |
|---|---|---|---|
| Business lead | | | |
| Technical lead | | | |
| IT / ITGC owner | | | |
| Project sponsor | | | |
