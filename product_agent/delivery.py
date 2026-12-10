"""Delivery agent: turns a prioritized request into a delivery pack.

PRD, epics, user stories with acceptance criteria, future-state process design,
release plan with milestone dates, and the governance document for its track
(change request, or go-live readiness for a new system).

Offline, stories come from a library of patterns per project type, filled in
with the project's systems, teams and integrations, the way a product team's
template library works. In Claude mode, Claude also drafts the PRD narrative.
"""
from datetime import timedelta

from . import llm
from .brd import success_metrics
from .diagrams import process_graph, to_mermaid
from .governance import CHANGE_TIER_RULES, GATE_NAME, STAGES, change_risk, freeze_check, gate_requirements

# share of the project's duration spent in each stage
STAGE_SHARE = {"Define": 0.15, "Design": 0.15, "Build": 0.30, "Test": 0.20, "Deploy": 0.05, "Hypercare": 0.15}


def _lead_team(p):
    return next((t for t in p["teams_affected"] if t != "All employees"), p["department"])


def _story(epic, role, want, so_that, ac, systems, critical=False, priority="Must"):
    return {"epic": epic, "story": f"As {role}, I want {want}, so that {so_that}.", "acceptance_criteria": ac,
            "systems": systems, "critical": critical, "priority": priority, "role": role, "want": want}


def build_backlog(p):
    """Epics and stories for the project, based on its type, systems and integrations."""
    team = _lead_team(p).lower()
    sysm = p.get("new_system") or p["systems"][0]
    sox = p["sox_relevant"]
    s = []

    if p["type"] == "implementation":
        s += [
            _story("Configure " + sysm, f"a {team} lead", f"{sysm} set up with our entities, departments and categories",
                   "every request lands in the right place from day one",
                   [f"Given the approved design, when {sysm} is configured, then all entities, departments and categories match NetSuite",
                    "Given a test request, when it is submitted, then it routes to the correct approvers"], [sysm, "NetSuite"] if "NetSuite" in p["systems"] else [sysm], sox),
            _story("Configure " + sysm, "an approver", "approval rules by amount, department and category",
                   "spend is approved by the right people before it happens",
                   ["Given a request above a threshold, when it is submitted, then the extra approver is added automatically",
                    "Given an approver is out of office, when a request arrives, then it goes to the named delegate"], [sysm], sox),
            _story("Access and security", "an IT administrator", "role-based access with segregation of duties",
                   "no one can both request and approve the same transaction",
                   ["Given the role matrix, when users are provisioned, then each has only the approved role",
                    "Given a requester, when they open their own request, then they cannot approve it"], [sysm], True),
        ]
        if "Okta" in p["systems"]:
            s.append(_story("Access and security", "an employee", "to sign in to " + sysm + " with Okta",
                            "access is granted and removed with my employment status",
                            ["Given an active employee, when they open " + sysm + ", then they sign in through Okta",
                             "Given a terminated employee, when Okta deactivates them, then " + sysm + " access is removed the same day"],
                            [sysm, "Okta"], True))
        if p["data_migration"]:
            s += [
                _story("Data migration", "the data migration owner", "legacy records extracted, cleansed and mapped",
                       "only accurate, active data moves to " + sysm,
                       ["Given the legacy extract, when cleansing rules run, then duplicates and inactive records are excluded and listed"], [sysm], sox),
                _story("Data migration", "the Controller", "a tie-out between legacy and " + sysm + " after the load",
                       "I can sign off that the migration is complete and accurate",
                       ["Given the load is complete, when the tie-out runs, then row counts match by entity",
                        "Given key fields, when compared, then every variance is listed and resolved before go-live"], [sysm], True),
            ]
        s.append(_story("Training and change management", "an end user", "short training and a quick-reference guide",
                        "I can use " + sysm + " on day one without help", ["Given launch week, when I open " + sysm + ", then the guide and support channel are linked"],
                        [sysm], False, "Should"))
    elif p["type"] == "automation":
        src = p["integrations"][0][0] if p["integrations"] else p["systems"][0]
        dst = p["integrations"][0][1] if p["integrations"] else p["systems"][0]
        wi = p.get("work_item", "item")
        wis = wi + "s"
        s += [
            _story("Intake and reading", f"a {team} specialist", f"new {wis} from {src} read automatically",
                   "nobody re-keys data", [f"Given a new {wi} in {src}, when it arrives, then its fields are captured within 15 minutes",
                                           f"Given a {wi} that can't be read, when reading fails, then it goes to the exception queue with the reason"], [src], sox),
            _story("Rules and decisions", f"a {team} manager", f"{wis} that pass every rule handled automatically",
                   "the team only works exceptions", [f"Given a {wi} that passes the rules, when they run, then it is handled with no manual touch",
                                                      f"Given a {wi} that fails a rule, when they run, then it is not handled automatically"], [src, dst], True),
            _story("Rules and decisions", "a system owner", "thresholds and rules kept in configuration",
                   "the business can tune them through a change request without code changes",
                   ["Given a rule change, when it is approved and deployed, then the next run uses the new value and the change is logged"], [dst], sox),
            _story("Exception routing", f"a {team} reviewer", f"each {wi} exception routed to me with a plain-language reason",
                   "I know what to check without investigating from scratch",
                   ["Given an exception, when it is routed, then the queue and the reason are shown",
                    "Given a resolved exception, when I close it, then my decision is recorded"], [dst], sox),
            _story("Audit and controls", "an internal auditor", "a log of every automated decision",
                   "I can test the control and trace any " + wi, [f"Given any processed {wi}, when I look it up, then I see the rule, inputs, decision, time and any reviewer action"], [dst], True),
            _story("Metrics and rollout", "the sponsor", "the automation run in shadow mode before it acts",
                   "we prove accuracy before turning it on", ["Given two weeks of shadow mode, when results are compared to manual decisions, then accuracy is reported and the go-live decision is documented"],
                   [dst], sox),
        ]
    elif p["type"] == "integration":
        s.append(_story("Design and mapping", "the system owner", "a signed-off field mapping for each data flow",
                        "everyone agrees what moves where", ["Given the mapping document, when reviewed, then business and system owners approve every field"], p["systems"], sox))
    elif p["type"] == "enhancement":
        s += [
            _story("Design", f"a {team} lead", "the future-state structure and old-to-new mapping",
                   "we can approve the change before building it", ["Given the mapping, when reviewed, then every old value maps to exactly one new value"], [p["systems"][0]], sox),
            _story("Build in sandbox", "the system owner", "the change built and tested in a sandbox first",
                   "production is never the test environment", ["Given the sandbox build, when unit tests run, then all pass before UAT starts"], [p["systems"][0]], sox),
            _story("Impact on dependents", "a report owner", "saved searches, reports and integrations updated for the change",
                   "nothing downstream breaks", ["Given the dependency list, when the change is applied, then each dependent report and integration is retested"], p["systems"], True),
        ]
        if p["data_migration"]:
            s.append(_story("Remap data", "the Controller", "balances and records remapped with a tie-out",
                            "the books match before and after", ["Given the remap, when the tie-out runs, then balances by entity and account match the pre-change trial balance"], [p["systems"][0]], True))
    elif p["type"] == "reporting":
        s += [
            _story("Dashboard", "an executive", "a self-service view of the numbers I ask for weekly",
                   "I don't wait for an analyst", ["Given the dashboard, when I filter by period and department, then results load in under 10 seconds"], p["systems"], False),
            _story("Tie-out and access", "the FP&A director", "dashboard totals that tie to the general ledger",
                   "execs trust the numbers", ["Given month end, when totals are compared to NetSuite, then they match"], p["systems"], True),
        ]

    # one story per data flow (all types except automation, which already covers its main flow)
    flows = p["integrations"][1:] if p["type"] == "automation" else p["integrations"]
    for a, b, what in flows:
        s.append(_story("Integrations", "the system owner", f"{what} to flow from {a} to {b} automatically",
                        "data is entered once", [f"Given a new or updated record in {a}, when the sync runs, then {b} shows it with mapped fields",
                                                 f"Given a record that fails, when the sync runs, then the owner is alerted and can re-process it"], [a, b], sox))
    if p["integrations"] and p["type"] != "reporting":
        s.append(_story("Integrations", "the system owner", "a daily reconciliation between source and target",
                        "missing or mismatched records are caught the same day",
                        ["Given the daily run, when counts and totals differ, then the variance report lists each record"],
                        sorted({x for a, b, _ in p["integrations"] for x in (a, b)}), sox))

    for i, st in enumerate(s, 1):
        st["id"] = f"{p['id']}-S{i:02d}"
    return s


