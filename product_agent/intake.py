"""Intake: load requests, read free-text requests, size them and pick a governance track."""
from datetime import date

import yaml

from . import llm
from .config import DATA, settings

TYPES = ["implementation", "integration", "automation", "enhancement", "reporting"]

EXTRACT_PROMPT = f"""You are the intake analyst on a Finance Systems product team. Read the business request
and return these fields: title (short), type (one of {TYPES}), new_system (name or null),
systems (list), integrations (list of [from, to, what flows]), teams_affected (list),
users_affected (int), manual_hours_per_month (number), hard_savings_usd (number),
sox_relevant (bool), audit_finding (bool), control_gap (text or null),
deadline (YYYY-MM-DD or null), deadline_reason (text or null),
objectives (subset of: scale, close, spend, ai, global), data_migration (bool),
confidence (high/medium/low: how solid the numbers in the request are).
Only use numbers the request states or clearly implies; otherwise use 0 and lower the confidence."""


def load_requests(path=DATA / "intake_requests.yaml"):
    reqs = yaml.safe_load(path.read_text())
    for r in reqs:
        for k in ("deadline", "submitted"):
            if isinstance(r.get(k), str):
                r[k] = date.fromisoformat(r[k])
    return reqs


def read_free_text(request_text, requested_by="", department=""):
    """Turn a free-text request into an intake record. Needs Claude mode."""
    if llm.mode() != "claude":
        raise RuntimeError("Reading free-text requests needs ANTHROPIC_API_KEY; use the structured form offline.")
    r = llm.extract_json(EXTRACT_PROMPT, request_text)
    r.update(request_text=request_text, requested_by=requested_by, department=department,
             depends_on=r.get("depends_on", []))
    if r.get("deadline"):
        r["deadline"] = date.fromisoformat(r["deadline"])
    return r


def complexity_points(r):
    """Simple, explainable complexity count used for t-shirt sizing."""
    pts = len(r["systems"]) + 2 * len(r["integrations"]) + len(r["teams_affected"]) / 2
    pts += 3 if r["data_migration"] else 0
    pts += 4 if r.get("new_system") else 0
    pts += 1 if r["sox_relevant"] else 0
    return round(pts, 1)


def tshirt_size(r):
    pts = complexity_points(r)
    for size, limit in settings()["size_thresholds"].items():
        if pts <= limit:
            return size
    return "XL"


def governance_track(r):
    """A new system goes live through the implementation track; everything else is a change to
    an existing system and goes through change management."""
    return "go-live" if r["type"] == "implementation" else "change"


def roles_needed(r):
    roles = ["Program manager", "Business systems analyst"]
    if r["integrations"]:
        roles.append("Integration engineer")
    if r["type"] in ("automation", "reporting"):
        roles.append("Automation / analytics developer")
    if r.get("new_system"):
        roles += [f"{r['new_system']} implementation partner or admin", "Security reviewer"]
    if r["data_migration"]:
        roles.append("Data migration owner")
    if r["sox_relevant"]:
        roles.append("SOX compliance reviewer")
    roles.append("UAT testers from " + ", ".join(t for t in r["teams_affected"] if t != "All employees"))
    return roles


def enrich(r):
    """Add the derived fields every later step uses."""
    s = settings()
    size = tshirt_size(r)
    r = dict(r)
    r.update(
        complexity_points=complexity_points(r),
        size=size,
        effort_hours=s["size_effort"][size]["hours"],
        duration_weeks=s["size_effort"][size]["weeks"],
        track=governance_track(r),
        broad_audience=len(r["teams_affected"]) >= s["broad_audience_teams"],
        roles=roles_needed(r),
    )
    return r
