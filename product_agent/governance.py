"""Stage gates, approvals and change management.

The lifecycle follows the IT EntApps SDLC: Intake, Define, Design, Build, Test,
Deploy, Hypercare, Maintenance. A project can only leave a stage when its gate
has every required approval and every required piece of evidence. That record
is the SOX audit trail.

Two governance tracks, because changing a system is not the same as launching one:

  change   - a change to a system already in production. A change request is
             risk-tiered (minor / medium / high); the tier sets approvers,
             evidence and whether it can deploy during the quarter-end freeze.
  go-live  - a new system. Adds a security review, cutover plan, data migration
             tie-out, user access review, ITGC onboarding and a go/no-go decision.

Sign-off rules follow the SDLC approvals table: projects affecting 4+ teams
need sponsor sign-off at kickoff, UAT and deployment.
"""
import csv
from datetime import date, timedelta

from .config import DATA, fiscal_quarter, settings

STAGES = ["Intake", "Define", "Design", "Build", "Test", "Deploy", "Hypercare", "Maintenance"]
STAGE_QUESTION = {
    "Intake": "The business has a specific ask.", "Define": "What do and don't we want?",
    "Design": "How do we get what we want?", "Build": "Create what we want.",
    "Test": "Did we get what we wanted?", "Deploy": "Let's use what we got.",
    "Hypercare": "Stabilize and get closer to what we want.", "Maintenance": "Run, repair and upgrade.",
}
GATE_NAME = {
    "Intake": "Project kickoff", "Define": "BRD sign-off", "Design": "Solution design sign-off",
    "Build": "Build complete", "Test": "UAT sign-off", "Deploy": "Production deployment approval",
    "Hypercare": "Hypercare exit",
}


# ------------------------------------------------------------------ change requests
def change_risk(p):
    """Points per risk factor -> change tier. Returns (tier, points, reasons)."""
    pts_cfg = settings()["change_risk_points"]
    checks = {
        "sox_relevant": (p["sox_relevant"], "touches a SOX-relevant process"),
        "posts_financial_data": ("NetSuite" in p["systems"] and p["type"] != "reporting", "creates or changes financial records in NetSuite"),
        "integration_change": (bool(p["integrations"]), f"{len(p['integrations'])} integration(s) change"),
        "over_100_users": (p["users_affected"] > 100, f"{p['users_affected']:,} users affected"),
        "hard_to_reverse": (p["data_migration"], "includes a data migration or structural change that is hard to reverse"),
    }
    reasons = [why for k, (hit, why) in checks.items() if hit]
    points = sum(pts_cfg[k] for k, (hit, _) in checks.items() if hit)
    tiers = settings()["change_tiers"]
    tier = "minor" if points <= tiers["minor"] else "medium" if points <= tiers["medium"] else "high"
    return tier, points, reasons


CHANGE_TIER_RULES = {
    "minor": {"approvers": ["Peer reviewer"],
              "evidence": ["Test evidence"],
              "freeze_allowed": True},
    "medium": {"approvers": ["Peer reviewer", "System owner"],
               "evidence": ["Test evidence", "UAT sign-off", "Rollback plan"],
               "freeze_allowed": False},
    "high": {"approvers": ["Peer reviewer", "System owner", "Business owner", "Change advisory review"],
             "evidence": ["Test evidence", "UAT sign-off", "Rollback plan", "Deployment plan and window",
                          "Post-deployment validation plan"],
             "freeze_allowed": False},
}


def in_freeze(d):
    """True if a date falls inside the pre-quarter-end freeze window."""
    end = fiscal_quarter(d)[3]
    return end - timedelta(days=settings()["freeze_days_before_quarter_end"]) < d <= end


def freeze_check(tier_or_track, d):
    if not in_freeze(d):
        return True, f"{d:%b %d, %Y} is outside the quarter-end freeze."
    if tier_or_track == "minor":
        return True, f"{d:%b %d, %Y} is inside the freeze, but minor changes are allowed."
    return False, (f"{d:%b %d, %Y} is inside the {settings()['freeze_days_before_quarter_end']}-day quarter-end freeze. "
                   "Move the date, or get an emergency approval from the Controller.")