def release_plan(p, start):
    """Stage dates from a start date, sized by the project's duration. Moves go-live out of a freeze."""
    total_days = p["duration_weeks"] * 7
    plan, d = [], start
    plan.append({"stage": "Intake", "start": start, "end": start, "milestone": GATE_NAME["Intake"]})
    for stage, share in STAGE_SHARE.items():
        days = max(2, round(total_days * share))
        end = d + timedelta(days=days)
        plan.append({"stage": stage, "start": d, "end": end, "milestone": GATE_NAME.get(stage, "")})
        d = end
    deploy = next(x for x in plan if x["stage"] == "Deploy")
    tier = "go-live" if p["track"] == "go-live" else change_risk(p)[0]
    ok, msg = freeze_check(tier, deploy["end"])
    note = None
    if not ok:
        shift = timedelta(days=settings_freeze() + 1)
        note = f"Go-live moved out of the quarter-end freeze. {msg}"
        idx = plan.index(deploy)
        for x in plan[idx:]:
            x["start"] += shift
            x["end"] += shift
    return plan, note


def settings_freeze():
    from .config import settings
    return settings()["freeze_days_before_quarter_end"]


def process_mermaid(p):
    return to_mermaid(process_graph(p), "TD")


def prd_markdown(p, stories, plan, note):
    goals = success_metrics(p)
    narrative = ""
    if llm.mode() == "claude":
        narrative = llm.write("You are a Finance Systems product manager. Write a 4-6 sentence product vision for this "
                              "project: the user, the outcome, and what will be different. Plain language, no preamble.",
                              f"{p['title']}\n{p.get('request_text', '')}", max_tokens=350)
    epics = list(dict.fromkeys(s["epic"] for s in stories))
    out = [f"# PRD: {p['title']} ({p['id']})", "",
           f"**Track:** {p['track']} · **Size:** {p['size']} · **Sponsor:** {p['sponsor']} · **Business lead:** {p['requested_by']}", ""]
    if narrative:
        out += ["## Vision", "", narrative, ""]
    out += ["## Problem", "", p.get("request_text", "").strip(), "",
            "## Goals and success metrics", ""] + [f"- {g}" for g in goals]
    out += ["", "## Non-goals", "", "- Redesigning processes outside the teams in scope",
            "- Replacing systems not listed in the architecture", "",
            "## Users", ""] + [f"- {t}" for t in p["teams_affected"]]
    counts = {e: sum(s["epic"] == e for s in stories) for e in epics}
    out += ["", "## Epics", ""] + [f"{i}. **{e}** ({counts[e]} {'story' if counts[e] == 1 else 'stories'})" for i, e in enumerate(epics, 1)]
    out += ["", "## Controls (SOX)" if p["sox_relevant"] else "## Controls", ""]
    if p["sox_relevant"]:
        out += ["- Every approval, automated decision and configuration change is logged with user and timestamp",
                "- Segregation of duties enforced by role", "- Screenshots kept for every UAT case",
                f"- Production changes follow the {p['track']} governance track"]
    else:
        out += ["- Standard change management; screenshots for high/critical UAT cases"]
    out += ["", "## Release plan", "", "| Stage | Start | End | Exit gate |", "|---|---|---|---|"]
    out += [f"| {x['stage']} | {x['start']:%b %d} | {x['end']:%b %d, %Y} | {x['milestone']} |" for x in plan]
    if note:
        out += ["", f"> {note}"]
    out += ["", "## Future-state process", "", "```mermaid", process_mermaid(p), "```", ""]
    return "\n".join(out)


