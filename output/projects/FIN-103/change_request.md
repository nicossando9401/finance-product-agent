# Change request: Chart of Accounts redesign for international expansion (FIN-103)

| | |
|---|---|
| Systems | NetSuite |
| Risk tier | **HIGH** (8 points) |
| Planned deployment | Mar 20, 2027 |
| Freeze window | OK: Mar 20, 2027 is outside the quarter-end freeze. |

## Why this tier

- touches a SOX-relevant process
- creates or changes financial records in NetSuite
- includes a data migration or structural change that is hard to reverse

## Required approvals

| Role | Name | Decision | Date |
|---|---|---|---|
| Peer reviewer | | | |
| System owner | | | |
| Business owner | | | |
| Change advisory review | | | |

## Required evidence

- [ ] Test evidence
- [ ] UAT sign-off
- [ ] Rollback plan
- [ ] Deployment plan and window
- [ ] Post-deployment validation plan

## Rollback plan

1. Disable the change (feature flag, workflow or integration toggle) so the process falls back to manual
2. Restore the previous configuration from the documented baseline
3. Reprocess or reverse any records created during the window, with approval
4. Confirm in the post-deployment check that the fallback is working

## Post-deployment validation

- Compare the first day's results against the expected outcomes from UAT
- System owner confirms no errors in integration and job logs
