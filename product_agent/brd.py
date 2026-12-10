"""Intake documents: the BRD and a first architecture diagram for every request.

Offline, the BRD is built from the intake fields and a requirement library per
project type. In Claude mode, Claude also drafts the problem statement and
requirements in plain language; the numbers, scores and sign-offs still come
from the rules.
"""
from . import llm
from .diagrams import architecture_graph, to_mermaid
from .governance import gate_requirements


def architecture_mermaid(p):
    return to_mermaid(architecture_graph(p), "LR")


TYPE_REQUIREMENTS = {
    "implementation": [
        "Single front door for the process, replacing email and spreadsheets",
        "Role-based access with segregation of duties between requesters, approvers and admins",
        "Configurable approval workflows by amount, department and category",
        "Every approval and change recorded with user and timestamp",
        "Reporting on volume, cycle time and exceptions",
    ],
    "integration": [
        "Automated, scheduled data flow with no manual re-keying",
        "Field mapping signed off by the business and system owners",
        "Failed records alert the owner and can be re-processed",
        "Daily reconciliation report between source and target",
    ],
    "automation": [
        "Clean transactions handled with no manual touch",
        "Exceptions routed to the right queue with a plain-language reason",
        "Thresholds and rules configurable without code changes",
        "Every automated decision logged for audit",
        "Monthly metrics: straight-through rate, exceptions by reason, false positives",
    ],
    "enhancement": [
        "Changes made in a sandbox and tested before production",
        "Existing reports, saved searches and integrations keep working",
        "Mapping from old to new values documented and approved",
    ],
    "reporting": [
        "Self-service view with filters by period, department and vendor",
        "Numbers tie out to the general ledger",
        "Access limited to approved roles",
    ],
}

OPEN_QUESTIONS = {
    "implementation": ["Which legacy data must migrate, and how much history?", "Who owns admin and configuration after go-live?",
                       "Which approval rules change, and who signs off on the new matrix?"],
    "integration": ["What is the system of record for each field?", "How often must data sync (real time, daily)?",
                    "Who is alerted when a record fails?"],
    "automation": ["What tolerance or threshold is acceptable to auto-process?", "Who reviews each exception type?",
                   "What does success look like after 90 days?"],
    "enhancement": ["Which reports and integrations depend on the current setup?", "Is there a cutover date tied to period close?"],
    "reporting": ["Who are the primary users and how often do they look?", "Which numbers must tie out, and to what?"],
}


def success_metrics(p):
    h = p["manual_hours_per_month"]
    m = [f"Manual effort: from ~{h:g} h/month today to a target set in Define (baseline confirmed first)"]
    if p["type"] == "automation":
        m.append("Straight-through rate and exception rate by reason, tracked monthly")
    if p["type"] == "implementation":
        m.append("Adoption: share of requests going through the new system instead of email")
        m.append("Cycle time from request to completion")
    if p["sox_relevant"]:
        m.append("Zero control deficiencies on the process at the next audit")
    if p.get("control_gap"):
        m.append(f"Control gap closed: {p['control_gap'].lower()}")
    return m


def brd_markdown(p, rank=None):
    f = p["factors"]
    approvers, _ = gate_requirements(p, "Define")
    problem = p.get("request_text", "").strip()
    reqs = list(TYPE_REQUIREMENTS[p["type"]])
    reqs += [f"{a} to {b}: {what}" for a, b, what in p["integrations"]]
    if "Okta" in p["systems"]:
        reqs.append("Single sign-on and provisioning through Okta")
    if p["sox_relevant"]:
        reqs.append("Controls documented in the SOX narrative and tested before go-live")
    if llm.mode() == "claude":
        problem = llm.write("You are a Finance Systems program manager. Rewrite the request as a crisp BRD problem "
                            "statement (3-4 sentences): who is affected, what goes wrong today, and the cost. No preamble.",
                            problem, max_tokens=300)
        extra = llm.write("List 3-5 additional business requirements for this request as short bullet lines starting "
                          "with '- '. Only requirements implied by the request. No preamble.", problem, max_tokens=300)
        reqs += [l.lstrip("- ").strip() for l in extra.splitlines() if l.strip().startswith("-")]

    out = [
        f"# BRD: {p['title']} ({p['id']})", "",
        "| | |", "|---|---|",
        f"| Requested by | {p['requested_by']} ({p['department']}) |",
        f"| Sponsor | {p['sponsor']} |",
        f"| Submitted | {p['submitted']} |",
        f"| Type / governance track | {p['type'].title()} / {p['track']} |",
        f"| Size | {p['size']} (~{p['effort_hours']} team hours, ~{p['duration_weeks']} weeks) |",
        f"| Priority score | {p['priority']}" + (f" (rank {rank})" if rank else "") + " |",
        "", "## 1. Business problem", "", problem, "",
        "**What it costs today**", "",
        f"- ~{p['manual_hours_per_month']:g} hours of manual work per month across {', '.join(p['teams_affected'])}",
        f"- Cost of that work plus stated hard savings: ~${p['annual_value_usd']:,.0f}/yr. This is the upper bound of the "
        "benefit; the realistic target is set in Define.",
    ]
    if p.get("control_gap"):
        out.append(f"- Control gap: {p['control_gap']}")
    if p.get("deadline"):
        out.append(f"- Hard deadline: {p['deadline']:%b %d, %Y} ({p['deadline_reason']})")
    out += ["", "## 2. Desired outcome and success metrics", ""] + [f"- {m}" for m in success_metrics(p)]
    out += ["", "## 3. Scope", "", "**In scope**", "", f"- Systems: {', '.join(p['systems'])}"]
    out += [f"- Data flow: {a} to {b} ({what})" for a, b, what in p["integrations"]]
    out += [f"- Teams: {', '.join(p['teams_affected'])}", "", "**Out of scope (confirm in Define)**", "",
            "- Process changes in teams not listed above", "- Changes to systems not listed above"]
    out += ["", "## 4. Stakeholders and roles", "", f"- **Sponsor:** {p['sponsor']}", f"- **Business lead:** {p['requested_by']}"]
    out += [f"- {r}" for r in p["roles"]]
    out += ["", "## 5. High-level requirements", ""] + [f"{i}. {r}" for i, r in enumerate(reqs, 1)]
    out += ["", "## 6. Impact estimate", "", "| Factor | Score (1-5) | Why |", "|---|---|---|"]
    out += [f"| {k.replace('_', ' ').capitalize()} | {v['score']} | {v['why']} |" for k, v in f.items()]
    out += ["", f"Cost of delay **{p['cost_of_delay']}** x confidence ({p['confidence']}) / size ({p['size']}) "
                f"= priority **{p['priority']}**."]
    out += ["", "## 7. Dependencies, risks and assumptions", ""]
    out.append(f"- Depends on: {', '.join(p['depends_on'])}" if p["depends_on"] else "- No dependencies on other projects")
    if p["data_migration"]:
        out.append("- Data migration: tie-out evidence required before go-live (row counts, field comparison, variances resolved)")
    out.append(f"- Confidence in the estimates: {p['confidence']}. Numbers come from the requester and are confirmed in Define.")
    out += ["", "## 8. Open questions for Define", ""] + [f"- {q}" for q in OPEN_QUESTIONS[p["type"]]]
    out += ["", "## 9. Sign-off to exit Define", "", "| Role | Name | Decision | Date |", "|---|---|---|---|"]
    out += [f"| {a} | | | |" for a in approvers]
    out += ["", "## Architecture (first draft)", "", "```mermaid", architecture_mermaid(p), "```", ""]
    return "\n".join(out)