def governance_markdown(p, plan):
    deploy = next(x for x in plan if x["stage"] == "Deploy")
    if p["track"] == "go-live":
        appr, ev = gate_requirements(p, "Deploy")
        out = [f"# Go-live readiness: {p['title']} ({p['id']})", "",
               f"New system: **{p['new_system']}**. Target go-live: **{deploy['end']:%b %d, %Y}**.", "",
               "A new system needs more than a change request: it has to be secured, loaded, tied out and brought under IT general controls before anyone uses it.", "",
               "## Go/no-go checklist", "", "| Item | Owner | Status | Evidence link |", "|---|---|---|---|"]
        out += [f"| {e} | | Not started | |" for e in ev if e != "Go/no-go checklist"]
        out += ["", "## Cutover plan (outline)", "",
                "1. Freeze changes in the legacy process (date set in the cutover plan)",
                "2. Final data extract, load and tie-out" if p["data_migration"] else "2. Configure production from the approved design",
                "3. Enable SSO and provision users from the approved role matrix",
                "4. Smoke test in production with read-only checks", "5. Go/no-go meeting and sign-off", "6. Announce launch and open hypercare",
                "", "## Rollback", "",
                "Keep the legacy process available until hypercare exit. If go/no-go criteria fail after launch, route new requests back to the legacy process and reverse open transactions with documented approval.",
                "", "## Sign-off", "", "| Role | Name | Decision | Date |", "|---|---|---|---|"]
        out += [f"| {a} | | | |" for a in appr]
        return "\n".join(out) + "\n"

    tier, points, reasons = change_risk(p)
    rules = CHANGE_TIER_RULES[tier]
    ok, msg = freeze_check(tier, deploy["end"])
    out = [f"# Change request: {p['title']} ({p['id']})", "",
           "| | |", "|---|---|",
           f"| Systems | {', '.join(p['systems'])} |",
           f"| Risk tier | **{tier.upper()}** ({points} points) |",
           f"| Planned deployment | {deploy['end']:%b %d, %Y} |",
           f"| Freeze window | {'OK' if ok else 'BLOCKED'}: {msg} |",
           "", "## Why this tier", ""] + [f"- {r}" for r in reasons]
    out += ["", "## Required approvals", "", "| Role | Name | Decision | Date |", "|---|---|---|---|"]
    out += [f"| {a} | | | |" for a in rules["approvers"]]
    out += ["", "## Required evidence", ""] + [f"- [ ] {e}" for e in rules["evidence"]]
    out += ["", "## Rollback plan", "",
            "1. Disable the change (feature flag, workflow or integration toggle) so the process falls back to manual",
            "2. Restore the previous configuration from the documented baseline",
            "3. Reprocess or reverse any records created during the window, with approval",
            "4. Confirm in the post-deployment check that the fallback is working", "",
            "## Post-deployment validation", "",
            "- Compare the first day's results against the expected outcomes from UAT",
            "- System owner confirms no errors in integration and job logs", ""]
    return "\n".join(out)
