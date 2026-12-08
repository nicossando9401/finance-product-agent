# Change request: SOX user access review automation (FIN-112)

| | |
|---|---|
| Systems | Okta, NetSuite, Zip, Brex |
| Risk tier | **MEDIUM** (7 points) |
| Planned deployment | Apr 17, 2027 |
| Freeze window | OK: Apr 17, 2027 is outside the quarter-end freeze. |

## Why this tier

- touches a SOX-relevant process
- creates or changes financial records in NetSuite
- 1 integration(s) change

## Required approvals

| Role | Name | Decision | Date |
|---|---|---|---|
| Peer reviewer | | | |
| System owner | | | |

## Required evidence

- [ ] Test evidence
- [ ] UAT sign-off
- [ ] Rollback plan

## Rollback plan

1. Disable the change (feature flag, workflow or integration toggle) so the process falls back to manual
2. Restore the previous configuration from the documented baseline
3. Reprocess or reverse any records created during the window, with approval
4. Confirm in the post-deployment check that the fallback is working

## Post-deployment validation

- Compare the first day's results against the expected outcomes from UAT
- System owner confirms no errors in integration and job logs
