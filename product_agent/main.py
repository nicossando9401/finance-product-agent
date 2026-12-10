"""Runs both agents and writes everything to output/.

    python -m product_agent.main                # portfolio + delivery packs
    python -m product_agent.main portfolio      # intake agent only
    python -m product_agent.main delivery       # delivery agent only (needs a portfolio run first)
"""
import csv
import json
import sys
from datetime import date

import yaml

from . import llm
from .brd import architecture_mermaid, brd_markdown
from .config import DATA, OUTPUT, settings
from .delivery import build_backlog, governance_markdown, prd_markdown, process_mermaid, release_plan
from .governance import STAGES, gate_status, load_approvals
from .intake import enrich, load_requests
from .overlap import find_overlaps
from .planning import plan, project_capacity_per_quarter
from .scoring import score
from .uat import build_cases, write_csv


def _json_default(o):
    return o.isoformat() if isinstance(o, date) else str(o)


# ---------------------------------------------------------------- agent 1
def run_portfolio(requests=None):
    reqs = [score(enrich(r)) for r in (requests or load_requests())]
    ranked = sorted(reqs, key=lambda r: -r["priority"])
    rank = {r["id"]: i for i, r in enumerate(ranked, 1)}
    overlaps = find_overlaps(reqs)
    merged = {max(o["a"], o["b"], key=rank.get) for o in overlaps if o["similarity"] >= settings()["merge_threshold"]}
    placed, loads = plan(ranked, merged)
    for r in ranked:
        r["rank"] = rank[r["id"]]
        r["plan"] = {k: v for k, v in placed[r["id"]].items() if k != "end_index"}
        r["overlaps"] = [o for o in overlaps if r["id"] in (o["a"], o["b"])]
    return {"generated": date.today().isoformat(), "mode": llm.mode(), "projects": ranked, "overlaps": overlaps,
            "capacity": loads, "capacity_per_quarter": project_capacity_per_quarter()}


def write_portfolio(portfolio):
    OUTPUT.mkdir(exist_ok=True)
    (OUTPUT / "portfolio.json").write_text(json.dumps(portfolio, indent=2, default=_json_default))
    for p in portfolio["projects"]:
        d = OUTPUT / "projects" / p["id"]
        d.mkdir(parents=True, exist_ok=True)
        (d / "BRD.md").write_text(brd_markdown(p, p["rank"]))
        (d / "architecture.mmd").write_text(architecture_mermaid(p) + "\n")
    (OUTPUT / "portfolio_review.md").write_text(portfolio_review_markdown(portfolio))


def portfolio_review_markdown(portfolio):
    ps = portfolio["projects"]
    out = ["# Portfolio review: recommended top 10", "",
           f"{len(ps)} requests scored. Capacity after KTLO and admin: {portfolio['capacity_per_quarter']:,} team hours per quarter.", "",
           "| Rank | ID | Project | Size | Priority | Recommendation | Why |", "|---|---|---|---|---|---|---|"]
    for p in ps[:10]:
        pl = p["plan"]
        w = settings()["weights"]
        top = max(p["factors"].items(), key=lambda kv: kv[1]["score"] * w[kv[0]])
        out.append(f"| {p['rank']} | {p['id']} | {p['title']} | {p['size']} | {p['priority']} | "
                   f"{pl['status']}{' · ' + pl['quarter'] if pl['quarter'] else ''} | {top[0].replace('_', ' ')}: {top[1]['why']} |")
    out += ["", "## Capacity by quarter", "", "| Quarter | Planned hours | Capacity |", "|---|---|---|"]
    out += [f"| {c['quarter']} | {c['planned_hours']:,} | {c['capacity_hours']:,} |" for c in portfolio["capacity"]]
    if portfolio["overlaps"]:
        out += ["", "## Overlapping requests", ""]
        out += [f"- {o['a']} and {o['b']} (similarity {o['similarity']}): shared systems {', '.join(o['shared_systems']) or 'none'}"
                for o in portfolio["overlaps"]]
    risks = [p for p in ps if p["plan"].get("deadline_risk")]
    if risks:
        out += ["", "## Deadline risks", ""] + [f"- {p['id']} {p['title']}: {p['plan']['reason']}" for p in risks]
    out += ["", "Decision for the meeting: confirm or move each project's quarter.", ""]
    return "\n".join(out)


