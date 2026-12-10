# Finance Product Manager Agent

Two agents that run a Finance Systems portfolio the way a Finance Systems product manager does, from the first business request to an audited production deployment.

1. **Portfolio intake agent.** Reads every request, drafts the BRD and a first architecture diagram, sizes it, scores its impact, spots overlapping requests, and fits the pipeline into team capacity. The output is a ranked top 10 for the quarterly portfolio planning meeting with the Finance leadership team. They make the call on what goes into Q1, Q2, Q3 and Q4.
2. **Delivery and governance agent.** Turns a committed project into a PRD, epics, user stories with acceptance criteria, a future-state process, a release plan with milestone dates, UAT test cases in the standard test template, and a change request or go-live readiness pack. Each stage ends in a gate that needs named approvals and evidence, which leaves a SOX-ready audit trail from intake to hypercare.

The process is modeled on the [IT EntApps planning process](https://handbook.gitlab.com/handbook/business-technology/enterprise-applications/pmo/#it-entapps-planning-process) and [SDLC approvals](https://handbook.gitlab.com/handbook/business-technology/enterprise-applications/pmo/pmo-governance/#sdlc-approvals) I helped document at GitLab. These agents automate the parts that used to take a PM days per project.

> All data is fictional: a made-up company, Northwind Cloud, with 16 intake requests modeled on the kinds of projects I've led (an intake-to-procure platform, a corporate card and expense rollout, a Chart of Accounts redesign, payroll integration, RPA and AI automations).

```
 Business request ─► INTAKE AGENT ─────────────────────────────► Portfolio review (exec meeting)
                     BRD · architecture · size · score            ranked top 10 · quarter plan
                     overlaps · capacity plan                     execs decide Q1-Q4
                                                                          │
                                                                          ▼
 Intake ► Define ► Design ► Build ► Test ► Deploy ► Hypercare ► Maintenance   ◄── DELIVERY AGENT
   │        │        │        │       │       │          │                     PRD · stories · UAT
   └── gate ┴─ gate ─┴─ gate ─┴ gate ─┴ gate ─┴── gate ──┘                     change / go-live pack
       every gate: named approvers + evidence → approval log (audit trail)
```

![Portfolio review](docs/portfolio_review.png)

---

## Agent 1: portfolio intake

The agent follows the five planning steps: **portfolio inventory → prioritization → t-shirt sizing → resources and capacity → project commits**.

**Scoring goes beyond hours and dollars.** Those work for RPA, but on their own they undervalue a project that closes an audit finding or has a contract deadline. Each request is scored 1-5 on five factors, and every score comes with its reason:

| Factor | Weight | What drives it |
| --- | --- | --- |
| Financial value | 30% | manual hours × 12 × loaded rate, plus hard savings |
| Strategic alignment | 20% | which of the Finance objectives it supports, and their weights |
| Risk reduction | 20% | SOX relevance, open audit findings, control gaps |
| Time criticality | 15% | days to a hard deadline (contract end, audit due date, new entity) |
| Reach | 15% | number of teams and users affected |

`Priority (0-100) = Cost of Delay × confidence ÷ size factor × 20`. Lower confidence in the numbers and bigger size both pull a request down, so a well-understood quick win can beat a vague big bet.

**Capacity planning** takes KTLO and admin time off first, places hard-deadline projects first, never starts a project before its dependency finishes, and marks the lower-ranked request in an overlapping pair as a merge candidate. Work in the first quarter is **Committed**, later quarters are **Planned**, and anything that doesn't fit is **Backlog**, using the same labels as the planning process.

**In the meeting**, execs change any project's quarter in the dashboard. Capacity, dependencies and deadlines are re-checked on the spot ("FIN-108 depends on FIN-103", "FY28 Q2 is over capacity"), and the final plan downloads as a CSV.

Each request also gets a **BRD** and an **architecture diagram**: problem, cost today, success metrics, scope, stakeholders, requirements, impact table, risks, open questions and the Define sign-off table. See [`output/projects/FIN-104/BRD.md`](output/projects/FIN-104/BRD.md).

## Agent 2: delivery and governance

For each committed project the agent writes:

| Output | File |
| --- | --- |
| PRD with goals, non-goals, controls, release plan and future-state process | `PRD.md` |
| Epics and user stories with Given/When/Then acceptance criteria (Jira import) | `backlog.csv` |
| UAT test cases in the standard test template | `uat_test_cases.csv` |
| Change request (existing systems) or go-live readiness pack (new systems) | `change_request.md` / `go_live_readiness.md` |

**UAT template.** Columns follow the multi-system test template: Test Case ID, Jira Story #, Business Process, Critical Path, Test Scenario, Preconditions, Test Steps, Test Type, Parent/Child UUIDs, then a Tester, Expected Result and Actual Result column for **each system in the project**, then Status, Test Date, Evidence Link and Defect #. A Brex project gets Brex, NetSuite, Workday and Okta columns; an AP automation gets NetSuite. Every critical control also gets a negative test, because a control has to be shown to stop the wrong thing, not just allow the right one.

**Two governance tracks, because changing a system is not launching one.**

| | Change to an existing system | New system go-live |
| --- | --- | --- |
| Risk | Tiered minor / medium / high, from SOX relevance, ledger impact, integrations, users and reversibility | Always treated as major |
| Approvals | Minor: peer review. Medium: + system owner. High: + business owner + change advisory review | Business lead, technical lead, IT/ITGC owner (+ sponsor for 4+ teams) |
| Evidence | Test evidence, UAT sign-off, rollback plan, deployment plan (by tier) | Go/no-go checklist, cutover plan, data migration tie-out, user access review and SoD, ITGC onboarding, training, hypercare plan |
| Quarter-end freeze | Medium and high blocked in the last 10 days of the quarter; the release plan moves go-live out automatically | Same |

**Stage gates.** A project leaves a stage only when its gate has every approval and every piece of evidence. Sign-offs follow the SDLC approvals table: projects affecting 4+ teams need sponsor sign-off at kickoff, UAT and deployment. The UAT gate also checks the test results: any failed or unrun case blocks it, and so does any passed case without a screenshot (all cases for SOX projects, high/critical cases otherwise). Every approval lands in [`data/approval_log.csv`](data/approval_log.csv) with who, when and what evidence: the trail auditors sample.

![Delivery gates](docs/delivery_gates.png)

The sample shows four committed projects mid-quarter. **FIN-104 (AP auto-approval)** is stuck at UAT sign-off: one failed case (DEF-231, a tolerance read as 1% instead of 2%), one case not run, one passed case missing its screenshot, and no business or technical lead sign-off yet.

---

## Run it

```bash
pip install pyyaml
python -m product_agent.main            # both agents; writes output/
python -m product_agent.main portfolio  # intake agent only
```

Offline, documents are filled from the intake fields and a template library per project type, the same way a product team's template library works. With an API key, Claude also reads free-text requests into intake records and drafts the problem statements, extra requirements and PRD vision:

```bash
pip install -r requirements.txt
export ANTHROPIC_API_KEY=...
python -m product_agent.main
```

Either way, **scores, sizes, gates and approvals come from the rules in [`config.yaml`](config.yaml)**, never from the model, so every number can be traced.

## Dashboard

```bash
pip install -r requirements-dashboard.txt
streamlit run dashboard/app.py
```

- **Portfolio review:** the ranked pipeline, the top 10 with an editable exec decision column, live capacity and dependency checks, overlaps, and CSV export.
- **Intake:** any request's BRD, architecture diagram and score breakdown, plus a form that scores a new request and shows where it would rank.
- **Delivery:** the stage tracker, milestones, current gate checklist (you can record an approval and watch the gate open), UAT results, PRD, backlog, change/go-live pack and the audit trail.

## Tests

```bash
pip install pyyaml pytest
python -m pytest -q
```

23 tests cover the fiscal calendar, scoring, sizing, overlap detection, dependency- and deadline-aware planning, sponsor sign-off rules, change tiers, the quarter-end freeze, the UAT gate and the template columns. They run on every push.

## Configure it

Everything lives in [`config.yaml`](config.yaml) and [`data/strategy.yaml`](data/strategy.yaml): scoring weights and bands, objectives, t-shirt sizes, team capacity and KTLO %, fiscal year start, overlap and merge thresholds, the sponsor threshold, change tier points and the freeze window.

## Taking it to production

- **Intake** from a Jira, GitLab or Zip form, or a Slack message read by Claude, instead of the YAML file
- **Epics, stories and test cases** created directly in Jira or GitLab through their APIs (the backlog CSV is already in import format)
- **Approvals** captured in the ticketing tool, with the approval log fed from there
- **Evidence** stored as attachments linked from the UAT sheet (screenshots here are placeholders)
- **Agent outputs** treated as drafts: a PM reviews every BRD and PRD before it goes to stakeholders

## Project layout

```
config.yaml                 every rule: weights, sizes, capacity, freeze, change tiers
data/
  intake_requests.yaml      16 sample requests
  strategy.yaml             Finance objectives and weights
  project_status.yaml       sample mid-quarter delivery status
  approval_log.csv          sample approvals (audit trail)
product_agent/
  intake.py                 load / read requests, sizing, governance track
  scoring.py                five-factor score and priority
  overlap.py                duplicate and overlap detection
  planning.py               capacity, dependencies, deadlines, commits
  brd.py                    BRD
  diagrams.py               architecture and process diagrams (Mermaid + Graphviz)
  delivery.py               PRD, backlog, release plan, change / go-live pack
  uat.py                    UAT test cases in the standard test template
  governance.py             stages, gates, approvals, change tiers, freeze
  main.py                   runs both agents
dashboard/app.py            Streamlit dashboard
tests/                      pytest
output/                     generated portfolio and delivery packs
```
