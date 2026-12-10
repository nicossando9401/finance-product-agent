"""Offline tests for both agents: calendar, scoring, sizing, overlap, planning, gates, change tiers, UAT."""
from datetime import date

import pytest

from product_agent import governance as gov
from product_agent.config import fiscal_quarter, upcoming_quarters
from product_agent.delivery import build_backlog, release_plan
from product_agent.intake import enrich, load_requests
from product_agent.main import run_portfolio
from product_agent.overlap import find_overlaps
from product_agent.scoring import score
from product_agent.uat import build_cases, columns


@pytest.fixture(scope="module")
def portfolio():
    return run_portfolio()


@pytest.fixture(scope="module")
def by_id(portfolio):
    return {p["id"]: p for p in portfolio["projects"]}


# ---------------------------------------------------------------- calendar
def test_fiscal_year_starts_in_february():
    assert fiscal_quarter(date(2027, 2, 1))[:2] == (2028, 1)
    assert fiscal_quarter(date(2027, 1, 31))[:2] == (2027, 4)
    assert fiscal_quarter(date(2027, 5, 1))[2] == date(2027, 5, 1)


def test_planning_starts_with_next_quarter():
    assert [q["label"] for q in upcoming_quarters()] == ["FY28 Q1", "FY28 Q2", "FY28 Q3", "FY28 Q4"]


# ---------------------------------------------------------------- scoring and sizing
def test_every_factor_has_a_score_and_a_reason(by_id):
    for p in by_id.values():
        for f in p["factors"].values():
            assert 1 <= f["score"] <= 5 and f["why"]


def test_new_system_with_migration_is_extra_large(by_id):
    assert by_id["FIN-101"]["size"] == "XL" and by_id["FIN-101"]["track"] == "go-live"


def test_changes_to_existing_systems_use_the_change_track(by_id):
    assert by_id["FIN-103"]["track"] == "change"


def test_audit_finding_raises_risk_score():
    r = enrich(next(x for x in load_requests() if x["id"] == "FIN-110"))
    base = score(r)["factors"]["risk_reduction"]["score"]
    assert score({**r, "audit_finding": True})["factors"]["risk_reduction"]["score"] > base


def test_low_confidence_lowers_priority():
    r = enrich(next(x for x in load_requests() if x["id"] == "FIN-104"))
    assert score({**r, "confidence": "low"})["priority"] < score(r)["priority"]


# ---------------------------------------------------------------- overlap and planning
def test_duplicate_invoice_requests_are_flagged_and_merged(portfolio, by_id):
    pairs = {(o["a"], o["b"]) for o in portfolio["overlaps"]}
    assert ("FIN-104", "FIN-105") in pairs
    assert by_id["FIN-105"]["plan"]["status"] == "Merge candidate"


def test_declared_dependencies_are_not_flagged_as_overlaps():
    reqs = [score(enrich(r)) for r in load_requests()]
    assert not any({o["a"], o["b"]} == {"FIN-102", "FIN-106"} for o in find_overlaps(reqs))


def test_capacity_is_never_exceeded(portfolio):
    for c in portfolio["capacity"]:
        assert c["planned_hours"] <= c["capacity_hours"]


def test_dependents_start_after_their_dependency_finishes(by_id):
    q = [x["label"] for x in upcoming_quarters()]
    for p in by_id.values():
        for dep in p["depends_on"]:
            if p["plan"]["quarter"]:
                assert q.index(p["plan"]["quarter"]) > q.index(by_id[dep]["plan"]["quarter"])


def test_hard_deadlines_are_met_in_the_recommendation(by_id):
    assert not any(p["plan"].get("deadline_risk") for p in by_id.values())
    assert by_id["FIN-102"]["plan"]["status"] == "Committed"  # legacy contract ends Jul 31