# ---------------------------------------------------------------- agent 2
def load_status():
    return yaml.safe_load((DATA / "project_status.yaml").read_text())


def apply_uat_results(cases, seed, pid):
    if not seed:
        return cases
    default, overrides = seed.get("default", {}), seed.get("overrides", {})
    for c in cases:
        short = c["Test Case ID"].split("-")[-1]
        r = {**default, **overrides.get(short, {})}
        c["Status"] = r.get("status", "Not Run")
        if c["Status"] in ("Passed", "Failed"):
            c["Test Date"] = str(r.get("date", ""))
            for k in c:
                if k.endswith(" Tester") and not c[k]:
                    c[k] = r.get("tester", "")
                    break
            if not r.get("no_evidence"):
                c["Evidence Link"] = f"sample-evidence/{pid}/{c['Test Case ID']}.png (placeholder)"
            first_actual = next(k for k in c if k.startswith("Actual Result"))
            c[first_actual] = "As expected" if c["Status"] == "Passed" else "Did not match expected result"
        c["Defect # / Comments"] = r.get("defect", "")
    return cases


def run_delivery(portfolio):
    status = load_status()
    approvals = load_approvals()
    packs = {}
    by_id = {p["id"]: p for p in portfolio["projects"]}
    for pid, st in status["projects"].items():
        p = by_id[pid]
        d = OUTPUT / "projects" / pid
        d.mkdir(parents=True, exist_ok=True)
        stories = build_backlog(p)
        rel, note = release_plan(p, st["start"])
        cols, cases = build_cases(p, stories)
        cases = apply_uat_results(cases, st.get("uat"), pid)

        (d / "PRD.md").write_text(prd_markdown(p, stories, rel, note))
        (d / "process.mmd").write_text(process_mermaid(p) + "\n")
        (d / ("go_live_readiness.md" if p["track"] == "go-live" else "change_request.md")).write_text(governance_markdown(p, rel))
        with open(d / "backlog.csv", "w", newline="") as f:  # Jira-importable
            w = csv.writer(f)
            w.writerow(["Issue Key", "Issue Type", "Epic", "Summary", "Acceptance Criteria", "Priority", "Labels"])
            for s in stories:
                w.writerow([s["id"], "Story", s["epic"], s["story"], " | ".join(s["acceptance_criteria"]), s["priority"],
                            "sox" if p["sox_relevant"] else ""])
        write_csv(d / "uat_test_cases.csv", cols, cases)

        current = STAGES.index(st["current_stage"])
        gates = []
        for i, stage in enumerate(STAGES[:-1]):
            ev = set(st.get("evidence", {}).get(stage, []))
            g = gate_status(p, stage, approvals, ev, cases if stage == "Test" else None)
            g["stage"] = stage
            g["state"] = "passed" if i < current else "current" if i == current else "upcoming"
            gates.append(g)
        packs[pid] = {"current_stage": st["current_stage"], "start": st["start"], "release_plan": rel,
                      "plan_note": note, "stories": len(stories), "test_cases": len(cases), "gates": gates}
    (OUTPUT / "delivery.json").write_text(json.dumps({"as_of": status["delivery_as_of"], "projects": packs},
                                                     indent=2, default=_json_default))
    return packs


def main():
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    portfolio = run_portfolio()
    if what in ("all", "portfolio"):
        write_portfolio(portfolio)
        print((OUTPUT / "portfolio_review.md").read_text())
    if what in ("all", "delivery"):
        packs = run_delivery(portfolio)
        for pid, pk in packs.items():
            cur = next(g for g in pk["gates"] if g["state"] == "current")
            missing = cur["approvers_missing"] + cur["evidence_missing"] + cur["blockers"]
            print(f"{pid}: {pk['current_stage']} ({pk['stories']} stories, {pk['test_cases']} test cases) - "
                  + ("ready to advance" if cur["can_advance"] else f"{len(missing)} item(s) before {cur['gate']}"))


if __name__ == "__main__":
    main()