# ------------------------------------------------------------------ gates
def gate_requirements(p, stage):
    """Approvers and evidence needed to leave `stage`."""
    broad, sox, golive = p["broad_audience"], p["sox_relevant"], p["track"] == "go-live"
    if stage == "Intake":
        return (["Project sponsor"] if broad else []) + ["Product Manager"], ["Intake scored and committed in portfolio review"]
    if stage == "Define":
        return ["Business lead", "Technical lead"], ["BRD", "Definition of done"]
    if stage == "Design":
        appr = ["Business lead", "Technical lead"] + (["Security reviewer"] if golive else [])
        ev = ["PRD", "Architecture diagram", "Future-state process design", "Release plan"]
        ev += ["Security review"] if golive else []
        ev += ["Data migration plan"] if p["data_migration"] else []
        ev += ["Control impact assessment"] if sox else []
        return appr, ev
    if stage == "Build":
        ev = ["Configuration / code peer review", "Unit test results"]
        ev += ["Change request raised"] if not golive else ["Cutover plan drafted"]
        return ["Peer reviewer"], ev
    if stage == "Test":
        appr = (["Project sponsor"] if broad else []) + ["Business lead", "Technical lead", "Testing participants"]
        ev = ["All UAT cases passed (or deferral approved)", "Defects logged and retested",
              "Screenshots for every test case" if sox else "Screenshots for high/critical test cases"]
        return appr, ev
    if stage == "Deploy":
        if golive:
            appr = ["Business lead", "Technical lead", "IT / ITGC owner"] + (["Project sponsor"] if broad else [])
            ev = ["Go/no-go checklist", "Cutover plan", "User access review and SoD check",
                  "ITGC onboarding (access, change management, backups)", "Training complete", "Hypercare plan"]
            ev += ["Data migration tie-out signed (row counts, field comparison, variances resolved)"] if p["data_migration"] else []
        else:
            tier = change_risk(p)[0]
            appr = list(dict.fromkeys(CHANGE_TIER_RULES[tier]["approvers"] + ["Business lead"] + (["Project sponsor"] if broad else [])))
            ev = ["Approved change request", "Freeze window check"] + CHANGE_TIER_RULES[tier]["evidence"]
        return appr, list(dict.fromkeys(ev))
    if stage == "Hypercare":
        return ["Business lead"], ["No open critical defects", "Hypercare metrics reviewed", "Handover to support (KTLO)"]
    return [], []


def load_approvals(path=DATA / "approval_log.csv"):
    if not path.exists():
        return []
    with open(path) as f:
        return list(csv.DictReader(f))


def gate_status(p, stage, approvals, evidence, uat=None):
    """What is still missing before `stage` can be exited.

    approvals: rows from the approval log; evidence: set of evidence names on file;
    uat: list of UAT rows (used for the Test gate).
    """
    need_appr, need_ev = gate_requirements(p, stage)
    got = {a["approver_role"] for a in approvals
           if a["project_id"] == p["id"] and a["stage"] == stage and a["decision"] == "Approved"}
    missing_appr = [a for a in need_appr if a not in got]
    missing_ev = [e for e in need_ev if e not in evidence]
    blockers = []
    if stage == "Test" and uat is not None:
        failed = [u["Test Case ID"] for u in uat if u["Status"] == "Failed"]
        not_run = [u["Test Case ID"] for u in uat if u["Status"] not in ("Passed", "Failed", "Deferred (approved)")]
        no_proof = [u["Test Case ID"] for u in uat if u["Status"] == "Passed" and not u.get("Evidence Link")
                    and (p["sox_relevant"] or u["Critical Path"] == "Y")]
        if failed:
            blockers.append(f"{len(failed)} failed test case(s): {', '.join(failed)}")
        if not_run:
            blockers.append(f"{len(not_run)} test case(s) not run yet")
        if no_proof:
            blockers.append(f"{len(no_proof)} passed case(s) missing screenshot evidence: {', '.join(no_proof[:5])}")
    return {
        "gate": GATE_NAME.get(stage, ""), "approvers_needed": need_appr, "approvers_missing": missing_appr,
        "evidence_needed": need_ev, "evidence_missing": missing_ev, "blockers": blockers,
        "can_advance": not (missing_appr or missing_ev or blockers),
    }


def record_approval(project_id, stage, role, name, decision="Approved", evidence="", comment="", when=None,
                    path=DATA / "approval_log.csv"):
    """Append one approval to the log (the audit trail)."""
    row = {"project_id": project_id, "stage": stage, "gate": GATE_NAME.get(stage, ""), "approver_role": role,
           "approver_name": name, "decision": decision, "date": (when or date.today()).isoformat(),
           "evidence": evidence, "comment": comment}
    new = not path.exists()
    with open(path, "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(row))
        if new:
            w.writeheader()
        w.writerow(row)
    return row