# ---------------------------------------------------------------- governance
def test_broad_projects_need_sponsor_sign_off(by_id):
    appr, _ = gov.gate_requirements(by_id["FIN-102"], "Test")
    assert "Project sponsor" in appr
    appr, _ = gov.gate_requirements(by_id["FIN-104"], "Test")
    assert "Project sponsor" not in appr


def test_new_system_go_live_needs_more_than_a_change_request(by_id):
    _, ev = gov.gate_requirements(by_id["FIN-102"], "Deploy")
    assert "User access review and SoD check" in ev
    assert any("tie-out" in e for e in ev)
    _, ev = gov.gate_requirements(by_id["FIN-104"], "Deploy")
    assert "Approved change request" in ev


def test_change_tiers(by_id):
    assert gov.change_risk(by_id["FIN-103"])[0] == "high"   # COA: SOX, ledger, hard to reverse
    assert gov.change_risk(by_id["FIN-104"])[0] == "medium"
    assert gov.change_risk(by_id["FIN-113"])[0] == "minor"  # dashboard


def test_quarter_end_freeze():
    assert gov.in_freeze(date(2027, 4, 25)) and not gov.in_freeze(date(2027, 4, 15))
    assert gov.freeze_check("minor", date(2027, 4, 25))[0] is True
    assert gov.freeze_check("high", date(2027, 4, 25))[0] is False


def test_uat_gate_blocks_on_failures_and_missing_screenshots(by_id):
    p = by_id["FIN-104"]
    _, cases = build_cases(p, build_backlog(p))
    for c in cases:
        c.update({"Status": "Passed", "Evidence Link": "x.png"})
    cases[0]["Status"] = "Failed"
    cases[1]["Evidence Link"] = ""
    g = gov.gate_status(p, "Test", [], set(), cases)
    assert not g["can_advance"] and len(g["blockers"]) == 2


def test_gate_opens_when_everything_is_in(by_id):
    p = by_id["FIN-112"]
    appr, ev = gov.gate_requirements(p, "Define")
    log = [{"project_id": p["id"], "stage": "Define", "approver_role": a, "decision": "Approved"} for a in appr]
    assert gov.gate_status(p, "Define", log, set(ev))["can_advance"]


def test_rejected_approval_does_not_count(by_id):
    p = by_id["FIN-112"]
    appr, ev = gov.gate_requirements(p, "Define")
    log = [{"project_id": p["id"], "stage": "Define", "approver_role": a, "decision": "Rejected"} for a in appr]
    assert not gov.gate_status(p, "Define", log, set(ev))["can_advance"]


# ---------------------------------------------------------------- delivery outputs
def test_uat_columns_follow_the_projects_systems(by_id):
    cols = columns(by_id["FIN-102"])
    for s in ["Brex", "NetSuite", "Workday", "Okta"]:
        assert any(c.startswith(f"{s} Tester") for c in cols)
    assert cols[:2] == ["Test Case ID", "Jira Story #"] and "Evidence Link" in cols


def test_each_control_gets_one_negative_test(by_id):
    p = by_id["FIN-102"]
    _, cases = build_cases(p, build_backlog(p))
    negatives = [c["Acceptance Criteria"] for c in cases if c["Test Type"].startswith("Negative")]
    assert negatives and len(negatives) == len(set(negatives))


def test_every_story_has_acceptance_criteria(by_id):
    for pid in ["FIN-101", "FIN-103", "FIN-104", "FIN-108", "FIN-113"]:
        for s in build_backlog(by_id[pid]):
            assert s["acceptance_criteria"] and all(a.startswith("Given") for a in s["acceptance_criteria"])


def test_release_plan_moves_go_live_out_of_the_freeze(by_id):
    p = by_id["FIN-103"]
    plan, note = release_plan(p, date(2027, 3, 10))  # would go live Apr 26, inside the Q1 freeze
    deploy = next(x for x in plan if x["stage"] == "Deploy")
    assert note and "freeze" in note
    assert not gov.in_freeze(deploy["end"])
